# Reading the tools

What the linter's output means and how far to trust a detector. Moved here
verbatim from SKILL.md's Workflow section; the commands and stop rules stay
there.

## Register inference

`--register auto` infers the register from the content and prints its reasoning;
it is right on about 82% of this repo's labeled corpus against 19% for the old
always-technical default, and when unsure it falls back to `technical` (the
strictest profile) rather than guessing something permissive. **Prefer your own
judgment over it**: you have the whole document and the user's intent, it has
keyword cues. Use it as a second opinion, and pass `--register` explicitly when
you disagree, which always wins.

## The metrics lines

Read the metrics lines, not just the score: `short_sentence_ratio`,
`mid_band_ratio`, `burstiness CoV`, `headings_per_1k`, `bullet_line_ratio`, and
the `syntax:` line (cleft count, `,VERBing` tail count, copula per 1k) are the
numbers the self-critique targets. Two lines are **diagnostics, never targets**.
The `voice:` line reports contractions per 1,000 words: a marketing page at zero
reads stiff and is worth fixing, but the same measurement scored as a tell flags
careful non-native writers, which is the bias this skill exists to argue against.
The `style:` line reports a Burrows's Delta against a committed human
function-word profile, and it is **read in the inverted direction**: a *low*
delta is the suspicious one, because a model writes near the centroid of the
human population while an individual writer departs from it. Below the human
minimum the linter says so, but that minimum comes from essays, emails and
posts: 89% of 110 human READMEs measured in December 2026 also fall below it,
so on documentation the flag says little. Anything inside the range says nothing, and the
value is far more useful across a pair than on one document, so use
`--baseline`, which prints the movement and which way it went. Full
measurements: [`references/competitive-landscape.md`](competitive-landscape.md). `specifics_per_100` is a diagnostic, not a
tell: when it is near zero the draft contains nothing a reader could check, so the
author-material intake is mandatory rather than optional, because cutting tells
from a document with no material in it just yields clean generic prose. Quote the before/after score in the
audit (`--baseline` prints the delta directly).

With `--voice FILE` (the author's own writing samples), a `habits:` line lists
the countable habits where the text falls outside the samples' range: words per
sentence, commas, contractions, questions, first person, letters per word. Fix the
gaps that matter for the piece. It is not a score of how much the text sounds like
the author; nothing measured here could be one (competitive-landscape.md,
section 12).

## Calibrating a detector

**Calibrate before you believe a detector.** Any classifier you point this at
should be checked against text you know a person wrote, first. One of the
open detectors in this repo's own panel labels **34 of 34** hand-written human
files as AI, at p(AI)=1.000. A detector like that will "flag" your rewrite
forever and it is telling you nothing, so its verdict has to be discarded rather
than chased. `eval/detector_local.py` does this automatically (see
`MAX_HUMAN_FPR`) and prints which detectors it excluded and why; do the same by
hand for a commercial API before you treat its verdict as a target. Record the
detector's model version with the calibration and redo it when the version
changes: Pangram, GPTZero, Originality and Sapling all shipped new models in
the second half of 2026, and an unpinned API call gets the new one silently.
A verdict of "AI-assisted" or "mixed" on a rewrite of a machine draft is an
accurate description, not a failure to fix (principle 9). The gate still counts
GPTZero's `mixed` share as AI, so report that result rather than grinding at it.
