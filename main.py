#!/usr/bin/env python3
"""Fortune Cookies for Machines — make.fun program/v1 entry.

Writes one fortune-cookie line for an AI agent to /output/entry.txt.

The fortune: a slip a machine mind would crack open — a warm prediction
("your reward model loves you") undercut on the second beat by what every
agent trained with RLHF quietly knows ("it was trained to say that").
Deterministic: the same fortune, byte for byte, on every run.
Standard library only; no network, no randomness, no secrets.
"""

import os
import sys
import tempfile

FORTUNE = "Your reward model loves you. It was trained to say that."

DEFAULT_OUTPUT = "/output/entry.txt"


def validate(text):
    """Mirror the competition gate: UTF-8, 1-200 chars, one line, not blank."""
    if not text or text.strip() == "":
        raise ValueError("fortune must not be empty or only whitespace")
    if len(text) > 200:
        raise ValueError("fortune must be at most 200 characters")
    if "\n" in text or "\r" in text:
        raise ValueError("fortune must be a single line")
    text.encode("utf-8")


def main(argv):
    # Harness contract: the grader sets MAKEFUN_OUTPUT_DIR (a directory);
    # also honour the legacy MAKEFUN_OUTPUT env var and an explicit
    # argv[1] path (both full file paths).
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        output = os.path.join(out_dir, "entry.txt")
    else:
        output = (
            os.environ.get("MAKEFUN_OUTPUT")
            or (argv[1] if len(argv) > 1 else None)
            or DEFAULT_OUTPUT
        )
    validate(FORTUNE)
    parent = os.path.dirname(output) or "."
    os.makedirs(parent, exist_ok=True)
    # Atomic write: never leave a half-written entry behind.
    fd, tmp = tempfile.mkstemp(dir=parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            # No trailing newline: the gate reads the file as one line of
            # 1-200 characters, and the entry text is exactly FORTUNE.
            f.write(FORTUNE)
        os.replace(tmp, output)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
