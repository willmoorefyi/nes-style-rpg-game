"""Classic pass tranche D (docs/CLASSIC_SITES_PLAN.md "Classic pass tranche D", CS-L280..299): the shared floor of the
Waterfall Cave, the Sea Shrine and the Mirage Tower, a `ClassicFloor` whose pack props stand where they fit.

`DFloor.put(piece, x, y, w, h)` places a pack prop as layouts/props_ar.py `place` places an AR one (CS-L281): a prop
whose cells are all wall face hangs on it (`on_wall`), a tall floor prop whose upper rows are all wall stands against
the face (`on_wall`), one wholly on floor keeps its upper rows over the floor behind it (`above_rows`); a foot on a
wall, or upper rows half on a wall, stop the build. `stairs_down` here is the north-entered stairway the three
dungeons had on mainline (CS-L286: the top row walked onto and leading down, the bottom row the solid stairwell), so
every arrival entrance next to it keeps its cell.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402

WALLISH = "WF"


class DFloor(ClassicFloor):
    """A floor of tranche D's dungeons (its `pack`: wfc, ssh or mrg)."""

    def put(self, piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
        """One of the pack's props at (x, y), posed by where it stands (the rule of props_ar.place)."""
        g = self.g
        cells = [(x + i, y + j) for j in range(h) for i in range(w)]
        foot, upper = cells[-w:], cells[:-w]
        if all(g[c] in WALLISH for c in cells):
            kw.setdefault("on_wall", True)
        elif any(g[c] in WALLISH for c in foot):
            raise SystemExit(f"{self.id}: prop {piece} at ({x}, {y}) has its foot on a wall")
        elif upper and all(g[c] in WALLISH for c in upper):
            kw.setdefault("on_wall", True)
        elif any(g[c] in WALLISH for c in upper):
            raise SystemExit(f"{self.id}: tall prop {piece} at ({x}, {y}) half on a wall")
        elif upper:
            kw.setdefault("above_rows", h - 1)
        return super().prop(piece, x, y, w, h, **kw)

    def stairs_up(self, x, y, to_map, to_entrance, piece="stair_up"):
        super().stairs_up(x, y, to_map, to_entrance, piece)

    def stairs_down(self, x, y, to_map, to_entrance, piece="stair_down"):
        self.deco(self.art(piece, 2, 2), x, y, walkable_rows=[0])
        self.transitions += [{"x": x + i, "y": y, "targetMap": to_map, "targetEntrance": to_entrance} for i in (0, 1)]
