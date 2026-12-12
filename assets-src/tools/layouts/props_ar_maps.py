"""AR-P2: where the AR dungeon props stand, per map: (prop id, x, y) of the prop's top-left cell (layouts/props_ar.py
`place`). common.Room.write dresses every map listed here, so the region scripts stay as they are. The cells were
picked off the paths: wall props on two-row wall faces, tall props with their upper rows on the wall face behind them,
floor props in open floor, none next to an NPC, chest, stair, door, transition, inspect cell or patch, none on a hazard
or bridge, and none cutting the floor in two. Lit props get their flame ambient.

Classic pass T0 (CS-L202): the table is split one file per dungeon, `props_ar_dress/<dungeon>.py` (each its own
`DRESS`), merged here in file order; a map id in two files stops the build. A tranche converting a dungeon edits only
its own file (or moves the rows into its scripts, as the Ice Cavern did, and deletes the file).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

DIR = Path(__file__).resolve().with_name("props_ar_dress")


def _load() -> dict[str, list[tuple[str, int, int]]]:
    out: dict[str, list[tuple[str, int, int]]] = {}
    for f in sorted(DIR.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"props_ar_dress_{f.stem}", f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for mid, rows in mod.DRESS.items():
            if mid in out:
                raise SystemExit(f"props_ar_maps: {mid} is dressed in two files ({f.name} and another)")
            out[mid] = rows
    return out


DRESS: dict[str, list[tuple[str, int, int]]] = _load()
