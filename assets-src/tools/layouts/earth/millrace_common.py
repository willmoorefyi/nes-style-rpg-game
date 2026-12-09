"""Nerrick's Millrace (cs28): the lock chamber its three floors share (design sheet ~/temp/ff-game/cs3/design/site_28.md
section 3; M2 toggles, M6 patches, D-CS16).

A chamber is a stone basin under its upstream wall, with a ledge on each side behind an iron rail. Its flag toggles
the water: for a base-LOW chamber (A, B) the flag FLOODS it, for a base-HIGH one (C, D) the flag DRAINS it.

| | LOW (drained) | HIGH (flooded) |
|---|---|---|
| the basin and its culverts | a dry bed (`_`), walked into by the slipway | water (`≈`, blocked, it shimmers) |
| the pontoon | grounded on the bed (a lying prop, blocking) | afloat at ledge level (floor under its art) |
| the lock gate / capstan / gauge | shut / DRAIN / float LOW | open, pouring / FLOOD / float HIGH |

The base state is drawn in the map; the flag's state is a set of patches (the basin and culverts, the pontoon, the
gate, the capstan, the gauge), each patch's own objects drawn whole below (L15). The lever is the capstan's foot.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from cs_ert_common import WALL, cs3, deco_at

N = 28
FLOOD_ON = ["Chains rattle. The lock gate swings open and the race pours in.",
            "The basin fills, and the pontoon lifts off the silt."]
DRAIN_ON = ["The gate shuts with a boom. Down in the basin a sluice gurgles, and the water drains away.",
            "The pontoon settles on the silt."]


@dataclass
class Lock:
    """One chamber: its flag, the bed rect (inclusive), the pontoon row and span (an even width, 2x1 pieces), the
    culvert cells, the gate's top-left on the upstream face (2x2), the capstan's and the gauge's top cells (1x2 each,
    standing on a ledge), and whether the base state is HIGH."""
    name: str
    bed: tuple[int, int, int, int]
    pontoon: tuple[int, int, int]                     # (y, x0, x1)
    gate: tuple[int, int]
    capstan: tuple[int, int]
    gauge: tuple[int, int]
    base_high: bool = False
    culverts: list[tuple[int, int]] = field(default_factory=list)
    keep_dry: list[tuple[int, int]] = field(default_factory=list)   # bed cells that are never water (a gated head)

    @property
    def flag(self) -> str:
        return f"CS{N}_LOCK_{self.name}"

    def cells(self) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
        """The water cells (bed and culverts, no pontoon) and the pontoon cells."""
        x0, y0, x1, y1 = self.bed
        py, px0, px1 = self.pontoon
        pont = [(x, py) for x in range(px0, px1 + 1)]
        wet = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if (x, y) not in pont and (x, y) not in self.keep_dry]
        return wet + list(self.culverts), pont


def _pontoons(py: int, px0: int, px1: int, afloat: bool) -> list[dict]:
    piece = "pontoon_afloat" if afloat else "pontoon_grounded"
    return [deco_at(piece, x, py, 2, 1, **({"block": False} if afloat else {"behind_rows": 0})) for x in range(px0, px1, 2)]


def build_lock(f, k: Lock) -> None:
    """Draw a chamber's base state and add its flag's patches and its lever."""
    g = f.g
    wet, pont = k.cells()
    py, px0, px1 = k.pontoon
    for x, y in wet:
        g.set(x, y, "≈" if k.base_high else "_")
    for x, y in pont:
        g.set(x, y, "-" if k.base_high else "_")          # afloat: ledge-level boards (no prop may stand on a bridge)
    for x, y in k.keep_dry:
        g.set(x, y, "-")
    base_afloat = k.base_high
    for o in _pontoons(py, px0, px1, base_afloat):
        f.objects.append(o)
    flag = k.flag
    f.patch(f"cs28_{k.name.lower()}_water", flag, wet, ground="_" if k.base_high else "≈")
    if base_afloat:
        f.patch(f"cs28_{k.name.lower()}_pontoon", flag, pont, ground="_", terrain=WALL, objects=_pontoons(py, px0, px1, False))
    else:
        f.patch(f"cs28_{k.name.lower()}_pontoon", flag, pont, ground="-", objects=_pontoons(py, px0, px1, True))
    gx, gy = k.gate
    open_, shut = deco_at("lock_gate_open_a", gx, gy, 2, 2, on_wall=True), deco_at("lock_gate_shut", gx, gy, 2, 2, on_wall=True)
    f.objects.append(open_ if k.base_high else shut)
    f.patch(f"cs28_{k.name.lower()}_gate", flag, [(gx + i, gy + j) for i in (0, 1) for j in (0, 1)], ground="F",
            objects=[shut if k.base_high else open_])
    for piece, (x, y), low, high in (("capstan", k.capstan, "capstan_drain", "capstan_flood"),
                                     ("gauge", k.gauge, "gauge_low", "gauge_high")):
        f.deco(cs3(high if k.base_high else low, 1, 2), x, y, behind_rows=0)
        f.patch(f"cs28_{k.name.lower()}_{piece}", flag, [(x, y), (x, y + 1)], terrain=WALL,
                objects=[deco_at(low if k.base_high else high, x, y, 1, 2, behind_rows=0)])
    cx, cy = k.capstan
    now, other = ("FLOOD", "DRAIN") if k.base_high else ("DRAIN", "FLOOD")
    f.look(cx, cy + 1, f"A sluice capstan, its iron pointer at {now}.", f"Turn it to {other}?",
           toggleFlag=flag, onText=DRAIN_ON if k.base_high else FLOOD_ON, offText=FLOOD_ON if k.base_high else DRAIN_ON)
    gx2, gy2 = k.gauge
    f.look(gx2, gy2 + 1, {"condition": flag, "text": [f"A gauge post. The red float sits at {'LOW' if k.base_high else 'HIGH'}."]},
           {"text": [f"A gauge post. The red float sits at {'HIGH' if k.base_high else 'LOW'}."]})


def rails(f, cells: list[tuple[int, int]]) -> None:
    """The iron rail on a basin's rim (standing, blocking, nothing walks behind it): ew on a row, ns on a column."""
    for i, (x, y) in enumerate(cells):
        prev = cells[i - 1] if i else None
        nxt = cells[i + 1] if i + 1 < len(cells) else None
        ns = any(c and c[0] == x for c in (prev, nxt))
        f.g.set(x, y, "-")
        f.deco(cs3("basin_rail_ns" if ns else "basin_rail_ew"), x, y, behind_rows=0)
