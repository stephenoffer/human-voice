# AI Tells: Full Catalog

The complete reference the skill loads during a rewrite. Ordered by depth:
substance first (what no linter catches), diction last (the shallowest), with the
v0.4.0 cited-tell categories (cliché, naming, inflation, and rhetoric
calibration) added as category 10. Each entry gives the tell and at least one
`BAD →` / `GOOD →` pair.

Treat lexical lists as a floor, never proof. Banned-word lists age. The PubMed
excess-vocabulary study (arXiv 2406.07016) measured a roughly 25× jump in
"delves" in 2024 abstracts, and writers have since learned to avoid it. A clean
lexical pass does not make text human, and a single flagged word does not make
it AI. The deep categories (1, 7, 8) decide far more than the shallow ones.

---

## 1. Substance

The hardest tells and the most important. A regex cannot see these; you have to
read for them.

**Vacuity.** A sentence or paragraph you can delete with zero information loss.

- BAD → "Data infrastructure is a critical component of modern systems. It plays
  an important role in how organizations operate and is worth careful
  consideration."
- GOOD → (deleted; say something with content instead) "Pick the store before
  you know your access patterns and you'll rewrite it within a year."

**Restatement.** The conclusion repeats the intro in new words.

- BAD → "In conclusion, as discussed above, the key takeaway is that performance
  matters."
- GOOD → end on the last real point; cut the recap.

**Meta-commentary / throat-clearing.** Narrating the document instead of
writing it.

- BAD → "This report aims to explore the multifaceted landscape of..."
- GOOD → state the finding: "Three things decide the outcome."

**Conversational scaffolding / chatbot framing.** The assistant register
leaking into the page: openers, fake engagement, and sign-offs that belong in a
chat reply, not a document. The single most recognizable tell in pasted-from-chat
text. The linter flags these as `chatbot_scaffold`.

- BAD → "Sure! Here's the thing about caching. Great question — let me break it
  down. I hope this helps!"
- GOOD → delete the scaffolding and open on the content: "Caching helps here only
  when reads dominate writes."

**Over-signposting / fake transitional glue.** "Furthermore", "Moreover",
"Additionally", "With that in mind", "As such" used as connective filler. The
test: a transition is earned only if removing it changes the logic.

- BAD → "Furthermore, the system is fast. Moreover, it scales. Additionally, it
  is secure."
- GOOD → drop the glue; let the sentences stand, and keep a transition only where
  it marks a real turn in the argument.

**The "it depends" / "no one-size-fits-all" non-conclusion.** The canonical AI
ending that commits to nothing (see also category 8, buried verdict).

- BAD → "Ultimately, the best choice depends on your specific needs and
  requirements."
- GOOD → commit: "Use Postgres unless you're past 50k writes/sec; then revisit."

**Fabricated specificity.** Invented numbers, sources, or detail to sound
precise.

- BAD → "This approach improves performance by up to 40%." (no source)
- GOOD → cite the measurement, or cut the number. Never invent one to add texture.

**Agent self-narration.** The writing describes its own analysis.

- BAD → "Our analysis determined that the GPU utilization was suboptimal."
- GOOD → "GPU sits at 22%."

**False agency.** An abstract or inanimate subject performing a human verb. AI
reaches for this because it lets a sentence sound active while dodging the actual
actor. A complaint doesn't *become* a fix; someone fixed it. Data doesn't *tell*
you anything; you read it and drew a conclusion. The fix is to name the human:
or, when no specific person fits, put the reader in the seat with "you." Never
invent an actor to satisfy the rule (that is fabrication; see the
anti-hallucination protocol). The linter flags this as `false_agency`, and
**mutes it for `academic`**, where "the data show" is a genuine convention.

- BAD → "The complaint becomes a fix that week."
- GOOD → "The on-call engineer shipped the fix that week."
- BAD → "The market rewards speed, and the data tells us where to invest."
- GOOD → "Buyers pay for the faster product; the conversion logs show where the
  drop-off is."

**Telling instead of showing / vague declarative.** A sentence that *announces*
weight (structural, significant, deep, hard) without naming the specific thing.
It is vacuity wearing a serious face: cut it, or replace it with the concrete
fact it gestures at. The linter flags the stock phrasings as `vague_declarative`.

- BAD → "The implications are significant." / "The reasons are structural." /
  "This is genuinely hard."
- GOOD → name the implication: "If this ships late, the launch slips a quarter
  and the contract renewal lapses."

---

## 2. Structure & rhythm

The structural half of what perplexity/burstiness detectors measure. Highest
mechanical leverage after substance.

**Low burstiness.** Every sentence the same length and shape. The single
strongest mechanical tell.

- BAD → "The system is fast. The system is reliable. The system is scalable. The
  system handles load well." (all ~5 words, same shape)
- GOOD → "The system is fast. Under sustained write load it holds p99 latency
  below 10ms, which is the number that actually matters when traffic spikes, and
  it degrades gracefully past that. Reliable enough."

**Rule of three.** The reflexive tricolon, everywhere.

- BAD → "fast, reliable, and scalable"
- GOOD → vary to two or four, or a clause: "fast, and reliable under load."

**Bold-lead-in listicles.** Every bullet `- **Term:** explanation`.

- BAD → a list where all eight items open with a bolded term and a colon.
- GOOD → convert most to prose; keep plain bullets only where scanning helps.

**Antithesis / "not only… but also"** and **"not X, it's Y"**.

- BAD → "It's not just a tool, it's a complete solution."
- GOOD → say what it is: "It handles ingestion, indexing, and query in one
  process."

**Uniform openers.** Many sentences starting the same way ("The…", "This…",
"It's important…").

- BAD → six sentences in a row opening with "The platform".
- GOOD → vary subject and structure.

**Wh-opener crutch.** A run of sentences opening with *What / When / Why / How /
Which* ("What makes this hard is…", "Why does this matter?"). A specific,
high-frequency case of uniform openers and a Socratic-posturing tell; the linter
flags it as `wh_opener` on a run of three or a high ratio. The fix is to lead
with the subject and name the thing.

- BAD → "What makes this hard is scale. Why does that matter? How do you know?"
- GOOD → "Scale is the hard part: at 50k writes/sec the index can't keep up."

**N-gram repetition.** The same bigram/trigram recurring.

- BAD → "in order to" four times; "it is important to" twice.
- GOOD → rephrase; most can simply be cut.

**Enumerated-promise opener.** Pre-announcing a count instead of just making the
points.

- BAD → "There are five key things to consider when choosing a database."
- GOOD → make the points; if a count helps the reader, it earns its place, but
  the list usually reads better without the throat-clear.

**Balanced-antithesis cadence.** Relentless two-part symmetry, beyond the literal
"not X, it's Y". The metronome rhythm is itself the tell.

- BAD → "It's not about speed; it's about reliability. Less talk, more action.
  Not a feature, but a philosophy."
- GOOD → break the symmetry; let one idea run long and the next land short.

**Colon overuse.** The "Label: explanation" reflex outside bullets ("The answer
is simple: ...", "Here's the catch: ...").

- BAD → "The result is clear: latency wins. The reason is simple: users feel it."
- GOOD → fold the clause into the sentence: "Latency wins because users feel it."

**Negative listing.** The multi-item striptease: listing what something is *not*
across two or more sentences before revealing what it *is*. Distinct from the
two-part "not X, it's Y" (that's antithesis); this is the three-beat runway. The
reader doesn't need it. State the answer. The linter flags it as
`negative_listing`.

- BAD → "It wasn't a tooling problem. It wasn't a staffing problem. It was a
  priorities problem."
- GOOD → "We had the tools and the people; we'd ranked the work wrong."

**Dramatic fragmentation / performative simplicity.** Sentence fragments staged
for profundity ("Speed. That's it. That's the tradeoff.", "X. And Y. And Z."). A
machine cadence in expository prose. Fragments are legitimate craft in
`creative`, `casual`, and terse `release_notes`, so the linter
(`dramatic_fragmentation`) **mutes this for those registers**. Fix it only where
the genre is straight exposition.

- BAD → "You can only pick two. That's it. That's the tradeoff."
- GOOD → "Speed, quality, cost — pick two."

---

## 2b. The syntactic signature (current-model prose)

Everything in section 2 predates the current model generation. This section is
what is left once a model has been trained away from "delve" and "tapestry": the
prose is clean, organized, and grammatically distinctive. Measured on this repo's
corpus, `participial_tail` and `cleft` together carry **30% of the score mass** on
realistic modern output and **0%** on 2023-era caricature.

Every construction below is ordinary English that good writers use deliberately.
The tell is the rate, never the instance, and the linter gates all of them on a
count plus a density. Do not hunt these to zero; that is principle 2's failure.

**Resultative participial tail** (linter: `participial_tail`) is a comma plus an
`-ing` verb that supplies the consequence of the main clause, appended to sentence
after sentence. It manufactures a sense of payoff for free, and because the tail
is grammatically subordinate it also slips a claim past unexamined.

- BAD → "The new system streams updates from the write path, ensuring that a
  document is searchable within seconds. We wrote a differ that replayed a week of
  queries, giving us a concrete list of the ones that disagreed."
- GOOD → "The new system streams updates from the write path. A document is
  searchable a few seconds after it is written. We wrote a differ and replayed a
  week of production queries against both clusters. Eleven of them disagreed."
- The test: if the tail were a separate sentence, would you still assert it? When
  the answer is no, the tail was decoration.

**Cleft** (linter: `cleft`): the sentence defers its real subject to stage the
point. Three forms, one habit.

- Wh-cleft. BAD → "What actually consumed the time was the reconciliation."
  GOOD → "Reconciliation consumed the time."
- Reversed cleft. BAD → "The reason the migration was hard is that our relevance
  tuning had drifted." GOOD → "Our relevance tuning had drifted, and that is what
  made the migration hard."
- It-cleft. BAD → "It is the second call that fails." GOOD → "The second call
  fails."
- One cleft in a page is rhetoric and worth keeping. Four is a cadence, and it
  reads as a writer who reaches for the same frame every time a point arrives.

**Copula-only paragraphs** (linter: `copula_density`): everything simply *is*.

- BAD → "Data quality is a foundational concern. The main risk is inconsistency.
  The result is a pipeline that is difficult to reason about."
- GOOD → "Bad rows reach the warehouse and nobody notices for a week. By then the
  dashboard has been wrong in three meetings."
- This one correlates with the vacuity in section 1 more than with anything
  mechanical: a paragraph where nothing happens usually is not saying anything.

**Clause welding** (linter: `clause_splice`): ", and it is…", ", but this
means…", four or five times a page. Correct English, and doing it repeatedly
flattens the prose into one continuous middle-length line, which is the same
defect burstiness measures from the other side.

- BAD → "The change is small on paper, and it is large in practice, and it removes
  the nightly window that everything else was scheduled around."
- GOOD → "The change is small on paper. In practice it removes the nightly window
  that everything else had quietly been scheduled around."

**Templated openings** (linter: `paragraph_openers`, `bullet_openers`): every
paragraph opening with the same two words, every list item opening with the same
verb or the same `-ing` form. A reader skimming sees only the openings, so
repetition there is disproportionately visible.

- BAD → four bullets that all begin "Improving…", "Reducing…", "Increasing…".
- GOOD → let the items say different kinds of thing, or fold the list into a
  sentence.

**Stacked noun chains** (linter: `noun_chain`): "the reduction of the complexity
of the design of the interface". Make one of the nouns the verb: "simplifying the
interface cut the design work."

## 2c. The 2026 dialect (the newest models, after the em-dash)

The models in use at the end of 2026 mostly stopped writing em-dashes and kept
everything else. Their tells differ by family (65% of the tells Graphite measured
across nine models belong to one family) and change between versions, so learn
the move rather than the phrase. Each entry says whether the linter scores it.

**The salience flag** (linter: `model_tics`). A sentence that announces a point
matters instead of showing why. "This matters" and "why _ matters" ran at 116 and
92 times the human rate in Claude Opus 5.5.

- BAD → "The cache key now includes the tenant. This matters. Before, one
  customer's cached response could reach another."
- GOOD → "The cache key now includes the tenant, so one customer's cached response
  can no longer reach another." If the draft never says why, cut the flag and ask
  for the reason; don't supply one.

**The signpost reveal** (linter: `model_tics`). "Here's the catch:", "Here's the
part that…", "worth flagging", "Looking ahead,". Staging before the content.

- BAD → "Here's the catch: the index only helps reads."
- GOOD → "The index only helps reads."

**The corrective hedge** (linter: `corrective_hedge`). Correcting a misreading
nobody made: "does not establish that", "should not be confused with", "should be
treated as X rather than Y", "rather than merely". Wikipedia's catalog gives it a
subsection of its own from mid-2026.

- BAD → "The survey does not establish that remote teams are less productive; it
  should be treated as a measure of reported satisfaction rather than output."
- GOOD → "The survey measured reported satisfaction, not output."

**Candor labels and intensifiers** (by eye; not scored). "The honest answer is",
"Honest caveat:", "genuinely", "the real problem". People use every one of these,
and the linter's measurement found them in this repo's human samples, so the
habit is the tell, not the phrase. Cut the label where it does nothing.

- BAD → "The honest answer is that we underestimated it. It was genuinely hard."
- GOOD → "We underestimated it. It was hard."

**Punctuation poverty** (by eye; not scored). A long document with almost no
parentheses, semicolons or exclamation marks, commas below a person's rate, and a
colon wherever a dash would have gone. One vendor's drafting study counted colons
at 9.6 per 1,000 words in AI drafts against 3.8 in the human originals. Vary the
marks the way a person does; an aside in parentheses is not a tell.

**The closing offer** (by eye; `chatbot_scaffold` catches "let me know if you").
"Want me to…?", "If you'd like, I can…", or a menu of next steps. End on the last
real point, or one question that needs an answer.

### By model family (late 2026)

Knowing which model wrote a draft tells you where to look first. Treat the rates
below as a dated snapshot: tells change between versions of the same model, and
most of them are ordinary English that people also write. The linter scores only
the ones that measured at zero or one hit across 1.5 million words of human text.

| Model | Measured at many times the human rate | Source |
|---|---|---|
| GPT-6 Astra | "the X is not simply" 576x, "matters because" 357x, "rather than relying" 187x, "not simply" 157x; "does not establish" 275x its rate in Claude Opus 5.5; em-dashes at about an eighth of the human rate | Graphite, Sep and Oct 2026 |
| Claude Opus 5 | "rather than merely" 160x, "matters because" 132x, "less like a X and more like" 105x, "looking ahead the" 33x; em-dashes at 12.9 per 1,000 words in one writer's count | Graphite; Bennett, Sep 2026 |
| Claude Opus 5.5 | "this matters" 116x, "why _ matters" 92x; about 2.5 times the bold lead-in bullets of Opus 5 and 35% more three-part lists; two em-dashes in 57,000 words | Graphite, Oct 2026; Bennett |
| Gemini 3.1 Pro | "is not just a X, it is" 153x, "ultimately this" 78x, "furthermore the" 43x, "absolutely essential" 32x, "profound" 25x, "remarkably" 19x | Graphite, Sep 2026 |
| ChatGPT after GPT-5.1 | "goblin" up 175% and "gremlin" up 52% (OpenAI's count against earlier ChatGPT output, not against people) | OpenAI, Apr 2026 |
| Research papers, all models | "rather than" went from 0.134 per 1,000 words in 2019 to 0.993 in 2026 | Zamaraeva et al., arXiv 2610.10092 |

Sources: [Graphite, AI tells](https://graphite.io/five-percent/research/ai-tells);
[Graphite, Opus 5.5 update](https://graphite.io/five-percent/research/ai-tells-opus-5-5-update);
[Bennett](https://www.jimbobbennett.dev/blogs/claude-compare/);
[OpenAI, where the goblins came from](https://openai.com/index/where-the-goblins-came-from/);
[Zamaraeva et al.](https://arxiv.org/abs/2610.10092).

## 3. Diction

The shallowest layer. Fix last. A swap that leaves the sentence vague is not an
improvement. Cut instead.

**Filler verbs/adjectives** (the bulk of AI's excess vocabulary, about 66% verbs,
~18% adjectives in the PubMed study):

- delve → examine; leverage → use; utilize → use; underscore → show; showcase →
  show; facilitate → help; foster → support; harness → use.
- robust, seamless, crucial, pivotal, vital, comprehensive, multifaceted,
  cutting-edge, revolutionary → usually cut; they add no information.
- intricate → complex; realm → area; myriad/plethora → many; elevate → raise.

**Clichés.** "at the end of the day", "when it comes to", "in today's digital
age".

- BAD → "When it comes to performance, at the end of the day it's about latency."
- GOOD → "Performance here means latency."

**Business jargon** (the linter's `jargon` category): corporate buzzwords that
delete cleanly: synergy, leverage, circle back, touch base, move the needle,
low-hanging fruit, value-add, core competency, actionable, best-in-class,
operationalize, paradigm shift, thought leadership, north star, table stakes,
mission-critical, frictionless, empower, supercharge, disruptive.

- Keep a term that does work (a precise domain term a reader needs); cut a word
  you could delete with no loss of meaning. The test is whether the word carries
  information.
- BAD → "We leverage our synergies to operationalize best-in-class, actionable
  solutions."
- GOOD → "We share one data pipeline across both teams, which cut duplicated
  ETL work in half."
- BAD → "This is mission-critical and moves the needle for stakeholders."
- GOOD → "This blocks the launch until it's fixed."

**The "not X, it's Y" template** (also structural; see category 2).

**Weak intensifiers.** "really", "very", "quite", "extremely", "incredibly"
propping up a flabby adjective.

- BAD → "This is a really important and very powerful feature."
- GOOD → delete the intensifier; if the sentence weakens, the adjective was doing
  the work and needs a stronger word, not an amplifier: "This feature ships the
  whole release."

**Gratuitous reformulation.** "In other words", "Simply put", "To put it another
way" followed by a restatement. Often the second version is the only one worth
keeping.

- BAD → "Latency is the time to first byte. In other words, how long users wait."
- GOOD → "Latency is how long users wait for the first byte."

**Hype-verb class.** "revolutionize", "transform", "unlock", "empower",
"supercharge", "elevate". The verb cousins of puffery; cut or replace with the
concrete action.

- BAD → "This unlocks new potential and empowers teams to supercharge delivery."
- GOOD → "This lets two teams share one pipeline, which cut release time in half."

---

## 4. Sourcing

**Vague attribution.** Authority with no source.

- BAD → "Studies suggest that..."; "Experts believe..."; "It is widely known..."
- GOOD → name the source ("the 2024 MLPerf results show...") or cut the claim.

**Redundancy / pleonasm.** A word that pays for nothing.

- BAD → "end result", "close proximity", "new innovation", "past history",
  "completely eliminate".
- GOOD → "result", "proximity", "innovation", "history", "eliminate".

**Tailing significance clause.** An empty "highlighting/underscoring its X"
tacked on.

- BAD → "...reduced latency, highlighting its commitment to performance."
- GOOD → cut the clause, or give a real consequence: "...reduced latency, which
  let us drop two cache layers."

---

## 5. Formatting

**Decorative emoji** in headings or bullets (outside genuinely casual/social
copy) → remove. The `--fix` autofixer strips them automatically in every
register except `creative` and `casual`.

**Ornamental bold.** Bolding for emphasis on phrases that aren't terms → remove.

**Section rules everywhere.** A `---` between every section → keep structure in
the headings, not in horizontal rules.

- BAD → emoji headings, a `---` after each paragraph, bold scattered mid-sentence.
- GOOD → plain headings; rules only where a real topic break needs one.

**Emoji-as-bullet / status-glyph decoration.** ✅ / ❌ / ⚠️ / 🔑 / 🚀 opening
bullets or scattered through a listicle, outside genuinely casual/social copy.

- BAD → "✅ Fast  ✅ Reliable  🚀 Scalable".
- GOOD → plain bullets, or prose. Reserve callout glyphs for documents that
  already use a consistent severity convention.

---

## 6. Register calibration

"Human" depends on genre. Match it; never bolt on a voice the genre rejects. The
universal core (categories 1, 2, 4, 5, 7, 8 minus the register-flexible bits)
holds everywhere.

| Register | Add what the genre wants | The genre's specific AI failure mode |
|---|---|---|
| technical | nothing; stay direct and present-tense | hype, warmth, "you"-selling |
| business | a brief courteous opener/closer | gush, hedging, filler |
| marketing | "you"/"we", contractions, light enthusiasm | **puffery and hype**, fake stats |
| academic | measured hedging, citations, "we"/passive | unsourced "studies show", clichés |
| casual | contractions, "I"/"you", rhetorical questions, fragments | listicle padding, meta-commentary |
| creative | em-dashes, fragments, wide cadence | clichés, pleonasm, lazy puffery |

- BAD (report bolting on casual voice) → "So basically, our infra is super
  solid, which is awesome 🔥"
- GOOD (technical) → "The cluster sustained 50k writes/sec for six hours with no
  failovers."

**Narrator-from-a-distance.** The disembodied lecturer voice that floats above
the scene ("Nobody designed this.", "People tend to…", "Humans are wired to…")
instead of putting the reader in it. A tell in reader-facing genres
(`marketing`, `casual`, `tutorial`), where "you" lands harder than "people."
Conventional and correct in `academic` prose, so the linter
(`narrator_distance`) **mutes it there**.

- BAD → "Nobody sits down and decides to accrue tech debt. People just ship."
- GOOD → "You never decide to take on tech debt; you just ship the Friday
  hotfix and mean to clean it up Monday."

**Over-explaining / audience miscalibration.** Explaining what the reader
already knows. Common when the register is technical but the prose condescends.

- BAD → "As you may know, a database is a system that stores data."
- GOOD → cut it; write to the reader's actual level.

**Parenthetical over-qualification.** Hedging stuffed into parentheses
("(though results may vary)", "(in most cases)", "(generally speaking)").

- BAD → "This halves latency (in most cases, though it depends on the workload)."
- GOOD → state the real condition once: "This halves latency on read-heavy
  workloads; write-heavy ones see less."

**Chatbot politeness / deference.** Assistant sign-offs and apologies bleeding
into a document: "I hope this helps!", "Feel free to reach out", "Of course!",
over-apologizing. A register tell in anything that isn't a chat reply.

- BAD → "I hope this helps! Feel free to reach out with any questions."
- GOOD → cut it; a document doesn't address its reader as a support ticket.

---

## 7. Consistency

One author holds one voice and one set of materials. Drift reads as machine even
when every sentence is clean.

**Terminology drift.** One concept, several names.

- BAD → "the model" → "the LLM" → "the network" → "the system", all for the same
  thing.
- GOOD → pick one term and keep it.

**Dialect drift.** Mixed American/British spelling.

- BAD → "optimize" in one paragraph, "optimise" in the next; "color" and
  "colour".
- GOOD → one dialect throughout (use `--dialect` to catch this).

**Heading-case drift.** Title Case headings mixed with sentence case.

- GOOD → pick one convention and hold it.

**Voice/tense drift.** Findings in present tense, then past, then back.

- GOOD → one tense for findings, one author voice end to end.

---

## 8. Stance & evaluation

The deepest human quality: judgment. A flawless but non-committal survey still
reads as AI. This is what most separates human writing from machine writing.

**Fence-sitting / false balance.** Presenting options as equally valid to avoid
committing.

- BAD → "There are several approaches, each with its own tradeoffs and merits."
- GOOD → "Use FSDP. Pipeline parallelism wins only above 70B parameters, and you
  aren't there."

**Buried verdict.** The recommendation arrives last, hedged.

- BAD → three paragraphs of survey, then "it may be worth considering option B."
- GOOD → lead with the verdict, then justify it.

**Missing mechanism.** A claim with no "why".

- BAD → "Postgres is the better choice here."
- GOOD → "Postgres is the better choice: you keep transactional guarantees and
  mature access-control tooling while partitioning handles write scale."

**Asymmetric tradeoffs stated as symmetric.** Real choices are usually lopsided.

- GOOD → "NoSQL scales further, but you'd rebuild consistency and access control
  by hand — the wrong place to economize for regulated data."

**Naming genuine limits.** Honest stance, not hedging.

- GOOD → "Not load-tested past 50k writes/sec, and this assumes a single region."

---

## 9. Punctuation & mechanics (dashes, repetition, spacing)

Mechanical correctness that the linter checks directly (`dash_style`,
`doubled_word`, `mechanics`) plus the consistency rules around them. These are
universal-core: wrong in every register.

### Dashes: use the right mark, and stay consistent

Three marks, three jobs. Mixing them up is a drift tell. Overusing the em-dash
is the tell readers still name first, even though the newest models have mostly
stopped doing it (see 2c).

- **Hyphen `-`** joins compound modifiers only: *well-known*, *state-of-the-art*,
  *read-only*. It is never a sentence connector.
- **En-dash `–`** is for ranges and spans: *10–20 requests*, *2024–25*,
  *pages 30–34*. Not a pause in a sentence.
- **Em-dash `—`** is what readers still cite first, so outside the `creative`
  register keep it rare: a short piece wants one at most. Replace the rest with a
  comma, period, parentheses, or a colon now and then. *Vary* the mark so you
  don't trade the dash signature for a uniform comma or colon signature. A paired aside becomes an appositive
  (`result — which surprised us — held` → `result, which surprised us, held`); a
  single dash usually wants a period or a colon. Reserve the em-dash for
  `creative`, where wide cadence is the genre's tool. The `--fix` autofixer
  rewrites em-dashes (and `--`, spaced hyphens, non-numeric en-dashes) to commas
  automatically; the rewrite pass then upgrades to a period/colon/parens where
  they read better.

Hard rules:

- **Never use `--` or a spaced hyphen ` - ` as a dash.** That is raw draft
  markup, not typography.
  - BAD → "The migration was risky -- we staged it." / "The plan - in short - worked."
  - GOOD → "The migration was risky, so we staged it." / "The plan worked, in short."
- **Pick one em-dash spacing and hold it.** American style sets it tight
  (`risk—we`); journalistic/British style spaces it (`risk — we`). Either is
  fine; mixing both in one document is a drift tell.
- **Em-dash overuse is the tell readers name first.** Two or more dashed asides
  in a short passage reads as machine cadence even when each is grammatical.
  - BAD → "The result — which surprised us — held up — mostly — under load."
  - GOOD → "The result surprised us. It held up under load, mostly."

### Repetition: three kinds, three fixes

- **Doubled words** ("the the", "to to", "is is") are editing typos. Cut the
  duplicate. (A real "that that" or "had had" is grammatical and stays.)
  - BAD → "We we shipped it." → GOOD → "We shipped it."
- **Phrase repetition.** The same bigram/trigram recurring ("it is important
  to" twice, "in order to" four times). Rephrase or cut; see category 2.
- **Structural repetition.** Consecutive sentences with the same opening
  ("This lets… This means… This is…"). Vary the subject and shape; see category 2.

The one repetition you *keep*: a single term per concept (don't rotate
"the model" / "the LLM" / "the network"). That is terminology consistency
(category 7), not the repetition to fix. Repeating a precise name is correct;
repeating a sentence shape is the tell.

### Spacing & punctuation mechanics

- **No space before** `,` `;` `:` `!` `?`; exactly one space after. ("done ,"
  and "ready ?" are errors.)
- **One terminal mark.** Not "!!", "??", or "?!?". One period or one question
  mark. (Interrobang `?!` is a rare, deliberate exception, casual/creative only.)
- **One sentence-spacing convention** (one space or two) held throughout, not mixed.
- **One quote style.** Don't mix straight (`"`) and curly (`"` `"`) quotes, or
  straight and curly apostrophes, in the same document.
- **One ellipsis style** (`…` or `...`), not both.

---

## 10. Cliché, naming, and inflation

The categories below were added in v0.4.0 from the cited-tell evidence
(JCarterJohnson/vibecoded-design-tells, MIT; oberskills, MIT) and Pangram Labs'
phrase-overuse measurements. They sit between diction and substance: each is a
specific, high-frequency reflex a reader recognizes on sight.

**Cliché metaphor.** The stock figurative phrase reached for instead of the
literal fact. AI defaults to a small set: *foundation*, *landscape*, *journey*,
*double-edged sword*, *tapestry*. The linter flags these as `cliche_metaphor`.

- BAD → "Building on this foundation, we navigate the evolving landscape of our
  data journey, a double-edged sword of opportunity and risk."
- GOOD → "We added partitioning to the existing schema. It cut query time but
  doubled the write path's complexity."

**Name selection.** Invented people skew hard to a few names. AI reaches for
*Emily* and *Sarah* in 63-70% of generated examples and over-uses the *Dr.* title.
A cast that is all Emilys and Doctors reads as synthetic. The linter flags this as
`name_selection`.

- BAD → "Dr. Emily Carter and Dr. Sarah Chen led the study."
- GOOD → use varied, ordinary names, or better, name the real person, or cut
  the example. Never invent a person to add texture (see the anti-hallucination
  protocol).

**Significance inflation.** Empty phrases that assert importance without earning
it: *opens new avenues*, *paves the way*, *cannot be overstated*, *marks a turning
point*. The linter flags these as `significance_inflation`.

- BAD → "This opens new avenues and paves the way for progress whose importance
  cannot be overstated."
- GOOD → name the consequence: "This lets the next team skip the manual ETL step,
  which was the slowest part of onboarding."

**Superlative creep.** Claims that outrun the evidence. *Best*, *most powerful*,
*revolutionary*, *unprecedented* applied to ordinary results. Match the claim to
what you measured.

- BAD → "This is the most powerful, revolutionary approach to caching available."
- GOOD → "This cache cut p99 read latency from 80ms to 30ms on our workload."

**Sycophancy.** Reflexive praise and agreement bleeding into prose: "Great
question!", "You're absolutely right", "Excellent point". One of the top cited
tells, and no word list catches all of it; read for the reflex. The linter flags
the stock openers as part of `chatbot_scaffold`.

- BAD → "Great question! You're absolutely right that caching matters here."
- GOOD → "Caching matters here because reads outnumber writes ten to one."

**Aidiolect phrases.** Multi-word collocations AI over-produces by huge margins.
Pangram Labs measured the overuse rate against a human baseline: *as a poignant*
~49,000x, *as a powerful reminder* ~43,000x, *faced numerous challenges* ~30,000x,
*the complex interplay* ~21,000x, *vibrant tapestry* ~17,000x, *in the
ever-evolving* ~11,000x. Any of these is a near-certain tell. The linter flags
them as `aidiolect`.

- BAD → "In the ever-evolving landscape, the complex interplay of forces is a
  powerful reminder of our vibrant tapestry."
- GOOD → cut every phrase and state the actual point, or delete the sentence.

**Rhetoric calibration.** The governing rule for this whole section: **claim
strength must not exceed evidence strength.** Two-thirds of AI outputs are
rhetorically stronger than the human original they replace; rhetoric intensity
correlates with estimated LLM usage at r=0.904. So the safest default is to
*understate*. If you measured a 40% drop, say 40%, not "dramatic." If you have one
example, don't say "consistently." The linter's significance, superlative, and
aidiolect checks all serve this one rule.

- BAD → "This revolutionary result dramatically transforms how we think about
  latency."
- GOOD → "This cut median latency by a third in our one test; we haven't checked
  it under sustained load."

Two facts to keep in view. Detection from **grammar alone reaches 88.85% F1**, so
structure and cadence matter more than any single word. And RLHF causes roughly
**76.2% diversity loss**, which is *why* models converge on these same few
metaphors, names, and intensifiers: the training that makes a model agreeable also
makes it predictable.

---

## Detector landscape (what we're up against, and the honest limits)

We target the *causes* detectors latch onto, not the detectors themselves. None
is ground truth; all have real false-positive rates.

- **Perplexity-based** (GPTZero core): runs text through a reference language
  model; low perplexity = too predictable = flagged AI. Beaten by genuine
  specificity and the accurate, less-expected word.
- **Burstiness** (GPTZero): variance of per-sentence perplexity/length. AI is
  smooth and monotone. The linter's sentence-length coefficient of variation
  targets this directly, the highest-leverage mechanical signal.
- **Curvature** (DetectGPT, Fast-DetectGPT): AI text sits in negative-curvature
  regions of a model's log-probability surface. Zero-shot, no training, but
  fragile: in the original paper, paraphrasing degraded detection substantially
  (roughly from the ~0.7–0.95 AUROC range toward chance, varying by model and
  domain), and it does not work on code. Treat the exact figure as
  dataset-specific, not a constant.
- **Newer zero-shot / feature detectors**: **Binoculars** (ratio of two models'
  perplexities, called cross-perplexity, strong zero-shot), **Ghostbuster**
  (structured search over model-feature combinations; more robust to
  paraphrase), **DNA-GPT** (divergent n-gram analysis), **GLTR** (token-rank
  visualization, the ancestor of perplexity tools), and **RADAR**
  (adversarially-trained detector). The same causes drive them: low perplexity,
  low burstiness, predictable n-grams, all of which genuine specificity and varied
  rhythm address honestly.
- **Watermarking**: a provider-side bias in the token distribution. Anthropic
  announced one for Claude's output in August 2026, and OpenAI has applied one to
  ChatGPT and Codex output in the EU since December 2026. We never try to strip
  it. Rewriting does weaken statistical watermarks as a side effect; that is not
  our goal and a humanization pass must never optimize for it (SKILL.md,
  principle 9).
- **Trained classifiers** (Originality.ai, Copyleaks, Turnitin): fine-tuned
  transformers plus stylometric and n-gram features. Addressed by the phrase,
  n-gram, and TTR checks. These carry the documented ESL false-positive bias
  most strongly.
- **Stylometry**: sentence/word length, type-token ratio, punctuation profile,
  function-word distribution. Addressed by burstiness, TTR, em-dash/punctuation
  profile, opener-entropy, and uniform-opener checks.
- **Pangram Labs**: a trained classifier whose published work also gives us
  hard frequency data on the *causes*. It measured the em dash at two to five
  times the human rate in the 2024-25 models (the newest models have since
  dropped below the human rate; see 2c) and quantified phrase
  overuse against a human baseline: *as a poignant* ~49,000x, *as a powerful
  reminder* ~43,000x, *faced numerous challenges* ~30,000x, *the complex
  interplay* ~21,000x, *vibrant tapestry* ~17,000x, *in the ever-evolving*
  ~11,000x. These feed the `aidiolect`, `dash_style`, and significance checks
  directly. As with every detector, treat the multipliers as a dated snapshot,
  not a constant.

Our local regex linter does **not** compute perplexity or curvature. It catches
the surface features that *correlate* with what these systems measure. The real
test is a skeptical human read, and we never use the adversarial tricks
(homoglyphs, zero-width characters, meaning-degrading synonym swaps, fabrication)
that the evasion literature describes. Those degrade the writing.

**Detectors have real, biased error rates.** Liang et al. (2023) showed leading
detectors flag non-native-English (ESL) writing as AI far more often than
native-English writing, a documented false-positive bias rather than noise. Accuracy
figures also expire: every number here is a snapshot that drifts as models and
detectors change, exactly as banned-word lists age. Report a score; never treat
one as proof.

## Sources

- GPTZero: perplexity and burstiness explainers and detector docs.
- Mitchell et al., *DetectGPT: Zero-Shot Machine-Generated Text Detection using
  Probability Curvature* (arXiv:2301.11305); Fast-DetectGPT.
- Krishna et al., *Paraphrasing evades detectors of AI-generated text, but
  retrieval is an effective defense* (arXiv:2303.13408).
- Liang et al., *GPT detectors are biased against non-native English writers*
  (arXiv:2304.02819): the ESL false-positive finding.
- Hans et al., *Spotting LLMs With Binoculars: Zero-Shot Detection of
  Machine-Generated Text* (arXiv:2401.12070).
- Verma et al., *Ghostbuster: Detecting Text Ghostwritten by Large Language
  Models* (arXiv:2305.15047).
- Yang et al., *DNA-GPT: Divergent N-Gram Analysis* (arXiv:2305.17359);
  Gehrmann et al., *GLTR* (arXiv:1906.04043); Hu et al., *RADAR*
  (arXiv:2307.03838).
- Kobak et al., *Delving into ChatGPT usage in academic writing through excess
  vocabulary* (arXiv:2406.07016): PubMed abstracts, δ/ratio method, about 280 excess
  style words, ~66% verbs / ~18% adjectives.
- Stylometry + classifier surveys; curated practitioner word lists (plusai.com,
  embryo.com, contentbeta.com) used only as a floor.
