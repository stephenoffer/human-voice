# Structural craft: writing human from the first draft

The linter catches surface tells. What it can't do is teach the choices that keep
those tells from appearing. Load this file for `generate` mode, and again on a
rewrite once the cheap tells are gone. The reason to bother is that structure
gives a text away by itself: classifiers shown only grammar and discourse
features, with the vocabulary withheld, still separate human from AI text at
about 88% F1.

## Five choices worth making on purpose

1. **Let sentence length swing.** Generated prose keeps nearly every sentence in
   the same middling range, so count a paragraph's words. If the counts are all
   within about four of each other, that evenness is what the reader hears.
   Follow a sentence that took its time with one that doesn't.
2. **Load some paragraphs and leave others light.** One paragraph might carry the
   version numbers, the dates and the error text. The next can make a single
   point. When every paragraph holds the same amount, the page reads as generated
   even if no sentence in it does.
3. **Break the expected order.** A model tends to lay out the situation, raise a
   problem, solve it and then reflect, whatever the subject. Open with the part
   you would tell a colleague first. Return to an earlier point when it matters
   again, and don't feel obliged to settle every question you raise. (See
   [`discourse-and-structure.md`](discourse-and-structure.md) for why discourse
   shape is the single largest detection signal.)
4. **Change how formal you sound partway through.** People loosen up for a line
   and then tighten again, even in a design doc. A voice that never moves sounds
   put on. Confidence should move too, along with how much you actually know: a
   plain statement of a small result persuades more than a large claim, and large
   claims are what readers now expect from a model.
5. **Pick one reader and one real case.** "Error 1062 on the nightly import"
   beats "data integrity issues". Dull particulars work better than drama,
   because nobody makes them up. The best evidence of a human author is a detail
   that no model could have guessed.

Don't run all five on every piece. A draft that does all of this in every
paragraph has a new template, and a reader hears it. Pick the two or three the
piece needs. sepia, another de-AI skill, caps itself at three to
five moves per piece for the same reason, and a 2026 study of research
introductions found that what set the human ones apart was how freely they varied
their moves, not which moves they used (arXiv 2610.01353).

## Tells the linter only partly sees (fix these by hand)

- **Passives that dodge.** "It was felt that the timeline slipped" leaves out who
  felt it and who let it slip. Where the actor is known and matters, put them in
  the sentence. Where nobody cares, as in "the logs are rotated nightly", the
  passive is right. The linter flags the common dodge phrases as
  `cowardly_passive`; the rest take judgment.
- **Matched clauses.** "The update speeds up search, simplifies billing, and
  strengthens security" gives three unrelated changes the same grammar and the
  same weight. Models do this far more often than people. Let one item have its own
  sentence: "Search is about twice as fast now. Billing lost two screens, which
  support had been asking for since spring."
- **A level mood.** Generated text stays calm or faintly pleased from start to
  finish. A person who fought with something for a week sounds like it, and a
  joke or a flat "this was a mistake" belongs in the draft if it's true. No word
  list can measure cheerfulness that never lets up.
- **No sign of a second thought.** People interrupt themselves in brackets, come
  back to a point, or change their mind halfway down the page. A model's first
  draft arrives with all of that sanded off. Saying plainly which part you aren't
  sure of reads as more human than hedging every line.
- **Explaining what the reader knows.** Models define common terms and supply
  background that wasn't requested. Decide who is reading, then leave out what
  that person already knows, even if some other reader might not.
- **Throat-clearing openers.** "In terms of…", "When it comes to…", "At the end
  of the day…" Start the sentence at its subject instead. (Flagged at low weight
  in `soft_filler`/`transitions`, common in careful and non-native writing, so
  the linter treats them as a whisper, not a verdict.)

## The second dialect (what's left after the first cleanup)

Strip the obvious slop and a subtler, equally-machine register takes its place.
A sophisticated reader catches it instantly. Hunt these four down on the rewrite
pass; the first two the linter now flags, the last two are yours to catch.

- **The ", and" splice rhythm.** Joining two independent clauses with a comma +
  *and* (or *but*/*so*), sentence after sentence, builds a uniform compound
  cadence: "We shipped on Tuesday, and latency jumped. We raised the limit, and
  it held." A few are fine. Banning them outright just makes a *different*
  uniform signature (principle 2). The fix is variety: split some into separate
  sentences, restructure others, keep one or two where the rhythm wants them.
  (The linter does **not** flag this, because humans and ESL writers use ", and"
  heavily and legitimately, so it is judgment rather than a check.)
- **Stacked "[noun] is [noun]" copulas.** Flat definitional sentences in a row:
  "Security is the constraint. The size was wrong. The keys were correct." One is
  fine; a run reads as a glossary. Break it with a verb that does work: "Security
  is the one thing you can't retrofit" → "Security shapes the schema from the
  first table you draw."
- **Reflexive triads, including noun-phrase ones.** "Encryption at rest,
  row-level access control, and audit logging." The linter's `rule_of_three` now
  catches noun-phrase triads too, but only flags a document with **two or more**
  (a single enumeration is legitimate). Either way, break the reflex: two items,
  four, or fold them into a clause.
- **"[inanimate thing] lives/sits in [place]."** "A project living in five
  tools", "the logic lives in the controller." Figurative life loaned to an
  inanimate noun. The linter flags the common shapes under `false_agency`; the
  fix is to say what literally happens ("you track one project across five
  tools").

The meta-rule: removing a tell is not the same as adding a voice. After every
cleanup pass, ask whether you traded the slop signature for a tidier one.

## Verbs and names (mostly for `creative`)

- **Adverbs doing the verb's job.** If a verb needs "quickly" or "carefully" to
  make sense, there is usually a better verb: someone who "ran quickly" sprinted,
  and someone who "read carefully" studied. In reports the adverb is often hiding a
  figure, so "greatly reduces load" should say by how much, or just "reduces
  load".
- **Stock names.** Emily and Sarah turn up in 63–70% of AI articles, and
  characters collect a "Dr." they don't need. Choose a name the character's
  parents would have chosen, given where, when and how they lived. Once the
  character has been introduced, call them what their friends would. The linter
  flags repeated stock names as `name_selection` (active only in
  creative/casual).

## The read-aloud test

Your ear finds an even rhythm sooner than your eye does, so read the draft out
loud. A steady beat means the sentence lengths need to swing more. If you sound
equally sure of everything, the tone never moved. Then look for one detail that
only someone who was there could have supplied. If there isn't one, the draft
isn't specific yet. Start with whichever of these failed first.

---

Sources: several of the ideas and the reported figures above come from the
structural-detection and counterfactual-rhetoric literature as summarized in [`ryanthedev/oberskills`](https://github.com/ryanthedev/oberskills)
(MIT) and the cited-tell study in
[`JCarterJohnson/vibecoded-design-tells`](https://github.com/JCarterJohnson/vibecoded-design-tells)
(MIT). See [`cited-vs-matched.md`](cited-vs-matched.md) for how these weight the
linter.
