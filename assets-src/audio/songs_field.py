"""The note notation and the scales every songs_*.py module shares.  (The dungeon song that was here is
songs_legacy_depths.py; the live `dungeon` is songs_depths.py.)

Duration reminder for the note strings:  1 = whole (4 beats), 2 = half, 4 = quarter (1 beat),
8 = eighth, 16 = sixteenth, "4." dotted, "8t" triplet.
"""
from __future__ import annotations

MAJOR = (0, 2, 4, 5, 7, 9, 11)
NAT_MINOR = (0, 2, 3, 5, 7, 8, 10)
PHRYGIAN = (0, 1, 3, 5, 7, 8, 10)
DORIAN = (0, 2, 3, 5, 7, 9, 10)


def mode(root: int, steps) -> tuple:
    return tuple(sorted((root + s) % 12 for s in steps))
