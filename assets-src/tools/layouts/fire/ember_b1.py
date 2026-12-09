"""The Ember Shrine B1, the channel hall (docs/CLASSIC_SITES_PLAN.md 7.1 site 14, cs14; band B5) ->
assets-src/maps/fir-ember-shrine-b1.yaml.

  python3 -I assets-src/tools/layouts/fire/ember_b1.py && python3 -I assets-src/tools/build_map.py fir-ember-shrine-b1

The lava sluices (M2 toggles, M6 patches; design sheet ~/temp/ff-game/cs4/design/site_14.md 3, 4, with CS-L66's
mirrored plan): a wheel sends the side vent's lava down one of two channels, and the other cools to a black crust that
can be walked. Sluice A, in the entrance hall, swaps the west channel (unset running) and the east channel (unset
crust): unset the east wing, the keepers' cells and their two chests; set the west wing. In the west wing sluice B
swaps the north channel (unset running; the north gallery and the stair down beyond it) and the alcove channel (unset
crust; a chest alcove). So the way on asks A set and B set.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import EMBER_1, OUT, SiteFloor, chest, cs4, swap, table_lines  # noqa: E402

N, BAND = 14, "B5"
A, B = "CS14_SLUICE_A", "CS14_SLUICE_B"
NOTE = ("Concept: the fire-keepers' shrine cut into the Cinder Wall, a side vent's lava led through channels of dressed "
        "stone by iron sluice gates.\n"
        "Distinct: a hall of basalt and flame glyphs; channels of molten lava or black crust; iron gates raised or "
        "lowered on the walls at their heads; the keepers' cells with their bones and steles.\n"
        "Topology: the door -> the hall (sluice A); A unset: the east channel's crust -> the keepers' cells; A set: "
        "the west channel's crust -> the west wing (sluice B); B unset: the alcove; B set: the north channel -> the "
        "north gallery and the stair down.")
W, H = 56, 40


def rect(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


WEST, EAST = rect(16, 32, 21, 33), rect(34, 32, 39, 33)
NORTH, ALCOVE = rect(5, 17, 6, 23), rect(14, 17, 15, 23)


def wheel(f, flag: str, x: int, y: int, off: str, on: str) -> None:
    """A sluice wheel's look: its pointer at the running channel (`off` unset, `on` set)."""
    f.look(x, y, {"condition": flag, "text": [f"An iron sluice wheel, its pointer at {on.upper()}.",
                                              f"Turn it to {off.upper()}?"]},
           {"text": [f"An iron sluice wheel, its pointer at {off.upper()}.", f"Turn it to {on.upper()}?"]},
           toggleFlag=flag,
           onText=[f"Iron grinds. The {off} gate drops and its channel darkens to a crust; the {on} gate lifts and "
                   "the fire pours down it."],
           offText=[f"Iron grinds. The {on} gate drops and its channel darkens to a crust; the {off} gate lifts and "
                    "the fire pours down it."])


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-ember-shrine-b1", "The Ember Shrine B1", W, H, script="fire/ember_b1.py", place="ember",
                  exit_to=(OUT, "fir_ember"))
    g = f.g
    for r in ((22, 30, 33, 36),                                # the entrance hall
              (27, 37, 28, H - 1),                             # the way in from the door
              (4, 24, 15, 36),                                 # the west wing
              (40, 26, 51, 36),                                # the east wing, the keepers' cells
              (3, 8, 9, 16),                                   # the north gallery
              (13, 12, 17, 16)):                               # the alcove
        g.carve(*r, "-")
    for c in WEST + EAST + NORTH + ALCOVE:
        g.set(*c, "-")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "fir_ember"} for x in (27, 28)]
    # A: unset the east channel crust and the west running; set they trade. B: unset the alcove crust, north running.
    swap(f, A, EAST, WEST, open_="_", shut="≈", props=[
        ("wheel_west", "wheel_east", 25, 30, 1, 2, {"behind_rows": 0}),
        ("sluice_raised", "sluice_lowered", 22, 28, 2, 2, {"on_wall": True}),
        ("sluice_lowered", "sluice_raised", 32, 28, 2, 2, {"on_wall": True})])
    swap(f, B, ALCOVE, NORTH, open_="_", shut="≈", props=[
        ("wheel_west", "wheel_east", 10, 24, 1, 2, {"behind_rows": 0}),
        ("sluice_raised", "sluice_lowered", 7, 22, 2, 2, {"on_wall": True}),
        ("sluice_lowered", "sluice_raised", 12, 22, 2, 2, {"on_wall": True})])
    wheel(f, A, 25, 31, "west", "east")
    wheel(f, B, 10, 25, "north", "alcove")
    # the hints (L5): the keepers' tablet by wheel A, the carved arrow by the north channel
    f.deco(cs4("keepers_tablet", 1, 2), 28, 28, on_wall=True)
    f.look(28, 29, "A tablet of the fire-keepers: \"WE LEAD THE FIRE.\"",
           "\"Shut a gate and its channel cools to stone; the fire takes the other way.\"")
    f.deco(cs4("flame_glyph", 1, 2), 9, 22, on_wall=True)
    f.look(9, 23, "A flame glyph with an arrow cut under it, pointing up the west channel: \"TO THE HEARTH.\"",
           "Beside the east channel, a smaller glyph: \"STORES.\"")
    # the hall's fire and the keepers' cells
    for x in (24, 31):
        f.deco(cs4("lava_spout", 1, 2), x, 28, on_wall=True)
    f.deco(cs4("obsidian_brazier", 1, 2), 22, 34)
    f.deco(cs4("obsidian_brazier", 1, 2), 33, 34)
    f.deco(cs4("keeper_remains", 2, 1), 41, 27)
    f.deco(cs4("keepers_stele", 1, 2), 47, 26)
    f.look(47, 27, "A keeper's stele: \"I fed the fire forty years. Now let it feed itself.\"",
           "The name is burnt away.")
    f.deco(cs4("ash_urns"), 50, 27)
    f.deco(cs4("coal_pan"), 44, 35)
    f.deco(cs4("ash_urns"), 4, 35)
    f.deco(cs4("spirit_crystal", 1, 2), 3, 8)
    f.stairs_down(5, 9, "fir-ember-shrine-b2", "arrival")
    f.npcs += [chest(N, BAND, "hall", 33, 36), chest(N, BAND, "cell_west", 42, 28),
               chest(N, BAND, "cell_east", 51, 28), chest(N, BAND, "alcove", 17, 13),
               chest(N, BAND, "gallery", 9, 15)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [27, 37], "from_b2": [6, 12], "r_west": [8, 30], "r_alcove": [15, 14]}
    print(f.write_floor("The Ember Shrine B1: the channel hall, its two wings and the sluices.\n" + NOTE, ents,
                        table=EMBER_1, roots=["from_b2", "r_west", "r_alcove"], backdrop="magma_temple"))


if __name__ == "__main__":
    main()
