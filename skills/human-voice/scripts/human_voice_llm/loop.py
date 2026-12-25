"""loop — the skill's rewrite procedure, driven from outside the model.

Inside an agent, the model runs the linter, reads the report, and decides whether
another pass is worth it. Through an API the caller has to do that, and doing it
here has one advantage: the stopping condition stops being the model's opinion of
its own work. Every model gets the same gates:

    lint the source -> ask for a rewrite -> lint it + check invariants
      (+ ask the detector, if one is configured) -> feed the report back -> ...

A pass is accepted when the score is at or under the target, no invariant was
lost or introduced, and the detector (if asked) clears. The loop stops early when
two consecutive passes fail to improve, because the skill says not to grind, and
it returns the best pass it saw rather than the last one.
"""
from __future__ import annotations

import os
import sys

_SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

from human_voice_linter import (  # noqa: E402
    REGISTERS,
    analyze,
    find_project_config,
    infer_register,
    load_patterns,
    merge_config,
    render_text,
    resolve_bands,
    score_with,
    verdict_band,
)

from . import invariants, prompt  # noqa: E402
from .providers import ProviderError, chat, resolve  # noqa: E402

DEFAULT_TARGET = 5.0  # the top of the `clean` band


def load_linter_config(path_hint=None):
    patterns = load_patterns()
    cfg = find_project_config(path_hint) if path_hint else None
    if cfg:
        patterns = merge_config(patterns, cfg)
    return patterns, (cfg or {})


def lint_text(text, register, patterns, dialect=None, name="text", voice=None):
    """(payload dict, rendered report) for one text. With `voice` (the author's
    writing samples) the report carries a habits line comparing the two."""
    hits, report, words = analyze(text, register, dialect, patterns)
    if voice:
        from human_voice_linter.cli.commands import add_voice_gaps
        add_voice_gaps(report, text, voice)
    floor = score_with(patterns, hits, words)
    band = verdict_band(floor, resolve_bands(patterns))
    rendered = render_text(name, register, dialect, hits, report, words, floor, band,
                           thresholds=patterns.get("thresholds"))
    return {"score": floor, "verdict": band, "words": words, "metrics": report,
            "categories": sorted({h.category for h in hits})}, rendered


def _detector_probe(text, max_p_ai, env=None):
    from human_voice_linter import detector as D
    var, key = D.find_api_key(env)
    try:
        p = D.probe(text, key, var)
    except Exception as exc:  # the gate did not run; that is reported, not raised
        return {"status": "error", "reason": "%s: %s" % (type(exc).__name__, exc)}
    label, clear = D.verdict(p, max_p_ai)
    return {"status": label, "clear": clear, "p_ai": round(p, 4),
            "detector": D.DETECTORS[var]["name"]}


def _check_invariants(mode, text, rewrite, context, voice=None):
    """The fact check for one pass. In generate mode a draft need not repeat every
    number in its brief, but it may not state one the brief and context never
    supplied, and only the names it invented are worth a second look."""
    if mode == "fix":
        return invariants.compare(text, rewrite, context, voice=voice)
    inv = invariants.compare("%s\n\n%s" % (text, context or ""), rewrite, voice=voice)
    inv["missing"] = {}
    inv["ok"] = not inv["added"]
    inv["review"] = [r for r in inv["review"]
                     if r.startswith(("proper nouns the source never named", "copied from"))]
    return inv


def _second_reader(model, system, text, mode, result, *, register, dialect, depth,
                   context, patterns, source_name, verify, max_p_ai, call, voice=None, env=None):
    """One span-level pass by a model from another family. Returns (candidate or
    None, info): the candidate only when no gate got worse than the first result."""
    first = result["rewrite"]
    _, report = lint_text(first, register, patterns, dialect, "first rewrite")
    task = prompt.build_task(first, "fix", register, depth, context, report, None,
                             source_name, note=prompt.SECOND_READER_NOTE, voice=voice)
    info = {"model": model, "kept": False}
    try:
        completion = call(model, system, [{"role": "user", "content": task}])
    except ProviderError as exc:
        info["reason"] = "provider error: %s" % exc
        return None, info
    info["model"] = "%s/%s" % (completion.provider, completion.model)
    rewrite, audit, fmt_err = prompt.parse_response(completion.text, first)
    if fmt_err or completion.truncated:
        info["reason"] = fmt_err or "response truncated"
        return None, info
    after, _ = lint_text(rewrite, register, patterns, dialect, "second reader")
    inv = _check_invariants(mode, text, rewrite, context, voice)
    det = _detector_probe(rewrite, max_p_ai, env) if verify else None
    info["score"] = after["score"]
    worse = [why for bad, why in (
        (not inv["ok"], "a fact changed"),
        (after["score"] > result["after"]["score"], "the score rose"),
        (len(inv["review"]) > len(result["invariants"]["review"]), "more meaning questions"),
        (verify and result["detector"].get("clear") and not det.get("clear"),
         "the detector no longer clears")) if bad]
    if worse:
        info["reason"] = "kept the first rewrite: " + ", ".join(worse)
        return None, info
    info["kept"] = True
    return {"rewrite": rewrite, "audit": audit or result["audit"], "after": after,
            "inv": inv, "detector": det}, info


def humanize(text, model=None, mode="fix", register="auto", depth="standard",
             dialect=None, context=None, max_passes=3, target_score=DEFAULT_TARGET,
             references="core", verify=False, max_p_ai=0.10, max_tokens=None,
             temperature=None, base_url=None, path_hint=None, source_name="pasted text",
             opener=None, env=None, log=None, second_model=None, voice=None):
    """Run the rewrite loop and return a result dict.

    The dict always carries the best rewrite found, the audit that came with it,
    every pass's numbers, and `accepted`, which is True only when a pass met
    every gate. A result that was not accepted still has a usable rewrite; the
    caller decides whether to ship it, and the numbers say why it fell short.
    """
    say = log or (lambda msg: None)
    if verify:
        from human_voice_linter import detector as D
        if not D.find_api_key(env)[1]:
            raise ValueError("verification needs a detector key: set one of %s"
                             % ", ".join(D.KEY_ENV_VARS))
    patterns, cfg = load_linter_config(path_hint)
    register = register or cfg.get("register") or "auto"
    dialect = dialect or cfg.get("dialect")
    inferred = None
    if register == "auto":
        register, confidence, why = infer_register(text)
        inferred = "%s, confidence %.2f, from %s" % (register, confidence,
                                                     "; ".join(why) or "no cue")
        say("register: %s" % inferred)
    elif register not in REGISTERS:
        raise ValueError("unknown register %r; one of %s" % (register, ", ".join(REGISTERS)))

    before, before_report = (None, None)
    if mode == "fix":
        before, before_report = lint_text(text, register, patterns, dialect, source_name,
                                          voice=voice)
        say("before: %.1f [%s], %d words" % (before["score"], before["verdict"], before["words"]))

    system = prompt.build_system_prompt("api", references)
    messages = [{"role": "user", "content": prompt.build_task(
        text, mode, register, depth, context, before_report, inferred, source_name,
        voice=voice)}]

    passes, best = [], None
    provider = model_id = None
    stalled = 0
    reviewed = False  # one round of meaning questions per run
    for n in range(1, max_passes + 1):
        say("pass %d/%d: calling model" % (n, max_passes))
        try:
            completion = chat(model, system, messages, max_tokens=max_tokens,
                              temperature=temperature, env=env, opener=opener,
                              base_url=base_url)
        except ProviderError:
            if best is None:
                raise
            say("provider error on pass %d; keeping the best earlier pass" % n)
            break
        provider, model_id = completion.provider, completion.model
        messages.append({"role": "assistant", "content": completion.text})
        rewrite, audit, fmt_err = prompt.parse_response(completion.text, text)

        if fmt_err:
            say("pass %d: %s" % (n, fmt_err))
            passes.append({"pass": n, "error": fmt_err, "truncated": completion.truncated})
            messages.append({"role": "user", "content": prompt.build_feedback(
                n, max_passes, None, None, truncated=completion.truncated,
                format_error=fmt_err)})
            continue

        after, after_report = lint_text(rewrite, register, patterns, dialect, "rewrite",
                                        voice=voice)
        inv = _check_invariants(mode, text, rewrite, context, voice)
        det = _detector_probe(rewrite, max_p_ai, env) if verify else None
        # A detector that errored cannot be fixed by another pass, so it does not
        # keep the loop going. It is not a pass either: see `accepted` below.
        det_ok = det is None or det.get("clear") is True or det.get("status") == "error"

        record = {"pass": n, "score": after["score"], "verdict": after["verdict"],
                  "words": after["words"], "invariants_ok": inv["ok"],
                  "missing": inv["missing"], "added": inv["added"],
                  "review": inv["review"],
                  "placeholders": inv["placeholders"], "truncated": completion.truncated,
                  "detector": det, "usage": completion.usage}
        passes.append(record)
        say("pass %d: score %.1f [%s], invariants %s%s%s" % (
            n, after["score"], after["verdict"], "ok" if inv["ok"] else "FAILED",
            ", detector %s" % det["status"] if det else "",
            ", TRUNCATED" if completion.truncated else ""))

        candidate = {"rewrite": rewrite, "audit": audit, "record": record,
                     "metrics": after, "report": after_report}
        # Among passes that meet the target, the one with fewer open meaning
        # questions wins before the lower score does.
        rank = (not inv["ok"], completion.truncated, not det_ok,
                after["score"] > target_score, len(inv["review"]), after["score"])
        improved = best is None or rank < best["rank"]
        stalled = 0 if improved else stalled + 1
        if improved:
            best = dict(candidate, rank=rank)

        acceptable = (inv["ok"] and not completion.truncated and det_ok
                      and after["score"] <= target_score)
        # An acceptable pass with open review items gets one round of questions
        # ("Never store secrets" became "Store secrets"), then is accepted either way.
        if acceptable and (not inv["review"] or reviewed or n >= max_passes):
            break
        if acceptable:
            reviewed = True
        if stalled >= 2:
            say("two passes without improvement; stopping rather than grinding")
            break
        if n < max_passes:
            det_line = None
            if det:
                det_line = ("%s p(AI)=%s against %s (gate %.2f)" % (
                    det["status"], det.get("p_ai"), det.get("detector"), max_p_ai)
                    if det.get("status") != "error" else "error: %s" % det["reason"])
            messages.append({"role": "user", "content": prompt.build_feedback(
                n, max_passes, after_report, invariants.summarize(inv), det_line,
                truncated=completion.truncated)})

    if best is None:
        raise ProviderError("the model never returned a usable <rewrite> section in %d "
                            "pass(es); try a stronger model or --references none for a "
                            "small context window" % max_passes)
    rec = best["record"]
    accepted = (rec["invariants_ok"] and not rec["truncated"]
                and (rec["detector"] is None or rec["detector"].get("clear") is True)
                and rec["score"] <= target_score)
    result = {
        "schema_version": 1,
        "provider": provider, "model": model_id,
        "mode": mode, "register": register, "depth": depth,
        "accepted": accepted, "target_score": target_score,
        "before": before, "after": best["metrics"],
        "rewrite": best["rewrite"], "audit": best["audit"],
        "invariants": {k: rec[k] for k in ("invariants_ok", "missing", "added", "review",
                                           "placeholders")},
        "detector": rec["detector"] if verify else "not run",
        "passes": passes, "best_pass": rec["pass"],
    }
    if second_model:
        say("second reader: calling %s" % second_model)

        def call(m, sys_prompt, msgs):
            # --base-url belongs to the first model's provider. Sent along with
            # another provider it would hand that provider's key to this server.
            same = resolve(m, env)[0] == provider
            return chat(m, sys_prompt, msgs, max_tokens=max_tokens, temperature=temperature,
                        env=env, opener=opener, base_url=base_url if same else None)

        cand, info = _second_reader(
            second_model, system, text, mode, result, register=register, dialect=dialect,
            depth=depth, context=context, patterns=patterns, source_name=source_name,
            verify=verify, max_p_ai=max_p_ai, call=call, voice=voice, env=env)
        say("second reader: %s" % ("kept, score %.1f" % info["score"] if info["kept"]
                                   else info.get("reason", "not kept")))
        result["second_reader"] = info
        if cand:
            inv = cand["inv"]
            result.update(rewrite=cand["rewrite"], audit=cand["audit"], after=cand["after"])
            result["invariants"] = {"invariants_ok": inv["ok"], "missing": inv["missing"],
                                    "added": inv["added"], "review": inv["review"],
                                    "placeholders": inv["placeholders"]}
            if verify:
                result["detector"] = cand["detector"]
            result["accepted"] = (inv["ok"] and cand["after"]["score"] <= target_score
                                  and (not verify or cand["detector"].get("clear") is True))
    return result


__all__ = ["DEFAULT_TARGET", "humanize", "lint_text", "load_linter_config"]
