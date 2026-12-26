<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <img alt="human-voice: writing that reads like a person wrote it, every fact intact" src="docs/assets/logo-light.svg" width="640">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/stephenoffer/human-voice/actions/workflows/test.yml"><img alt="tests" src="https://github.com/stephenoffer/human-voice/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-blue">
  <img alt="zero dependencies" src="https://img.shields.io/badge/dependencies-0-brightgreen">
  <img alt="any model" src="https://img.shields.io/badge/models-any%20major%20provider-4F46E5">
  <img alt="MIT license" src="https://img.shields.io/badge/license-MIT-green">
</p>

AI writing quit saying "delve" a while ago. You can still tell. Nearly every
sentence runs the same length. The document comes back shaped like a chat
answer, with a heading every eighty words and a recap at the end.

**human-voice** rewrites for the tells that survive a good model, then checks
that no number, date, quote or citation went missing. It runs in Claude Code,
Codex, Cursor and six other agents, or against any model's API.

<!-- human-voice: ignore-start -->

<table>
<tr>
<th width="50%" align="left">Before &nbsp;·&nbsp; <code>105.0 strong-tell</code></th>
<th width="50%" align="left">After &nbsp;·&nbsp; <code>0.0 clean</code></th>
</tr>
<tr>
<td valign="top">
<p><b>Unlock the Power of Effortless Team Collaboration</b></p>
<p>In today's fast-paced digital landscape, teams need a robust, seamless, and scalable solution that empowers them to work smarter, not harder. Our cutting-edge platform stands as a testament to innovation, delivering a comprehensive suite of best-in-class tools designed to move the needle for every stakeholder.</p>
<p>Furthermore, studies suggest that teams using collaborative software are significantly more productive. […] It's not just a tool — it's a complete solution. 🚀</p>
</td>
<td valign="top">
<p><b>Your team's work, in one place</b></p>
<p>The brief is sitting in somebody's email, the files are buried in a chat thread from last week, and the one person who knows which version is current is on holiday. That isn't a discipline problem, it's a handful of apps that can't see each other.</p>
<p>So put it all on one board instead: tasks, files, and the conversation about them, right where everyone is already looking. […] Try it on one project. If people stop asking each other where things are, keep it.</p>
</td>
</tr>
</table>
<!-- human-voice: ignore-end -->

A landing page a model drafted, scored by the linter. Under 5 reads clean; 15 or
more is a strong tell. 164 words became 145. The line about studies went
because no study stood behind it.

## The facts come through

A rewrite isn't accepted until every number, date, quote, link, code span and
citation from your draft is still in it, unchanged. If a "not" or a "may"
disappears, the sentence gets flagged for a second look.

Most humanizers skip this. An [October 2026 audit](https://arxiv.org/abs/2611.00359)
of eleven commercial ones found every one changing or dropping a checkable fact
in 35-65% of the documents that had one. Turning "March 3" into "March 4" makes a
document worse, whatever a detector thinks of it.

## The tells a word list misses

Any word list catches that landing page. The harder case is five paragraphs on
running one-on-ones with no filler and not one em-dash. Every lexical check
passes them. The rhythm gives them away.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/rhythm-dark.svg">
    <img alt="Sentence lengths of the full example before and after. Before, every sentence falls between 9 and 29 words and 73% sit in the 12 to 26 word band. After, lengths run from 6 to 41 words and only 31% stay in that band." src="docs/assets/rhythm-light.svg" width="100%">
  </picture>
</p>

Before the rewrite, 73% of the sentences sat between 12 and 26 words. Afterwards
31% do. The average barely moved, from 19.1 words to 19.3, because the long
sentences got longer while the middle emptied out.
[The pair, with notes](skills/human-voice/examples/modern-ai-notes.md).

Shape goes deeper than sentences. A model drafting a design doc fills every
heading in its outline, which is how a rate-limiter draft ended up with nine
headings covering two ideas. The structure pass took it from 547 words to 304.
Three promises nobody had planned yet stayed in, flagged for an owner, because a
claim that appears in only one place never gets deleted without asking you.
[Section map and claim diff](skills/human-voice/examples/architecture-notes.md).

Coding agents get a register of their own. The handoff leads with what actually
ran, with the evidence for every "done" sitting beside it. In a
[2026 study](https://arxiv.org/abs/2606.09863) of agents on the AppWorld
benchmark, 75.8% of the failed runs that reported a status reported success.

Eleven pairs across genres, each scored live: [docs/examples.md](docs/examples.md).

## Install

In Claude Code:

```
/plugin marketplace add stephenoffer/human-voice
/plugin install human-voice@human-voice
```

With the [skills CLI](https://www.skills.sh/stephenoffer/human-voice), for most agents:

```bash
npx skills add stephenoffer/human-voice
```

Or run the installer, which also covers Aider:

```bash
git clone https://github.com/stephenoffer/human-voice.git && cd human-voice
python3 install.py
```

Then point it at a draft, or just ask your agent to humanize something:

```
/human-voice docs/launch-post.md
```

You get the rewrite plus an audit of what changed and what it couldn't verify.
It stays on for the rest of the session.

Without an agent, `humanize.py` runs the same procedure against any model's API:

```bash
export ANTHROPIC_API_KEY=...   # or OpenAI, Gemini, Bedrock, Mistral, xAI, a local Ollama...
python3 skills/human-voice/scripts/humanize.py draft.md -o draft.human.md
```

That sends your draft to the provider you pick, and to an AI detector only if you
ask for one with `--verify`.

The linter also works as a CI gate, with no model and no network. In a checkout:

```bash
python3 skills/human-voice/scripts/detect_ai_prose.py --register auto --recursive --fail-over 5 docs/
```

Or `pip install human-voice-linter` and call it as `human-voice-lint`.

[Getting started](docs/getting-started.md) walks through all three routes,
including a GitHub Actions workflow that annotates pull requests. MCP clients,
chat apps and all seventeen providers are in [docs/install.md](docs/install.md).

## How it works

Edits go in a fixed order. Shape comes first: the headings, the bullets, the
bold, the recap. Then substance, meaning what the document says and whether it
commits to anything. Syntax and rhythm follow, with word choice last, because
swapping "leverage" for "use" barely moves anything.
[Why that order](docs/evidence.md).

It writes to the genre. A technical report stays professional while a landing
page talks to "you". Eleven registers share a core of tells that get fixed in
all of them.

Point it at GPTZero, Pangram, Originality, Sapling or Winston and it keeps rewriting
until the text clears or stops improving. Calibrate the detector on writing you
know is human first, since some misfire on careful non-native writers.

The linter underneath has 71 checks and no dependencies. Treat its score as a
floor: a text can score zero and still read machine-made.
[How it compares with other tools](docs/comparison.md).

## What it won't do

No Unicode homoglyphs, zero-width characters, planted typos or synonym swaps
that bend the meaning. No invented facts or faked quotes. Those tricks get past
some detectors by making the text worse. Disclosure lines and provenance
watermarks stay where they are.

## Evidence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.svg">
    <img alt="Evaluation results. Current-model drafts flagged by the linter: 18 of 20 before, 0 of 20 after. Documents flagged by an independent AI classifier: 7 of 19 before, 0 of 19 after. Mean score 17.3 before, 1.3 after. Non-native writers wrongly flagged: 0 of 10." src="docs/assets/results-light.svg" width="100%">
  </picture>
</p>

The chart comes straight from the committed eval output. CI scores the corpus
again and fails if the linter's numbers drift. The classifiers run by hand, on
local open models with nothing sent anywhere, so their counts are from the last
saved run. The corpus is small and one person wrote all of it. Try the tool on
your own text before you trust it. [Caveats in full](docs/evidence.md).

Docs: [getting started](docs/getting-started.md) ·
[examples](docs/examples.md) · [install](docs/install.md) ·
[usage](docs/usage.md) · [evidence](docs/evidence.md) ·
[comparison](docs/comparison.md) · [the rules](skills/human-voice/SKILL.md) ·
[the eval](eval/EVAL.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).
`make test` runs the suite, which CI runs on Python 3.8 through 3.13.

Tells are weighted by how often readers cite them as AI, following
[vibecoded-design-tells](https://github.com/JCarterJohnson/vibecoded-design-tells)
and [oberskills](https://github.com/ryanthedev/oberskills) (both MIT) and the
~90k-post study behind them. human-voice is MIT licensed; see [LICENSE](LICENSE).
