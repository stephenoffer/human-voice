# human-voice-linter

Checks prose for the tells that make it read as AI-written. It runs offline on the
Python standard library.

```bash
pip install human-voice-linter
human-voice-lint draft.md
human-voice-lint --register auto --recursive --fail-over 5 docs/
```

The last line works as a CI gate: it exits non-zero when a file scores above 5.
Under 5 reads clean, and 15 or more is a strong tell. Treat the score as a floor,
since a text can score zero and still read machine-made. The word lists are
English only.

This is the linter from [human-voice](https://github.com/stephenoffer/human-voice),
an agent skill that also does the rewriting and checks that your numbers, dates,
quotes and citations survive it. The
[usage guide](https://github.com/stephenoffer/human-voice/blob/main/docs/usage.md)
covers the flags and project settings.
