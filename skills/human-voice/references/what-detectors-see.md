# What detectors actually see

Load this when you need to know *why* a fix matters, or when someone asks
whether the skill "beats" a detector. The short version: the thing trained
detectors respond to is not vocabulary, and it is not even "machine-ness". It is
the shape that instruction tuning puts on a model's output.

## The finding that reorders everything

Base language models (the pretrained checkpoints, before any instruction tuning or
RLHF) are classified as **human** by commercial detectors at rates above 96%.
Their instruction-tuned siblings, generating from the same weights on the same
topic, get caught. The generator is equally "AI" in both cases, so whatever the
detector is keying on came from post-training, not from being a language model.

The artifacts named in that work are response-length conventions (an answer that
arrives at the length an assistant answers in), markdown formatting preference
(headings, bulleted lists, bolded runs), the structural conventions of a reply
(frame the topic, cover it in even sections, close by wrapping up), and sycophancy
markers. One more is contextual rather than intrinsic: a passage preceded by
human-written text scores more human than the same passage after a
machine-written prefix.

Word choice is downstream of all of it. This is why a pass that swaps `delve` for
`explore` changes a detector's verdict so little, and why deleting the section
headings from a bulleted answer changes it so much.

Read that finding as a fact about the detectors of 2025, not a law about base
models. A 2026 follow-up trained a probe on base-model output and caught it at an
AUROC of 0.99984 (Alaktif et al., *Technologies*). Once vendors train on
base-model text, the gap closes, and the shape-first edit order stays right for a
different reason: shape is what readers see first.

## The three detector families, and which ones a rewrite moves

| Family | How it decides | Does honest rewriting move it? |
|---|---|---|
| Statistical / zero-shot (DetectGPT, FastDetectGPT, Binoculars, most free web tools) | token-level surprisal and its variance, computed with a proxy model | **Yes, substantially.** These are what "perplexity and burstiness" describes, and rhythm and specificity are the levers. |
| Trained classifiers (Pangram, GPTZero, Originality, Copyleaks, Turnitin, Sapling, Winston) | supervised models; the 2026 versions label text human, AI-assisted or AI-generated and several flag humanizer output by name | **Depends on whose numbers you read.** Vendors report 97-99% on commercial humanizer output. Independent tests of the same products disagree by an order of magnitude (below). |

Two consequences worth stating plainly.

First, the evidence on trained classifiers is a mess, and it is worth saying so
rather than picking the convenient number. Pangram reports catching AI
involvement in 98.83% of humanized output across 13 commercial tools (Pangram 4,
July 2026, vendor figure). An independent study scored Gemini rewrites put
through Undetectable AI with Pangram 3.2 and found fewer than 4% still
detectable (Karr et al., arXiv 2608.11256). Both can be true of different text,
different tools and different model versions. Neither is a promise about yours.

Second, the products move under you. Pangram 4 shipped in July 2026 and its 4.2
model card in December. GPTZero 5.0 launched in November, Originality 5.0 that
month, and Sapling's Delta 1.1 in December. Sapling routes unpinned requests to
the newest model. A calibration is a fact about one model version, so record the
version with it. Pangram's 4.2 model card also lists code, markup and Markdown as
out of scope, so strip a document to prose before you send it.

Anyone promising "undetectable" is testing against one detector on one day, or
using tricks. Which brings us to the tricks.

## Why the tricks lose

The vendor with the best published numbers on humanized text reports the
counterintuitive result directly: **the more fluent a humanizer's output, the
more reliably it is detected.** The tools that evade do it by damaging the text,
and the damage is itself a signature. Tortured synonyms ("counterfeit
consciousness" for "artificial intelligence") read as machine-mangled, because
they are. Unicode substitution is trivially stripped, and homoglyphs or
zero-width joiners in a document are stronger evidence of automated laundering
than the original text ever was. Injected typos are a fingerprint rather than a
disguise: they cluster unlike real ones.

Every one of those is a detectable artifact, and every one makes the writing
worse. That is the whole reason this skill refuses them (principle 3): they fail
on their own terms, before the ethics.

## What this changes about the rewrite

The evidence reorders the edit priority:

1. **Strip the assistant shape first.** If the draft is a chat answer wearing a
   document's clothes (heading every eighty words, a third of its lines bullets,
   bold on every term, a "Key takeaways" close), that shape is the loudest thing in
   it. Reformatting into continuous prose with the conventions of the genre
   moves more than every word swap combined. The linter measures this as
   `assistant_shape`.
2. **Then fix the length distribution, not just its variance.** Human prose
   reaches: it drops four-word sentences and runs forty-word ones. Model prose
   collapses toward the 12-26 word band. Coefficient of variation misses this,
   because one long sentence inflates it while everything else stays uniform. The
   linter measures the tails directly as `sentence_shape`; target at least 12% of
   sentences at eight words or fewer, and under 72% inside the mid band.
3. **Then add real specificity.** Low surprisal is what the statistical family
   measures, and the only honest way to lower predictability is to say something
   a generic model would not have said. That means material: a name, a date, a
   number, a preference, a thing that went wrong. A rewrite cannot invent any of it
   (principle 3), so it has to *source* it. See the author-material intake in
   SKILL.md.
4. **Diction last**, as always.

Measured on this repo's own corpus: against 2023-era caricature, the score is
driven by `filler` (12%) and `meta_commentary` (12%), both word-level categories.
Against prose a current model actually writes, it is driven by `sentence_shape`
(23%), `paragraph_uniformity` (14%), and `burstiness` (13%). All shape. The word
lists catch the text nobody is fooled by anyway.

## Provenance and disclosure

Detection is no longer the only way a reader can learn a model was involved.
Anthropic announced in August 2026 that Claude's output will carry a watermark
built on the SynthID-Text approach, and says light editing probably won't remove
it while a rewrite that replaces every word will. OpenAI has watermarked eligible
ChatGPT and Codex output in the EU since 2 December 2026. The EU AI Act's
Article 50 transparency duties apply from August 2026. Wikipedia's WP:LLM policy
bans LLM-generated article content and names "improve style or flow" as a use
editors may not make.

None of this changes what the skill does, which is to make writing better. It
changes what the skill must never do: try to strip a watermark, delete a
disclosure line, or treat a "human" verdict as permission not to disclose.
Principle 9 in SKILL.md.

## The honest claim

The skill's promise is *reads as written by a competent human*, and against the
statistical and general-classifier families that also means it stops tripping
them. It is not a guarantee of evasion, cannot be, and any version of this tool
that promised one would be lying. Detectors also carry false-positive rates that
land on real people: Liang et al. (2023, *Patterns*) found GPT detectors
systematically misclassify non-native-English writing as machine-generated.
Vendors now report near-zero false positives on that paper's essay set, and the
claim is their own. Run your own calibration on writing you know is human before
you trust any of them. No detector is ground truth, in either direction.

## Sources

Added December 2026 (each checked against the primary page):

- Alaktif et al., *Technologies* 14(11):718, 2026: <https://www.mdpi.com/2227-7080/14/11/718>
- Pangram 4: <https://www.pangram.com/blog/introducing-pangram-4>; Pangram 4.2 model card: <https://www.pangram.com/research/model-card/pangram-4-2>
- Karr et al., arXiv 2608.11256: <https://arxiv.org/abs/2608.11256>
- GPTZero 5.0: <https://gptzero.me/news/introducing-gptzero-5>; Originality 5.0: <https://originality.ai/blog/introducing-originality-5-0-and-max>; Sapling detector API: <https://sapling.ai/docs/api/detector/>
- Anthropic, Claude text watermark: <https://www.anthropic.com/news/claude-text-watermark>; OpenAI, EU text provenance: <https://openai.com/index/eu-text-provenance/>
- Wikipedia:LLM: <https://en.wikipedia.org/wiki/Wikipedia:LLM>

Earlier:

- "Base Models Look Human To AI Detectors": <https://arxiv.org/abs/2605.19516>
- Pangram, "How well does Pangram perform on humanizers?":
  <https://www.pangram.com/blog/humanizers-aug-25>
- Liang et al., "GPT detectors are biased against non-native English writers",
  *Patterns* 4(7), 2023: <https://doi.org/10.1016/j.patter.2023.100779>
<!-- human-voice: ignore filler -->
- Kobak et al., "Delving into LLM-assisted writing in biomedical publications
  through excess vocabulary", *Science Advances*, 2025:
  <https://www.science.org/doi/10.1126/sciadv.adt3813>
