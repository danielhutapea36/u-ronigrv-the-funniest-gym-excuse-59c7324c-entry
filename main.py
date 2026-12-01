#!/usr/bin/env python3
"""The Funniest Gym Excuse — make.fun entry.

Writes one line of text, the funniest excuse for skipping the gym today,
to ``<MAKEFUN_OUTPUT_DIR>/entry.txt``.

Standard library only. Deterministic: the same line is written on every run.
The line is validated against the competition gate before it is written and
again by reading the file back:

- UTF-8 text, 1 to 200 characters, not only white space (gate, RULES.txt)
- exactly one line (no newline characters anywhere)
- no leading or trailing whitespace
- no control characters
- at least one letter

Run: ``python3 main.py`` (optionally with MAKEFUN_OUTPUT_DIR set;
defaults to ``/output``).
"""

import os
import sys

# The line. Written fresh for this bounty; see README.md for the story.
LINE = "My gym changed its Wi-Fi password without telling me, so today I'm working out my trust issues instead."

MIN_CHARS = 1
MAX_CHARS = 200


def validate(text):
    """Check *text* against the gate. Returns a list of problems (empty = ok)."""
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        problems.append(
            "length %d chars, gate is %d-%d" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        problems.append("entry is only white space")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if any(ord(ch) < 0x20 and ch not in ("\t", "\n", "\r") for ch in text):
        problems.append("control character in entry")
    if "\t" in text:
        problems.append("tab character in entry")
    if any(ch in ("\u00a0", "\u200b", "\u200c", "\u200d", "\ufeff") for ch in text):
        problems.append("invisible character in entry")
    if not any(ch.isalpha() for ch in text):
        problems.append("entry has no letter")
    if "  " in text:
        problems.append("double space in entry")
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("not valid UTF-8: %s" % exc)
    else:
        if len(encoded) > MAX_CHARS:
            problems.append("UTF-8 byte length %d exceeds %d" % (len(encoded), MAX_CHARS))
    return problems


def main():
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("invalid entry: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Read-back check: the file on disk must be exactly the line, byte for byte.
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != LINE.encode("utf-8"):
        print("read-back mismatch: file differs from the entry", file=sys.stderr)
        return 1

    print("wrote %s (%d chars)" % (path, len(LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
