"""files — replacing a document on disk without losing anything about it."""
from __future__ import annotations

import os
import stat


def uses_crlf(raw: bytes) -> bool:
    return b"\r\n" in raw


def replace_text(path: str, text: str, crlf: bool = False) -> None:
    """Write `text` to `path` atomically, through a temp file beside it.

    A symlink is followed, so the link survives and its target changes, and an
    existing file keeps its permissions. Raises OSError, leaving `path` as it was.
    """
    real = os.path.realpath(path)
    try:
        mode = stat.S_IMODE(os.stat(real).st_mode)
    except FileNotFoundError:
        mode = None
    tmp = "%s.hv-%d.tmp" % (real, os.getpid())
    # Created with the final mode, so a private draft is never briefly readable.
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666 if mode is None else mode)
    try:
        with open(fd, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as fh:
            fh.write(text)
        if mode is not None:
            os.chmod(tmp, mode)
        os.replace(tmp, real)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


__all__ = ["uses_crlf", "replace_text"]
