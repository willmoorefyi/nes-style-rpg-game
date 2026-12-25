"""Shared parts of Gurgu Volcano's floors (docs/WORLD_PLAN.md 4.4, stage S15; FIR-D1): the encounter tables, the design
note every floor carries, the chest helper, the lava hazard (`MapData.hazards`, damage 1 a step, one rect per row run
of lava cells) and the floor writer.

gurgu_upper.py writes B1 and B2, gurgu_lower.py B3 to B5; both import this module.

Classic pass tranche C (docs/CLASSIC_SITES_PLAN.md "Classic pass tranche C", CS-L261): the floors are built by
`ClassicFloor` (layouts/classic/classic_floor.py), place type `volcano` on its matched set `clt_volcano_*` (pack
`cl_volcano`), so they obey the sites' construction rules (a wall top over a 2-row face everywhere, faces phased and
edges made in code, every prop posed, every interactive prop answering). The ground chars: `-` the basalt floor, `%`
the basalt with the set's cinder decals (the ash court), `_` the lava (the set's fifth piece, walkable, 1 HP a step,
moving: `lava: {ground: floor}`), its edge with the basalt the set's soft cross-fade (rule 23: a crust, never a hard
tile edge). Props are the Gurgu pack's (`gen/approved/town/gurgu_props`, cells `gurgu_<piece>_<r>_<c>`,
gen/gurgu_art_cut.py) and the AR sheet's fire props.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401
from gurgu_lava import crust  # noqa: E402

LAVA = "_"                                   # the lava char (the `floor` legend name)
EXIT = ("overworld", "fir_volcano")
WON = "FIRE_CRYSTAL_LIT"
NOTE = ("Concept: a volcano hollowed by a sun cult that wanted to bottle the fire; its last priestess walked into the "
        "flame and the mountain has been hers since, ash falling like snow in the court where she waits.\n"
        "Distinct: a caldera rim you walk all the way round, its crater a sheer pit of rock; two lava galleries that "
        "cross one under the other, the upper one's far stair dropping into a sealed forge the lower one never "
        "reaches; on B4 a choice between a short wade across open lava and a dry corridor that doubles back round "
        "the field; lava streams that cross the upper gallery from wall to wall, each passable dry only at one ford "
        "of bare stone.\n"
        "Topology: B1 -> B2 (twin stairs: east to the arrival, west to the west landing) -> B3 (B2's east stair to "
        "the north gallery; its west stair to a dead-end forge) -> B4 (two routes, the short one over lava) -> "
        "B5 boss.")
UPPER = [{"groups": [{"id": "fire_lizard", "min": 1, "max": 2}], "weight": 3},
         {"groups": [{"id": "hellhound", "min": 1, "max": 2}], "weight": 3},
         {"groups": [{"id": "lava_worm", "min": 1}, {"id": "pyrolisk", "min": 0, "max": 2}], "weight": 2},
         {"groups": [{"id": "pyrolisk", "min": 2, "max": 4}], "weight": 2},
         {"groups": [{"id": "fire_elemental", "min": 1}], "weight": 1}]
LOWER = [{"groups": [{"id": "horned_devil", "min": 2, "max": 4}], "weight": 3},
         {"groups": [{"id": "fire_hydra", "min": 1, "max": 2}], "weight": 2},
         {"groups": [{"id": "fire_gigas", "min": 1}, {"id": "pyrolisk", "min": 0, "max": 2}], "weight": 2},
         {"groups": [{"id": "fire_elemental", "min": 1, "max": 2}], "weight": 2},
         {"groups": [{"id": "dragon", "min": 1}], "weight": 1}]


CHANCE = 8                                   # pass S1 (S1-4c): the original's dungeon chance, 8/256


class Floor(ClassicFloor):
    """One Gurgu floor (a ClassicFloor of place type `volcano`, the `gurgu` prop pack): its encounter table, the exit
    to the volcano's flank, its lava (the `_` cells: the set's lava texture, a hazard, moving) and its stairs."""

    def __init__(self, map_id: str, name: str, w: int, h: int, script: str):
        super().__init__(map_id, name, w, h, script=script, place="volcano", exit_to=EXIT, pack="gurgu")
        self.mats = {**self.mats, "floor": {"from": "clt_volcano_water"}}      # `_`: the lava (the set's fifth piece)

    def write_gurgu(self, header: str, entrances: dict, *, table: list, bg: str, extra: dict | None = None,
                    roots: list | None = None):
        doc = dict(extra or {})
        props = {(o["x"] + i, o["y"] + j) for o in self.objects for j, row in enumerate(o.get("parts") or [])
                 for i, part in enumerate(row) if part}
        for x, y in props:                        # a prop standing in the lava (B4's pillars) stands on basalt:
            self.g.set(x, y, "-", only=LAVA)      # no hazard cell, and the lava's motion stops at its foot
        g = self.g                                # a lava cell left alone (no lava beside it) is basalt (L21)
        for x, y in [(x, y) for y in range(g.h) for x in range(g.w) if g[x, y] == LAVA and (x, y) not in props]:
            if not any(g.inside(x + dx, y + dy) and g[x + dx, y + dy] == LAVA
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g.set(x, y, "-")
        crust(self.g, sum(map(ord, self.id)))     # CS-L280: the cooling bank where the lava meets the basalt
        lava = lava_rects(self.g)
        if lava:
            doc["hazards"] = [{"id": f"{self.id.replace('-', '_')}_lava", "damage": 1, "rects": lava}]
            doc["lava"] = {"ground": "floor"}              # T0 (CS-L207): the lava moves (the compiler's `lava`)
        return self.write_classic(header + "\n" + NOTE, entrances, chance=CHANCE, table=table, backdrop=bg,
                                  roots=roots, extra=doc)


def lava_rects(g, skip=frozenset()) -> list[list[int]]:
    """The lava cells (but `skip`) as inclusive [x0, y, x1, y] row runs, top to bottom, left to right."""
    out = []
    for y in range(g.h):
        x = 0
        while x < g.w:
            if g[x, y] == LAVA and (x, y) not in skip:
                x0 = x
                while x + 1 < g.w and g[x + 1, y] == LAVA and (x + 1, y) not in skip:
                    x += 1
                out.append([x0, y, x, y])
            x += 1
    return out


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_FIR_D1_{cid.upper()}", "dialog": [f"You found {label}!"]}
