"""The Ember Shrine B2, the hearth (docs/CLASSIC_SITES_PLAN.md 7.1 site 14, cs14; band B5) ->
assets-src/maps/fir-ember-shrine-b2.yaml.

  python3 -I assets-src/tools/layouts/fire/ember_b2.py && python3 -I assets-src/tools/build_map.py fir-ember-shrine-b2

The stair from B1 comes down at the stair foot, beside the side shrine (design sheet ~/temp/ff-game/cs4/design/
site_14.md 4, with CS-L66's plan). The hearth hall's west floor holds sluice C; east of it the hearth moat, a channel
the full height of the hall, runs between the floor and the lava lake round the hearth's island, crossed only by the
causeway. Sluice C swaps the moat (unset running) and the forge channel off the vent gallery (unset crust; the
keepers' forge beyond it). Set, the moat crusts and the party crosses to the causeway, where Cinderheart waits.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import EMBER_2, OUT, SiteFloor, chest, cs4, swap, table_lines  # noqa: E402
from ember_b1 import rect, wheel  # noqa: E402

N, BAND = 14, "B5"
C = "CS14_SLUICE_C"
NOTE = ("Concept: the fire-keepers' hearth under the shrine, an island of dressed stone in a lake of lava where the "
        "keepers fed the shrine's fire; that fire has grown wild on the hearth.\n"
        "Distinct: the hearth hall's lava lake and its island altar; the moat channel the hall's full height; the vent "
        "gallery's spouts; the keepers' forge across its channel; the side shrine's urns.\n"
        "Topology: the stair foot -> the side shrine; -> the hearth hall's west floor (sluice C) -> the vent gallery; C "
        "unset: the forge channel's crust -> the forge; C set: the moat's crust -> the causeway (Cinderheart) -> the "
        "island (the boss chest, the Fire spirit, the hearth's coal pan).")
W, H = 48, 38
MOAT = rect(22, 13, 23, 31)
FORGE = rect(22, 5, 27, 6)
BOSS = (24, 21)


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-ember-shrine-b2", "The Ember Shrine B2", W, H, script="fire/ember_b2.py", place="ember",
                  exit_to=(OUT, "fir_ember"))
    g = f.g
    for r in ((3, 16, 9, 24),                                  # the stair foot
              (6, 25, 6, 27), (3, 28, 9, 33),                  # the side shrine and its passage
              (10, 19, 11, 20),                                # the way into the hall
              (12, 13, 21, 31),                                # the hall's west floor
              (14, 9, 15, 12), (12, 4, 21, 8),                 # the vent gallery and its stair
              (28, 3, 35, 8),                                  # the keepers' forge
              (25, 18, 32, 26)):                               # the hearth's island
        g.carve(*r, "-")
    g.carve(24, 13, 40, 31, "≈")                               # the lava lake round the island
    g.carve(25, 18, 32, 26, "-")
    g.set(*BOSS, "-")                                          # the causeway
    for c in MOAT + FORGE:
        g.set(*c, "-")
    g.faces(2)
    f.stairs_up(5, 14, "fir-ember-shrine-b1", "from_b2")
    swap(f, C, FORGE, MOAT, open_="_", shut="≈", props=[
        ("wheel_west", "wheel_east", 17, 13, 1, 2, {"behind_rows": 0}),
        ("sluice_raised", "sluice_lowered", 22, 11, 2, 2, {"on_wall": True}),
        ("sluice_lowered", "sluice_raised", 24, 3, 2, 2, {"on_wall": True})])
    wheel(f, C, 17, 14, "moat", "forge")
    f.look(21, 12, {"condition": C, "text": ["The moat's iron gate is down. A red glow seeps under it."]},
           {"text": ["The moat's iron gate is up. Lava pours out from under it down the moat."]})
    f.deco(cs4("keepers_tablet", 1, 2), 19, 11, on_wall=True)
    f.look(19, 12, "The hearth's tablet: \"THE HEARTH IS FED BY THE MOAT. TO TEND IT, SHUT THE MOAT.\"",
           "\"When the moat runs, the forge is cold; when the forge runs, the moat is stone.\"")
    # the vent gallery, the forge, the side shrine
    for x in (13, 17, 20):
        f.deco(cs4("lava_spout", 1, 2), x, 2, on_wall=True)
    f.deco(cs4("obsidian_brazier", 1, 2), 12, 7)
    f.deco(cs4("keepers_forge", 2, 2), 31, 3)
    f.look(32, 5, "The keepers' forge. Its anvil is still warm.", "Tongs and a half-made sluice gear lie on it.")
    f.deco(cs4("keeper_statue", 1, 2), 3, 28)
    f.deco(cs4("keeper_statue", 1, 2), 9, 28)
    f.deco(cs4("ash_urns"), 4, 33)
    f.deco(cs4("ash_urns"), 8, 33)
    f.look(6, 28, "The side shrine of the keepers. Urns of ash stand in rows.",
           "\"We go into the fire we kept.\"")
    f.deco(cs4("obsidian_brazier", 1, 2), 12, 29)
    # the island: the hearth altar, the coal pan, the boss on the causeway
    f.deco(cs4("hearth_altar", 3, 2), 27, 18)
    f.look(28, 20, "The hearth altar. White fire burns on it with nothing to feed it.",
           "The stone round it has run like wax.")
    f.deco(cs4("coal_pan"), 30, 24)
    f.deco(cs4("flame_glyph", 1, 2), 20, 11, on_wall=True)
    f.boss(BOSS[0] + 1, BOSS[1], ["cinderheart", "pyrolisk", "pyrolisk"], "The hearth's fire rises, white at its heart: Cinderheart!")
    f.npcs += [chest(N, BAND, "vent_gallery", 21, 5), chest(N, BAND, "side_shrine", 6, 32),
               chest(N, BAND, "forge", 34, 7, last=True), chest(N, BAND, "hearth", 31, 21, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [5, 16], "cs14_anchor_summoner": [28, 21], "cs14_anchor_shaman": [29, 24]}
    print(f.write_floor("The Ember Shrine B2: the hearth hall, the vent gallery and the forge.\n" + NOTE, ents,
                        table=EMBER_2, roots=["cs14_anchor_summoner"], backdrop="magma_temple"))


if __name__ == "__main__":
    main()
