"""The Sand-Keel, the engine deck and the keel (docs/CLASSIC_SITES_PLAN.md 7.1 site 12, cs12; band B5) ->
assets-src/maps/fir-sand-keel-3.yaml.

  python3 -I assets-src/tools/layouts/fire/keel_3.py && python3 -I assets-src/tools/build_map.py fir-sand-keel-3

The ladder from the middle deck comes down into the crew hall. Valve D works the last pair (design sheet
~/temp/ff-game/cs4/design/site_12.md 5): unset the engine room is clear (its nook, a chest, the aeronaut's bones) and
the keel hold choked; set the engine room chokes and the keel hold clears, the way down to the keel chamber where the
Keelmaw has dug its funnel through the hull. So the way on asks D set; the engine room asks it unset.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import KEEL_3, OUT, SiteFloor, chest, cs4, place, swap, table_lines  # noqa: E402

N, BAND = 12, "B5"
D = "CS12_VALVE_D"
NOTE = ("Concept: the sky-ship's engine deck over its keel; the hull is broken under the keel, where a great antlion "
        "has dug its funnel into the ship.\n"
        "Distinct: the crew hall with valve D; the engine room's boiler coil, its nook and an aeronaut's bones; the "
        "keel hold choked or clear; the keel chamber's ribs and the Keelmaw's funnel.\n"
        "Topology: the ladder -> the crew hall (valve D); D unset: the engine room -> its nook; D set: the keel hold "
        "-> the arch (the Keelmaw) -> the keel chamber (the boss chest).")
W, H = 44, 34
BOSS = (21, 26)
BOILER = (35, 7)                                               # its 2x2 cells stand outside the swap (no sand on it)
ENGINE = [(x, y) for y in range(4, 13) for x in range(32, 38)
          if not (BOILER[0] <= x <= BOILER[0] + 1 and BOILER[1] <= y <= BOILER[1] + 1)]
KEEL = [(x, y) for y in range(14, 25) for x in range(12, 32)]
VALVE_ON = "The wheel turns hard. Sand thunders into the engine room, and the keel hold's chutes run dry."
VALVE_OFF = "The wheel turns back. Sand thunders into the keel hold, and the engine room's chutes run dry."


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-sand-keel-3", "The Sand-Keel, Engine Deck", W, H, script="fire/keel_3.py", place="keel",
                  exit_to=(OUT, "fir_sandkeel"))
    g = f.g
    for r in ((14, 4, 29, 10),                                 # the crew hall
              (30, 7, 31, 8),                                  # the engine room's door
              (38, 6, 41, 9),                                  # the engine nook
              (21, 11, 22, 13),                                # the hatch down to the keel hold
              (21, 25, 21, 26),                                # the arch into the keel chamber
              (8, 19, 11, 22),                                 # the keel hold's alcove (the shipwright's locker)
              (14, 27, 29, 31),                                # the keel chamber
              (32, 4, 37, 12), (12, 14, 31, 24)):              # the engine room, the keel hold
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_up(20, 2, "fir-sand-keel-2", "from_d3")
    # D: unset the engine room clear and the keel hold choked; set they trade
    swap(f, D, ENGINE, KEEL, open_="_", shut="≈", props=[
        ("valve_aft", "valve_fore", 16, 4, 1, 2, {"behind_rows": 0}),
        ("chute_dry", "chute_pouring", 34, 2, 1, 2, {"on_wall": True}),
        ("chute_pouring", "chute_dry", 23, 12, 1, 2, {"on_wall": True}),
        ("chute_pouring", "chute_dry", 20, 12, 1, 2, {"on_wall": True})])
    f.look(16, 5, {"condition": D, "text": ["A brass sand-valve. Its gauge needle points to ENGINE.", "Turn it to KEEL?"]},
           {"text": ["A brass sand-valve. Its gauge needle points to KEEL.", "Turn it to ENGINE?"]},
           toggleFlag=D, onText=[VALVE_ON], offText=[VALVE_OFF])
    f.deco(cs4("engineer_slate", 1, 2), 18, 4, behind_rows=0)
    f.look(18, 5, "The chief's slate: \"Keel hatch under the hall. If the keel is choked, send the sand to the engine.\"",
           "Under it, scratched deep: \"It is in the keel. Do not open the keel.\"")
    f.deco(cs4("hammock_row", 2, 1), 25, 3, on_wall=True)
    f.deco(cs4("porthole_shaft", 1, 2), 28, 2, on_wall=True)
    f.deco(cs4("cargo_crates"), 14, 10)
    place(f, "barrels", 29, 10)
    # the engine room and its nook
    f.deco(cs4("boiler_coil", 2, 2), *BOILER, behind_rows=0)
    f.look(35, 8, "The boiler's coil is cold. Sand has packed its fire-box.", "A brass plate: ZEPHYR, OUT OF MELMOND YARD.")
    f.deco(cs4("aeronaut_remains", 2, 1), 39, 9)
    f.look(40, 5, "An aeronaut's goggles hang on a peg. The log beside them ends:",
           "\"Something under the keel answers when the engine turns. We have stopped the engine.\"")
    # the keel hold and the chamber
    f.deco(cs4("keel_rib", 1, 2), 9, 17, on_wall=True)
    f.deco(cs4("cargo_crates"), 11, 19)
    f.look(22, 25, "The keel plates are torn open here, bent inward. Sand drains down into the dark.",
           "Something below is breathing.")
    f.boss(*BOSS, ["keelmaw", "scorpion", "scorpion"], "The Keelmaw rises out of its funnel, mandibles wide!")
    f.deco(cs4("antlion_funnel", 3, 3), 23, 29)
    f.deco(cs4("keel_rib", 1, 2), 15, 29)
    f.deco(cs4("keel_rib", 1, 2), 28, 29)
    f.deco(cs4("bone_heap"), 17, 30)
    f.deco(cs4("sand_heap"), 19, 31)
    f.npcs += [chest(N, BAND, "engine_nook", 41, 8), chest(N, BAND, "keel_alcove", 9, 21, last=True),
               chest(N, BAND, "keel", 28, 28, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [20, 6], "cs12_anchor_aeronaut": [40, 8], "r_keel": [17, 28], "r_keel_alcove": [10, 21]}
    print(f.write_floor("The Sand-Keel, Engine Deck: the crew hall, the engine room, the keel hold and the keel.\n"
                        + NOTE, ents, table=KEEL_3, roots=["cs12_anchor_aeronaut", "r_keel", "r_keel_alcove"], backdrop="desert"))


if __name__ == "__main__":
    main()
