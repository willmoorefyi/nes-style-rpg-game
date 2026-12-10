"""Castle Nocturne 1F-3F (docs/CLASSIC_SITES_PLAN.md 7.1 site 25, cs25; band B7) ->
assets-src/maps/wnd-nocturne-1f.yaml, -2f.yaml, -3f.yaml.

  python3 -I assets-src/tools/layouts/wind/nocturne_lower.py && python3 -I assets-src/tools/build_map.py wnd-nocturne-1f

Design sheet ~/temp/ff-game/cs7/design/site_25.md 4. 1F, the great hall: the gate from the isle -> the hall under the
fallen chandelier (two chests) -> the guard room (a chest) -> the stair up. 2F, the first mirror hall: both mirrors
turned to their windows open the moon door (`CS25_MOON_A`) to the stair up (three chests). 3F, the portrait gallery:
the stair foot -> the gallery of portraits and the pipe organ (three chests) -> the stair up.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wnd_common import NOCT, chest, cs7, extra, floor, table_lines  # noqa: E402
from nocturne_common import EXIT, N, NOTE, mirror_floor  # noqa: E402

SCRIPT = "wind/nocturne_lower.py"
W, H = 48, 40


def f1():
    f = floor(N, "wnd-nocturne-1f", "Castle Nocturne, the great hall", W, H, SCRIPT, "nocturne", EXIT)
    g = f.g
    for r in ((23, 30, 24, H - 1), (6, 12, 41, 29),            # the gate passage, the great hall
              (4, 4, 13, 8), (8, 9, 9, 11),                   # the guard room
              (34, 4, 43, 8), (38, 9, 39, 11)):               # the stair landing
        g.carve(*r, "-")
    g.carve(21, 14, 26, 29, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": EXIT[0], "targetEntrance": EXIT[1]} for x in (23, 24)]
    f.look(22, 34, "The gate stands open on the black isle and the meadow where the airship waits.")
    f.deco(cs7("fallen_chandelier", 2, 2), 14, 19)
    f.look(14, 20, "A great chandelier lies where it fell, its candles still in their cups.",
           "Up the stair the castle's halls open only to the moon, the servants used to say.")
    for x in (8, 18, 29, 39):
        f.deco(cs7("knight_armour", 1, 2), x, 13)
    for x in (12, 35):
        f.deco(cs7("portrait", 1, 2), x, 10, on_wall=True)
    f.deco(cs7("torn_banner", 1, 2), 20, 10, on_wall=True)
    f.deco(cs7("torn_banner", 1, 2), 27, 10, on_wall=True)
    f.deco(cs7("coffin", 1, 2), 5, 5)
    f.stairs_up(40, 2, "wnd-nocturne-2f", "arrival")
    chests = [chest(N, "hall_west", 6, 28), chest(N, "hall_east", 41, 28), chest(N, "guard", 13, 4)]
    return f, {"arrival": [23, 31], "from_2f": [40, 5]}, chests


def f2():
    f = floor(N, "wnd-nocturne-2f", "Castle Nocturne, the first mirror hall", W, H, SCRIPT, "nocturne", EXIT)
    ents = mirror_floor(f, ("CS25_MIRROR_A1", "CS25_MIRROR_A2"), "CS25_MOON_A", ("wnd-nocturne-3f", "arrival"),
                        ("wnd-nocturne-1f", "from_2f"))
    chests = [chest(N, "mirror_a_west", 6, 27), chest(N, "mirror_a_east", 41, 27), chest(N, "landing_a", 14, 7)]
    return f, {**ents, "from_3f": ents.pop("from_up")}, chests


def f3():
    f = floor(N, "wnd-nocturne-3f", "Castle Nocturne, the portrait gallery", W, H, SCRIPT, "nocturne", EXIT)
    g = f.g
    for r in ((22, 4, 33, 9), (26, 10, 27, 13), (4, 14, 43, 23),   # the stair foot, the gallery
              (8, 24, 9, 27), (4, 28, 15, 35)):                # the organ loft
        g.carve(*r, "-")
    g.carve(6, 16, 41, 21, "_")
    g.faces(2)
    f.stairs_down(24, 7, "wnd-nocturne-2f", "from_3f")
    for x in range(6, 42, 6):
        f.deco(cs7("portrait", 1, 2), x, 12, on_wall=True)
    f.look(20, 15, "Portraits of the castle's lords, every face pale, every eye turned to the window.",
           "The last frame is empty, and its brass plate reads only: \"NOCTURNE.\"")
    f.deco(cs7("pipe_organ", 2, 2), 8, 29)
    f.look(9, 30, "A pipe organ furred with dust. One key is worn down to the wood.")
    f.deco(cs7("candelabra", 1, 2), 14, 29)
    for x in (12, 35):
        f.deco(cs7("knight_armour", 1, 2), x, 21)
    f.stairs_up(38, 12, "wnd-nocturne-4f", "arrival")
    chests = [chest(N, "gallery_west", 4, 22), chest(N, "organ", 15, 35), chest(N, "gallery_east", 43, 15)]
    return f, {"arrival": [26, 6], "from_4f": [38, 14]}, chests


def main() -> None:
    for build, head in ((f1, "Castle Nocturne 1F: the great hall.\n"), (f2, "Castle Nocturne 2F: the first mirror hall.\n"),
                        (f3, "Castle Nocturne 3F: the portrait gallery.\n")):
        f, ents, chests = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=NOCT, backdrop="abandoned_castle", extra=extra(f)))


if __name__ == "__main__":
    main()
