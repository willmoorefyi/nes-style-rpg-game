"""The Sand-Keel, the middle deck (docs/CLASSIC_SITES_PLAN.md 7.1 site 12, cs12; band B4) ->
assets-src/maps/fir-sand-keel-2.yaml.

  python3 -I assets-src/tools/layouts/fire/keel_2.py && python3 -I assets-src/tools/build_map.py fir-sand-keel-2

The ladder from the forecastle comes down at the west end of the gangway, the ship's long passage. Four holds open off
it, two each side, worked in pairs by valves B and C (design sheet ~/temp/ff-game/cs4/design/site_12.md 4):
- B: the north-fore hold (unset choked; set clear: its nook and chest) against the south-fore hold (unset clear: the
  bilge crawl east to the south-aft hold, and a chest in it);
- C: the north-aft hold (unset clear: its nook and chest) against the south-aft hold (unset choked; set clear). The
  south-aft hold's own door off the gangway is stove in: it is reached only by the bilge crawl, and its nook holds
  the ladder down. So the way on asks B unset and C set.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import KEEL_2, OUT, SiteFloor, chest, cs4, place, swap, table_lines  # noqa: E402

N, BAND = 12, "B4"
B, C = "CS12_VALVE_B", "CS12_VALVE_C"
NOTE = ("Concept: the sky-ship's cargo deck, four holds off one gangway, the sand still pouring between them as the "
        "valves send it.\n"
        "Distinct: a long gangway with two valves; holds choked to the beams or swept clear; a bulkhead stove in by the "
        "sand; the bilge crawl under the south holds.\n"
        "Topology: the ladder -> the gangway (valves B, C); B unset: the south-fore hold -> the bilge crawl -> the "
        "south-aft hold (C set) -> its nook and the ladder down; B set: the north-fore nook; C unset: the north-aft "
        "nook.")
W, H = 48, 36


def hold(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


NF, SF, NA, SA = hold(8, 6, 18, 12), hold(8, 23, 18, 28), hold(30, 6, 40, 12), hold(30, 23, 39, 28)


def valve(f, flag: str, x: int, fill: str, empty: str) -> None:
    on = f"The wheel turns hard. Sand thunders into the {fill} hold, and the {empty} hold's chutes run dry."
    off = f"The wheel turns back. Sand thunders into the {empty} hold, and the {fill} hold's chutes run dry."
    f.look(x, 17, {"condition": flag, "text": [f"A brass sand-valve. Its gauge needle points to {fill.upper()}.",
                                               f"Turn it to {empty.upper()}?"]},
           {"text": [f"A brass sand-valve. Its gauge needle points to {empty.upper()}.", f"Turn it to {fill.upper()}?"]},
           toggleFlag=flag, onText=[on], offText=[off])


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-sand-keel-2", "The Sand-Keel, Middle Deck", W, H, script="fire/keel_2.py", place="keel",
                  exit_to=(OUT, "fir_sandkeel"))
    g = f.g
    for r in ((4, 16, 44, 19),                                 # the gangway
              (8, 2, 11, 5), (37, 2, 40, 5),                   # the north nooks
              (12, 13, 13, 15), (34, 13, 35, 15),              # the north holds' doors
              (12, 20, 13, 22), (35, 20, 36, 22),              # the south holds' doors (south-aft: stove in)
              (19, 27, 29, 28),                                # the bilge crawl
              (40, 23, 44, 28),                                # the south-aft nook (the ladder down)
              (8, 6, 18, 12), (30, 6, 40, 12), (8, 23, 18, 28), (30, 23, 39, 28)):   # the holds
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_up(5, 14, "fir-sand-keel-1", "from_d2")
    # B: unset the south-fore hold clear, the north-fore choked; C: unset the north-aft clear, the south-aft choked
    swap(f, B, SF, NF, open_="_", shut="≈", props=[
        ("valve_fore", "valve_aft", 10, 16, 1, 2, {"behind_rows": 0}),
        ("chute_pouring", "chute_dry", 10, 2, 1, 2, {"on_wall": True}),
        ("chute_dry", "chute_pouring", 15, 23, 1, 2, {"on_wall": True})])
    swap(f, C, NA, SA, open_="_", shut="≈", props=[
        ("valve_aft", "valve_fore", 32, 16, 1, 2, {"behind_rows": 0}),
        ("chute_dry", "chute_pouring", 38, 2, 1, 2, {"on_wall": True}),
        ("chute_pouring", "chute_dry", 41, 23, 1, 2, {"on_wall": True})])
    valve(f, B, 10, "south-fore", "north-fore")
    valve(f, C, 32, "north-aft", "south-aft")
    # the south-aft hold's door, stove in (the bilge crawl is its only way)
    f.deco(cs4("bulkhead_burst", 2, 2), 35, 21)
    f.look(36, 20, "The bulkhead is stove in. Planks and packed sand jam the doorway to the beams.",
           "Somewhere under the deck, sand is running.")
    f.look(20, 26, "A low crawl under the beams, the bilge. It runs east under the south holds.",
           "Daylight shows at the far end, where the aft hold is.")
    f.deco(cs4("engineer_slate", 1, 2), 26, 16, behind_rows=0)
    f.look(8, 16, "A brass plate riveted to the bulkhead: \"FORE VALVE. NORTH HOLD OR SOUTH HOLD, NEVER BOTH.\"",
           "\"The chutes of the hold it fills pour; the other runs dry.\"")
    f.look(26, 17, "The slate: \"Ladder to the engine deck: SOUTH-AFT nook. Its door caved. Go by the bilge.\"",
           "\"Keep the south-fore hold clear for the crawl.\"")
    f.deco(cs4("hammock_row", 2, 1), 22, 15, on_wall=True)
    f.deco(cs4("porthole_shaft", 1, 2), 42, 14, on_wall=True)
    f.deco(cs4("deck_cannon", 2, 1), 41, 18)
    f.deco(cs4("cargo_crates"), 8, 5)
    place(f, "barrel_tipped", 40, 5)
    f.deco(cs4("sand_heap"), 24, 28)
    f.stairs_down(42, 26, "fir-sand-keel-3", "arrival")
    f.npcs += [chest(N, BAND, "nf_nook", 9, 4), chest(N, BAND, "na_nook", 39, 4), chest(N, BAND, "bilge", 27, 27)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [7, 16], "from_d3": [44, 28], "r_nf_nook": [10, 5], "r_bilge": [20, 27]}
    print(f.write_floor("The Sand-Keel, Middle Deck: the gangway, the four holds and the bilge crawl.\n" + NOTE, ents,
                        table=KEEL_2, roots=["from_d3", "r_nf_nook", "r_bilge"], backdrop="desert"))


if __name__ == "__main__":
    main()
