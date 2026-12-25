"""markdown — normalization and the line-level markdown grammar every check shares.

Everything here preserves line geometry unless it says otherwise, so an offset
found in a derived text still resolves to the right source line.
"""
from __future__ import annotations

import re

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"   # symbols, pictographs, emoticons, transport, supplemental
    "\U00002700-\U000027BF"   # dingbats (✂ ✅ ✨ ❌ ❤)
    "\U0001F1E6-\U0001F1FF"   # regional indicators (flags)
    "\U0000FE0F"              # emoji variation selector
    "]"
)

CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

CODE_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?(?:\n([\s\S]*?))?(?:\n[ \t]*\1[ \t]*$|\Z)",
                           re.MULTILINE)
INLINE_CODE_RE = re.compile(r"`+[^`\n]*`+")
# The bodies exclude their own opener, so a run of unclosed `[` or `<` fails at once
# instead of rescanning the line from every one of them.
LINK_RE = re.compile(r"!?\[([^\[\]]*)\]\([^)]*\)")
BARE_URL_RE = re.compile(r"(?:https?|ftp)://\S+|www\.\S+")
FOOTNOTE_REF_RE = re.compile(r"\[\^[^\[\]]+\]")
HTML_TAG_RE = re.compile(r"<[^<>\n]+>")
EMPHASIS_RE = re.compile(r"\*\*\*|\*\*|\*|~~")
# Underscore emphasis only at a word boundary. CommonMark does not treat an
# intraword underscore as emphasis, and the old pattern did: `get_user_by_id`
# became `getuserbyid` and `MAX_RETRY_COUNT` became `MAXRETRYCOUNT`, which
# corrupted the word count, the n-gram counts, and the type-token ratio of every
# technical document that names an identifier outside backticks.
UNDERSCORE_EMPHASIS_RE = re.compile(
    r"(?<![A-Za-z0-9_])_{1,3}(?=\S)|(?<=\S)_{1,3}(?![A-Za-z0-9_])")
HEADING_LINE_RE = re.compile(r"^[ \t]*#{1,6}[ \t]+")
SETEXT_RE = re.compile(r"^[ \t]*(=+|-+)[ \t]*$")
LIST_MARKER_RE = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+")
BLOCKQUOTE_RE = re.compile(r"^[ \t]*>+[ \t]?")
TABLE_ROW_RE = re.compile(r"^[ \t]*\|.*\|?[ \t]*$")
TABLE_SEP_RE = re.compile(r"^[ \t]*\|?[\s:|-]*[-:][\s:|-]*\|?[ \t]*$")
SECTION_RULE_RE = re.compile(r"^[ \t]*([-*_])(?:[ \t]*\1){2,}[ \t]*$")
SECTION_RULE_MULTILINE_RE = re.compile(r"^[ \t]*([-*_])(?:[ \t]*\1){2,}[ \t]*$", re.MULTILINE)
FOOTNOTE_DEF_RE = re.compile(r"^[ \t]*\[\^[^\]]+\]:")


def normalize_text(text):
    """Canonical form every entry point must agree on.

    CRLF endings, a UTF-8 BOM, and stray control characters all change what the
    line-anchored patterns match: `---\\r\\n` front matter is not recognized as
    front matter, and a NUL inside a word breaks tokenization. `read_input` used
    to do this and the library entry point did not, so `lint(open(f).read())`
    and the CLI could disagree about the same file. Both call this now.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("﻿"):
        text = text[1:]
    return CONTROL_CHARS_RE.sub("", text)


def comment_spans(text):
    """(start, end) of every closed HTML comment."""
    spans = []
    start = text.find("<!--")
    while start >= 0:
        end = text.find("-->", start + 4)
        if end < 0:
            break
        spans.append((start, end + 3))
        start = text.find("<!--", end + 3)
    return spans


def _indent_width(line):
    lead = line[:len(line) - len(line.lstrip(" \t"))]
    return len(lead.expandtabs(4))


def indented_code_spans(text):
    """(start, end) of every code block written with four spaces and no fence.

    Follows the CommonMark rule: the block opens after a blank line, and inside a
    list item the four spaces count from the item's own text, so an indented
    second paragraph of a list item is prose.
    """
    fences = [m.span() for m in CODE_FENCE_RE.finditer(text)]
    spans: list = []
    items: list = []       # text column of each open list item, outermost first
    after_blank = True
    code_indent = 0        # indent the open code block needs, 0 when none is open
    pos = fence = 0
    for line in text.split("\n"):
        start, end = pos, pos + len(line)
        pos = end + 1
        while fence < len(fences) and fences[fence][1] <= start:
            fence += 1
        if fence < len(fences) and fences[fence][0] <= start:
            after_blank = False
            code_indent = 0
            continue
        if not line.strip():
            after_blank = True
            continue
        indent = _indent_width(line)
        if code_indent and indent >= code_indent:
            spans[-1] = (spans[-1][0], end)
            after_blank = False
            continue
        code_indent = 0
        marker = LIST_MARKER_RE.match(line)
        if marker or after_blank:
            while items and indent < items[-1]:
                items.pop()
        need = (items[-1] if items else 0) + 4
        if after_blank and indent >= need:
            spans.append((start, end))
            code_indent = need
        elif marker:
            items.append(len(marker.group(0).expandtabs(4)))
        after_blank = False
    return spans


def frontmatter_end(text):
    """Offset just past a leading YAML/TOML front-matter block, 0 without one."""
    if not (text.startswith("---\n") or text.startswith("+++\n")):
        return 0
    fence = text[:3]
    pos = 4
    for line in text[4:].split("\n"):
        pos += len(line)
        if line.strip() in (fence, "---", "..."):
            return pos
        pos += 1
    return 0  # no closing fence: treat as ordinary content


def blank_frontmatter(text):
    """Blank a leading YAML/TOML front-matter block (keeping line geometry).

    Front-matter delimiters (`---`) are otherwise counted as horizontal rules
    and the key/value lines are scored as prose.
    """
    end = frontmatter_end(text)
    return "\n" * text.count("\n", 0, end) + text[end:]


def strip_code(text):
    """Replace fenced and inline code with newline-preserving blanks.

    Keeps the character/line geometry so reported line numbers still line up
    with the original file.
    """
    def fence_sub(m):
        return "\n" * m.group(0).count("\n")
    text = CODE_FENCE_RE.sub(fence_sub, text)
    text = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), text)
    return text


def strip_inline_markup(line):
    line = LINK_RE.sub(r"\1", line)        # links/images -> anchor text only
    line = BARE_URL_RE.sub(" ", line)      # drop bare URLs
    line = FOOTNOTE_REF_RE.sub(" ", line)
    line = HTML_TAG_RE.sub(" ", line)
    line = EMPHASIS_RE.sub("", line)       # drop emphasis markers, keep words
    line = UNDERSCORE_EMPHASIS_RE.sub("", line)
    return line


def is_structural_line(line):
    """Headings, setext underlines, rules, and table rows: markup, not prose."""
    return bool(HEADING_LINE_RE.match(line) or SETEXT_RE.match(line)
                or SECTION_RULE_RE.match(line) or TABLE_ROW_RE.match(line))


__all__ = [
    "EMOJI_RE",
    "CONTROL_CHARS_RE",
    "CODE_FENCE_RE",
    "INLINE_CODE_RE",
    "LINK_RE",
    "BARE_URL_RE",
    "FOOTNOTE_REF_RE",
    "HTML_TAG_RE",
    "EMPHASIS_RE",
    "UNDERSCORE_EMPHASIS_RE",
    "HEADING_LINE_RE",
    "SETEXT_RE",
    "LIST_MARKER_RE",
    "BLOCKQUOTE_RE",
    "TABLE_ROW_RE",
    "TABLE_SEP_RE",
    "SECTION_RULE_RE",
    "SECTION_RULE_MULTILINE_RE",
    "FOOTNOTE_DEF_RE",
    "normalize_text",
    "comment_spans",
    "indented_code_spans",
    "frontmatter_end",
    "blank_frontmatter",
    "strip_code",
    "strip_inline_markup",
    "is_structural_line",
]
