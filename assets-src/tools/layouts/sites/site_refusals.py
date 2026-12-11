"""Refusals (CS-L172, rule 38): a blocking hazard says why it blocks.

`refuse(f, rects, text, unless)` adds a `MapData.refusals` entry to the SiteFloor `f`. Walking into a blocked cell of
`rects` (inclusive x0, y0, x1, y1) says `text` once per press, until the flag `unless` is held
(src/systems/fieldRefusals.ts). Only the text: the cells block by their own terrain. `SiteFloor.write_floor` writes
`f.refusals` into the source.
"""
from __future__ import annotations


def refuse(f, rects: list[tuple[int, int, int, int]], text: list[str], unless: str | None = None) -> None:
    f.__dict__.setdefault("refusals", []).append(
        {"rects": [list(r) for r in rects], "text": list(text), **({"unlessFlag": unless} if unless else {})})
