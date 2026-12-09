#!/usr/bin/env python3
"""Write the Friday 5 PM hotfix commit line to the entry file.

The program holds one commit subject line and writes it, on its own,
to the path the harness expects (``$MAKEFUN_OUTPUT`` when set, otherwise
``/output/entry.txt``). Before writing it checks the line is a single
non-blank line of 1-100 characters, then reads the file back and confirms
the bytes on disk are exactly the line it meant to write.
"""

import os
import sys
from pathlib import Path

# The commit subject, drafted short first and sharpened in a later edit.
COMMIT_LINE = "hotfix: revert 5pm deploy that logged out every user; auth restored, weekend uncancelled"

MIN_CHARS = 1
MAX_CHARS = 100
DEFAULT_TARGET = "/output/entry.txt"


def pick_target() -> Path:
    """Return the output path, honouring the harness override if set."""
    override = os.environ.get("MAKEFUN_OUTPUT", "").strip()
    return Path(override) if override else Path(DEFAULT_TARGET)


def check_line(line: str) -> None:
    """Reject anything that could not be a valid one-line commit subject."""
    if not line or not line.strip():
        raise ValueError("commit line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("commit line must be exactly one line")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"commit line is {len(line)} chars, must be {MIN_CHARS}-{MAX_CHARS}"
        )


def emit_line(line: str, target: Path) -> Path:
    """Write *line* plus a trailing newline, then verify the round trip."""
    check_line(line)
    target.parent.mkdir(parents=True, exist_ok=True)
    # No trailing newline: the entry file must be exactly the line itself.
    payload = line.encode("utf-8")
    target.write_bytes(payload)
    if target.read_bytes() != payload:
        raise RuntimeError(f"round-trip mismatch writing {target}")
    return target


def main() -> int:
    try:
        target = emit_line(COMMIT_LINE, pick_target())
    except (ValueError, RuntimeError, OSError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {len(COMMIT_LINE)} chars to {target}")
    print(COMMIT_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
