"""The Sand-Keel, the upper deck (docs/CLASSIC_SITES_PLAN.md 7.1 site 12, cs12; treasure band B4) ->
assets-src/maps/fir-sand-keel-1.yaml.

  python3 -I assets-src/tools/layouts/fire/keel_1.py && python3 -I assets-src/tools/build_map.py fir-sand-keel-1

The stern hatch (the world door `fir_sandkeel`) drops into the stern hall of a sky-ship the desert buried. The engineers'
station beside it works valve A: the desert's sand pours through the hull's chutes into one of two holds, the fore hold
or the aft hold, and the other runs clear (design sheet ~/temp/ff-game/cs4/design/site_12.md 3, 4). With the valve at
FORE (unset) the fore hold is choked and the aft hold clear: the aft hold's nook and its chest. At AFT (set) the aft
hold chokes and the fore hold clears: the forecastle, its chest and the ladder down to the middle deck.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import KEEL_1, OUT, SiteFloor, chest, cs4, place, swap, table_lines  # noqa: E402

N, BAND = 12, "B4"
FLAG = "CS12_VALVE_A"
NOTE = ("Concept: an aeronauts' sky-ship that came down in the eastern desert and was buried to its stern rail; its "
        "sand valves still turn the desert's flow from hold to hold.\n"
        "Distinct: a stern hall under the gilded windows; the engineers' station with its valve, ballast board and "
        "slate; two holds in turn choked with poured sand or swept clear; the chutes in the hull pouring or dry.\n"
        "Topology: the hatch -> the stern hall -> the station (valve A); FORE: the aft hold -> its nook; AFT: the fore "
        "hold -> the forecastle -> the ladder down to the middle deck.")
W, H = 48, 36
FORE = [(x, y) for y in range(10, 21) for x in range(17, 31)]
AFT = [(x, y) for y in range(24, 32) for x in range(33, 40)]
VALVE_ON = "The wheel turns hard. Sand thunders down the aft chutes, and the fore hold's chutes run dry."
VALVE_OFF = "The wheel turns back. Sand thunders down the fore chutes, and the aft hold's chutes run dry."


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-sand-keel-1", "The Sand-Keel, Upper Deck", W, H, script="fire/keel_1.py", place="keel",
                  exit_to=(OUT, "fir_sandkeel"))
    g = f.g
    for r in ((18, 26, 29, 31),                                # the stern hall
              (23, 32, 24, H - 1),                             # the stern hatch
              (8, 26, 15, 31), (16, 28, 17, 29),               # the engineers' station
              (30, 28, 32, 29), (40, 24, 42, 26),              # the aft hold's door, its nook
              (23, 21, 24, 25), (23, 7, 24, 9),                # the fore hold's doors
              (20, 3, 27, 6),                                  # the forecastle
              (17, 10, 30, 20), (33, 24, 39, 31)):             # the fore hold, the aft hold
        g.carve(*r, "-")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "fir_sandkeel"} for x in (23, 24)]
    # the valve and the chutes (L4: both states drawn; L20: the chutes on the holds' walls show it past the hero);
    # unset the aft hold is clear and the fore hold choked, set they trade
    swap(f, FLAG, AFT, FORE, open_="_", shut="≈", props=[
        ("valve_fore", "valve_aft", 11, 26, 1, 2, {"behind_rows": 0}),
        ("chute_pouring", "chute_dry", 22, 8, 1, 2, {"on_wall": True}),
        ("chute_pouring", "chute_dry", 25, 8, 1, 2, {"on_wall": True}),
        ("chute_dry", "chute_pouring", 35, 22, 1, 2, {"on_wall": True}),
        ("chute_dry", "chute_pouring", 38, 22, 1, 2, {"on_wall": True})])
    f.look(11, 27, {"condition": FLAG, "text": ["A brass sand-valve. Its gauge needle points to AFT.", "Turn it to FORE?"]},
           {"text": ["A brass sand-valve. Its gauge needle points to FORE.", "Turn it to AFT?"]},
           toggleFlag=FLAG, onText=[VALVE_ON], offText=[VALVE_OFF])
    # the first mechanic's hints (L5): the ballast board and the slate beside the valve
    f.deco(cs4("ballast_board", 1, 2), 13, 26, behind_rows=0)
    f.look(13, 27, "A ballast board: two holds drawn as scales, a valve between them.",
           "FILL ONE HOLD, THE OTHER EMPTIES. KEEP HER TRIM.")
    f.deco(cs4("engineer_slate", 1, 2), 9, 26, behind_rows=0)
    f.look(9, 27, "The engineer's slate. Chalked arrows run from a valve to the fore hold and the aft hold.",
           "Under them: \"Ladder in the forecastle. Clear the fore hold to reach it.\"")
    # the stern hall: the gilded windows' light, the crew's hammocks, the cargo
    f.deco(cs4("porthole_shaft", 1, 2), 20, 24, on_wall=True)
    f.deco(cs4("porthole_shaft", 1, 2), 27, 24, on_wall=True)
    f.deco(cs4("hammock_row", 2, 1), 24, 24, on_wall=True)
    f.deco(cs4("cargo_crates"), 19, 30)
    f.deco(cs4("sand_heap"), 22, 31)
    f.deco(cs4("keel_rib", 1, 2), 29, 26)
    f.look(25, 33, "Sand pours in a thin stream through the hatch above.", "The ship's name is carved over the door: ZEPHYR.")
    # the aft hold's nook and the forecastle
    f.deco(cs4("aeronaut_remains", 2, 1), 40, 26)
    place(f, "barrels", 20, 3)
    f.deco(cs4("cargo_crates"), 27, 3)
    f.stairs_down(22, 4, "fir-sand-keel-2", "arrival")
    f.npcs += [chest(N, BAND, "stern", 28, 30), chest(N, BAND, "aft_nook", 42, 25),
               chest(N, BAND, "forecastle", 26, 6)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [23, 33], "from_d2": [25, 5]}
    print(f.write_floor("The Sand-Keel, Upper Deck: the stern hall, the engineers' station and the two holds.\n" + NOTE,
                        ents, table=KEEL_1, roots=["from_d2", [41, 25]], backdrop="desert"))


if __name__ == "__main__":
    main()
