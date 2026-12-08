#!/usr/bin/env python3
"""The Hundred-Play Pitch Jam entry.

Writes one four-line game pitch to /output/entry.txt (or argv[1]).

The pitch is a fixed, hand-written text. The program checks the bounty
gate itself before writing: exactly four lines (Name, Hook, Core loop,
Why replay), at most 120 words, 1-800 characters, UTF-8, one line each.
Deterministic and offline: no randomness, no clock, no network.
"""

import hashlib
import sys
from pathlib import Path

PITCH = (
    "Name: The Hundredth Seat\n"
    "Hook: You seat guests at a restaurant where every table argues, "
    "and the only way to keep the peace is to sit the right strangers "
    "together.\n"
    "Core loop: Read two guests' quirks, drag them to a table, and "
    "watch their conversation spark or sour before the next pair "
    "arrives.\n"
    "Why replay: Each night seats a new cast with new quirks and "
    "grudges, and the pairings that worked yesterday become the feuds "
    "you must avoid tomorrow."
)

LABELS = ("Name:", "Hook:", "Core loop:", "Why replay:")


def check(text: str) -> None:
    """Raise if the pitch breaks the bounty gate or the on-task guard."""
    lines = text.split("\n")
    if len(lines) != 4:
        raise ValueError(f"expected exactly 4 lines, got {len(lines)}")
    for label, line in zip(LABELS, lines):
        if not line.startswith(label):
            raise ValueError(f"line must start with {label!r}: {line!r}")
        if line != line.strip():
            raise ValueError(f"line has leading/trailing space: {line!r}")
        if not line.strip():
            raise ValueError("line must not be blank")
    if any(ord(ch) < 32 and ch not in ("\n",) for ch in text):
        raise ValueError("control characters are not allowed")
    chars = len(text)
    if not 1 <= chars <= 800:
        raise ValueError(f"expected 1-800 characters, got {chars}")
    words = len(text.split())
    if words > 120:
        raise ValueError(f"expected at most 120 words, got {words}")
    # On-task guard: the replay engine must name what changes run to run
    # (a new cast with new quirks and grudges) and what draws the player
    # back (yesterday's pairings becoming tomorrow's feuds).
    if "quirks" not in text or "feuds" not in text:
        raise ValueError("pitch must name its replay engine (quirks, feuds)")
    replay = lines[3][len("Why replay:"):].strip()
    if "new" not in replay or "tomorrow" not in replay:
        raise ValueError(
            "replay line must name what changes and what draws the player back"
        )
    if "table" not in text:
        raise ValueError("pitch must show the core loop at a table")
    # The hook must be one sentence: exactly one sentence-ending mark
    # (period, exclamation or question mark), at the very end of its line.
    hook = lines[1][len("Hook:"):].strip()
    terminators = sum(hook.count(mark) for mark in ".!?")
    if terminators != 1 or hook[-1] not in ".!?":
        raise ValueError("hook must be exactly one sentence")


def main(argv) -> int:
    check(PITCH)
    out = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    data = PITCH.encode("utf-8")
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise ValueError("read-back mismatch after writing entry")
    print(f"wrote {len(data)} bytes to {out}")
    print(f"sha256 {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
