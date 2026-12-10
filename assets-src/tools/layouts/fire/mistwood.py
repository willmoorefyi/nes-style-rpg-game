"""The Mistwood (docs/CLASSIC_SITES_PLAN.md 7.1 site 13, cs13; treasure band B4) -> assets-src/maps/fir-mistwood.yaml.

  python3 -I assets-src/tools/layouts/fire/mistwood.py && python3 -I assets-src/tools/build_map.py fir-mistwood

The lost woods (M8: same-map transitions, layout only; design sheet ~/temp/ff-game/cs4/design/site_13.md 3). The world
door `fir_mistwood` leads up into the first glade, G0; its north path leads plainly on into G1. Each of G1-G4 has its
exits on the sides the party did not come in by, every one a two-cell path into a mist bank. Beside exactly one exit
stands the glade's landmark, in the rhyme's order: "stump, then stone, then willow, then bones". That exit's mist leads
on; every other exit's mist is a transition back to G0 (`lost`). A wrong-order landmark (the last glade's) stands by a
wrong exit as a decoy. G2's east side is a nook with a chest; G4's east path, lit by will-o'-wisp lanterns, runs on to
the lights glade (the Dancer's anchor); G4's bones mark the ravine down to the Shadow Glen.

Playtest fix 2026-12-09 (CS-L115): the ninjas' trail. Once Mistfang is beaten (CS13_BOSS) the ninjas have cut a trail
east out of G0, marked by their waymark: a short path into the mist straight down to the Shadow Glen, so a party
coming back to the ninjas no longer walks the rhyme. Before, it was thick wood (a look says so); it is an S4
`shortcut` in sites.yaml (the glen is reachable by the rhyme either way).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import MIST, OUT, WALL, SiteFloor, chest, cs4, deco_at, place, table_lines  # noqa: E402

N, BAND = 13, "B4"
NOTE = ("Concept: a dark wood south of the volcano where the mist never lifts; Crescent's woodcutters walk it by their "
        "grandmothers' rhyme.\n"
        "Distinct: glades walled by old trees; every way out a path into the same mist bank; one landmark per glade "
        "(a stump, a stone, a willow, a heap of bones); a sign in the first glade for those the mist brings back.\n"
        "Topology: the door -> G0 -> G1 (stump: east) -> G2 (stone: north; the east nook) -> G3 (willow: west) -> G4 "
        "(bones: north, the ravine to the Shadow Glen; east, the lights glade). Every wrong exit -> G0.")
W, H = 64, 48
# each glade: its floor rect (inclusive) and the arrival cell of its entrance
ROOMS = {"g0": (26, 32, 37, 41), "g1": (4, 32, 15, 41), "g2": (48, 32, 59, 41), "g3": (4, 8, 15, 17),
         "g4": (26, 8, 37, 17)}
ARRIVE = {"g1": [9, 40], "g2": [49, 36], "g3": [10, 16], "g4": [36, 12], "lost": [31, 37]}
# exits: glade -> side -> where its mist leads (an entrance of this map, or a (map, entrance) pair)
EXITS = {"g1": {"N": "lost", "E": "g2", "W": "lost"},
         "g2": {"N": "g3", "S": "lost"},
         "g3": {"N": "lost", "E": "lost", "W": "g4"},
         "g4": {"N": ("fir-shadow-glen", "arrival"), "W": "lost", "S": "lost"}}
# the landmarks (beside the right exit) and the decoys (the last glade's landmark beside a wrong one)
MARKS = {"g1": ("E", "cut_stump"), "g2": ("N", "standing_stone"), "g3": ("W", "weeping_willow"),
         "g4": ("N", "bone_heap")}
DECOYS = {"g2": ("S", "cut_stump"), "g3": ("E", "standing_stone"), "g4": ("W", "weeping_willow")}
SIZE = {"cut_stump": (1, 1), "standing_stone": (1, 2), "weeping_willow": (2, 2), "bone_heap": (1, 1)}
LOOKS = {"cut_stump": ["A woodcutter's stump, the axe marks old and clean.", "Moss grows on its north side only."],
         "standing_stone": ["A grey standing stone, taller than a man.", "Someone has scratched a notch in it, low down."],
         "weeping_willow": ["A weeping willow, its long fronds hanging into the mist.",
                            "Its roots are worn smooth by passing feet."],
         "bone_heap": ["A heap of bones, picked clean. Not all of them are deer.",
                       "Claw marks run past it down toward a ravine."]}
WISPS = [(40, 11), (43, 11), (46, 11)]
# the ninjas' trail (CS-L115): opened by the boss flag, east out of G0 at its middle rows, into the mist to the glen
TRAIL_FLAG = "CS13_BOSS"
TRAIL = [(x, y) for x in (38, 39, 40) for y in (36, 37)]
WAYMARK = (37, 34)                                          # 1x2, on G0's east edge just north of the trail mouth


def gap(room: tuple[int, int, int, int], side: str) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """The path cells of an exit (from the room's edge outward, 3 deep) and its last row / column (the mist's)."""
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
    last = [c for c in path if (c[1] if side in "NS" else c[0]) == end]
    return path, last


def beside(room: tuple[int, int, int, int], side: str, w: int, h: int) -> tuple[int, int]:
    """Where a landmark stands: inside the room, on its edge right beside the exit's gap."""
    x0, y0, x1, y1 = room
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    return {"N": (mx - w, y0), "S": (mx + 2, y1 - h + 1), "W": (x0, my - h),
            "E": (x1 - w + 1, my + 2)}[side]


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-mistwood", "The Mistwood", W, H, script="fire/mistwood.py", place="mistwood",
                  exit_to=(OUT, "fir_mistwood"))
    g = f.g
    for r in ROOMS.values():
        g.carve(*r, "-")
    g.carve(31, 42, 32, H - 1, "-")                            # the path in from the world door
    g.carve(31, 29, 32, 31, "-")                               # G0's plain way on, north into G1
    g.carve(60, 35, 62, 38, "-")                               # G2's east nook
    g.carve(38, 12, 39, 13, "-")                               # G4's east path to the lights glade
    g.carve(40, 10, 47, 15, "-")                               # the lights glade
    for x, y in TRAIL:                                         # the ninjas' trail (gated shut until Mistfang falls)
        g.set(x, y, "-")
    paths = {}
    for room, exits in EXITS.items():
        for side in exits:
            paths[room, side] = gap(ROOMS[room], side)
            for x, y in paths[room, side][0]:
                g.set(x, y, "-")
    for room in ROOMS.values():                                # soft glade floors of moss
        g.carve(room[0] + 1, room[1] + 1, room[2] - 1, room[3] - 1, "_")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "fir_mistwood"} for x in (31, 32)]
    f.transitions += [{"x": x, "y": 29, "targetMap": "fir-mistwood", "targetEntrance": "g1"} for x in (31, 32)]
    for x in (31, 32):                                         # G0's way on is a mist bank like every other (L27)
        for y in (29, 30):
            f.deco(cs4("mist_bank"), x, y, block=False)
    f.look(30, 30, "The woodcutters' path runs north into the mist.", "Every way out of this glade looks like this one.")
    for (room, side), (path, last) in paths.items():
        to = EXITS[room][side]
        tmap, tent = to if isinstance(to, tuple) else ("fir-mistwood", to)
        f.transitions += [{"x": x, "y": y, "targetMap": tmap, "targetEntrance": tent} for x, y in last]
        depth = (lambda c: abs(c[1] - last[0][1])) if side in "NS" else (lambda c: abs(c[0] - last[0][0]))
        mist = [c for c in path if depth(c) <= 1]
        for x, y in mist:
            f.deco(cs4("mist_bank"), x, y, block=False)
        if side not in (MARKS.get(room, ("",))[0], DECOYS.get(room, ("",))[0]):   # an unmarked way: its cue (L27)
            x0, y0, x1, y1 = ROOMS[room]
            mx, my = (x0 + x1) // 2, (y0 + y1) // 2
            f.look(*{"N": (mx - 1, y0 - 1), "S": (mx - 1, y1 + 1), "W": (x0 - 1, my - 1), "E": (x1 + 1, my - 1)}[side],
                   "A path runs off between the trees into the mist.", "It looks like every other way out.")
    for table in (MARKS, DECOYS):
        for room, (side, piece) in table.items():
            w, h = SIZE[piece]
            x, y = beside(ROOMS[room], side, w, h)
            f.deco(cs4(piece, w, h), x, y)
            f.look(x, y + h - 1, *LOOKS[piece])
    # the ninjas' trail (CS-L115): G0's east way, choked with bamboo and gated until Mistfang falls; then a cut path
    # into the mist, straight to the glen. The compiler needs the cells walkable, so the gate holds them shut.
    for x in sorted({c[0] for c in TRAIL}):
        f.deco(cs4("bamboo_clump", 1, 2), x, TRAIL[0][1], block=False, behind_rows=0)
    mist_at = [c for c in TRAIL if c[0] == 40]                 # the mist on its last column, as every exit
    f.patch("cs13_trail", TRAIL_FLAG, TRAIL, ground="-",
            objects=[deco_at("mist_bank", x, y, block=False) for x, y in mist_at])
    f.transitions += [{"x": 40, "y": y, "targetMap": "fir-shadow-glen", "targetEntrance": "arrival"} for y in (36, 37)]
    shut = [{"text": ["Bamboo grows here as thick as a wall, the stems bound together with old cord.",
                      "Someone on the far side keeps it so. There is no way through."]}]
    f.gates += [{"x": 38, "y": y, "requiredFlag": TRAIL_FLAG, "permanent": False, "message": shut} for y in (36, 37)]
    f.patch("cs13_waymark", TRAIL_FLAG, [WAYMARK, (WAYMARK[0], WAYMARK[1] + 1)], terrain=WALL,
            objects=[deco_at("ninja_waymark", *WAYMARK, 1, 2)])
    f.look(WAYMARK[0], WAYMARK[1] + 1, {"condition": TRAIL_FLAG, "text": [
               "A ninja's waymark beside a fresh trail, cut east through the bamboo.",
               "\"For the glen's friends: straight on, no rhyme.\""]},
           {"text": ["Bamboo crowds the glade's east side, bound with old cord.", "Somebody wants it shut."]})
    # G0: the sign for the lost, the hollow log
    f.deco(cs4("glade_sign", 1, 2), 29, 36)
    f.look(29, 37, "A woodcutter's sign: \"LOST? THE MIST BRINGS YOU BACK HERE. MIND THE RHYME.\"",
           "Under it, in a child's hand: \"STUMP, THEN STONE ...\" The rest is weathered away.")
    f.deco(cs4("hollow_log", 2, 1), 34, 40)
    f.look(26, 33, "The mist hangs in the trees like wet wool. It does not drift.",
           "Every way out of this glade looks the same.")
    # G3's fallen hut, the lights glade's lanterns
    f.deco(cs4("fallen_hut", 2, 2), 13, 8)
    for x in (13, 14):          # its base answers from behind too (the row behind it is walk-behind, L16)
        f.look(x, 9, "A woodcutter's hut, fallen in. The mist got him too.")
    for x, y in WISPS:
        f.deco(cs4("wisp_lantern", 1, 2), x, y - 1)
    f.look(44, 15, "Little lights bob in the mist here, never still, never near.",
           "They seem to dance, and to lead.")
    for x0, y0, x1, y1 in ROOMS.values():                     # glow-caps in the glades' corners
        place(f, "mushrooms_glow", x0 + 2, y1 - 1)
        place(f, "mushrooms_glow", x1 - 1, y0 + 2)
    f.npcs += [chest(N, BAND, "g0_log", 36, 40), chest(N, BAND, "g2_nook", 62, 36),
               chest(N, BAND, "g3_hut", 15, 9), chest(N, BAND, "lights", 47, 13)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [31, 45], **ARRIVE, "from_glen": [32, 9], "cs13_anchor_dancer": [45, 13]}
    print(f.write_floor("The Mistwood: the lost woods, five glades and the lights glade.\n" + NOTE, ents, table=MIST,
                        roots=["g1", "g2", "g3", "g4", "lost"], backdrop="dark_forest"))


if __name__ == "__main__":
    main()
