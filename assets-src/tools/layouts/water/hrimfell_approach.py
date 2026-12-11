"""Hrimfell's approach, the whiteout (docs/CLASSIC_SITES_PLAN.md 7.1 site 26, cs26; band B6) ->
assets-src/maps/wat-hrimfell-approach.yaml.

  python3 -I assets-src/tools/layouts/water/hrimfell_approach.py && python3 -I assets-src/tools/build_map.py wat-hrimfell-approach

The cairn walk (M8: same-map transitions, layout only; design sheet ~/temp/ff-game/cs6/design/site_26.md 3; the
Mistwood's pattern, fire/mistwood.py). The world door leads up into the first field, F0, whose north path leads into
F1 through the drifts. Each of F1-F3 has its ways out on the sides the party did not come in by, each a short path into
a snow drift; beside exactly one stands a waymark cairn (`cairn_guide`), beside the others a fallen cairn or nothing.
The cairn's way leads on; every other way is a transition back to F0 (`lost`), from which the door is always in reach.
F3's cairn way leads to the gate of Hrimfell. Playtest fix 4 (CS-L184): every drift's transition is `effect:
whiteout` (snow blows up the screen to white, then the same frames reversed at the new place), so a drift reads as
being lost in the blizzard, not as a teleport.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import OUT, SNOW, SiteFloor, chest, cs6, table_lines  # noqa: E402

N = 26
NOTE = ("Concept: the white waste below Hrimfell's crag, where the wind turns travellers round; the giants marked "
        "their road with cairns and the old whalers still say \"cairn to cairn\".\n"
        "Distinct: snowfields walled by drifted rock, every way out the same white drift, a waymark cairn beside the "
        "right one, fallen cairns beside some wrong ones, a bear pelt and a giant's broken spear.\n"
        "Topology: the door -> F0 -> F1 (cairn: east) -> F2 (cairn: north) -> F3 (cairn: north, the gate of "
        "Hrimfell). Every other way -> F0.")
W, H = 50, 40
ROOMS = {"f0": (18, 29, 29, 34), "f1": (4, 17, 14, 26), "f2": (33, 17, 43, 26), "f3": (18, 5, 29, 13)}
ARRIVE = {"f1": [9, 25], "f2": [34, 21], "f3": [23, 12], "lost": [23, 31]}
EXITS = {"f1": {"N": "lost", "E": "f2", "W": "lost"},
         "f2": {"N": "f3", "S": "lost", "E": "lost"},
         "f3": {"N": ("wat-hrimfell-1", "arrival"), "W": "lost", "E": "lost"}}
MARKS = {"f1": "E", "f2": "N", "f3": "N"}
FALLEN = {"f1": "N", "f2": "E", "f3": "W"}


def gap(room: tuple[int, int, int, int], side: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """An exit's path cells (3 deep from the room's edge) and its last row / column (the transition's)."""
    x0, y0, x1, y1 = room
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    if side in "NS":
        ys = range(y0 - 3, y0) if side == "N" else range(y1 + 1, y1 + 4)
        path = [(x, y) for y in ys for x in (mx, mx + 1)]
        end = min(ys) if side == "N" else max(ys)
    else:
        xs = range(x0 - 3, x0) if side == "W" else range(x1 + 1, x1 + 4)
        path = [(x, y) for x in xs for y in (my, my + 1)]
        end = min(xs) if side == "W" else max(xs)
    return path, [c for c in path if (c[1] if side in "NS" else c[0]) == end]


def beside(room: tuple[int, int, int, int], side: str) -> tuple[int, int]:
    """Where a cairn stands: inside the room on its edge, beside the exit's gap (the top of a 1x2 cairn)."""
    x0, y0, x1, y1 = room
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    return {"N": (mx - 1, y0), "S": (mx + 2, y1 - 1), "W": (x0, my - 2), "E": (x1, my + 2)}[side]


def build() -> SiteFloor:
    f = SiteFloor(N, "wat-hrimfell-approach", "The Whiteout", W, H, script="water/hrimfell_approach.py",
                  place="snowfield", exit_to=(OUT, "wat_hrimfell"))
    g = f.g
    for r in ROOMS.values():
        g.carve(*r, "-")
    g.carve(23, 35, 24, H - 1, "-")                            # the path in from the world door
    g.carve(23, 26, 24, 28, "-")                               # F0's way on, north into F1
    paths = {}
    for room, exits in EXITS.items():
        for side in exits:
            paths[room, side] = gap(ROOMS[room], side)
            for x, y in paths[room, side][0]:
                g.set(x, y, "-")
    for x0, y0, x1, y1 in ROOMS.values():
        g.carve(x0 + 1, y0 + 1, x1 - 1, y1 - 1, "_")           # wind-packed snow in the fields
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "wat_hrimfell"} for x in (23, 24)]
    f.transitions += [{"x": x, "y": 26, "targetMap": "wat-hrimfell-approach", "targetEntrance": "f1", "effect": "whiteout"}
                      for x in (23, 24)]                       # CS-L184: the snow blows up to white, and back
    for x in (23, 24):
        for y in (26, 27):
            f.deco(cs6("snow_drift"), x, y, block=False)
    f.look(25, 27, "Drifted rocks either side of the way north. The giants' road begins here:",
           "a cairn stands at the end of every right turn.")
    f.deco(cs6("cairn_guide", 1, 2), 21, 29)
    f.look(21, 30, "A waymark cairn of piled stones, a giant's height, beside the way north into the white.",
           "Words cut in its base: \"CAIRN TO CAIRN. THE SNOW TAKES BACK ANYONE WHO LEAVES THE LINE.\"")
    for (room, side), (path, last) in paths.items():
        to = EXITS[room][side]
        tmap, tent = to if isinstance(to, tuple) else ("wat-hrimfell-approach", to)
        f.transitions += [{"x": x, "y": y, "targetMap": tmap, "targetEntrance": tent, "effect": "whiteout"} for x, y in last]
        depth = (lambda c: abs(c[1] - last[0][1])) if side in "NS" else (lambda c: abs(c[0] - last[0][0]))
        for x, y in (c for c in path if depth(c) <= 1):
            f.deco(cs6("snow_drift"), x, y, block=False)
        x, y = beside(ROOMS[room], side)
        if MARKS[room] == side:
            f.deco(cs6("cairn_guide", 1, 2), x, y)
            f.look(x, y + 1, "A waymark cairn, its stones capped with snow.", "The way beside it runs on into the white.")
        elif FALLEN[room] == side:
            f.deco(cs6("cairn_fallen"), x, y + 1)
            f.look(x, y + 1, "A cairn, fallen. Its stones lie scattered in the snow.", "No one keeps this way.")
        else:
            f.look(x, y + 1, "A drift runs off between the rocks into the white.", "No cairn marks it.")
    f.deco(cs6("bear_pelt", 2, 1), 19, 33)
    f.look(27, 30, "The wind howls across the field and the snow hides every track.",
           "Every way out of here looks the same.")
    f.deco(cs6("giant_weapons", 2, 2), 26, 5, on_wall=True)
    f.deco(cs6("snow_drift"), 6, 18)
    f.deco(cs6("snow_drift"), 41, 25)
    f.npcs += [chest(N, "pelt", 28, 34), chest(N, "west_field", 5, 26), chest(N, "spear", 19, 6)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, 37], **ARRIVE, "cs26_anchor_bard": [40, 18]}
    print(f.write_floor("The Whiteout: Hrimfell's approach, four snowfields and the cairn line.\n" + NOTE, ents,
                        table=SNOW, roots=["f1", "f2", "f3", "lost"], backdrop="ice_cave"))


if __name__ == "__main__":
    main()
