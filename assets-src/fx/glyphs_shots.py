"""The projectile sprites of a hero's attack move (factory bead tf-dzs, 2026-12-24; docs/REMIX_GEAR_PLAN.md 14.5 left
them out of pass RW): an arrow, a crossbow bolt, a round shot with a short streak and a 3-frame muzzle flash.

Each points along +x (the runtime turns it along its travel, src/scenes/battle/weapon/projectileSprite.ts) and is
drawn in the one fixed palette `shot` (fx_palette.SHOT): `0`-`9` index it. The muzzle flash starts at the cell's left
edge, mid height (the muzzle), and opens to the right. weapon-motion.yaml `projectiles` names these glyphs.
"""
from __future__ import annotations

# 0 ink, 1 wood dark, 2 wood, 3 wood light, 4 steel dark, 5 steel, 6 white, 7 feather red, 8 flash orange, 9 flash yellow

# 14 px long: red fletching, a wooden shaft with a lit top, a steel head
ARROW = [
    "................",
    ".77.............",
    "..77......455...",
    ".12323232256666.",
    "..77......444...",
    ".77.............",
    "................",
]

# 10 px long, stubby: pale leather vanes, a dark shaft, a broad steel head
BOLT = [
    "............",
    ".33....55...",
    ".1122224566.",
    ".33....44...",
    "............",
]

# a lead ball (3 px) with a short hot streak behind it
BALL = [
    "...........",
    "......56...",
    ".88999565..",
    "......44...",
    "...........",
]

# the muzzle flash: the first spark, the full flare, the flare breaking up into smoke
MUZZLE = [
    [
        "..............",
        "..............",
        "..............",
        "...9..........",
        ".8996.9.......",
        ".9666699......",
        ".8996.9.......",
        "...9..........",
        "..............",
        "..............",
        "..............",
    ],
    [
        "..............",
        "......8...8...",
        "...8.899.8....",
        "..899996998...",
        ".89966669998..",
        ".966666666999.",
        ".89966669998..",
        "..899996998...",
        "...8.899.8....",
        "......8...8...",
        "..............",
    ],
    [
        "..............",
        "........5.....",
        "....8..555..8.",
        "..5...8.5.....",
        ".555.9....8...",
        "..5.898..9.5..",
        ".....9....555.",
        "..8.....8..5..",
        "......5.......",
        ".....555..8...",
        "..............",
    ],
]

# name: (frames as rows)
SHOTS: dict[str, list[list[str]]] = {
    "shot_arrow": [ARROW],
    "shot_bolt": [BOLT],
    "shot_ball": [BALL],
    "muzzle": MUZZLE,
}
