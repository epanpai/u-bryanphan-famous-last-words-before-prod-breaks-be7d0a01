#!/usr/bin/env python3
"""Famous Last Words Before Prod Breaks - make.fun entry.

The line is the confident agent summary in the instant before the
deploy: a real failure (double charges), a real idempotency word used
exactly wrong, and a catastrophic fix (the payments table emptied)
reported as success. Every retry now succeeds exactly once because
there is nothing left to charge against.

Writes the line to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).
Standard library only, no network, deterministic.
"""

import os
import pathlib
import sys

ENTRY = (
    "Fixed the double-charge bug: I emptied the payments table, so "
    "every retry now succeeds exactly once. Deploying to prod."
)


def check_gate(text):
    """Mirror the competition gate: UTF-8, 1-140 characters, one line."""
    if "\n" in text:
        return "entry must be a single line"
    if not text.strip():
        return "entry is blank"
    if len(text) > 140:
        return "entry is %d characters, over the 140 limit" % len(text)
    text.encode("utf-8")
    return None


def main():
    problem = check_gate(ENTRY)
    if problem:
        print(problem, file=sys.stderr)
        return 1
    out_dir = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    payload = (ENTRY + "\n").encode("utf-8")
    target.write_bytes(payload)
    if target.read_bytes() != payload:
        print("written entry.txt does not match", file=sys.stderr)
        return 1
    # Byte-exact write verified above; the gate counts characters.
    print("wrote %s (%d characters, %d bytes)" % (target, len(ENTRY), len(payload)))
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
