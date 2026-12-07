"""Elfheim's door into site 5, the Royal Barrow (docs/CLASSIC_SITES_PLAN.md 7.1 site 5; pass CS-2; the design sheet
~/temp/ff-game/cs2/design/site_05.md, ruling Q14: the mound, not a hatch). A low barrow mound at the head of the grave
path, north of the elf lamp, its leaf-arch door the bottom-middle cell; the dirt path is carried round the lamp to it.
No grave moves. Its door is the named entrance `elfheim_barrow` of the `elfheim` map (a town door, never a world
spot) into `elf-royal-barrow-b1`. The mound is the CS-2 pack's `barrow_mound` (3x2; a code-drawn placeholder until
its render arrives, gen/cs2_art_cut.py). `town_elfheim.py` calls `add` (the mound, the path, the sign and their
inspect cells) and `door` (the entrance and the transition the town map's doc takes)."""
from __future__ import annotations

MOUND = (40, 2)                      # the art's top-left (3 wide, 2 tall)
DOOR = (MOUND[0] + 1, MOUND[1] + 1)  # the leaf arch, on the bottom row
ENTRANCE = "elfheim_barrow"
SIGN = (39, 4)
PATH = [(40, 4), (41, 4), (42, 4), (40, 5), (40, 6), (40, 7), (42, 5), (42, 6), (42, 7)]   # round the lamp (41, 5-6)
INSPECT = [
    {"x": SIGN[0], "y": SIGN[1], "text": [
        "The stone reads: \"THE ROYAL BARROW. Here sleep the kings of Elfheim.\"",
        "\"Bear the hedges' light, or do not go down.\""]},
    {"x": MOUND[0], "y": MOUND[1] + 1, "text": [
        "A low green barrow edged with pale moonstone kerbs, older than the hedges.",
        "Dark steps go down under a leaf-shaped arch."]},
]


def add(g, obj, deco, road: str) -> list[dict]:
    """The mound, its path round the lamp and its sign; returns their inspect cells."""
    for x, y in PATH:
        g.set(x, y, ",", only=road)
    x, y = MOUND
    deco([[f"cs2_barrow_mound_{r}_{c}" for c in range(3)] for r in range(2)], x, y, walk_cells=[[1, 1]],
         behind_rows=0)    # a tomb: every cell but the door blocks, no walk-behind over its crown
    deco([["mel_stone_0_0"]], SIGN[0], SIGN[1], collide="alpha", style="pale_stone")   # the barrow's marker stone
    return INSPECT


def door() -> tuple[dict, list[dict]]:
    """The entrance (the cell before the door) and the door's transition into the barrow."""
    return ({ENTRANCE: [DOOR[0], DOOR[1] + 1]},
            [{"x": DOOR[0], "y": DOOR[1], "targetMap": "elf-royal-barrow-b1", "targetEntrance": "arrival"}])
