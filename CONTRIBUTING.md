# Contributing to human-voice

Thanks for helping improve the skill. It has two halves: the **methodology**
(`skills/human-voice/SKILL.md`, `references/ai-tells.md`, `STYLE-GUIDE.md`,
`examples/`) and the **linter**, the `scripts/human_voice_linter/` package with
`scripts/ai_prose_patterns.json`, run via the `scripts/detect_ai_prose.py` entry
point. Both are pure-stdlib Python 3.8+, so no `pip install` is needed to run them.

The linter package is split into small modules: `defaults` (the single source of
truth for thresholds/weights/bands), `checks` (every `check_*`), `analyze` (the
orchestrator), `score`, `report`, `autofix`, `config`, `schema` (config
validation), `directives` (inline ignore comments), `cli`, and `api`.
`detect_ai_prose.py` is a thin shim that re-exports the package.

The **model-agnostic layer** sits beside the linter in `scripts/human_voice_llm/`:
`providers` (one `chat()` call, every provider, four wire formats), `prompt`
(compiles SKILL.md for a model with no tools), `invariants` (the fact-preservation
diff), `loop` (lint, rewrite, check, feed back), `cli` (`humanize.py`) and
`mcp_server`. Also stdlib-only. `install.py` at the repo root knows where each
coding agent loads skills from.

To add a provider that speaks OpenAI chat completions, add one entry to
`PROVIDERS` in `providers.py` with its base URL, key variable and a default model,
then add a resolution test in `tests/test_llm.py`. A provider with its own wire
format needs a body builder and a parser beside the four that exist, plus a
`Recorder` branch in the tests. No test may touch the network.

Keep `SKILL.md` frontmatter inside the [Agent Skills spec](https://agentskills.io/specification):
`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
Agent-specific fields go under `metadata`. The portability test fails otherwise.

## Run the tests

```bash
make test          # stress suite (500+ checks) + the provider/MCP/installer unit tests
make eval-check    # fail if eval metrics drift from the committed golden JSON
make eval          # regenerate the golden metrics after an intentional change
make quality       # dev-only: ruff + mypy + pytest (needs `pip install ruff mypy pytest`)
```

CI runs the stress suite on Python 3.8–3.13 plus a single-version `quality` job
(ruff/mypy/pytest) and the eval regression gate (`.github/workflows/test.yml`).
The runtime stays pure stdlib; ruff/mypy/pytest are dev-only (the `dev` extra in
`pyproject.toml`). A PR must keep all of it green.

If you change patterns or a check and the eval metrics move intentionally, run
`make eval` to regenerate `eval/results.json` / `eval/ablation_results.json` and
review the diff. That committed change is what `make eval-check` gates against.

## Adding or editing tells (word lists)

Edit `scripts/ai_prose_patterns.json`. The linter reads all word/phrase lists,
thresholds, category weights, and verdict bands from it.

- Add a lexical entry as `"phrase": "suggested fix"` (or `"phrase": null` to mean
  "usually cut"). The forward-compatible object form `{"suggestion": "..."}` is
  also accepted.
- Lexical lists are a **floor, not proof**, so prefer high-signal phrases over
  broad words that fire on legitimate prose. If a word has a common innocent sense
  (e.g. `harness`, `vital`), add a `context_exceptions` phrase rather than the
  bare word, or leave it out.
- Every new entry should come with a stress-test case: a positive (it fires) and,
  where false positives are plausible, a negative (it stays quiet). Add both to
  `tests/stress_test.py`.
- Rotate stale tells. Banned-word lists age; bump `version`/`updated` in the
  patterns file when you do.

## Adding a new linter check

Checks live in `scripts/human_voice_linter/checks/`, one class per tell, grouped
by what they measure (`syntax.py`, `rhythm.py`, `punctuation.py` and so on). The
module docstring of `checks/__init__.py` says which file owns what.

1. Subclass a base from `core/check.py`. `Check` is the general case: set
   `category` and implement `run(doc, ctx)`. Read the text from `doc` (the
   `Document` holds the code-stripped source, the metric prose, the sentences and
   a line map for each), write metrics to `ctx.report`, and emit findings with
   `ctx.emit(self.hit(line, text, suggestion))`. Use `self.span_hit` for exact
   columns when you matched against `doc.code_stripped`. If the tell is a rate,
   `DensityCheck` (one document-level finding) or `RateCheck` (a finding per
   instance, once the construction is a habit) already does the gating.
2. Add its category to `DEFAULTS["category_weights"]` in `config/defaults.py`
   **and** to `category_weights` in the patterns file (a stress-test drift guard
   fails if they disagree). Add any threshold to `DEFAULTS["thresholds"]` too and
   read it with `ctx.threshold("key")`, which applies register multipliers.
3. Add an instance to `DEFAULT_CHECKS` in `checks/__init__.py`. The tuple is the
   run order, and the order is part of the output: new checks go where they will
   not reorder existing hits, which is usually the end of their group.
4. Mute it by register in `register_mutes`/`muted_checks` if it doesn't apply
   everywhere (e.g. passive voice in academic prose).
5. Add positive and negative tests. Confirm `examples/after.md` still scores
   `clean`. New checks must not over-flag good human prose.

## Docs and charts

The README charts and the score table in `docs/examples.md` are generated. After a
change to the linter, the eval results or an example pair, run
`python3 docs/assets/make_visuals.py` and commit the output. CI runs it with
`--check` and fails when anything is stale. The pages in `docs/` go through the
same prose gate as the README (`make dogfood`), so they have to score clean.

## Project config

Projects can drop a `.humanvoicerc` (JSON) at their root to set a default
`register`/`dialect`, override `thresholds`/`category_weights`/`score_bands`, and
add `protected_terms` (product names and required jargon that must never be
flagged). See the README.

## Versioning

`.claude-plugin/plugin.json` is the **canonical** version. When you bump it,
update the matching `version` in `.claude-plugin/marketplace.json`,
`scripts/ai_prose_patterns.json`, `gemini-extension.json`, the root `plugin.json`, the `metadata.version`
in `SKILL.md`, and `SERVER_INFO` in `human_voice_llm/mcp_server.py`. Drift guards
in the stress suite and `tests/test_llm.py` fail if any disagree. Add a `CHANGELOG.md` entry.

Pushing a `v<version>` tag runs `.github/workflows/release.yml`, which checks the
tag against that version, runs the tests and publishes `human-voice-linter` to PyPI.

## Verify install

Before release, confirm both install paths work end to end:

```bash
# from the repo
python3 skills/human-voice/scripts/detect_ai_prose.py skills/human-voice/examples/after.md
# marketplace (in Claude Code)
/plugin marketplace add stephenoffer/human-voice
/plugin install human-voice@human-voice
```

`marketplace.json` uses `"source": "./"`, so the repo root is the plugin root.

## Scope

The linter and word lists are English-only today (the dialect map covers
American/British). Non-English support would namespace the pattern lists by
language; contributions welcome.
