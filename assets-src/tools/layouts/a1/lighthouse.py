"""The beacon tower, floors 1F-3F (docs/CLASSIC_SITES_PLAN.md 7.1 site 3, cs03; band B1; atlas amendment Q13) ->
assets-src/maps/a1-lighthouse-1f.yaml, -2f.yaml, -3f.yaml.

  python3 -I assets-src/tools/layouts/a1/lighthouse.py && python3 -I assets-src/tools/build_map.py a1-lighthouse-1f a1-lighthouse-2f a1-lighthouse-3f

Pravoka's old signal tower on the shore below the harbour (the world door `a1_lighthouse`, open from the start).
1F is the base with its storerooms and the stair down to the smugglers' cove; 2F the keepers' quarters; 3F the lamp
room, where the brazier lever (M2, `setFlag`, once) lights the beacon and sets CS03_BEACON: on the world map the
causeway to the cove islet rises (M13, the patch `a1_cs03_causeway`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import CRYPT, OUT, TOWER, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 3
BEACON = f"CS{N:02d}_BEACON"
W, H = 36, 28
TOPOLOGY = ("Topology: 1F (the shore door) -> the stair up to 2F and the stair down to the grotto (a ledge over the "
            "cove's water, a dead end); 2F -> 3F; 3F's brazier lights the beacon (the causeway to the islet); the cove "
            "B1 is entered only from its islet door -> B2 (the boss).")
NOTES = {
    "1f": ("Concept: the base of Pravoka's old signal tower, its storerooms stripped by Bikke's deserters, who use the "
           "stair under it to reach their cave.\n"
           "Distinct: a round hall under the stair; a cellar room with a stair down into the rock; a powder store.\n"),
    "2f": ("Concept: the keepers' quarters of the signal tower, left in haste when the pirates came.\n"
           "Distinct: a bunk room of overturned cots; a chart room with the Aldi's soundings on the wall; a stair "
           "wound round the tower's core.\n"),
    "3f": ("Concept: the lamp room at the top of the signal tower, where the great brazier was lit to guide ships "
           "into Pravoka.\n"
           "Distinct: a brazier on a raised floor in the middle of the room; a gallery of windows on the Aldi; the "
           "lever that feeds the brazier its oil.\n"),
}


def floor(level: str, name: str) -> SiteFloor:
    return SiteFloor(N, f"a1-lighthouse-{level}", name, W, H, script="a1/lighthouse.py", mats=CRYPT,
                     exit_to=(OUT, "a1_lighthouse"))


def stairwell(f: SiteFloor, x: int, y: int, to_map: str, to_ent: str) -> None:
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], x, y, walkable_rows=[0])
    f.transitions += [{"x": x + i, "y": y, "targetMap": to_map, "targetEntrance": to_ent} for i in (0, 1)]


def base() -> tuple[SiteFloor, dict]:
    f = floor("1f", "Beacon Tower 1F")
    g = f.g
    for r in ((10, 14, 25, 25), (17, 26, 18, H - 1), (12, 6, 23, 11), (17, 12, 18, 13), (2, 15, 7, 24),
              (8, 19, 9, 19), (28, 15, 33, 24), (26, 19, 27, 19)):
        g.carve(*r, "-")
    for x, y in ((11, 24), (24, 15), (3, 16), (32, 23)):
        g.set(x, y, "%")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "a1_lighthouse"} for x in (17, 18)]
    f.stairs_up(17, 4, "a1-lighthouse-2f", "from_1f")
    stairwell(f, 3, 21, "a1-lighthouse-grotto", "arrival")   # CS-1 fix: the grotto, not the cove
    for x, y in ((29, 16), (30, 16), (12, 15)):
        place(f, "barrels", x, y)
    place(f, "barrel_tipped", 23, 24)
    place(f, "wall_torch", 14, 12)
    place(f, "wall_torch", 21, 12)
    f.look(16, 13, "A painted board hangs over the arch: \"PRAVOKA LIGHT. Keep the fire, keep the fleet.\"",
           "Someone has carved a skull and crossed cutlasses under it.")
    f.look(1, 20, "Steps cut in the rock go down into the dark. Salt air comes up them.",
           "The keepers' old stair, down to the sea grotto under the tower.")
    f.look(34, 20, "The powder store is empty but for a smell of brimstone.", "Whoever emptied it took the barrels to sea.")
    f.npcs += [chest(N, "powder_store", 33, 17)]
    return f, {"arrival": [17, H - 2], "from_2f": [19, 6], "from_cove": [5, 21]}


def quarters() -> tuple[SiteFloor, dict]:
    f = floor("2f", "Beacon Tower 2F")
    g = f.g
    for r in ((10, 8, 25, 19), (2, 8, 7, 19), (8, 13, 9, 13), (28, 8, 33, 19), (26, 13, 27, 13), (13, 22, 22, 25),
              (17, 20, 18, 21)):
        g.carve(*r, "-")
    for x, y in ((3, 18), (11, 9), (32, 9)):
        g.set(x, y, "%")
    g.faces(2)
    stairwell(f, 17, 24, "a1-lighthouse-1f", "from_2f")
    f.stairs_up(17, 6, "a1-lighthouse-3f", "from_2f")
    for x in (3, 5):
        place(f, "barrel_tipped", x, 10)
    place(f, "bookshelf_ruined", 30, 8)
    place(f, "wall_torch", 12, 6)
    place(f, "wall_torch", 23, 6)
    f.look(34, 14, "A chart of the Aldi is pinned to the wall, its soundings marked in a careful hand.",
           "Someone has drawn a ring round a rock below the tower and written \"the cove\".")
    f.look(1, 14, "The keepers' cots lie overturned, their blankets slashed.", "A child's wooden boat lies under one of them.")
    f.look(17, 21, "The stair winds round the tower's core, worn hollow in the middle of each step.",
           "Up: the lamp room. Down: the base.")
    f.npcs += [chest(N, "chart_room", 33, 18)]
    return f, {"from_1f": [19, 25], "from_3f": [19, 8]}


def lamp_room() -> tuple[SiteFloor, dict]:
    f = floor("3f", "Beacon Tower 3F")
    g = f.g
    for r in ((8, 8, 27, 21), (13, 22, 22, 24)):
        g.carve(*r, "-")
    g.rect(15, 12, 20, 16, "+")             # the raised floor round the brazier
    g.faces(2)
    stairwell(f, 17, 23, "a1-lighthouse-2f", "from_3f")
    # CS-1 fix: the brazier stands cold and grey until the beacon is lit; then the patch repaints it lit and its flame
    # light burns (the flame ambient on CS03_BEACON)
    f.deco(art("beacon_lamp_unlit", 1, 2), 17, 13, behind_rows=0)   # CS-1 art: all below, so the patch repaints it whole
    f.patch("cs03_beacon_fire", BEACON, [(17, 13), (17, 14)], ground="+", terrain=1,
            objects=[{"type": "deco", "parts": art("beacon_lamp_lit", 1, 2), "x": 17, "y": 13, "behind_rows": 0}])
    f.ambient.append({"kind": "flame", "x": 17, "y": 13, "ox": 23, "oy": 22, "style": "fire", "glow": 40,
                      "requiredFlag": BEACON})
    place(f, "cobweb", 9, 6)
    place(f, "cobweb", 26, 6)
    f.inspect.append({"x": 17, "y": 14, "text": [
        {"condition": BEACON, "text": ["The beacon roars in its cage. Its light runs out over the Aldi to the islet below.",
                                       "On the shore, a causeway of old stones has risen out of the shallows."]},
        {"text": ["The great brazier is cold, its oil pipe stopped with a wooden plug.", "Pull the plug and light it?"]}],
        "setFlag": BEACON, "once": True,
        "onText": ["You pull the plug. Oil gushes into the brazier, and the beacon catches with a roar.",
                   "Far below, the sea draws back from a line of old stones: a causeway to the islet."]})
    f.deco([["lectern"]], 21, 14)
    f.look(21, 14, "The keeper's log lies open on its stand. The last line reads: \"Pulled the plug, lit the beacon.\"",
           "\"The old road showed by the islet before the first watch was out.\"")
    f.look(8, 7, "Through the gallery windows the Aldi lies grey under the clouds.",
           "A small islet sits off the shore below the tower, a dark cave mouth in its side.")
    f.look(27, 7, "Scratched in the window frame: \"When the light burns, the old road rises.\"",
           "Under it, in another hand: \"So does the tide. Don't dawdle.\"")
    f.npcs += [chest(N, "lamp_room", 26, 20)]
    return f, {"from_2f": [19, 23]}


def main() -> None:
    for level, build in (("1f", base), ("2f", quarters), ("3f", lamp_room)):
        f, ents = build()
        print(table_lines(f.npcs))
        roots = [e for e in ents if e != next(iter(ents))]
        print(f.write_floor(f"{f.name}: the old signal tower by Pravoka.\n" + NOTES[level] + TOPOLOGY, ents,
                            table=TOWER, roots=roots or None))


if __name__ == "__main__":
    main()
