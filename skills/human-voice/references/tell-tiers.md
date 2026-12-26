# The tells, tier by tier

The priority-ordered list SKILL.md works from, moved here verbatim so the skill
itself stays short enough to load on every call. Load this before any rewrite
deeper than `quick`. Every category also has a BAD → GOOD pair in
[`ai-tells.md`](ai-tells.md).

## Top tells, in order of how loud they are

Tiered, because a flat list of forty prohibitions gives no priority signal and
produces keyword-avoidance instead of writing. The tiers come from the
measurement (see [`what-detectors-see.md`](what-detectors-see.md)): Tier 1 is shape and rhythm, and
it is where the signal is. The **full** catalog with BAD → GOOD pairs for every
category is [`references/ai-tells.md`](ai-tells.md). Load it for the
rewrite.

### Tier 1: shape and rhythm (fix these first; they carry most of the signal)

- **Assistant shape** (a heading every ~80 words, a third of lines bulleted, bold
  on every term, a "Key takeaways"/"In conclusion" recap section) → reformat to
  what the *genre* would look like written by a person. Usually far less markdown.
  Linter: `assistant_shape`.
- **Compressed sentence lengths** (everything 12–26 words, no short punches, no
  long runs) → reach past both ends. At least one sentence in eight at ≤8 words.
  Linter: `sentence_shape`, `burstiness`.
- **Even paragraphs** (every block the same size) → let a paragraph be one
  sentence when that's what the point needs. Linter: `paragraph_uniformity`.
- **Bold-lead-in bullets** (`- **Term:** ...` on every item) → convert some to
  prose; drop ornamental bold.
- **Five-paragraph mold** (intro previews, three even body blocks, "In
  conclusion…" recap) → let structure follow the argument; end on the last real
  point.
- **Uniform openers / Wh-opener runs / SVO monotony** (a run of "What makes
  this… / Why does this…"; every sentence Subject-Verb-Object) → vary the entry
  point; lead with the subject and name the thing.
- **Dashes** → outside `creative`, readers still read a cluster of em-dashes as
  a machine's, so keep them rare, *varying* the replacement (comma, period,
  parentheses, restructure) so the rhythm doesn't flatten. Don't trade them all
  for colons: that is the 2026 model habit (colons at about 2.5 times the human
  rate in one vendor's count). Keep the hyphen for compounds and the en-dash for
  ranges (10–20). Never `--` or a spaced ` - ` as a dash. `--fix` does the
  mechanical part.
- **Rule of three everywhere** ("fast, reliable, and scalable"; also the
  noun-phrase kind, "encryption at rest, row-level access control, and audit
  logging") → vary to two or four, or a sentence.
- **Paste residue** (`oaicite`, `turn0search3`, `[cite: 4]`, `grok_render_...`,
  `utm_source=chatgpt.com` on a link, an unfilled `[Your Name]`) → delete it.
  These are the only tells here that are proof rather than evidence: no writer
  types them, and they mean the text went from a chat window into a document
  unread. Linter: `llm_artifact`.
- **Assembled heading trees** (a level skipped, a second H1, a heading whose whole
  body is the next heading, a heading running straight into a bullet list) →
  write the section, or merge the headings. Linter: `heading_structure`.
- **Content architecture** (the overview reworded as the summary; stub sections
  beside a bloated one; five sections of identical length; framing that outweighs
  the subject; a hollow "Scalability" section next to one quoting config keys;
  "in simple terms" in a document for experts) → build a section map, merge
  restatements, weigh sections by the reader's questions, and hold one depth.
  Anything a section alone says moves; it is not cut without the author's
  approval. Linter: `restatement`, `section_balance`, `depth_drift`. Full pass:
  [`references/content-architecture.md`](content-architecture.md).
- **The "second dialect"**: what's left after the obvious slop is gone: a uniform
  ", and" splice rhythm, stacked "[noun] is [noun]" copulas, "[thing] lives in
  [place]" locatives. Trade the slop signature for a *voice*, not a tidier
  signature. See [`references/structural-craft.md`](structural-craft.md).

#### The syntactic signature (what a current model writes when the slop is gone)

The lexical lists catch 2023. A model in 2026 writes clean, well-organized prose
whose tells are grammatical rather than lexical. Four constructions carry most of
it. Each one is ordinary English that good writers use, so **the tell is the
stacking, never the single instance**, and that is how the linter gates them.

- **Clefts** ("What actually consumed the time was the reconciliation", "The
  reason this was hard is that…", "It is the second call that fails") → the
  sentence delays its subject to stage the point. One is rhetoric. Four in a page
  is a cadence. Put the subject first and say the thing. Linter: `cleft`.
- **Resultative participial tails** (", making it easier to…", ", allowing teams
  to…", ", ensuring that…", ", giving us a concrete list") → a consequence clause
  bolted onto sentence after sentence, manufacturing payoff for free. It also
  slips the claim past unexamined, so cutting it usually improves the argument
  and not just the rhythm. Split it into its own sentence or drop it. Linter:
  `participial_tail`.
- **Copula avoidance**: the opposite failure, and the newer one. Nothing is
  allowed simply to *be* anything, so each subject instead *serves as*, *stands
  as*, *functions as*, *represents*, *embodies* or *boasts*. Wikipedia's
  AI-Cleanup corpus measured "is" and "are" falling more than 10% after 2022 while
  these rose. Say what the thing is. Linter: `copula_avoidance`.
- **Copula density**: everything simply *is*. X is Y, Y is important, the result
  is Z. A paragraph where nothing happens reads as a glossary read aloud, and it
  correlates with the vacuity in Tier 2. Give the sentences verbs that do work.
  Linter: `copula_density`.
- **Clause welding** (", and it is…", ", but this means…" four or five times a
  page) → correct English, and doing it repeatedly flattens the prose into one
  continuous middle-length line. End the sentence. Linter: `clause_splice`.

Two more shape checks in the same family: every paragraph opening with the same
two words (`paragraph_openers`) and every list item opening with the same word or
an -ing verb (`bullet_openers`). Both are templating a reader sees while skimming.

#### The 2026 dialect (what the newest models write once the em-dash is gone)

Tells now differ by model family and churn between versions: in one vendor's
September 2026 count, 65% of measured tells belonged to a single family. So read
this list for the move, not the word. The old shape tells did not fade with the
dash; one comparison found Claude Opus 5.5 using more bold lead-in bullets and
more triads than Opus 5.

- **Salience flags**: "This matters.", "Why this matters", "Here's the catch:"
  announce importance instead of showing it. Cut the label; if the point
  matters, the next sentence shows why. Linter: `model_tics`.
- **The corrective hedge**: "does not establish that", "should not be confused
  with", "should be treated as X rather than Y". It corrects a misreading nobody
  made. Wikipedia gives it its own mid-2026 subsection. Cut it, or say what the
  evidence does show. Linter: `corrective_hedge`.
- **Candor labels and intensifiers**: "The honest answer is", "Honest caveat:",
  "genuinely", "the real problem". People write these too, which is why the
  linter leaves them alone. By eye, cut the label when it is a habit rather
  than a turn of phrase.
- **Punctuation poverty**: few commas, no parentheses, no semicolons, no
  exclamation marks, and a colon where a dash used to be. A long document with
  that profile reads machine-made with no dash in sight. By eye only: this
  repo's corpus cannot measure it, because its human samples carry no
  parentheses or exclamation marks either.
- **The offer as a closer**: "Want me to…?", "If you'd like, I can…", a menu of
  next steps. End on the last real point (see Agent reports in SKILL.md).

### Tier 2: substance and stance (no regex sees these; only your read does)

- **Vacuity**: a paragraph you can delete with no information loss → delete it.
  The highest tell in the list and the one no tool catches.
- **Sycophancy** ("Great question!", "You're absolutely right", "Good catch",
  "I'd be happy to help") → cut entirely; open on the content.
- **Fence-sitting / false balance** ("several approaches, each with tradeoffs")
  → commit to one and say why the others lose here.
- **Meta-commentary** ("This report aims to / will explore") → state the finding.
- **Chatbot scaffolding** ("Sure! Here's…", "Let's break it down") → delete; open
  on the content.
- **Empty conclusions** ("In conclusion, X is a powerful tool…") → end on the
  last real point.
- **Fabricated specificity** ("up to 40%") with no source → cite or cut; never
  invent.
- **Vague attribution** ("studies suggest", "experts believe") → name the real
  source or cut.
- **Telling not showing / vague declarative** ("The implications are
  significant", "the reasons are structural") → name the specific thing, or cut.
- **Agent self-narration** ("Our analysis determined", "The agent identified") →
  say it directly ("GPU sits at 22%").
- **False agency** (abstract subject + human verb: "the data tells us", "the
  market rewards") → name the human who acted, or use "you"; never invent an
  actor. Muted for `academic` ("the data show").
- **Narrator-from-a-distance** ("Nobody designed this", "People tend to…") → put
  the reader in the scene with "you". Fine in `academic`.
- **Hedging stacks** ("may potentially help to somewhat") → commit, or name the
  real uncertainty once.
- **Cowardly passives** ("It can be seen that…", "Mistakes were made") → name the
  actor. Actor-irrelevant passive ("the logs are rotated nightly") is fine. Don't cut
  passives in general: GPT-4o used agentless passives at roughly half the human
  rate (Reinhart et al., *PNAS* 2025), so "prefer the active voice" can push
  prose toward the model, not away from it.
- **Negative listing** ("It wasn't X. It wasn't Y. It was Z.") → state Z; drop
  the runway.
- **Tailing significance clause** ("…, highlighting its commitment to X") → cut
  it, or give a real consequence.

### Tier 3: diction, mechanics, consistency (last, and least)

- **Filler** (delve, leverage, robust, seamless, crucial, comprehensive,
  landscape, realm) → the plain word, or cut.
- **Aidiolect phrases** ("a testament to", "speaks volumes", "the complex
  interplay", "faced numerous challenges") → multi-word tics the model overuses
  at thousands of times the human rate; rewrite the claim.
- **Puffery / hype** ("stands as a testament", "world-class", "rich tapestry") →
  a concrete claim, or cut.
- **Significance inflation** ("opens new avenues", "paves the way", "cannot be
  overstated") → state the finding; match claim to evidence.
- **Cliché metaphor** ("building blocks", "double-edged sword", "tip of the
  iceberg") → literal or domain-specific language. If the metaphor fits any
  topic, it fits none.
- **Over-signposting** ("Furthermore / Moreover / Additionally" as glue) → keep a
  transition only where removing it would change the logic.
- **Redundancy** ("end result", "close proximity", "new innovation") → cut the
  free half.
- **Terminology drift** (one concept, three names) → one term per concept. This is
  the repetition you *keep*.
- **Dialect / heading-case / voice drift** → one dialect, one heading convention,
  one author voice throughout.
- **Emoji / decorative bold / `---` between every section** → remove. (`--fix`
  strips decorative emoji outside `creative`/`casual`.)
- **Doubled words** ("the the") → cut the duplicate; it's an editing typo.
- **Punctuation mechanics** → no space before `,;:!?`; one terminal mark; one
  quote and ellipsis style throughout. Curly quotes mixed lopsidedly with straight
  ones usually marks the seam where pasted output meets typed text. Linter:
  `quote_style`.
- **N-gram repetition** → vary repeated bigrams and repeated sentence openers.

### The costume is not the fix

- **Over-correction costume** (forced all-lowercase, sprinkled "lol/idk/honestly?",
  staccato fragments, conspicuous dash-avoidance, "it's giving", "load-bearing")
  → the anti-AI costume is its own uniform signature, and the linter flags it as
  `over_correction`/`internet_tells`. Deleting the old tell is not the same as
  having a voice. See [`references/over-correction.md`](over-correction.md).
- **Performative fragmentation** ("Speed. That's it. That's the tradeoff.") →
  complete sentences in exposition; fragments stay only in `creative`/`casual`.
- **One-mark punctuation substitution** (every em-dash became a semicolon, or a
  colon, or a comma) → the tool's own fingerprint, and the linter flags it as
  `over_correction`. The human maximum on this repo's corpus is 5.5 semicolons per
  1,000 words; above 7 with no dash anywhere, the document has been through a
  mechanical pass rather than an edit.

### Five highest-signal fixes (BAD → GOOD)

Concrete anchors for the most common tells. The full catalog with a pair for every
category is in [`references/ai-tells.md`](ai-tells.md).

- **Vacuity.** BAD: "Data infrastructure is a critical component of modern
  systems and plays an important role." → GOOD: "Pick the store before you know
  your access patterns and you'll rewrite it within a year."
- **Rule of three + puffery.** BAD: "Our robust, scalable, and seamless platform
  stands as a testament to innovation." → GOOD: "It handles ingestion, indexing,
  and query in one process."
- **Buried verdict / fence-sitting.** BAD: "There are several approaches, each
  with tradeoffs; ultimately it depends on your needs." → GOOD: "Use FSDP.
  Pipeline parallelism only wins above 70B parameters, and you aren't there."
- **Chatbot scaffolding.** BAD: "Great question! Let's dive in. Here's the thing
  about caching…" → GOOD: open on the content: "Caching helps here only when
  reads dominate writes."
- **False agency.** BAD: "The complaint becomes a fix and the data tells us
  where to invest." → GOOD: name the actor: "The on-call engineer shipped the
  fix; the conversion logs showed where users dropped off." (Never invent the
  actor: if the source names none, use "you" or flag it.)
