"""detector — call an external AI detector, so the rewrite can be *verified*.

The linter is a floor and says so everywhere. It computes no perplexity, runs no
model, and a document can score 0.0 on it and still be flagged by a trained
classifier. That gap is the reason this module exists: the only way to know
whether a rewrite actually clears a detector is to ask that detector.

Nothing here runs unless the user sets an API key. There is no default endpoint,
no telemetry, and no network call on the offline path. The skill's verification
gate (SKILL.md, Workflow step 9) drives this: rewrite, probe, and do not call the
job done while the detector still flags the text.

REQUEST SHAPES ARE UNVERIFIED AGAINST LIVE APIS. They come from each vendor's
published documentation, not from a call made in this repo. A stale shape surfaces
as a clear error naming the field that was missing, and the fix is one entry in
DETECTORS. Treat the first run against a new provider as a smoke test.

Detector verdicts are evidence, not truth, in either direction. Liang et al.
(2023, Patterns) found GPT detectors systematically misclassify non-native-English
writing as machine-generated, so a "human" verdict does not certify authorship and
an "AI" verdict does not refute it. Use the gate to catch a rewrite that did not go
far enough; never use it to tune prose into nonsense that happens to score well
(see references/what-detectors-see.md on why that loses anyway).
"""
from __future__ import annotations

import json as _json
import os
import time


def _sapling_body(text):
    """Sapling routes an unpinned request to its newest model and rescoring
    changes with it ("Specifying a `version` turns this routing off", per its API
    docs, Dec 2026). A calibration is a fact about one model, so pin it with
    SAPLING_MODEL_VERSION (e.g. 20261210) once you have calibrated."""
    body = {"text": text}
    version = os.environ.get("SAPLING_MODEL_VERSION")
    if version:
        body["version"] = version
    return body


def _pangram_body(text):
    """Pangram's model card lists code, markup and Markdown as out of scope, so
    only the prose goes. The model is named explicitly, as its docs ask."""
    from .core.document import Document
    return {"text": Document(text).metric_prose, "model": "pangram-4"}


# Each entry: how to build the POST, and where p(AI) lives in the response.
DETECTORS: dict = {
    "GPTZERO_API_KEY": {
        "name": "GPTZero",
        "url": "https://api.gptzero.me/v2/predict/text",
        "headers": lambda key: {"x-api-key": key, "Content-Type": "application/json"},
        "body": lambda text: {"document": text},
        # Current docs (docs.gptzero.me, Dec 2026): class_probabilities with
        # human/ai/mixed keys in [0,1]. The older completely_generated_prob is
        # read if a response still carries it. "mixed" means part of the document
        # reads as AI, so it counts toward p(AI): 0.05 ai with 0.90 mixed is not clear.
        "path": ("documents", 0, "class_probabilities", "ai"),
        "also_paths": (("documents", 0, "class_probabilities", "mixed"),),
        "fallback_paths": (("documents", 0, "completely_generated_prob"),),
    },
    "ORIGINALITY_API_KEY": {
        "name": "Originality.ai",
        "url": "https://api.originality.ai/api/v1/scan/ai",
        "headers": lambda key: {"X-OAI-API-KEY": key, "Content-Type": "application/json"},
        "body": lambda text: {"content": text},
        "path": ("score", "ai"),
    },
    "SAPLING_API_KEY": {
        "name": "Sapling",
        "url": "https://api.sapling.ai/api/v1/aidetect",
        "headers": lambda key: {"Content-Type": "application/json"},
        "body": _sapling_body,
        "path": ("score",),
        "key_in_body": True,
    },
    "WINSTON_API_KEY": {
        "name": "Winston AI",
        "url": "https://api.gowinston.ai/v2/ai-content-detection",
        "headers": lambda key: {"Authorization": "Bearer " + key,
                                "Content-Type": "application/json"},
        "body": lambda text: {"text": text},
        # Winston reports a 0-100 "human score"; normalized in probe().
        "path": ("score",),
        "human_scale_100": True,
    },
    "PANGRAM_API_KEY": {
        "name": "Pangram",
        "url": "https://text.external-api.pangram.com/task",
        "headers": lambda key: {"x-api-key": key, "Content-Type": "application/json"},
        "body": _pangram_body,
        # Asynchronous (docs.pangram.com, Dec 2026): POST returns a task_id, then
        # GET /task/{id} until stage is STAGE_SUCCESS. fraction_ai is the share of
        # the text classified AI-generated; AI-assisted is reported separately.
        "path": ("fraction_ai",),
        "poll": {"id": ("task_id",), "url": "https://text.external-api.pangram.com/task/%s",
                 "stage": ("stage",), "done": "STAGE_SUCCESS", "failed": "STAGE_FAILED"},
    },
}
# Generic alias so a provider this table does not know can still be pointed at
# GPTZero-compatible request shape.
DETECTORS["AI_DETECTOR_API_KEY"] = DETECTORS["GPTZERO_API_KEY"]

KEY_ENV_VARS = tuple(DETECTORS)

# Default gate: a document is treated as clearing the detector below this p(AI).
# Deliberately strict, because the cost of a false "clear" is the user shipping
# text they believed was verified.
DEFAULT_MAX_P_AI = 0.10


class DetectorUnavailable(RuntimeError):
    """No API key configured, so no detector can be called."""


def find_api_key(env=None):
    """(env_var, key) for the first configured detector, or (None, None)."""
    env = os.environ if env is None else env
    for var in KEY_ENV_VARS:
        val = env.get(var)
        if val:
            return var, val
    return None, None


def dig(payload, path):
    """Walk a mixed dict/list path, raising KeyError naming the failing step."""
    node = payload
    for step in path:
        try:
            node = node[step]
        except (KeyError, IndexError, TypeError):
            raise KeyError("detector response has no %r (found %s); the request "
                           "shape in DETECTORS is probably stale"
                           % (step, type(node).__name__)) from None
    return node


def _request(url, data, headers, timeout, opener):
    """POST when `data` is given, GET otherwise; decoded JSON either way."""
    if opener is not None:
        return opener(url, data, headers, timeout)
    import urllib.request
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return _json.load(resp)


def _await_task(spec, first, headers, timeout, opener, interval):
    """Poll an asynchronous detector until its task finishes or `timeout` passes."""
    poll = spec["poll"]
    task_id = dig(first, poll["id"])
    deadline = time.monotonic() + timeout
    payload = first
    while True:
        stage = payload.get("stage") if isinstance(payload, dict) else None
        if stage == poll["done"]:
            return payload
        if stage == poll["failed"]:
            raise ValueError("detector task %s failed" % task_id)
        if time.monotonic() > deadline:
            raise TimeoutError("detector task %s did not finish in %ss" % (task_id, timeout))
        time.sleep(interval)
        payload = _request(poll["url"] % task_id, None, headers, timeout, opener)


def probe(text, api_key=None, key_var=None, timeout=30, opener=None, poll_interval=1.0):
    """Return p(AI) in [0,1] for `text` from the configured external detector.

    `opener` is an injection point for tests: any callable taking (url, data,
    headers, timeout) and returning the decoded JSON. Standard library only on the
    real path, so the zero-dependency promise holds.
    """
    if key_var is None or api_key is None:
        found_var, found_key = find_api_key()
        key_var = key_var or found_var
        api_key = api_key or found_key
    if not api_key:
        raise DetectorUnavailable(
            "no detector API key set. Set one of %s to enable verification."
            % ", ".join(KEY_ENV_VARS))
    spec = DETECTORS.get(key_var)
    if spec is None:
        raise ValueError("no request shape registered for %s" % key_var)

    body = spec["body"](text)
    if spec.get("key_in_body"):
        body = dict(body, key=api_key)
    headers = spec["headers"](api_key)
    data = _json.dumps(body).encode("utf-8")

    payload = _request(spec["url"], data, headers, timeout, opener)
    if spec.get("poll"):
        payload = _await_task(spec, payload, headers, timeout, opener, poll_interval)

    try:
        raw = float(dig(payload, spec["path"]))
        for path in spec.get("also_paths", ()):
            try:
                raw = min(1.0, raw + float(dig(payload, path)))
            except KeyError:
                continue
    except KeyError:
        for path in spec.get("fallback_paths", ()):
            try:
                raw = dig(payload, path)
                break
            except KeyError:
                continue
        else:
            raise
    value = float(raw)
    if spec.get("human_scale_100"):
        # A 0-100 "how human is this" score inverts into p(AI).
        value = 1.0 - (value / 100.0)
    if not 0.0 <= value <= 1.0:
        raise ValueError("detector returned %r, which is not a probability" % value)
    return value


def verdict(p_ai, max_p_ai=DEFAULT_MAX_P_AI):
    """('clear'|'flagged', bool) for a probability against the gate threshold."""
    clear = p_ai < max_p_ai
    return ("clear" if clear else "flagged"), clear


__all__ = [
    "DETECTORS",
    "KEY_ENV_VARS",
    "DEFAULT_MAX_P_AI",
    "DetectorUnavailable",
    "find_api_key",
    "dig",
    "probe",
    "verdict",
]
