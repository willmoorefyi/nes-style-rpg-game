"""The Gloam Caverns B1, the Rim (docs/CLASSIC_SITES_PLAN.md 7.1 site 8, cs08; band B3, S7-S10) ->
assets-src/maps/elf-gloam-b1.yaml.

  python3 -I assets-src/tools/layouts/elf/gloam_b1.py && python3 -I assets-src/tools/build_map.py elf-gloam-b1

The cleft in the crag west of the Western Keep (the world door `elf_gloam`) opens on a passage that climbs to the Rim,
a broad ledge holed by four shafts the keep's gaolers dropped their prisoners down: the Throat, the Well, the
Chimney and the Gullet. Each is a one-way drop (M4) to B2; only the Gullet's pocket goes on down. High above the Rim
runs the gaolers' gallery, reached only up the prisoners' ropes from below (their tops are fast to iron rings, never
a way down), whose one way off is the gaolers' chute, a smooth channel along the crag's east wall that slides down to the
passage (CS-2 fix2, L27: its mouth a one-way lip over the passage). No flags.

The chute is a real chute (user playtest ruling 2026-12-09; M5's forced path, `ride: slide`): a step onto its head
slides the hero down the whole channel, input held, to the passage below its lip (the landing, `from_gallery`); its
cells but the head and the lip are ride-only (blocked to walking), and a step onto the lip from the passage pushes
him straight back off it (a one-cell push line, his facing kept), the first time with a line.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import GLOAM_B1, OUT, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

N = 8
NOTE = ("Concept: the sinkholes under the Western Keep's crag, where the keep's gaolers dropped their prisoners down "
        "the shafts by their crimes; the keep is a ruin and the bats have the caverns now.\n"
        "Distinct: a broad rim holed by four named shafts in a row, each with its marker; the keep's iron prison chute "
        "over a heap of bones; a high gallery of rope tops that no one climbs down.\n"
        "Topology: the cleft -> the passage -> the Rim; four one-way shafts to B2's four pockets (only the Gullet's "
        "goes on to B3); every pocket's rope and B3's climb to the gallery, whose chute slides down to the passage.")
W, H = 48, 38
B2 = "elf-gloam-b2"
# the four shafts (x, y of the hole; 2 wide for the Gullet), their landing on B2, and their markers' lines
SHAFTS = [
    ((10, 9), 1, "throat", ["Cut into the rock: THE THROAT. A tally of marks runs under it.",
                            "A cold draught breathes up from the hole."]),
    ((16, 9), 1, "well", ["Cut into the rock: THE WELL. A tally of marks runs under it.", "You hear water far below."]),
    ((22, 9), 1, "chimney", ["Cut into the rock: THE CHIMNEY. A tally of marks runs under it.",
                             "The hole is narrow and very dark."]),
    ((29, 9), 2, "gullet", ["Cut into the rock: THE GULLET. Below the name another hand has scratched:",
                            "\"the long way down\"."]),
]
ROPE_TOPS = {"g_throat": 4, "g_well": 9, "g_chimney": 14, "g_gullet": 19, "g_gaoler": 24}
JUMP = (31, 3)                                     # the gallery's east end, the head of the gaolers' chute
CHUTE = [(32, 3, 46, 3), (46, 4, 46, 25), (33, 25, 45, 25)]   # CS-2 fix2 (L27): along the crag's wall to the passage
MOUTH = (32, 25)                                   # its mouth, a polished lip over the passage (one way)
LANDING = (31, 25)                                 # the passage cell below the lip, where a slide ends
CLIMB = ["The chute is too steep and slick to climb."]


def chute_path() -> list[list[int]]:
    """The slide from the head to the landing, cell by cell: along the gallery's row, down the wall, back west along
    the passage's row, over the lip."""
    (hx0, hy, hx1, _), (vx, vy0, _, vy1), (lx0, ly, lx1, _) = CHUTE
    cells = [(x, hy) for x in range(hx0, hx1 + 1)] + [(vx, y) for y in range(vy0, vy1 + 1)]
    cells += [(x, ly) for x in range(lx1, lx0 - 1, -1)] + [MOUTH, LANDING]
    return [list(c) for c in cells]


def conveyors() -> list[dict]:
    """M5: the chute's slide, and the push back off its lip (`back`: its far end, the landing, is the passage)."""
    return [{"id": "gaolers_chute", "path": chute_path(), "ride": "slide"},
            {"id": "chute_lip_push", "path": [list(MOUTH), list(LANDING)], "ride": "slide", "keepFacing": True,
             "back": True, "text": CLIMB}]


def chute_tiles() -> list[tuple[int, int, str]]:
    """Each CHUTE / MOUTH cell and its tile: the head at the gallery end, straights, a corner at each turn, the lip."""
    (hx0, hy, hx1, _), (vx, vy0, _, vy1), (lx0, ly, lx1, _) = CHUTE
    out = [(hx0, hy, "chute_head")] + [(x, hy, "chute_h") for x in range(hx0 + 1, hx1)]
    out += [(hx1, hy, "chute_corner_ws")] + [(vx, y, "chute_v") for y in range(vy0, vy1)]
    out += [(vx, vy1, "chute_corner_nw")] + [(x, ly, "chute_h") for x in range(lx0, lx1 + 1)]
    return out + [(MOUTH[0], MOUTH[1], "chute_lip")]
NO_WANDER = [[x, y] for y in range(15, 19) for x in range(26, 42)] + [[x, y] for y in (13, 14) for x in (40, 41)]


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-gloam-b1", "The Gloam B1", W, H, script="elf/gloam_b1.py", place="cavern",
                  exit_to=(OUT, "elf_gloam"))
    g = f.g
    for r in ((2, 2, 31, 3),                                   # the gaolers' gallery (only up the ropes)
              (7, 7, 44, 12),                                  # the Rim
              (11, 13, 13, 15), (9, 16, 17, 20),               # the chute cave
              (40, 13, 41, 14), (26, 15, 44, 18),              # the bat cave
              (30, 19, 31, 25), (20, 24, 31, 26), (20, 27, 21, H - 1), (14, 30, 19, 32)):   # the passage, a side nook
        g.carve(*r, "-")
    for r in CHUTE:                                            # the chute, worn smooth (ground 2)
        g.carve(*r, "+")
    g.set(*MOUTH, "+")
    for x, y in ((8, 12), (43, 7), (10, 20), (44, 18), (31, 22), (15, 32)):
        g.set(x, y, "%")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "elf_gloam"} for x in (20, 21)]
    for (x, y), w, ent, _ in SHAFTS:                            # the drawn holes, one-way down to their pockets
        piece = cs2("shaft_great", 2, 2) if w == 2 else cs2("shaft_small")
        f.deco(piece, x, y, walkable_rows=list(range(w)))
        f.transitions += [{"x": x + i, "y": y + j, "targetMap": B2, "targetEntrance": ent} for i in range(w) for j in range(w)]
    for name, x in ROPE_TOPS.items():                          # blocking rope tops: never a way down
        f.deco(cs2("rope_top"), x, 2)
    # CS art (2026-12-08): the chute drawn with its six tiles (floor props): the head off the gallery, the straights,
    # the two corners, the polished lip over the passage; only the head and the lip are stepped on (2026-12-09: the
    # rest is ride-only, the slide's)
    for x, y, piece in chute_tiles():
        f.deco(cs2(piece), x, y, block=(x, y) not in (CHUTE[0][:2], MOUTH))
    for (x, _y), _w, _e, lines in SHAFTS:                       # the markers on the Rim's back wall
        f.wall(cs2("shaft_marker"), x, 6)
        f.look(x, 6, *lines)
    f.deco(cs2("gaoler_desk"), 34, 10)
    f.look(34, 10, "A gaoler's ledger, chained to its desk. Most pages have rotted. One survives:",
           "\"Thieves to the Throat. Debtors to the Well. Deserters to the Chimney. Murderers to the Gullet, and from "
           "the Gullet to the Gaoler's own cells.\"")
    f.wall(cs2("prison_chute", 1, 2), 15, 14)
    f.look(15, 16, "Bones lie heaped under the chute's mouth, some still in fetters.",
           "Whoever came down it did not walk away.")
    f.look(JUMP[0] - 1, 2, "At the gallery's end a chute, worn smooth by the gaolers' sacks, runs off along the wall.",
           "It slopes down toward the passage far below. You could slide it, but never climb back up.")
    f.look(MOUTH[0], MOUTH[1] - 1, "Above you the gaolers' chute ends in a polished lip of stone.",
           "It is far too steep and smooth to climb.")
    f.look(*MOUTH, "The gaolers' chute ends here in a polished lip of stone.", *CLIMB)
    f.look(12, 3, "Prisoners' ropes come up through cracks in the gallery floor, each tied to an iron ring.",
           "Their knots are frayed almost through. None would hold a climb down.")
    f.look(20, 29, "The passage climbs into the crag. Cold air and the smell of bats come down it.",
           "Far above, something squeaks and flutters.")
    for x, y in ((28, 7), (38, 15)):
        f.wall(cs2("bat_roost"), x, y - 1)
    for x, y in ((43, 12), (27, 18), (16, 20)):
        f.deco(cs2("guano_heap"), x, y)
    place(f, "bone_pile", 9, 17)
    place(f, "skull", 17, 31)
    place(f, "skeleton_slumped", 14, 30)
    place(f, "stalagmite", 36, 17)
    place(f, "cobweb", 7, 5)
    # the bats keep to the dead ends (the chute cave, the bat cave's east end): the way from the passage to the Rim
    # through the bat cave is `noWander`, so a wandering bat never plugs it
    f.npcs += [{"id": "cs08_bat_rim", "sprite": "bat", "x": 12, "y": 18, "wander": True,
                "dialog": ["The bat squeaks and flits off up the chute."]},
               {"id": "cs08_bat_cave", "sprite": "bat", "x": 43, "y": 17, "wander": True,
                "dialog": ["The bat squeaks and flits off to its roost."]},
               chest(N, "gaolers_post", 41, 8), chest(N, "bat_cave", 43, 16)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [20, H - 2], "from_gallery": [MOUTH[0] - 1, MOUTH[1]], "cs08_anchor_ninja": [26, 10],
            **{name: [x, 3] for name, x in ROPE_TOPS.items()}}
    print(f.write_floor("The Gloam B1: the Rim, its four shafts and the gaolers' gallery.\n" + NOTE, ents,
                        table=GLOAM_B1, roots=["g_throat"], backdrop="cave", extra={"noWander": NO_WANDER, "conveyors": conveyors()}))


if __name__ == "__main__":
    main()
