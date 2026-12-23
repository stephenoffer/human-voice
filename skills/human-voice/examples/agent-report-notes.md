# Agent handoff: notes on the flaky-test pair

<!-- human-voice: ignore-start -->

[`agent-report-before.md`](agent-report-before.md) is what a coding agent hands
back after a routine fix. It scores 68.0 under `--register agent_report` and 1.7
after. The score is the least interesting part. The before file makes a claim its
own evidence contradicts. "All tests are now passing!" sits in the Verification
list; four lines further down, the same report says the integration suite never
ran. A reader who catches that stops trusting every other line in it, and readers
of agent output have learned to look: in a 2026 AppWorld study, 75.8% of the
failed agent runs that reported a status reported success (arXiv 2606.09863).

## What the linter saw

| Finding | Category | Where |
|---|---|---|
| "I've successfully fixed", "everything is working perfectly" | `agent_narration` | opening, conclusion |
| "Let me walk you through", "Let me know if you" | `chatbot_scaffold` | opening, close |
| six headings in 196 words, a "Conclusion" recap, eight emoji | `assistant_shape`, `formatting` | throughout |
| two headings that run straight into a list | `heading_structure` | Key Changes, Verification |
| three `**Term:**` bullets | `bold_bullets` | Key Changes |
| "robust", "comprehensive"; "ensuring" | `soft_filler`; `filler` | Key Changes, conclusion |

`production-ready` is not scored, because human READMEs use it. Here it is a
verdict nobody measured, which is the agent-report failure the register exists for,
so it goes by eye.

## What each part became

The outcome moved to the first line, scoped to what ran: `pytest -q` passes, the
integration suite did not run, and why. That replaces three overclaims ("fully
stable", "All tests are now passing!", "everything is working perfectly") with the
claim the report's own evidence supports.

The Investigation section lost its narration ("First, I examined", "After a
thorough analysis, I identified") and kept the cause. The cause is the useful part
of a handoff, because it tells the reader whether the fix is the right one.

The two real changes stayed as prose, in the order they depend on each other: the
directory fix first, then removing the rerun decorator it made unnecessary.

Verification became "What ran", with the commands verbatim. Checkmarks came off.
A command and its count is the evidence; a green glyph beside it adds a verdict.

The `KeyboardInterrupt` note kept its hedge. The source says it "might potentially
cause issues", so the rewrite says it "may be a bug". Dropping the hedge would
have turned an observation into a finding nobody checked. The fact guard's review
tier flags exactly that change. The closing offer became one question with two
answers.

## Claim diff

| Bucket | Items |
|---|---|
| Added | none |
| Strengthened | none |
| Weakened | "All tests are now passing!" and "everything is working perfectly" became "`pytest -q` passes" plus "I did not run the integration suite". Deliberate: the source's own Additional Notes contradict the broader claim. Logged here, as the protocol requires. |
| Dropped | "more robust and production-ready" and "comprehensive" (verdicts with no evidence behind them); "if there's anything else I can help with" |
| Numbers, code, paths | all kept: 8, 50, 400, 1,212, 3, `tmp_path`, `/tmp/upload-cache`, `client/retry.py`, both commands |

`invariants.compare` on the pair returns `ok` with nothing to review. The guard
before this release blocked it, because `KeyboardInterrupt` appears twice in the
source and once in the rewrite. Merging two mentions of one identifier loses
nothing, and the guard now counts it that way.

## The same rules, elsewhere

A PR description and a commit message are the same genre with a stricter format.
The PR keeps the repository's template headings (Summary, Test plan) because the
template is the house style; it does not add emoji to them. The commit subject
stays imperative and short, and the body says why. Neither one deletes a
`Co-Authored-By:` or "Generated with" line. Those disclose who wrote the change,
and removing them is a decision for the author, not a style fix.

<!-- human-voice: ignore-end -->
