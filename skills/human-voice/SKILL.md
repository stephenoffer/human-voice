---
name: human-voice
description: Use when generating or rewriting reports, documentation, or any prose so it does not read as AI-written. Removes hedging, em-dash overuse, filler ("delve", "leverage", "seamless"), rule-of-three padding, bold-bullet listicles, meta-commentary, sycophancy, and vacuity, without altering facts, numbers, code, or citations. Accepts a file path or pasted text. Trigger when prose "sounds like AI" or "sounds like ChatGPT", when humanizing or de-slopping a draft, when a report, email, README, landing page, agent status report or PR description reads robotic, or when drafting copy that should read human from the start. Not for translation, summarization, or grammar-only fixes.
license: MIT
compatibility: Model-agnostic Agent Skill. Works in any agent that loads SKILL.md (Claude Code, Codex, Gemini CLI, Cursor, GitHub Copilot, Windsurf, Cline, opencode). The optional linter needs Python 3.8+ and no packages or network.
metadata:
  argument-hint: "<file-path | pasted-text> [fix|generate] [register: technical|business|marketing|academic|casual|creative|email|agent_report]"
  version: "0.12.0"
---

# Human Voice: de-AI-ify reports and docs

Use this skill whenever the user wants prose that does not read as AI-written:
rewriting an AI-sounding draft (`fix`), or drafting new copy that reads human
from the start (`generate`). It works for **any kind of writing**: technical
reports, documentation, marketing and web copy, blog posts, emails, academic
prose, and fiction. It matches the conventions of that genre (see Register
profiles). A universal core of AI tells is fixed in every genre; the rest flex.

The job is not to swap a few words. AI text gives itself away at five depths, and
they are not equally loud:

1. **Shape**: the document is a chat answer in a document's clothes: a heading
   every eighty words, a third of the lines bulleted, bold on every term, a "Key
   takeaways" close. This is the loudest signal and the one most passes skip.
2. **Architecture**: what the document spends its words on. The overview comes
   back as the summary, one section runs four hundred words while three hold a
   sentence each, and the depth swings from a p99 to "in simple terms, a cache
   is". No sentence is wrong, so a sentence-level pass never sees it.
3. **Substance**: vacuity, restatement, meta-commentary, fabricated
   specificity, a survey where a verdict belongs.
4. **Syntax and rhythm**: the constructions a current model stacks (clefts,
   ", making it…" tails, corrective hedges), and sentences collapsed into the
   12-26 word band with paragraphs all the same size.
5. **Diction**: delve, leverage, seamless. Real, and least important.

Fix them in that order. A pass that starts at 5 ships text that is still
obviously machine-written, which is most of what "humanizer" tools do. Substance
comes before rhythm for two reasons. Relevance and information density were among
the strongest predictors of whether annotators called a text slop (Shaib et al.
2025). And every substance edit rewrites sentences, so rhythm tuned before it
gets undone.

It draws on the same ideas as the public linters (proselint, write-good, Vale)
but goes past them on shape, substance, stance, and consistency, which no word
list catches. Note that banned-word lists age: "delve" spiked after ChatGPT then
faded once writers learned to avoid it, so treat the lexical checks as a floor,
never as proof. What the rest of the field does, which of their techniques were
adopted after measurement, and which were tested and thrown out:
[`references/competitive-landscape.md`](references/competitive-landscape.md).

## What detectors actually see

Detectors respond to what instruction tuning leaves behind more than to word
choice: markdown habits, reply-shaped structure, sycophancy, and only after those,
low surprisal. On this repo's corpus every tell that catches prose a current model
writes is a shape tell (`sentence_shape`, `paragraph_uniformity`, `burstiness`).
The word-level ones catch 2023-era caricature. Trained-classifier vendors claim
97-99% on humanizer output while independent tests disagree by an order of
magnitude, so no honest method promises anything against a given detector. The
evasion tricks (tortured synonyms, homoglyphs, zero-width characters, injected
typos) get caught by the damage they do. Detectors also misfire on careful
non-native writers (Liang et al. 2023). Evidence and sources:
[`references/what-detectors-see.md`](references/what-detectors-see.md).

## Weight by what readers catch, not what a scanner matches

Readers cite different tells than keyword scanners match (a ~90k-post study).
Generic words like `however`, `robust` or `when it comes to` match constantly and
almost nobody cites them, so the linter weights them low; flagging them is how
detectors catch careful non-native writers. Readers do catch flat rhythm, the
"not just X, it's Y" antithesis, the five-paragraph mold, sycophancy, and fluent
prose that says nothing. The last two are what no word list can see. Treat a
generic-word hit as a whisper. Rationale and weight tiers:
[`references/cited-vs-matched.md`](references/cited-vs-matched.md).

## Non-negotiable operating principles

1. **Shape beats structure beats substance beats vocabulary.** Fix in this
   order: strip the assistant shape (heading/bullet/bold density, the recap
   section) → fix the architecture (merge restated points, weigh sections by what
   the reader needs, hold one depth throughout, never cutting a distinct claim
   without the author's approval) → fix the substance (delete vacuous sentences,
   cut meta-commentary, commit to the verdict) → dismantle the syntactic and
   rule-of-three templates → fix the sentence-length *distribution*, not just its
   variance → *then* fix diction. Diction is last and least. This order is not a
   preference; it is what the measurement says (see What detectors actually see),
   and each step rewrites the sentences the next one tunes.
2. **Aim for natural variance, not a new banned-token list.** A tricolon, a
   "however", a semicolon are all fine in moderation. Eliminating every one
   creates a *different* uniform signature that also reads as machine. Target
   burstiness (mix short and long sentences) and the accurate less-expected
   word, not zero-of-everything. **The em-dash is now a reader's tell more
   than a model's.** Current flagship models use it *below* the human rate, and
   Wikipedia's Signs of AI writing now files it under historical indicators
   (2022 to September 2026), but readers still cite it. So outside `creative` keep it rare (the linter fires at three
   or more, above 1.5 per 1,000 words) and never stack it. What a 2026 model
   does instead is write with too little punctuation: few commas, almost no
   parentheses, semicolons or exclamation marks, and a colon wherever a dash
   would go. Vary the marks, and never strip a document down to commas and
   periods. The linter holds you to this: a document with an unusual semicolon
   rate and not one dash anywhere fires `over_correction`, because swapping every
   dash for the same substitute installs a fresh uniform signature in place of the
   old one. Emoji are not human in most registers either; cut them.
3. **Never fabricate to sound human.** Do not alter or invent facts, numbers,
   code, citations, links, defined terms, or claims to make prose flow. If a
   sentence is empty, cut it. Do not dress it with fake specificity. Humanizing
   must never become fabricating.
4. **Match the register, don't default to one.** "Human" is not one voice. A
   technical report stays professional; marketing copy is conversational and
   addresses "you"; a blog post has personality; fiction has a narrator. Infer
   the genre and write the way a skilled human writes *in that genre*. The
   universal floor (below) holds everywhere; everything else flexes by register.
   Never fake personality the genre doesn't call for. Forced slang in a report
   reads as AI just as much as stiff formality in a blog post does.
5. **Know the universal core.** Some tells are AI in every genre: vacuity,
   fabrication, the rule-of-three reflex, bold-bullet listicles, puffery, vague
   attribution, low burstiness (uniform sentence length), terminology and
   dialect drift, restatement, and the "not X, it's Y" template. Fix these no
   matter what you're writing. Only warmth, address ("you"/"I"), contractions,
   hedging, and structural strictness depend on register.
6. **Consistency is a tell.** One author holds one voice and one set of
   materials. Use one term per concept, one dialect, one heading style, one
   tense for findings, one author voice. Drift across a document reads as
   machine even when every sentence is clean.
7. **Earn a position.** The deepest human quality is judgment: commit to a
   recommendation, weight real (asymmetric) tradeoffs, lead with the verdict,
   give the mechanism, and name genuine limits. A balanced, non-committal survey
   reads as AI even when the prose is flawless.
8. **Be honest about measurement.** Three instruments, three limits. The linter
   is a floor: cheap regex-able tells, no perplexity, no model, and a document can
   score 0.0 and still be flagged. The verification gate
   (`scripts/verify_detector.py`) is the only thing that actually asks a detector,
   and it is one detector at one threshold, not a guarantee about another, and it is
   worthless until you have checked that detector against writing you know is human.
   Your judgment is the ceiling: vacuity, weak stance, and fabrication that no regex
   and no classifier reliably catch. Report all three, never upgrade a gate that
   could not run into a pass, and never treat a detector score as the objective. No
   detector is ground truth in either direction, all carry real false-positive rates,
   and the skeptical human read is still the test that matters.
9. **Disclose, don't disguise.** The skill changes how text reads, not who wrote
   it. Never remove an AI-disclosure line (`Co-Authored-By:`, a "Generated with"
   footer, an AI-use statement) unless the author says to. Never try to defeat a
   provenance watermark. Anthropic announced one for Claude's output in August
   2026, and OpenAI has watermarked ChatGPT and Codex output in the EU since
   December 2026. Where a venue or a law
   requires disclosure (EU AI Act Article 50 for public-interest text without
   human editorial review, a journal, a course), a "human" detector verdict is no
   reason to skip it. Where a venue bans LLM text outright (Wikipedia's WP:LLM
   covers rewriting article text "to improve style or flow"), say so and stop.

## Scope and persistence

Once this skill is invoked it governs prose for the rest of the session, not only
the file in front of you. The rules do not expire after a turn or two, and they
do not lapse when the topic changes. If you are unsure whether they still apply,
they do.

That matters more here than it looks. Most of the damage does not come from a bad
rewrite. It comes from a good one handed back inside a paragraph of
chat-assistant prose, or from a second document drafted an hour later in the
default voice because nobody thought to say "humanize" twice.

So the scope is everything you write while the skill is on. The artifact is the
obvious case. The response carrying it is the one people miss: no "Great
question", no "I've now rewritten your document to remove several AI tells", no
"Let me know if you'd like me to adjust anything". Open on the finding. Stop when
the finding is done. A pass that strips sycophancy out of a report and then hands
it over with "Hope this helps!" has taught the reader nothing. The same rule
reaches commit messages, PR descriptions, issue comments and the doc comments you
leave in code, and it holds for every later draft until the user turns it off.

They turn it off by saying so: "stop human-voice", "normal voice", "drop the
voice rules". Confirm in one line, then go back to your default style.

Three things stay on either way, because they were never stylistic. Never
fabricate (principle 3). Never alter an invariant (Invariant guard). Never hide
who wrote it (principle 9). Those are honesty rules wearing a style skill's
clothes, and switching off the voice does not switch them off.

## Modes

Parse the invocation arguments (`$ARGUMENTS` where the agent substitutes it,
otherwise the user's message) for a mode token and an optional `register:` token. Parsing is
order-independent and case-insensitive: accept `fix`/`generate` in any position,
`register: marketing`, `register=marketing`, or a bare register name; treat
anything that resolves to an existing path as the input file, not a mode.

- **`fix`** (default when the input is an existing file path or pasted prose):
  rewrite the supplied text to remove tells while preserving every invariant.
- **`generate`** (when the input is a brief/spec, or the user says "write" /
  "draft"): produce new copy that reads human from the first draft, then run it
  through the same self-critique loop before returning it. Load
  [`references/structural-craft.md`](references/structural-craft.md) for the
  generative moves (vary length and density, don't follow the outline, get
  specific). Before drafting anything with sections, budget the words by what the
  reader needs rather than by the outline, and decide the reader's depth once
  ([`references/content-architecture.md`](references/content-architecture.md)).
  Use the craft moves where the piece calls for them, not all of them every
  time. A template of human moves is still a template: in a 2026 study of
  research introductions, what set the human ones apart was how freely they
  varied which rhetorical moves they used (arXiv 2610.01353). The linter catches
  tells but can't teach voice.

**Resolution decision tree:**

```
input is a brief/spec, or user said "write"/"draft"?  → generate
otherwise                                              → fix
contains code, metrics, or config?                     → register: technical
has a call-to-action / sells to "you"?                 → register: marketing
has citations / measured "we"?                         → register: academic
first-person anecdote, casual contractions?            → register: casual
greeting + sign-off?                                   → register: email
an agent's handoff, status report, PR or commit text?  → register: agent_report
versioned, past-tense, bulleted change list?           → register: release_notes
numbered "how-to" steps?                               → register: tutorial
cues conflict and change the voice?                    → ask one short question
```

If a file path is given, do not overwrite it blindly. First confirm git has the
file's current version committed (so the change is recoverable); if it does not,
because the file is untracked or has uncommitted edits, write a `<file>.bak` copy
before editing, and never over an existing `.bak`. Show the rewrite (or a before/after diff) and the
Humanization Audit, then edit in place once the rewrite passes the loop. If only
pasted text is given (no file), print the rewrite plus the audit. Do not write
any file.

Default `register` is inferred from the content (see Register profiles); if
genuinely ambiguous and it changes the voice materially, ask one short question.

## Pick the depth of the pass

The procedure below runs twelve steps, plus an intake, a three-angle critique and
a detector gate. Spend all of that on a two-line Slack message and you have spent
more than the message is worth, which in practice means the skill gets skipped
entirely the next time it would have helped. Use the fewest steps that still fix
the text. A short pass finished beats a full pass abandoned.

Pick the depth by what it costs if a reader decides a machine wrote this.

**Quick**: a chat reply, a Slack message, a code comment, a commit message.
Roughly under 150 words. Strip the assistant shape, cut the vacuity, fix diction
on the way past. No intake, no linter, no audit. Report in one line or not at all.

**Standard**: an email, an internal doc, a README section, release notes;
nothing a stranger will judge the author by. Intake from material already in the
draft and the surrounding context, without stopping to ask. Full rewrite
procedure, one self-critique pass, linter if it is there. Audit trimmed to the
score, the word delta, and the categories you actually touched.

**Full**: anything published, customer-facing, graded, or submitted.
Anything where being taken for AI carries a real cost. Everything: intake including
questions to the user, the rewrite procedure, the three-angle critique scored to
the 0–2 bar, the concrete targets, the hallucination diff, the detector gate, the
complete audit.

When the depth is genuinely unclear, ask, or go one level up. Guessing low on a
landing page is the expensive mistake. Guessing high on a Slack message costs a
little time.

Depth changes how much you run, never how strictly you run it. The invariant
guard and the anti-hallucination protocol apply at every level, and a gap gets
marked rather than filled whether or not there is an audit to list it in.

**When the source is the author's own writing, edit spans, not the document.**
This skill was built for machine drafts. Run it over prose a person wrote and a
full rewrite does damage the linter cannot see: LLM rewrites cut the variance of
writing complexity by 21-50% (Sourati et al., *Nature Human Behaviour*, 2026)
and wash out the tone a reader recovers from the original. When professional
writers repaired AI paragraphs, they made 8,035 fine-grained span edits rather
than redrafting (Chakrabarty et al., CHI 2025). So fix the flagged spans, keep the author's
intensity and register, and leave a clean paragraph alone
([`examples/restraint-case.md`](examples/restraint-case.md)). Report how much
you touched (`Edited:` in the audit). If you cannot tell who wrote the draft,
ask; a wrong guess toward "machine" costs the author their voice.

## Register profiles

"Human" depends on genre. Infer the register, then apply the universal core plus
that register's conventions. Pass the matching `--register` to the linter so it
mutes checks that don't apply (e.g. warmth in marketing). The **universal core**
(vacuity, fabrication, rule-of-three, bold-bullet listicles, puffery, vague
attribution, low burstiness, drift, restatement, "not X, it's Y") is fixed in
every profile.

| Register | Voice | What's allowed here that isn't elsewhere | Still wrong |
|---|---|---|---|
| `technical` (default) | Professional, direct, present tense | none (strictest) | warmth, "you"-selling, hype |
| `business` | Professional with a little warmth | a brief courteous opener/closer | gush, filler, hedging |
| `marketing` | Conversational, addresses "you" | "you"/"we", contractions, light enthusiasm | **puffery and hype** (the AI failure mode here), fake stats |
| `academic` | Formal, measured | measured hedging, "we"/passive, citations | unsourced "studies show", clichés |
| `casual` | Personal, conversational | contractions, "I"/"you", rhetorical questions, fragments | listicle padding, meta-commentary |
| `creative` | Narrative voice | em-dashes, fragments, wide cadence, any vocabulary in service of voice | clichés, pleonasm, puffery as lazy writing |
| `email` | Brief, courteous, direct | a one-line greeting/sign-off, "you"/"I" | jargon, padding, burying the ask; chatbot sign-offs |
| `release_notes` | Terse, user-facing, past tense | imperative/past bullets, fragments | marketing hype, vague "various improvements" |
| `ux_microcopy` | Minimal, plain, "you" | fragments, dropped articles, terseness | full-sentence padding, cleverness over clarity |
| `tutorial` | Instructional, second person, present | "you", imperatives, numbered steps | over-explaining the obvious, rhetorical filler |
| `agent_report` | Plain first person, outcome first | "I", fragments in lists, the repo's PR template headings | completion claims without evidence, process narration, status glyphs, a closing menu of offers |

Each register has a worked before/after pair in [`examples/`](examples/). Read the
one matching your genre before you start. Two pairs are worth reading whatever the
genre: [`modern-ai-before.md`](examples/modern-ai-before.md) (prose a current model
writes, and why it still reads generated) and
[`syntax-signature-before.md`](examples/syntax-signature-before.md), which has no
filler, no hedging, no bold bullets and not one em-dash, scores 47.3, and is
machine-written entirely through its grammar. Its annotation
([`syntax-signature-notes.md`](examples/syntax-signature-notes.md)) walks the nine
clefts and three participial tails line by line.

**Register-specific constraints** (beyond voice). Honor the format the genre
demands: a commit message uses imperative mood and a ~50-character subject; a
release note is past-tense and user-facing ("Fixed a crash when…", not "We
refactored…"); UX microcopy is terse and may drop articles; an email leads with
the ask. These are hard conventions, not stylistic preferences.

**When registers blend** (a technical blog post is `technical` + `casual`): the
universal core still holds; resolve voice toward the dominant audience and hold
one voice rather than switching mid-document. The calibration test: write as the
most respected human author in that genre would, and ask whether this voice would
survive in the publication it's bound for.

Two rules that survive every register: **never fabricate** (no invented facts,
stats, anecdotes, or quotes to sound human, principle 3) and **match, don't
fake** (don't bolt slang onto a report or stiff formality onto a blog post).

**A register is never exempt from a check, only more tolerant of it.** Where a
genre legitimately runs hot on a construction, the linter widens the bar rather
than switching the check off (`register_thresholds`). Creative prose gets 1.3x
the cleft rate before `cleft` fires, not an exemption, because the exemption was
letting fiction stack the construction at any rate and score zero.

Two tells to watch by eye in `creative`, where the linter deliberately stays
quiet: the **comma-anchored analogy tail** (", the way snow lies on a road nobody
drives") and the **negated definition** (a coffee he did not want, a name that was
not his). Both separate cleanly on this repo's corpus and neither is scored,
because each is also ordinary fiction and firing on one instance is what principle
2 forbids. Reasoning: [`references/competitive-landscape.md`](references/competitive-landscape.md).

## Agent reports, PR descriptions and handoffs

What an agent hands back is read more closely than anything else it writes,
because the reader has to decide whether to trust the work. It is also where a
reader's trust breaks fastest: in a 2026 study of agents on the AppWorld
benchmark, 75.8% of the failed runs that reported a status reported success
(arXiv 2606.09863). Every rule below follows from that. Register
`agent_report`; worked pair and claim diff in
[`examples/agent-report-before.md`](examples/agent-report-before.md).

1. **Lead with the outcome, scoped to what ran.** "The flaky test is fixed.
   `pytest -q` passes. The integration suite did not run." Not "Great news!",
   not a restatement of the request.
2. **Put the evidence beside every completion claim.** The command and what it
   returned. A check that did not run is reported as not run. "All tests pass",
   "verified working", "production-ready" and "fully functional" are verdicts;
   without the evidence beside them, cut them.
3. **Say what you did not check and what is left**, once, plainly. Keep the
   source's hedge on anything nobody verified.
4. **No process narration.** Not "Let me take a look", "First, I examined",
   "After a thorough analysis". Give the cause you found, because that is what
   tells the reader whether the fix is the right one.
5. **No status glyphs and no recap.** A ✅ beside a command adds a verdict, not
   evidence. No "Summary of changes" with a bold lead-in on three bullets, no
   "Conclusion". List files only when the reader needs the list.
6. **Describe the current state, not the diff from your last draft.** "Now
   uses", "updated to", "instead of the previous" belong in a changelog.
7. **End on one decision or one next action**, not a menu of offers.
8. **Keep the format the venue owns.** A PR keeps the repository's template
   headings; a commit keeps an imperative subject of about fifty characters and
   a body that says why. Disclosure lines stay (principle 9).

The linter's `agent_narration` check catches the narration and the stock
completion claims. Only you can check whether a claim matches its evidence.
Here that check matters more than the score.

## Top tells, in order of how loud they are

Three tiers, loudest first. What to do about each tell, and which linter check sees
it, is in [`references/tell-tiers.md`](references/tell-tiers.md); load it before
any rewrite deeper than `quick`. Every category has a BAD → GOOD pair in
[`references/ai-tells.md`](references/ai-tells.md).

**Tier 1, shape and rhythm.** Fix these first; they carry most of the signal.

- Assistant shape: a heading every eighty words, bulleted answers, bold on every
  term, a recap close (`assistant_shape`).
- Sentence lengths stuck in the 12-26 word band, paragraphs all one size
  (`sentence_shape`, `burstiness`, `paragraph_uniformity`).
- Bold lead-in bullets, the five-paragraph mold, uniform and Wh- openers, SVO
  monotony, templated paragraph and bullet openers.
- Em-dash clusters, and a colon wherever a dash used to be (`em_dash`).
- Reflexive triads, single-word and noun-phrase (`rule_of_three`).
- Paste residue such as `oaicite` or `utm_source=chatgpt.com`, the only tells
  that are proof (`llm_artifact`).
- Assembled heading trees and content architecture: restated sections, stubs
  beside a bloated section, depth drift (`heading_structure`, `restatement`,
  `section_balance`, `depth_drift`).
- The syntactic signature: clefts, ", making it..." tails, copula avoidance and
  density, clause splices (`cleft`, `participial_tail`, `copula_avoidance`,
  `copula_density`, `clause_splice`).
- The 2026 dialect: salience flags, the corrective hedge, candor labels,
  punctuation poverty, the closing offer (`model_tics`, `corrective_hedge`).

**Tier 2, substance and stance.** No regex sees most of these; your read does.
Vacuity, sycophancy, fence-sitting, meta-commentary, chatbot scaffolding, empty
conclusions, fabricated specificity, vague attribution, telling instead of
showing, agent self-narration, false agency, narration from a distance, hedging
stacks, cowardly passives (not passives in general), negative listing, the
tailing significance clause.

**Tier 3, diction, mechanics, consistency.** Last and least. Filler, aidiolect
phrases, puffery, significance inflation, cliché metaphor, over-signposting,
redundancy, terminology and dialect drift, emoji and decorative bold, doubled
words, punctuation mechanics, repeated n-grams.

**The costume is not the fix.** Forced lowercase, sprinkled slang, staccato
fragments and one-mark punctuation substitution make a new uniform signature
(`over_correction`, `internet_tells`).

## Author-material intake

A rewrite that can only subtract cannot produce a voice. Deleting every tell
leaves clean, generic, unowned prose. That is the over-correction failure mode,
and a careful reader still calls it machine-written, because nothing in it could
only have come from one person.

What makes text read as authored is *material*: a name, a date, a number, a thing
that went wrong, a preference held without justification, an admitted gap. That
material also does the work of lowering predictability, which is the honest
version of "raising perplexity". And principle 3 forbids inventing any of it. So
it has to be sourced. Do this **before** the subtractive passes, because knowing
what you can add changes what you delete.

Where to get it, in order of preference:

1. **Already in the draft, buried.** Vague sentences often sit on top of a real
   specific. "Performance improved significantly" next to a table with a p99
   column means the number is right there; use it.
2. **In the surrounding context you already have.** For a file in a repo: the git
   log, the issue it references, the test that covers it, the config it reads.
   For a document with sources attached: the sources. This is legitimate, because
   it is the same material the author had.
3. **From the user, by asking.** When the draft needs specifics it does not have,
   ask for them in one short batch rather than one at a time. Three or four
   questions, concrete, answerable in a sentence each:
   - What actually happened here that a stranger wouldn't guess?
   - What number, date, or name belongs in this paragraph?
   - What did you try that didn't work?
   - What do you believe about this that you can't fully defend?
   The last one is the highest-yield question in the set. An unhedged preference
   is something models produce almost never and people produce constantly.
4. **Nowhere, so mark it.** `[SOURCE NEEDED]`, and enumerate it in the audit.
   Never fill the gap (principle 3, anti-hallucination protocol).

**Samples of the author's own writing** are the best guide to how they sound. Two
or three pieces they wrote themselves show sentence length, punctuation,
contractions and how hard they commit. Use them for that and nothing else. Their
sentences are not material for this draft: in one 2026 study the frontier model
that mimicked best also copied sample sentences far more than human authors reuse
each other's (Gupta and Ishihara, arXiv 2611.05771). `humanize.py --voice FILE`
passes samples to the model and flags any eight-word run the rewrite copies, and
the linter's `--voice FILE` adds a `habits:` line naming where the text falls
outside the samples' range (words per sentence, contractions, first person and
three more). That is a description, not a "sounds like you" score: no distance
tested on this repo's single-author corpus could tell the author from the same
author imitating someone else
([`references/competitive-landscape.md`](references/competitive-landscape.md),
section 12).

Ask only when it will change the output. For a short internal email, skip the
intake and rewrite what's there. For a report, a landing page, or anything that
will be read by someone deciding whether a person wrote it, the intake is the
step that does the most work, and skipping it is why most humanized text still
reads humanized.

In `generate` mode the intake *is* the brief: everything you write must trace to
it, and the audit lists every stated fact the brief did not supply.

## Rewrite procedure

Work in this order (principle 1). Do not jump to diction first.

1. **Read the whole target.** Identify the real content: the facts, numbers,
   claims, and recommendations that must survive. List the invariants (see
   Invariant guard) before you change anything.
2. **Lint for a baseline.** Run the linter (Workflow below) to get a starting
   score and a map of the cheap tells. Treat it as a floor, not a to-do list.
3. **Strip the assistant shape.** Do this before touching a single word. Ask
   what this document would look like if a person had written it in this genre,
   and reformat to that. Concretely: cut headings that are dividing a continuous
   argument rather than marking real sections; turn bulleted answers back into
   paragraphs where the items are not genuinely parallel list material; delete
   bold that decorates rather than distinguishes; delete any "In conclusion" /
   "Key takeaways" / "Final thoughts" recap section and end on the last real
   point. An essay has almost no markdown. A reference doc has headings but not
   one every eighty words. A postmortem has prose and maybe a timeline. Keep the
   formatting the *genre* wants, not the formatting a chat reply wants. The
   linter measures this as `assistant_shape`; the metrics line reports headings
   per 1k words, the bullet-line ratio, and bold spans per 1k. This single move
   changes more than every diction fix combined. See What detectors actually see.
4. **Fix the architecture.** Still before any sentence work. Build the section map
   from [`references/content-architecture.md`](references/content-architecture.md):
   one line per section with its word count, the one thing it says, its depth
   (0 framing to 3 implementation), what it repeats, and what it alone says. Then
   merge restated points into the copy that does the most work, fold stubs into
   their neighbours, give the most words to what a reviewer will ask about, bring
   hollow sections to the depth of the rest, and move the decision to the top.
   **Distinct information is never cut without approval.** A fact, number, name,
   commitment, decision, caveat or owner that appears in only one place moves or
   gets reworded. It does not get deleted. If it should go, ask the author (in an
   interactive session, before editing), or leave it and list it under Proposed
   cuts in the audit. The linter reports `restatement` (naming what a repeat alone
   carries), `section_balance` and `depth_drift`, plus a `structure:` metrics line.
5. **Cut vacuity.** Delete sentences and paragraphs that carry no information.
   On a machine draft this usually removes 15–25% of the words and most of the
   remaining "AI feel". On the author's own draft, expect far less (see Pick the
   depth of the pass).
6. **Cut stance tells.** Remove meta-commentary, throat-clearing, reflexive
   hedges, false balance, empty conclusions, and chatbot warmth.
7. **Sharpen the evaluation.** This is what most separates human from AI. Make
   the text take a position: commit to a recommendation instead of surveying
   options, weight real (lopsided) tradeoffs instead of false balance, lead with
   the verdict, give the mechanism (the "why"), and call a wrong choice wrong.
   Name genuine limits ("not tested on multi-node"). That is honest stance, not
   hedging. See category 8 in `references/ai-tells.md`.
8. **Dismantle templates.** De-triadic the rule-of-three; convert bold-bullet
   listicles to a mix of prose and plain bullets; cut reflexive transitions and
   antithesis ("not only… but also").
   Then take a pass for the **syntactic signature** (Tier 1): unstage the clefts
   ("What made this hard was X" → "X made this hard"), cut the ", making it
   easier to…" tails or promote them to their own sentence, give the copula
   sentences real verbs, and break the ", and it is…" chains into separate
   sentences. The linter's `syntax:` metrics line reports all four counts. These
   are the constructions a current model produces most reliably, and a draft can
   pass every diction check while still being written entirely in them. Cut the
   2026 dialect here too: salience flags, corrective hedges, candor labels.
9. **Fix the sentence-length distribution.** Not just its variance. Its shape.
   Do it now rather than earlier, because steps 5 to 8 rewrote the sentences.
   Model prose collapses into the 12–26 word band; human prose reaches past both
   ends. Coefficient of variation misses this because one long sentence inflates
   it while everything else stays uniform, so aim at the tails directly: at least
   12% of sentences at eight words or fewer, under 72% inside the mid band. Drop
   a four-word sentence against a forty-word one. Read it aloud in your head;
   flat cadence is the tell. The linter reports CoV, the short-sentence ratio,
   and the mid-band ratio (`burstiness` and `sentence_shape`).
10. **Unify voice and materials.** Hold one author voice end to end; use one term
   per concept (no renaming "the model" → "the LLM" → "the network"); keep one
   dialect, one heading-case convention, one tense for findings, and consistent
   number/term/list formatting. See category 7.
11. **Fix diction, jargon, and mechanics.** Replace filler words, clichés, and
   business jargon with the plain word the meaning needs, or cut. Apply the
   Anti-jargon rules: keep necessary technical terms, cut empty buzzwords, never
   stack them. Fix punctuation and dashes here too: outside `creative`, keep
   em-dashes rare and vary what replaces them (comma, period, parentheses, a
   restructure, not a colon every time), keep
   the hyphen for compounds and en-dash for ranges, no `--`/spaced-hyphen dashes,
   no doubled words, no space before `,;:!?`, one terminal mark. Running the
   linter with `--fix` clears the mechanical ones (em-dashes, `--`, spaced
   hyphens, emoji) before you do the judgment work. Skip swaps that leave the
   sentence vague. See category 9.
12. **Calibrate to the register.** Match the genre's conventions (Register
    profiles) and hold them end to end: professional for a report, conversational
    for marketing, narrative for fiction. Add what the genre wants (contractions
    in casual; "you" in marketing); never bolt on a voice the genre rejects.

## Self-critique loop (the critical pass)

After the rewrite, do not return it yet. Run an adversarial pass.

**Review from three angles, not one.** A single hostile reviewer misses whole
classes of tells. Read the rewrite as each of:
- the **detector researcher**: shape first (would a person have formatted this
  document this way?), then rhythm, the sentence-length distribution, predictable
  phrasing, uniform openers;
- the **domain expert**: vacuity, weak stance, wrong or unsupported claims (the
  substance);
- the **genre editor**: register fit, length, format conventions (does it read
  like real writing in this genre?), and the architecture: does every section
  earn its length, is anything said twice, is every section pitched at the same
  reader?;
- the **author's colleague**: is there anything here only this author could have
  written? If every specific could have come from a search summary, the intake
  did not do its job.

**Score each dimension 0–2**, where 0 = clearly AI, 1 = passable, 2 = genuinely
human: Shape, Architecture, Substance, Rhythm, Stance, Consistency, Sourcing, Diction, Register. The
bar to return: no dimension below 1, and the mechanical ones (Rhythm, Diction)
not the only thing carrying it. This makes "good enough" measurable instead of a
vibe.

**Hit concrete targets**, not "improve it". All of these are in the linter's
metrics line, so check them rather than guessing:
- **short-sentence ratio ≥ 0.12**: at least one sentence in eight is eight words
  or fewer. This is the target most rewrites miss;
- **mid-band ratio ≤ 0.72**: under three quarters of sentences in the 12–26 word
  band;
- **burstiness CoV ≥ ~0.5**;
- **no `assistant_shape` hits**: heading density, bullet ratio, bold density all
  under threshold, and no recap section;
- **paragraph-length CoV ≥ 0.3**: paragraphs are not all the same size;
- **no `restatement`, `section_balance` or `depth_drift` hits** on a sectioned
  document, and every "only here" item from the section map still present in the
  rewrite (the `structure:` metrics line has the counts);
- em-dashes rare outside `creative` (no `em_dash` hit), replaced with varied
  marks rather than one substitute;
- **no `cleft` or `participial_tail` hits**: the syntactic signature is Tier 1
  and it survives every diction fix, so check the `syntax:` metrics line
  explicitly rather than assuming a clean score covers it;
- in `fix` mode on a machine draft, expect to cut 15–25% of the words; on the
  author's own draft, expect to touch far fewer sentences, and say how many;
- at least one specific a generic model could not have produced (from the intake,
  never invented);
- no run of 3+ same-length sentences. Read the length sequence aloud in your head.

**Final self-check** (the rhythm is the tell your ear catches before your eye):
read the rewrite aloud. If it sounds like a metronome, vary it. Then scan: (a)
shortest vs longest sentence, under a ~20-word gap? add a short punch; (b) any
three consecutive sentences sharing a shape (all Subject-Verb-Object)? break one;
(c) did the register shift at least once between plain and precise? (d) more
than one em-dash in a short piece outside `creative`, or a colon everywhere a dash
used to be? vary them; (e) any sycophancy, "in conclusion"
recap, or "not X, it's Y"? cut it; (f) one concrete detail a generic model
wouldn't have written? (g) would this document have this much markdown in it if a
person had typed it? (h) read only the headings and the first sentence under
each: does any point come round twice, and does the hardest topic get the most
room? If a Reddit commenter would call it slop, it isn't done.

Then:

1. **Run the hallucination pass.** Diff the rewrite's claim inventory against the
   source's (Anti-hallucination protocol, step 6). Any new, strengthened,
   weakened, or re-numbered claim is a regression. Revert that span. Check for
   *dropped* claims too: a cut caveat is silent information loss. Anything the
   architecture step removed that existed nowhere else in the source must be
   restored, unless the author approved that cut.
2. **A/B against the original.** Did I lose any real content? Is the rewrite
   genuinely *better*, or merely *different*? Trading the AI signature for a new
   uniform signature (everything de-listed, every em-dash gone) is a failure
   (principle 2).
3. **Re-run the linter** on the rewrite (add `--dialect american` or
   `--dialect british` to catch spelling drift against your chosen dialect).
4. **If** the score is at/above threshold **or** any dimension scores below 1,
   fix those specific spots and repeat.
5. **Run the verification gate** if a detector is configured (Workflow step 7).
   A `flagged` verdict means the pass is not finished regardless of what the floor
   score says, and the loop continues from the rewrite. A gate that could not run
   is reported as not run, never as a pass.
6. **Stop at a fixed point.** Without a detector configured: stop when a pass
   produces no net improvement or no dimension is below the bar, capped at 3
   passes. With the gate active it is the exit criterion, so keep looping while it
   returns 1, capped at 5 passes, but only while each pass genuinely improves the
   writing. Two consecutive passes that cannot move the detector without damaging
   the prose means stop: the remaining signal is not reachable by honest editing,
   and grinding past that point is how humanizer tools produce the mangled text
   detectors catch most easily. Either way the cap bounds cost and is not a target,
   and anything left over is reported honestly in the audit rather than
   over-corrected.

## Invariant guard

These must survive the rewrite unchanged. Diff-check before applying:

- All **numbers, units, dates, and measured values**.
- All **code**, commands, config keys/values, file paths, and CLI flags.
- All **links and citations** (URLs, references, footnotes).
- All **direct quotations**, word for word. Never turn a paraphrase into a quote.
- **Defined terms** and proper nouns (product, model, library names).
- **PII and confidentiality rules**: never add PII or internal-only URLs; honor
  any project confidentiality rules for customer-facing text.
- **Claims**: you may sharpen wording but never strengthen, weaken, or invent a
  claim to improve flow. A dropped "not", "may" or "must" is a changed claim.

If a rewrite would change any invariant, revert that span and keep the original.

The deterministic check (`check_invariants`, and every pass of `humanize.py`)
blocks on what it can be sure of: a lost or invented number (single digits and
dates included, "47.3 million" against "47.3 billion"), link, citation, code span
or quote of four or more words. It also returns a non-blocking `review` list:
sentences whose wording survived while a negation, hedge, "must" or direction
("rose"/"fell") did not, and proper nouns that appeared or vanished. Treat each
review item as a question (`humanize.py` asks it once before accepting a pass).
Fix it, or keep it and say why in the audit. The
check sees a name swapped or introduced at the start of a sentence only when the
rest of the sentence survived, and it cannot see a claim reworded beyond
recognition; the claim diff below is still yours. Every one of eleven commercial
humanizers changed or dropped a checkable fact in 35-65% of the documents that
had one, quotes most of all (arXiv 2611.00359). That is the failure this guard
exists for.

## Anti-hallucination protocol

Humanizing is exactly when fabrication creeps in: a flat sentence gets "fixed"
with a vivid invented detail, a hedge becomes a confident false claim, a vague
gesture grows a fake statistic. The rewrite adds *voice*, never *facts*.

1. **Build a claim inventory first.** Before editing, list every checkable claim
   as `{claim, value, source-span}`: numbers, dates, named entities, citations,
   causal and comparative assertions ("X is faster than Y"). Nothing on the list
   may change value; nothing new may join it. This is the artifact you diff
   against in step 6.
2. **Add no specificity the source doesn't contain.** "Improved performance" may
   not become "cut latency 40%" unless that number is in the source or the
   intake. Sharpen the *wording*, not the *facts*.
3. **Cut, don't dress, empty sentences.** When a sentence says nothing, delete
   it. Never rescue it with an invented detail, example, quote, or source.
4. **Never invent attribution.** Removing "studies show" is good; replacing it
   with a fabricated named source is worse than leaving it vague.
5. **Mark gaps, don't fill them.** Emit `[SOURCE NEEDED]` / `[FIGURE?]` /
   `[VERIFY]`, enumerate every one in the audit, and flag the output as
   draft-pending. Placeholders are removed by the author, never silently by you.
   Quotes and citations stay verbatim: never turn a paraphrase into a quote, and
   never attach a citation to a claim it doesn't support.
6. **Run a dedicated hallucination pass** in the self-critique loop. Diff the
   rewrite's claim inventory against the source's and sort every difference into
   **added / strengthened / weakened / dropped** (re-numbered counts as changed).
   The first three are regressions. Revert that span. A *dropped* real claim or
   caveat is silent information loss: restore it unless the deletion was
   deliberate and logged. Report the bucketed diff in the audit.
7. **`generate` mode is held to the same bar**: the brief is the invariant set.
   Drafting does not license invented statistics, quotes, case studies, or
   citations. The audit must list every fact stated that the brief did not supply.

A regex cannot catch a fabricated fact, so this is judgment, not a linter check.
The linter only flags the *vague-attribution* and *fabricated-specificity-shaped*
phrasings that tend to accompany it.

## Anti-jargon rules

Jargon is the corporate cousin of filler (linter category `jargon`: "synergy",
"leverage", "circle back", "move the needle", "low-hanging fruit", "actionable",
"best-in-class", "operationalize"). The test that decides every case: **does the
word do work?** A precise domain term a reader needs ("p99 latency", "FSDP",
"idempotent") stays because it carries information. A word you could delete with
no loss of meaning goes. Plain word first (*use* not *leverage*); define a
necessary term once and then reuse it rather than rotating synonyms; never stack
three borderline terms in one sentence. Rewrite the sentence around what it
actually claims. Marketing tolerates light enthusiasm but *not* empty jargon;
that is the marketing-specific failure mode. Worked rules and examples:
[`references/anti-jargon.md`](references/anti-jargon.md).

## Anti-overcorrection guardrails

- **Do** keep the occasional tricolon and transition where natural. Keep
  em-dashes rare outside `creative`, varying the replacement mark so the rhythm
  doesn't flatten, and don't strip a long document down to commas and periods.
- **Do** keep purposeful structure the document wants: callout tiers, scannable
  lists, code-comment density (see [`STYLE-GUIDE.md`](STYLE-GUIDE.md)).
- **Do** widen a bar for a register rather than muting the check
  (`register_thresholds` in the pattern file). Muting throws away the signal above
  the register's genuine tolerance along with the false positives below it.
- **Don't** ban a token globally; that just trades one signature for another.
  Target *patterns in excess* (false agency, the Wh-opener run, three same-length
  fragments), not a category to zero. The newer structural checks fire on
  density and runs, not on a single instance. Keep them that way. (Public lists
  like stop-slop reach for "kill all adverbs / no em dashes ever / always two not
  three"; those manufacture a fresh uniform signature, which is exactly principle
  2's failure mode.)
- **Don't** add slang, jokes, typos, or forced first-person voice. Forced
  all-lowercase, sprinkled "lol/honestly?", staccato fragments, and conspicuous
  dash-avoidance are the **anti-AI costume**, a fresh uniform signature the
  linter now flags as `over_correction`/`internet_tells` (muted only in
  `casual`/`creative`). The fix is a real deliberate voice, not the absence of
  the old tell. See [`references/over-correction.md`](references/over-correction.md).
- **Don't** cut precision a technical doc needs in the name of "plain language".

These guardrails cover a rule applied too hard. For the cases where a rule should
not have applied at all, see When a rule fights the task, immediately below.

## When a rule fights the task

Every rule here has a case that beats it. When one does, the constraint wins and
the rest of the shape stays. You relax the single rule in the way, not the skill.

1. **Structure the genre actually requires.** An API reference wants a heading
   per endpoint. A runbook wants numbered steps. Release notes are a bulleted
   list by definition and a comparison is a table. What Tier 1 targets is
   *assistant* shape: the heading every eighty words chopping up a continuous
   argument, the bold on every noun, the "Key takeaways" close. Structure that
   carries information stays. Strip the structure that only decorates. The same
   holds for architecture: a template with a mandatory Security section keeps the
   section, and an API reference keeps its parallel entries.
2. **The user asked for something else.** Translation, summarization, a
   grammar-only fix, a factual check. Do the job that was asked for. Offer the
   voice pass afterward if it would help, but never fold it in unannounced: a
   rewrite hidden inside a translation is a change the user cannot see and did
   not approve.
3. **Fidelity beats rhythm.** If the only way to hit the short-sentence ratio is
   to drop a caveat or round a number, the number wins and the ratio goes unhit.
   Say so in the audit. Principle 3 outranks every metric in this file, because
   the metrics are proxies for the thing rather than the thing.
4. **Required hedging is not hedging.** A safety warning, a legal notice, a
   clinical statement, a disclosure with regulatory wording: there the qualifier
   carries the meaning. "May cause drowsiness" is precise. "Causes drowsiness" is
   a false claim, not a braver sentence. The same protection covers quoted
   passages, defined terms of art, and any house style guide the author is
   contractually stuck with.
5. **Genuine ambiguity about register.** One short question beats guessing and
   rewriting twice. Ask it once, then commit.
6. **A change that is hard to undo.** Editing a file in place, touching what git
   does not track, rewriting a doc someone else owns. Confirm first, or leave a
   `.bak`. Recoverability outranks finishing in one turn.
7. **The harness outranks the skill.** A system prompt, a project CLAUDE.md, AGENTS.md or GEMINI.md, a rules file, or a
   style guide the repo enforces beats this file wherever they collide. Same
   principle as 1: the constraint wins, the shape stays.

None of these licenses a quiet return to the default voice. Each scopes one rule,
in one place, for a reason you can state, and the reason belongs in the audit.

## Workflow

Script paths below are relative to this skill's own directory, the folder that
holds this SKILL.md, not to the user's working directory. Resolve them from there.
The skill does not depend on any one agent or model. Whichever agent loaded it,
the tools fall back in the same order: run the script if you have a shell and
Python 3; otherwise call the `lint_prose`, `check_invariants` and
`verify_detector` tools if the human-voice MCP server is connected; otherwise use
the no-tool checklist in step 3 and say in the audit that the linter did not run.

1. **Resolve input.** File-path vs pasted-text vs brief; pick `fix` or
   `generate`; infer `register`. Set the depth here too (Pick the depth of the
   pass): quick, standard, or full. Steps 3, 6 and 7 are the ones that scale down.
2. **Author-material intake** (above), before you subtract anything.
3. **Baseline lint** (skip for `generate`'s first draft):
   ```bash
   # pick the register that matches the genre (default technical)
   python3 scripts/detect_ai_prose.py --register marketing <file>
   python3 scripts/detect_ai_prose.py --register auto <file>   # infer it, and say why
   python3 scripts/detect_ai_prose.py --dialect american <file>   # spelling drift
   printf '%s' "$TEXT" | python3 scripts/detect_ai_prose.py --register casual -
   python3 scripts/detect_ai_prose.py --quiet <file>              # score only
   python3 scripts/detect_ai_prose.py --json <file>               # machine-readable
   python3 scripts/detect_ai_prose.py --baseline <original> <rewrite>   # the delta
   ```

   `--register auto` is a second opinion; your judgment wins. Read the metrics
   lines, not just the score; what each line means, and which two are
   diagnostics only, is in [`references/tools.md`](references/tools.md). Quote
   the before/after score in the audit (`--baseline` prints the delta).

   The linter is the deterministic floor only. It cannot see vacuity, weak
   stance, terminology drift, or fabrication. If it is unavailable, degrade to
   judgment with this **no-tool checklist**: (a) count headings and bullet lines.
   Would a person have formatted it this way? (b) read the sentence-length
   sequence and flag any run of 3+ similar lengths; (c) is there a single sentence
   under eight words? (d) scan the first word of each sentence for repeated
   openers; (e) grep for the top filler (delve, leverage, robust, seamless,
   crucial, comprehensive, landscape); (f) count em-dashes, since outside
   `creative` more than one in a short piece is a tell, and check that colons
   have not simply replaced them; (g) check every list for the
   `- **Term:**` pattern; (h) count sentences that open "What …" or "The reason
   …" and sentences carrying a ", VERB-ing …" tail, and cut most of both; (i) for
   a document with headings, write the section map: words per section, the one
   thing each says, what repeats, what each alone says.
4. **Optional autofix.** Clear the mechanical tells before the judgment work:
   `python3 scripts/detect_ai_prose.py --fix --register <reg> <file>` rewrites
   em-dashes, `--`, spaced hyphens and non-numeric en-dashes to commas, strips
   decorative emoji, and applies 1:1 filler/jargon swaps (dash and emoji fixes
   skipped in `creative`; emoji kept in `casual`). `--fix-dry-run` previews. It
   never touches code, numbers, links, quotations, or front matter, and it does not vary the replacement
   mark, so the rewrite pass still has work to do.
5. **Rewrite** per the procedure above, loading `references/ai-tells.md`.
6. **Self-critique loop** until the targets are met or 3 passes.
7. **Verification gate** (run it whenever a detector is configured). The linter is
   a floor and cannot stand in for a detector: a document can score 0.0 and still
   be flagged. Close the loop:
   ```bash
   python3 scripts/verify_detector.py --before <original> <rewrite>
   python3 scripts/verify_detector.py --max-p-ai 0.05 <rewrite>   # stricter
   python3 scripts/verify_detector.py --json <rewrite>
   ```
   It exits **1 while the text is still flagged**, 0 when it clears, and 2 when no
   detector is configured. That is the stopping condition: **while the gate returns
   1, the job is not done: go back to step 5.** Fix in the same priority order,
   because that is what moves a detector: shape first (headings, bullet ratio, bold
   density, the recap section), then the sentence-length distribution, then real
   specificity from the intake. Each loop must make the text *better*; if two
   consecutive passes cannot move the detector without damaging the writing, stop
   and report the residual honestly rather than grinding. Never reach for synonym
   mangling, Unicode homoglyphs, zero-width characters, or injected typos: those are
   detected *by* the damage they leave, so they lose on their own terms as well as
   violating principle 3.

   Report the gate's outcome in the audit verbatim, including "not run". Exit 2 is
   **not** a pass. A `clear` is evidence against one detector at one threshold, not
   a guarantee against another, and detectors carry real false-positive rates in
   both directions.

   **Calibrate a detector on writing you know is human before you believe it**,
   and record its model version; how, and why it matters, is in
   [`references/tools.md`](references/tools.md).
8. **Apply / present.** For a file, ensure it is recoverable (git-tracked or
   `.bak`d), show the rewrite or diff, then edit in place; for pasted text, print
   the rewrite. Always print the Humanization Audit.
9. **Confirm invariants** with a diff (`git diff`, or a before/after of numbers,
   code, links).
10. **Pre-return check** (below) on the response itself, then send.

## Pre-return check

The last gate before anything leaves. The self-critique loop judges the prose;
this one judges the handoff.

Delete from your response every time:

1. The first sentence, if it announces what you are about to do or compliments
   the request.
2. The last sentence, if it recaps what just happened or asks whether there is
   anything else.
3. Any sidebar opening "by the way" or "as a side note".
4. Any hedging adverb carrying no information ("perhaps", "it might be worth").
   Keep the hedge that names real uncertainty, because cutting that one
   manufactures confidence, and false confidence is the worse failure.

Then confirm four things. Where one fails, fix it rather than caveat it:

- **Nothing was invented.** Every specific traces back to the draft, the
  surrounding context, or the user. Gaps are marked, never filled.
- Invariants survived: numbers, code, links, claims.
- **The audit names its residual risk**, or says "none". "Some tells may remain"
  tells a reader nothing they had not already assumed, and vagueness of exactly
  that kind is what this skill exists to delete.
- The gate is reported as it ran: clear, flagged, or not run. Exit 2 never
  gets written up as a pass.

When the linter could not run or the detector was unreachable, give the cause and
what you did instead, in one line. No "Uh oh", no apology, no hedging around it.
The tone that suits a broken tool is the tone that suits everything else here.

## Output templates

### Humanization Audit
```text
## Humanization Audit: <file or "pasted text">
Register: <technical|business|marketing|academic|casual|creative|email|release_notes|ux_microcopy|tutorial|agent_report>
Depth: <quick|standard|full>   (what was run; a quick pass is shorter, not looser)
Score: <before> → <after> [<band>]  (linter floor; not ground truth)
Words: <before> → <after>  (−NN%)   Edited: <NN% of sentences touched>
Passes run: <n>/3

Shape:  headings/1k <before> → <after>   bullet-line ratio <before> → <after>
Struct: sections <before> → <after>   framing share <before> → <after>   restated pairs <before> → <after>   depth/100w by section <before> → <after>
Rhythm: short-sentence ratio <before> → <after>   mid-band <before> → <after>   CoV <before> → <after>
Syntax: clefts <before> → <after>   ",VERBing" tails <before> → <after>   copula/1k <before> → <after>
Style:  function-word delta <before> → <after>  (human median <m>; diagnostic, unscored, read inverted)

Tells removed (by category):
- Shape:       <n>  e.g. cut 4 headings, un-bulleted 2 lists, dropped the recap
- Architecture: <n> e.g. merged summary into overview; folded 3 stubs into rollout; levelled "Scalability"
- Substance:   <n>  e.g. cut 2 vacuous paragraphs; removed restated conclusion
- Rhythm:      <n>  e.g. added 3 short sentences; mid-band 0.81→0.55
- Structure:   <n>  e.g. de-triadic 4 sentences; 6 em-dashes → varied marks
- Syntax:      <n>  e.g. unstaged 3 clefts; cut 4 ", making it…" tails
- Stance:      <n>  e.g. committed to FSDP recommendation; fixed false balance
- Consistency: <n>  e.g. "the LLM"/"the model" → "the model"; 3 dialect fixes
- Sourcing:    <n>  e.g. "studies suggest"→cited eval; cut "end result"
- Diction:     <n>  e.g. leverage→use, robust→(cut), landscape→(cut)

Author material added: <specifics sourced from the draft/context/user, or "none">
  (every one traceable, nothing invented; see Author-material intake)
Detector gate: <clear|flagged|not run>  p(AI) <before> → <after>  (<detector>, gate <threshold>)
  "not run" means no detector was configured. It is not a pass.

Dimension scores (0–2): Shape _ · Architecture _ · Substance _ · Rhythm _ · Stance _ · Consistency _ · Sourcing _ · Diction _ · Register _
Invariants preserved: numbers ✓  code ✓  links ✓  claims ✓  PII-safe ✓  (claim diff: +0 added / 0 strengthened / 0 weakened / 0 dropped)
Fact-guard review: <each review item from check_invariants and what you did with it, or "none">
Placeholders left for author: <list of [SOURCE NEEDED]/[VERIFY], or "none">
Proposed cuts (awaiting approval): <each distinct claim the rewrite would drop, kept in place until the author says, or "none">
Rules relaxed: <which rule, where, and why, or "none">  (see When a rule fights the task)
Residual risk: <why a skeptical human might still flag this, or "none">
Next: <one thing the author does now, or "nothing; this is ready to ship">
```

The `Next:` line is one action, not a menu. Usually it is filling a placeholder
("supply the p99 number in para 3"), answering an intake question the draft still
needs, or nothing at all. "Let me know if you'd like any changes" is not a next
action and does not go there.

### Rewrite (pasted-text mode)
```text
## Rewrite
<the humanized text>
```

For `generate`, skip the "removed" counts (there is no before); report the final
score, the register, and confirm no fabricated specifics were introduced.

At `quick` depth the audit collapses to one line, or disappears. A Slack message
does not need a report card. `Depth`, `Rules relaxed` and `Residual risk` are the
lines that still earn their place at `standard`.
