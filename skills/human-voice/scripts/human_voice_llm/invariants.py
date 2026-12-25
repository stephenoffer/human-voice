"""invariants — did the rewrite keep every fact it was handed?

SKILL.md makes numbers, code, links, citations, quotes and proper nouns
invariant, and inside an agent the model checks that with a diff. Through a bare
API nobody runs the diff, and a smaller model is exactly the one that turns "p99
of 340 ms" into "sub-second latency". So the loop checks it deterministically.

Two tiers, because a deterministic check is only worth blocking on where it is
almost never wrong:

- `missing` / `added` block a pass. Numbers (single digits included, so "March 3"
  becoming "March 4" is caught) with their sign, magnitude and unit ("47.3 million"
  is not "47.3 billion", 340 ms is not 340 s), dates, links, inline, fenced and
  indented code, citations, and direct quotes of four or more words. A quote must survive verbatim; a quote the source never
  contained is a fabricated one.
- `review` never blocks. A sentence whose content survived while its negation,
  hedge, obligation or direction did not ("Never store secrets" -> "Store
  secrets"; "may cause" -> "causes"; "rose" -> "fell"), and proper nouns that
  appeared or vanished. At the start of a sentence a capital says nothing, so
  there it compares matched sentence pairs and asks a word list built from the
  stdlib's docstrings whether the new opener is an ordinary word: "The team
  audits" -> "Acme audits" is flagged, "Keep" -> "Leave" is not. Legitimate edits trip these too ("Don't hesitate to reach
  out" -> "Reach out" drops a negation and changes nothing), so they are handed to
  the model and the audit as questions, not verdicts.

This is still a floor. It reads tokens and sentence overlap, not meaning.
"""
from __future__ import annotations

import json
import os
import re
import textwrap
from collections import Counter

from human_voice_linter.checks.architecture.vocabulary import content_terms
from human_voice_linter.core.check import clip
from human_voice_linter.text.markdown import comment_spans, indented_code_spans
from human_voice_linter.text.tokens import STOPWORDS
from human_voice_linter.text.tokens import sentences as split_sentences

_FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})[^\n`]*\n.*?^[ \t>]*\1[ \t]*$", re.M | re.S)
_INLINE_CODE = re.compile(r"`([^`\n]+)`")
_URL = re.compile(r"\bhttps?://[^\s<>()\[\]\"']+[^\s<>()\[\]\"'.,;:!?]")
_LINK_TARGET = re.compile(r"\]\(([^)\s]+)")
# A real tag, not any text between a less-than and a greater-than sign: "p50 < 20
# ms and p99 > 300 ms" states two facts.
_HTML_TAG = re.compile(
    r"</?[A-Za-z][\w:-]*(?:\s+[A-Za-z@:][\w:@.-]*(?:=(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s\"'<>=]+))?)*"
    r"\s*/?>")
_PLACEHOLDER = re.compile(r"\[(?:SOURCE NEEDED|VERIFY)[^\]]*\]")
# Any bracketed all-caps marker ([SOURCE NEEDED], [FIGURE?], [OWNER?]) is an
# editor's note, not a name or a fact.
_MARKER = re.compile(r"\[[A-Z][A-Z0-9 ?_/:-]*\]")
_CITATION = re.compile(r"\[\d+(?:[,–-]\s*\d+)*\]|\([A-Z][A-Za-z'-]+(?: et al\.)?(?:,| and [A-Z][A-Za-z'-]+,)? (?:19|20)\d\d[a-z]?\)")

# Numbers with their sign, currency, magnitude or unit: 3.2, 1,200, -40%, $5,
# v1.2.3, 2026-09-16, 47.3 million, 12bn, 340 ms. A minus sign has to open the
# token, so the hyphen in 10-20 is a range and not a negative number.
_MAGNITUDE_WORDS = {"thousand": "k", "million": "m", "billion": "b", "trillion": "t"}
_NUMBER = re.compile(
    r"((?<![^\s(\[\"“'~<>=≤≥|*_])[-−–](?=[$€£¥]?\d))?"
    r"(?<![\w.])([$€£¥]?v?\d+(?:,\d+)*(?:\.\d+)*)", re.I)
_MAGNITUDE = re.compile(r"\s+(thousand|million|billion|trillion)\b", re.I)
_PERCENT = re.compile(r"[ \u00a0]?%|\s+per ?cent\b", re.I)
_SUFFIX = re.compile(r"[a-zA-Z]{1,3}\b")
_CLOCK = re.compile(r"[ \u00a0]?([ap])(?:\.[ ]?m\.|m\b)", re.I)
# The unit may follow a space, a hyphen ("a 5-minute call") or a wrapped line.
_UNIT = re.compile(r"([^\S\n]*\n?[^\S\n]*|-)(°[ \u00a0]?[CF]|[A-Za-zµμ]+)\b")
# Words match in any case, symbols only as written: "5 US states" is not
# microseconds. "in" and "a" after a number are words, so neither is a unit here.
_UNIT_WORDS = {alias: unit for unit, aliases in {
    "ns": "nanosecond nanoseconds", "us": "microsecond microseconds",
    "ms": "msec msecs millisecond milliseconds", "s": "sec secs second seconds",
    "min": "min mins minute minutes", "h": "hr hrs hour hours", "day": "day days",
    "week": "week weeks", "month": "month months", "year": "yr yrs year years",
    "byte": "byte bytes", "kb": "kb kilobyte kilobytes", "mb": "mb megabyte megabytes",
    "gb": "gb gigabyte gigabytes", "tb": "tb terabyte terabytes", "pb": "pb petabyte petabytes",
    "kib": "kib", "mib": "mib", "gib": "gib", "tib": "tib",
    "kbps": "kbps", "mbps": "mbps", "gbps": "gbps", "tbps": "tbps",
    "hz": "hz", "khz": "khz", "mhz": "mhz", "ghz": "ghz",
    "m": "meter meters metre metres", "yard": "yard yards",
    "l": "liter liters litre litres", "ml": "ml milliliter milliliters millilitre millilitres",
    "gallon": "gallon gallons",
    "mm": "mm millimeter millimeters millimetre millimetres",
    "cm": "cm centimeter centimeters centimetre centimetres",
    "km": "km kilometer kilometers kilometre kilometres", "mile": "mile miles",
    "ft": "foot feet", "inch": "inch inches",
    "mg": "mg milligram milligrams", "kg": "kg kilogram kilograms", "g": "gram grams",
    "lb": "lb lbs pound pounds", "oz": "oz ounce ounces",
    "usd": "usd", "eur": "eur euro euros", "gbp": "gbp", "jpy": "jpy yen", "cad": "cad",
    "aud": "aud", "chf": "chf", "cny": "cny", "inr": "inr rupee rupees",
    "dollar": "dollar dollars", "cent": "cent cents",
}.items() for alias in aliases.split()}
_UNIT_SYMBOLS = {"ns": "ns", "us": "us", "µs": "us", "μs": "us", "ms": "ms", "s": "s", "h": "h",
                 "d": "day", "g": "g", "W": "w", "kW": "kw", "MW": "mw", "GW": "gw",
                 "kWh": "kwh", "MWh": "mwh", "V": "v", "mV": "mv", "kV": "kv", "mA": "ma",
                 "px": "px", "ft": "ft", "L": "l"}
_DURATIONS = frozenset(("s", "min", "h", "day", "week", "month", "year"))
# "5 to 10 minutes" gives the 5 its unit as well.
_RANGE_GAP = re.compile(r"\s*(?:to|and|or|through|[-–—/])\s*", re.I)
# A list marker ("1." or "2)" opening a line, bulleted or not) is numbering, not
# a fact. Stripped before numbers are read so single digits elsewhere still count.
_LIST_MARKER = re.compile(r"^([ \t]*(?:[-*+][ \t]+)?#*[ \t]*)\d{1,2}[.)](?=[ \t])", re.M)
# Spelled-out counts. A rewrite may write "three" for "3" or the reverse, and
# neither is a changed fact. "one" is left out: it is a pronoun too often.
_NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "zero _ two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()) if w != "_"}
_NUMBER_WORD_RE = re.compile(r"\b(" + "|".join(_NUMBER_WORDS) + r")\b", re.I)

_MONTH = (r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|"
          r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?")
_DATE_MD = re.compile(r"\b" + _MONTH + r"\s+(\d{1,2})(?:st|nd|rd|th)?\b")
_DATE_DM = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MONTH + r"\b")

# Direct quotations in double quotes. Single quotes are skipped: an apostrophe
# cannot be told from one by a regex.
_QUOTE = re.compile(r"[\"“]([^\"“”\n]{3,400}?)[\"”]")
MIN_QUOTE_WORDS = 4

# Proper-noun candidates: a capitalized word (Postgres), a camel-cased one
# (GitHub, NoSQL) or an acronym (HNSW, SSOs) that is not opening a sentence, a
# line, or a clause after a colon, dash, bullet or opening quote.
_CAP_WORD = re.compile(r"(?<![\w'’])([A-Z][a-z]+(?:[A-Z][A-Za-z]*)?|[A-Z]{2,6}s?)\b")
_NOT_ENTITIES = frozenset((
    "I", "I'm", "I've", "I'd", "I'll", "OK", "Ok", "Note", "Also", "See",
    "The", "This", "That", "These", "Those", "It", "If", "When", "Then", "But",
    "And", "Or", "So", "For", "In", "On", "At", "To", "We", "You", "They", "A", "An",
    # Emphasis and editor's marks written in capitals.
    "NOT", "NEVER", "ALWAYS", "NOTE", "WARNING", "IMPORTANT", "TODO", "FIXME", "AND",
    "OR", "THE", "ALL", "NO", "YES", "NEW", "TBD", "FYI", "ASAP"))
_HEADING_LINE = re.compile(r"^[ \t]*#{1,6}[ \t].*$", re.M)
_SINGLE_DIGIT = re.compile(r"(?<![\w.,])\d(?![\w.,]*\d)(?![\w%])")
_BLOCK_START = re.compile(r"^[ \t]*(?:#{1,6}[ \t]|[-*+][ \t]|\d{1,2}[.)][ \t]|>|\|)")
_TABLE_RULE = re.compile(r"^[ \t]*\|?[ \t:]*-{3,}.*$", re.M)

# Review tier: polarity, modality and direction words.
_NEGATORS = frozenset(("not", "never", "no", "none", "nobody", "nothing", "neither",
                       "nor", "cannot", "without", "nowhere"))
# "can" is ability far more often than doubt, and "need" is ordinary speech
# ("what we need from you"); both made the review list noise.
_HEDGES = frozenset(("may", "might", "could", "possibly", "perhaps", "likely",
                     "probably", "sometimes", "often", "usually"))
_OBLIGATIONS = frozenset(("must", "should", "required", "mandatory", "shall"))
_UP = frozenset(("rose", "rise", "rises", "risen", "increase", "increased",
                 "increases", "grew", "grow", "grows", "higher", "faster", "above",
                 "gained", "gain", "gains", "improved", "doubled", "tripled"))
_DOWN = frozenset(("fell", "fall", "falls", "fallen", "decrease", "decreased",
                   "decreases", "shrank", "shrink", "shrinks", "lower", "slower",
                   "below", "lost", "dropped", "drop", "drops", "declined",
                   "regressed", "halved"))
_WORD = re.compile(r"[A-Za-z][A-Za-z'’]*")
_ONE_MILLION = re.compile(r"\bone(?=\s+(?:thousand|million|billion|trillion)\b)", re.I)
# "fell 40%" and "down by 40%" state a negative change; "fell to 40%" states a level.
_FELL_BY = re.compile(r"\b(?:%s|down|cut|negative|minus)\s+(?:by\s+)?(?:about\s+|roughly\s+)?$"
                      % "|".join(sorted(_DOWN)), re.I)
_SENTENCE_LIKE = re.compile(r"[\"“]?[A-Z].*[.!?][\"”]?", re.S)
MIN_SENTENCE_WORDS = 6
# Common capitalized sentence openers that are not names. A matched sentence
# pair whose first word changed between two of these is a rewording, not a swap.
_OPENERS = frozenset((
    "add", "after", "all", "also", "always", "any", "ask", "avoid", "before",
    "both", "build", "call", "change", "check", "choose", "consider", "create",
    "do", "don't", "each", "even", "every", "first", "fix", "for", "get", "give",
    "go", "here", "however", "if", "in", "instead", "it's", "just", "keep", "let",
    "make", "many", "most", "move", "much", "never", "next", "no", "not", "now",
    "once", "one", "only", "our", "pick", "put", "read", "remove", "run", "see",
    "set", "since", "so", "some", "start", "still", "stop", "take", "tell",
    "that's", "there's", "today", "try", "turn", "two", "until", "use", "we're",
    "what", "when", "where", "while", "why", "with", "without", "write", "yes",
    "you", "you're", "your"))
MIN_MATCH_TERMS = 3        # a sentence needs this many content words to be matched
MATCH_OVERLAP = 0.6        # share of a source sentence's content words a match keeps
MATCH_OVERLAP_BACK = 0.4   # and of the match's own, so a merged sentence is no match
MAX_REVIEW_SENTENCES = 3000
MAX_REVIEW_ITEMS = 25


def _unit_after(text, pos):
    """(canonical unit or "", end) for a unit written after the number ending at pos."""
    m = _PERCENT.match(text, pos)
    if m:
        return "%", m.end()
    m = _CLOCK.match(text, pos)
    if m:
        return m.group(1).lower() + "m", m.end()
    m = _UNIT.match(text, pos)
    if not m:
        return "", pos
    gap, word = m.group(1), m.group(2)
    if word == "m" and gap:  # "5 m" is meters, "5m" is five million
        return "m", m.end()
    if word[0] == "°":
        return "°" + word[-1].lower(), m.end()
    unit = _UNIT_SYMBOLS.get(word) or _UNIT_WORDS.get(word.lower())
    # A capitalized word on the next line starts a sentence, not a unit.
    if not unit or ("\n" in gap and word.istitle()):
        return "", pos
    return unit, m.end()


def _show(value, unit):
    return value + (" " + unit if unit[:1].isalpha() else unit)


def _numbers(text):
    """(stated, implied): the (value, unit, fell) of every number in `text`, and
    the (value, unit) pairs it implies: "5 to 10 minutes" also says 5 minutes, and
    "fell 40%" (where `fell` is true) also says -40%."""
    stated, implied = [], set()
    prev = None  # (value, end) of the last number when it had no unit
    for m in _NUMBER.finditer(text):
        end = m.end()
        value = m.group(2).replace(",", "").lower()
        if m.group(1) and not (m.group(1) == "–" and text[:m.start()].rstrip()[-1:].isdigit()):
            value = "-" + value  # "10 –20" is a range set with an en dash
        unit = ""
        magnitude = _MAGNITUDE.match(text, end)
        if magnitude:
            value += _MAGNITUDE_WORDS[magnitude.group(1).lower()]
            end = magnitude.end()
            unit, end = _unit_after(text, end)
        else:
            unit, end = _unit_after(text, end)
            suffix = None if unit else _SUFFIX.match(text, end)
            if suffix:
                tail = suffix.group(0).lower()
                end = suffix.end()
                if tail in ("bn", "mn"):
                    value += tail[0]
                elif tail not in ("st", "nd", "rd", "th"):  # "3rd" and "3" are one rank
                    value += tail
        if unit and prev and _RANGE_GAP.fullmatch(text, prev[1], m.start()):
            implied.add((prev[0], unit))
        prev = None if unit else (value, end)
        fell = bool(_FELL_BY.search(text[max(0, m.start() - 60):m.start()]))
        if fell:
            implied.add(("-" + value, unit))
        # A bare "1", or "1 hour", is too often "one" or "an hour" written short,
        # or a step, to block on.
        if value != "1" or (unit and unit not in _DURATIONS):
            stated.append((value, unit, fell))
    return stated, implied


def _canon(text):
    """One normal form for quotes and for the prose they are searched in: lower
    case, straight apostrophes, no quote marks, no clause punctuation, single
    spaces. "Twice," and "twice." both become "twice"; 2.5 stays 2.5."""
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"[\"“”]", " ", text)
    text = re.sub(r"[.,;:!?]+(?=\s|$)", " ", text)
    text = re.sub(r"[^\w'%$.,\-]+", " ", text)
    return " ".join(text.split()).strip("'")


def _cut(text, spans):
    """`text` with each span replaced by one space."""
    out, pos = [], 0
    for start, end in spans:
        out.append(text[pos:start])
        pos = end
    return " ".join(out + [text[pos:]])


def _code_lines(block):
    """A code block without its outer indentation or trailing spaces."""
    return textwrap.dedent("\n".join(ln.rstrip() for ln in block.expandtabs(4).split("\n")))


def _has_code(lines, block):
    """True when `block` appears in `lines` as whole consecutive lines, at any depth."""
    want = block.split("\n")
    return any(line.strip() == want[0].strip()
               and _code_lines("\n".join(lines[i:i + len(want)])) == block
               for i, line in enumerate(lines))


def _comments(text):
    """Spans of HTML comments, leaving out the ones quoted as code."""
    def hide(m):
        return "\0" * len(m.group(0))
    masked = list(_FENCE.sub(hide, text))
    for a, b in _indented_code(text):
        masked[a:b] = "\0" * (b - a)
    return comment_spans(_INLINE_CODE.sub(hide, "".join(masked)))


def _indented_code(text):
    """Spans of code set off by four spaces. A paragraph someone indented by hand
    looks the same to Markdown, so a block that reads as a sentence stays prose."""
    return [(start, end) for start, end in indented_code_spans(text)
            if not (_SENTENCE_LIKE.fullmatch(text[start:end].strip())
                    and len(_WORD.findall(text[start:end])) >= MIN_SENTENCE_WORDS)]


def _strip_markup(text):
    """(fences, inline code, prose with code/links/comments/tags removed, urls)."""
    text = _cut(text, _comments(text))  # editor notes, not published facts
    fences = [textwrap.dedent(m.group(0)).strip() for m in _FENCE.finditer(text)]
    prose = _FENCE.sub(" ", _cut(text, _indented_code(text)))
    inline = _INLINE_CODE.findall(prose)
    no_code = _INLINE_CODE.sub(" ", prose)
    urls = _URL.findall(no_code) + [t for t in _LINK_TARGET.findall(no_code)
                                    if not t.startswith("http")]
    no_urls = _HTML_TAG.sub(" ", _URL.sub(" ", _LINK_TARGET.sub("](", no_code)))
    return fences, inline, _MARKER.sub(" ", no_urls), urls


def _logical_lines(prose):
    """Lines with hard-wrapped paragraphs rejoined, so a sentence is not split
    at the wrap. Headings, list items, quotes and table rows stay separate."""
    out = []
    for raw in prose.splitlines():
        line = raw.strip()
        if not line:
            out.append("")
        elif out and out[-1] and not _BLOCK_START.match(raw) and not _HEADING_LINE.match(out[-1]):
            out[-1] += " " + line
        else:
            out.append(line)
    return [line for line in out if line]


def _is_title_case(line):
    """A headline-style line ("Touching Base re: Synergizing Our Q3 Deliverables")."""
    words = [w for w in _WORD.findall(line) if len(w) >= 4]
    return len(words) >= 3 and sum(w[0].isupper() for w in words) / len(words) >= 0.6


def _dates(text):
    out = []
    for m in _DATE_MD.finditer(text):
        out.append("%s %d" % (m.group(1)[:3].lower(), int(m.group(2))))
    for m in _DATE_DM.finditer(text):
        out.append("%s %d" % (m.group(2)[:3].lower(), int(m.group(1))))
    return out


def _quotes(text):
    out = []
    for m in _QUOTE.finditer(text):
        body = m.group(1)
        if len(_WORD.findall(body)) >= MIN_QUOTE_WORDS:
            out.append(_canon(body))
    return out


def _entities(prose):
    """Capitalized words that are not just sentence- or clause-initial."""
    body = _TABLE_RULE.sub(" ", _HEADING_LINE.sub(" ", prose))
    found = set()
    for line in _logical_lines(body):
        if _is_title_case(line):
            continue
        for sent in split_sentences(line):
            for m in _CAP_WORD.finditer(sent):
                word = m.group(1)
                if word in _NOT_ENTITIES:
                    continue
                # Only a word that continues a clause (after a letter, digit or
                # comma) can be told from one that opens it; a bullet, a glyph, a
                # colon or a quote mark all start a fresh clause.
                before = sent[:m.start()].rstrip()
                if not before or not (before[-1].isalnum() or before[-1] in ",'’"):
                    continue
                found.add(word)
    return found


def extract(text):
    """{kind: Counter(token)} for every blocking invariant kind in `text`."""
    fences, inline, prose, urls = _strip_markup(text)
    return {
        "code_blocks": Counter(fences),
        "indented_code": Counter(_code_lines(text[a:b]) for a, b in _indented_code(text)),
        "inline_code": Counter(inline),
        "links": Counter(urls),
        "numbers": Counter(_show(v, u) for v, u, _ in _numbers(_countable(prose))[0]),
        "dates": Counter(_dates(prose)),
        "quotes": Counter(_quotes(prose)),
        "citations": Counter(_CITATION.findall(prose)),
    }


def _countable(prose):
    """Prose without the digits that only number its structure."""
    numeric = _LIST_MARKER.sub(lambda m: m.group(1), prose)
    # "# 5 Things I Learned" and "## Step 3" number the structure; a rewrite that
    # drops the listicle drops the count with it. Longer numbers in headings
    # ("Q3 2026 results") are still facts.
    return _HEADING_LINE.sub(lambda m: _SINGLE_DIGIT.sub(" ", m.group(0)), numeric)


def _supplied_numbers(prose):
    """(pairs, units): every (value, unit) a text supplies, counting spelled-out
    numbers and ranges, and every unit it names anywhere."""
    digits = _NUMBER_WORD_RE.sub(lambda m: _NUMBER_WORDS[m.group(0).lower()],
                                  _ONE_MILLION.sub("1", _countable(prose)))
    stated, implied = _numbers(digits)
    pairs = {(v, u) for v, u, _ in stated} | implied
    units = {u for _, u in pairs} | {
        _UNIT_WORDS.get(w.lower()) or _UNIT_SYMBOLS.get(w)
        for w in _WORD.findall(prose) if len(w) > 1}
    if _PERCENT.search(prose):
        units.add("%")
    return pairs, units - {"", None}


def _unmatched_numbers(prose, supplied):
    """Numbers `prose` states that `supplied` lacks. One written without a unit
    needs only its value there: if the other side added a unit, the comparison in
    the opposite direction reports it."""
    pairs, units = supplied
    values = {v for v, _ in pairs}

    def matched(value, unit):
        if not unit:
            return value in values
        if (value, unit) in pairs:
            return True
        if value == "1":  # "1 mile" and "a mile"
            return unit in units
        # The unit may sit apart from its number: "94 days for one, 187 for the
        # other", "40+ hours", "5 business days". A percent sign may not.
        return unit != "%" and unit in units and (value, "") in pairs
    return sorted({_show(v, u) for v, u, fell in _numbers(_countable(prose))[0]
                   if not matched(v, u) and not (fell and matched("-" + v, u))})


def _flags(words):
    lw = {w.lower().replace("’", "'") for w in words}
    neg = bool(lw & _NEGATORS) or any(w.endswith("n't") for w in lw)
    return {
        "negation": neg,
        "hedge": bool(lw & _HEDGES),
        "obligation": bool(lw & _OBLIGATIONS),
        "up": bool(lw & _UP),
        "down": bool(lw & _DOWN),
    }


def _changes(a, b):
    """What changed between a source sentence's flags (a) and its match's (b)."""
    what = []
    if a["negation"] != b["negation"]:
        what.append("negation %s" % ("dropped" if a["negation"] else "added"))
    if a["hedge"] and not b["hedge"]:
        what.append("hedge dropped (is the claim now stronger than the source?)")
    if a["obligation"] and not b["obligation"]:
        what.append("must/should dropped")
    one_way = a["up"] != a["down"] and b["up"] != b["down"]
    if one_way and a["up"] != b["up"]:
        what.append("direction reversed")
    return what


_COMMON_WORDS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                  "common_words.json")
_PRONOUNS = frozenset(("he", "she", "it", "we", "they", "i", "you", "her", "his", "him",
                       "them", "their", "its", "our", "my", "me", "us", "your", "this",
                       "that", "these", "those", "who", "what", "which"))
_common_cache: dict = {}


def _common_words():
    """Lowercase words seen in stdlib docstrings (eval/build_lexicon.py). An
    empty set if the file is missing, which only makes the check quieter."""
    if "w" not in _common_cache:
        try:
            with open(_COMMON_WORDS_PATH, encoding="utf-8") as fh:
                _common_cache["w"] = frozenset(json.load(fh).get("words", ()))
        except (OSError, ValueError, AttributeError):
            _common_cache["w"] = frozenset()
    return _common_cache["w"]


def _new_name(word, src_words):
    """True when an opening word is likely a name the source never used: not an
    ordinary word, a pronoun or preposition, or a form of a source word."""
    w = word.lower()
    if not _common_words() or w in _common_words() or w in _PRONOUNS or w in STOPWORDS:
        return False
    return not any(s[:5] == w[:5] for s in src_words if len(s) >= 5 and len(w) >= 5)


def _opening_name(sentence):
    """The sentence's first word when it could be a name, else None."""
    words = _WORD.findall(sentence)
    if not words or not words[0][0].isupper():
        return None
    w = words[0].replace("’", "'")
    if w in _NOT_ENTITIES or w.lower() in _OPENERS or w.lower() in _NEGATORS:
        return None
    if w.lower().endswith(("ing", "ed", "ly")):
        return None  # "Deprecating it means..." opens with a verb, not a name
    return w


def _swapped_opener(src_sent, out_sent, src_words, out_words):
    """A matched pair whose opening name changed to one the other text never uses."""
    # Both openers must look like names. Flagging any new capitalized opener
    # ("Leave", "About", "Her") put five false items on the 29 shipped pairs and
    # caught nothing, so a name INTRODUCED at a sentence start stays unseen.
    a, b = _opening_name(src_sent), _opening_name(out_sent)
    if not b or b.lower() in src_words or (a and a.lower() in out_words):
        return None
    if a:
        return "opening name changed (%s -> %s)" % (a, b)
    # A name the rewrite put where the source had an ordinary word ("The team
    # audits" -> "Acme audits"). Without a word list this flagged "Leave",
    # "About" and "Her"; the stdlib lexicon and the stem test filter those.
    if _new_name(b, src_words):
        return "opens with a name the source never uses (%s)" % b
    return None


def _review_sentences(src_prose, out_prose, known_prose=None):
    """Sentences whose content survived while their polarity, direction or
    opening name changed."""
    src = [s for line in _logical_lines(src_prose) for s in split_sentences(line)]
    out = [s for line in _logical_lines(out_prose) for s in split_sentences(line)]
    if len(src) > MAX_REVIEW_SENTENCES or len(out) > MAX_REVIEW_SENTENCES:
        return ["(polarity review skipped: over %d sentences)" % MAX_REVIEW_SENTENCES]
    out_terms = [content_terms(s) for s in out]
    src_words = {w.lower().replace("’", "'") for w in _WORD.findall(known_prose or src_prose)}
    out_words = {w.lower().replace("’", "'") for w in _WORD.findall(out_prose)}
    index = {}
    for i, terms in enumerate(out_terms):
        for t in terms:
            index.setdefault(t, []).append(i)
    items = []
    for s in src:
        terms = content_terms(s)
        if len(terms) < MIN_MATCH_TERMS:
            continue
        hits = Counter(i for t in terms for i in index.get(t, ()))
        if not hits:
            continue
        best, shared = hits.most_common(1)[0]
        if shared / len(terms) < MATCH_OVERLAP or \
                shared / max(len(out_terms[best]), 1) < MATCH_OVERLAP_BACK:
            continue
        what = _changes(_flags(_WORD.findall(s)), _flags(_WORD.findall(out[best])))
        swapped = _swapped_opener(s, out[best], src_words, out_words)
        if swapped:
            what.append(swapped)
        if what:
            items.append("%s: %r -> %r" % ("; ".join(what), _clip(s), _clip(out[best])))
        if len(items) >= MAX_REVIEW_ITEMS:
            break
    return items


def _clip(s, n=90):
    return clip(" ".join(s.split()), n)


def _lost(kind, before, after, rewrite, out_norm):
    """Items of one invariant kind that the rewrite no longer carries."""
    if kind == "indented_code":
        # Fencing the block is fine, so look for its lines anywhere in the rewrite.
        lines = rewrite.split("\n")
        return sorted(c for c in set(before) if not _has_code(lines, c))
    if kind in ("inline_code", "links", "code_blocks"):
        # Merging two mentions of one identifier or link loses nothing.
        return sorted(set(before) - set(after))
    if kind == "quotes":
        # Verbatim survival is what matters; the quote marks may move.
        return sorted(q for q in set(before) if " %s " % q not in out_norm)
    return sorted((before - after).elements())


COPY_RUN_WORDS = 8  # a shared run this long is copying, not a shared phrase


def copied_runs(samples, rewrite, known=""):
    """Spans of the rewrite copied word for word from the author's writing samples.

    Samples teach a voice; they are not a source of sentences. A frontier model's
    apparent style mimicry has been traced to reusing sample sentences far more
    than human authors reuse each other's (Gupta and Ishihara, arXiv 2611.05771).
    Runs the draft or context already shares with the samples are the author's
    own words in both places and do not count.
    """
    def words(text):
        return [w.lower().replace("’", "'") for w in _WORD.findall(_strip_markup(text)[2])]

    n = COPY_RUN_WORDS
    def grams(ws):
        return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}

    sample_grams = set()
    for s in samples:
        sample_grams |= grams(words(s))
    copied = sample_grams - grams(words(known))
    out_words = words(rewrite)
    spans, i = [], 0
    while i <= len(out_words) - n:
        if tuple(out_words[i:i + n]) in copied:
            j = i + n
            while j <= len(out_words) - n + 1 and tuple(out_words[j - n + 1:j + 1]) in copied:
                j += 1
            spans.append(" ".join(out_words[i:j]))
            i = j
        else:
            i += 1
    return spans


def _entity_review(src_prose, out_prose, known_prose):
    """Proper nouns that vanished from the rewrite, or that nothing sourced."""
    out_words = {w.lower() for w in _WORD.findall(out_prose)}
    src_words = {w.lower() for w in _WORD.findall(known_prose)}
    gone = sorted(e for e in _entities(src_prose) if e.lower() not in out_words)
    new = sorted(e for e in _entities(out_prose) if e.lower() not in src_words)
    items = []
    if gone:
        items.append("proper nouns no longer in the rewrite: %s" % ", ".join(gone[:12]))
    if new:
        items.append("proper nouns the source never named: %s" % ", ".join(new[:12]))
    return items


def compare(original, rewrite, context=None, voice=None):
    """Report what the rewrite lost, what it introduced, and what to re-read.

    `missing`: invariants in the original that are absent from the rewrite.
    `added`: numbers, dates, links, citations and quotes that appear only in the
    rewrite, the shape fabrication takes. Code the model added is not listed; a
    rewrite that wraps a term in backticks has not invented anything. Anything
    present in `context` (author material the caller supplied) is sourced, not
    invented. A number written out in words counts as present.
    `review`: non-blocking. Sentences whose negation, hedge, obligation or
    direction changed while their content survived, proper nouns that appeared
    or vanished, and runs copied from the author's writing samples (`voice`, a
    list of texts) that the draft did not already contain.
    """
    before, after = extract(original), extract(rewrite)
    sourced = extract(context) if context else None
    src_prose, out_prose = _strip_markup(original)[2], _strip_markup(rewrite)[2]
    known_prose = src_prose + "\n" + (_strip_markup(context)[2] if context else "")
    out_norm, src_norm = " %s " % _canon(out_prose), " %s " % _canon(known_prose)
    missing, added = {}, {}
    for kind in before:
        if kind == "numbers":
            lost = _unmatched_numbers(src_prose, _supplied_numbers(out_prose))
        else:
            lost = _lost(kind, before[kind], after[kind], rewrite, out_norm)
        if lost:
            missing[kind] = lost
        if kind in ("numbers", "dates", "links", "citations", "quotes"):
            if kind == "numbers":
                new = set(_unmatched_numbers(out_prose, _supplied_numbers(known_prose)))
            else:
                new = set(after[kind]) - set(before[kind]) - (set(sourced[kind]) if sourced else set())
            if kind == "quotes":
                # Quoting the source's own words is not inventing them.
                new = {q for q in new if " %s " % q not in src_norm}
            if new:
                added[kind] = sorted(new)

    review = _review_sentences(src_prose, out_prose, known_prose) + _entity_review(
        src_prose, out_prose, known_prose)
    for span in copied_runs(voice or (), rewrite, original + "\n" + (context or ""))[:3]:
        review.append("copied from the author's writing samples: %r" % _clip(span, 80))
    placeholders = sorted(set(_PLACEHOLDER.findall(rewrite)))
    return {"ok": not missing and not added, "missing": missing, "added": added,
            "review": review, "placeholders": placeholders}


def summarize(result, limit=12):
    """Plain lines a model can act on."""
    lines = []
    for label, key in (("MISSING from the rewrite (restore verbatim)", "missing"),
                       ("INTRODUCED by the rewrite (not in the source; remove, or mark [SOURCE NEEDED])", "added")):
        for kind, items in sorted(result[key].items()):
            shown = ", ".join(repr(i if len(i) < 80 else i[:77] + "...") for i in items[:limit])
            more = " (+%d more)" % (len(items) - limit) if len(items) > limit else ""
            lines.append("%s, %s: %s%s" % (label, kind, shown, more))
    for item in result.get("review", [])[:limit]:
        lines.append("CHECK (not blocking; fix it, or keep it if the change is deliberate "
                     "and say so in the audit): %s" % item)
    return lines


__all__ = ["extract", "compare", "copied_runs", "summarize"]
