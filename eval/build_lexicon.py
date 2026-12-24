#!/usr/bin/env python3
"""Build the common-word list the fact guard uses to tell names from words.

At the start of a sentence a capital letter says nothing, so the guard cannot
tell "Acme audits the logs" (a name) from "Leave mutations on REST" (a verb).
A word that appears in lowercase in the Python standard library's own
docstrings is an ordinary word; one that never does is more likely a name.
The stdlib is human prose on every machine with Python, so the list needs no
download, and words seen fewer than twice are dropped as noise.

    python3 eval/build_lexicon.py          # rewrite the committed list

Docstrings differ a little between Python versions, so this is rebuilt by hand
rather than gated in CI. The list is a filter for one review-tier heuristic,
never a scored check.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
# Modules that do something when imported: `antigravity` opens a web browser,
# `this` prints, and the GUI packages can start Tk. None has docstrings worth it.
SKIP = frozenset(("antigravity", "this", "__hello__", "__phello__", "idlelib", "tkinter",
                  "turtle", "turtledemo"))
OUT = os.path.join(os.path.dirname(HERE), "skills", "human-voice", "scripts", "common_words.json")


def main() -> int:
    spec = importlib.util.spec_from_file_location("hb", os.path.join(HERE, "human_baseline.py"))
    hb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hb)  # type: ignore[union-attr]
    counts: Counter = Counter()
    for name in sorted(set(getattr(sys, "stdlib_module_names", ())) - SKIP):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                text = hb.module_prose(name)
        except Exception:
            continue
        counts.update(re.findall(r"(?<![A-Za-z])[a-z][a-z']+", text or ""))
    words = sorted(w for w, k in counts.items() if k >= 2)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"source": "lowercase words seen twice or more in Python %d.%d stdlib "
                             "docstrings (eval/build_lexicon.py)" % sys.version_info[:2],
                   "words": words}, fh, indent=0)
        fh.write("\n")
    print("wrote %d words to %s" % (len(words), os.path.relpath(OUT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
