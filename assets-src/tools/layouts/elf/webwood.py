"""Webwood (docs/CLASSIC_SITES_PLAN.md 7.1 site 7, cs07; band B3, S7-S10) -> assets-src/maps/elf-webwood.yaml.

  python3 -I assets-src/tools/layouts/elf/webwood.py && python3 -I assets-src/tools/build_map.py elf-webwood

The river-cut wood west of the marsh road (the world door `elf_webwood`), choked with webs since a brood came up out
of the delta. A web closes the cart track; the woodcutters' board points west to their camp, where one dry torch
hangs on the rack (`CS07_TORCH`, M2). The torch burns every web (levers needing the torch): the track web, the glade
web, the brood web (an ambush behind it) and the great web over the hollow oak's mouth, the only way down to B1.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import OUT, THICKET, SiteFloor, chest, cs2, place, table_lines  # noqa: E402

N = 7
NOTE = ("Concept: the woodcutters' wood west of the marsh road, its tracks closed by webs as thick as rope since a "
        "brood came up out of the delta; their camp lies silent, and the great hollow oak at its heart is sheeted in web.\n"
        "Distinct: a cart track winding through a grey-webbed wood; the abandoned woodcutters' camp with its torch rack; "
        "webs drawn whole and burned once fired; the great oak whose hollow hides root steps down.\n"
        "Topology: the door -> the cart track -> the junction (the deer path west to the camp and its torch) -> the track "
        "web -> the heart clearing (the glade web east, the brood web west) -> the great web -> B1 (the hollow).")
W, H = 56, 44
TORCH, FT = (7, 18), f"CS{N:02d}_TORCH"
TRACK_WEB, GLADE_WEB = (25, 11), (37, 6)
BROOD_WEB = [(12, 6), (12, 7)]
GREAT = [(23, 3), (24, 3), (23, 4), (24, 4)]
AMBUSH = (11, 6)
WEB_TEXT = {
    "blocked": ["A web as thick as rope closes the way, from trunk to trunk.", "Steel only tangles in it. It would take fire to clear."],
    "before": ["The web hangs across the way. Burn it?"],
    "pulled": ["The web flares and shrivels to black threads. The way is clear."],
    "after": ["Burned threads hang from the trunks."],
}


def burn(flag: str, before: list[str], blocked: list[str], pulled: list[str], after: list[str]) -> dict:
    """A web: a lever that needs the torch and burns once."""
    return {"text": [{"condition": flag, "text": after}, {"text": before}], "requiredFlag": FT, "setFlag": flag,
            "once": True, "blockedText": blocked, "onText": pulled}


def web(f: SiteFloor, flag: str, pid: str, x: int, y: int) -> None:
    """A 1x1 web on its blocking cell, burned away (walkable, the burned art) while its flag is set."""
    f.deco(cs2("web_whole"), x, y, behind_rows=0, on_wall=True)
    f.patch(pid, flag, [(x, y)], objects=[{"type": "deco", "parts": cs2("web_burned"), "x": x, "y": y, "block": False}])
    f.inspect.append({"x": x, "y": y, **burn(flag, WEB_TEXT["before"], WEB_TEXT["blocked"], WEB_TEXT["pulled"],
                                            WEB_TEXT["after"])})


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-webwood", "Webwood", W, H, script="elf/webwood.py", place="thicket",
                  exit_to=(OUT, "elf_webwood"))
    g = f.g
    for r in ((4, 5, 10, 8), (11, 6, 11, 6), (13, 5, 36, 8), (38, 5, 50, 8), (25, 9, 25, 10), (23, 3, 24, 3),
              (10, 15, 22, 16), (5, 16, 15, 20), (32, 22, 40, 27), (14, 28, 22, 34), (30, 36, 40, 40)):
        g.carve(*r, "-")
    for r in ((24, 12, 26, 12), (23, 13, 27, 21), (24, 22, 31, 25), (28, 26, 31, 33), (23, 28, 28, 30),
              (31, 32, 42, 35), (42, 35, 46, 37), (44, 38, 46, H - 1)):
        g.carve(*r, "_")
    for x, y in ((6, 8), (15, 7), (33, 5), (48, 8), (14, 20), (36, 26), (20, 33), (39, 38), (27, 19), (45, 40)):
        g.set(x, y, "%")
    g.faces(2)
    f.transitions += [{"x": x, "y": H - 1, "targetMap": OUT, "targetEntrance": "elf_webwood"} for x in (44, 45, 46)]
    # the great oak at the wood's heart; its hollow (2x2) is the only way down, closed by the great web
    oak, gw = cs2("great_oak", 4, 4), cs2("great_web_whole", 2, 2)
    for j in (2, 3):                               # the great web hangs in the hollow (the oak's bottom centre 2x2)
        oak[j][1:3] = gw[j - 2]
    f.deco(oak, 22, 1, behind_rows=0, on_wall=True, walkable_rows=[2])   # the root steps' row behind the web
    f.look(22, 4, "The great oak of the wood, too old and too broad to fell.", "Its bark is grey with web up to the crown.")
    f.patch("cs07_great_web", f"CS{N:02d}_GREAT_WEB", GREAT, terrain=8,
            objects=[{"type": "deco", "parts": cs2("great_web_burned", 2, 2), "x": 23, "y": 3, "block": False}])
    f.transitions += [{"x": x, "y": 3, "targetMap": "elf-webwood-b1", "targetEntrance": "arrival",
                       "requiredFlag": f"CS{N:02d}_GREAT_WEB"} for x in (23,)]
    for x in (23, 24):
        f.inspect.append({"x": x, "y": 4, **burn(f"CS{N:02d}_GREAT_WEB",
            ["Layer on layer of web fills the oak's hollow like a sail.", "Burn it?"],
            ["Layer on layer of web fills the oak's hollow like a sail.", "Steel only tangles in it. It would take fire to clear."],
            ["The great web goes up in a sheet of flame. Root steps lead down into the dark of the oak."],
            ["The oak's hollow stands open. Root steps lead down into the dark."])})
    # the webs: the track web (the way on), the glade web east, the brood web west (an ambush behind it)
    web(f, f"CS{N:02d}_WEB_TRACK", "cs07_web_track", *TRACK_WEB)
    web(f, f"CS{N:02d}_WEB_GLADE", "cs07_web_glade", *GLADE_WEB)
    fb = f"CS{N:02d}_WEB_BROOD"
    f.deco(cs2("brood_web_whole", 1, 2), 12, 6, behind_rows=0, on_wall=True)
    f.patch("cs07_web_brood", fb, BROOD_WEB,
            objects=[{"type": "deco", "parts": cs2("brood_web_burned", 1, 2), "x": 12, "y": 6, "block": False}])
    for x, y in BROOD_WEB:
        f.inspect.append({"x": x, "y": y, **burn(fb,
            ["This web is hung with pale sacs the size of a fist. Something moves inside them.", "Burn it?"],
            ["This web is hung with pale sacs the size of a fist. Something moves inside them.",
             "You would need fire to get past it."],
            ["The sacs pop and hiss in the flames. Beyond the smoke, something stirs."],
            ["Split, blackened sacs lie in the ash."])})
    f.encounters_.append({"x": AMBUSH[0], "y": AMBUSH[1], "enemyIds": ["black_widow", "black_widow", "black_widow", "tarantula"],
                          "flag": f"CS{N:02d}_BROOD", "isBoss": False, "message": "Spiders pour out of the ashes!"})
    # the woodcutters' camp: the torch rack (full, then taken), tents, the cold fire, the chopping block
    f.deco(cs2("torch_rack_full", 1, 2), TORCH[0], TORCH[1] - 1)
    f.patch("cs07_torch_rack", FT, [(TORCH[0], TORCH[1] - 1), TORCH], terrain=1,
            objects=[{"type": "deco", "parts": cs2("torch_rack_taken", 1, 2), "x": TORCH[0], "y": TORCH[1] - 1}])
    f.inspect.append({"x": TORCH[0], "y": TORCH[1], "setFlag": FT, "once": True,
                      "text": [{"condition": FT, "text": ["Only the rotten torches are left in the rack."]},
                               {"text": ["A rack of pitch torches by the cold fire. Three are black with damp. One is still dry.",
                                         "Take it?"]}],
                      "onText": ["You light the torch from your tinderbox. It spits and roars, and the webs nearby curl from the heat."]})
    f.deco(cs2("woodcutter_tent", 2, 2), 11, 16)
    f.deco(cs2("woodcutter_tent", 2, 2), 5, 16)
    f.deco(cs2("cold_campfire"), 9, 18)
    f.deco(cs2("chopping_block"), 13, 19)
    f.look(9, 18, "A ring of stones and cold ash. Charred torch ends lie in it.", "The woodcutters fought back with fire.")
    f.look(12, 17, "Cut into the tent pole: a tally of days, eleven marks, then nothing.",
           "A woodcutter's tent, its flap stitched to the ground with web.")
    # the board by the track web (the hint), the scorched stump in the clearing, cocoons and bones
    f.deco(cs2("woodcutters_board", 1, 2), 21, 13, on_wall=True)   # CS-2 fix2 (L24): on the track's own west wall
    f.look(24, 11, "The track ends in a wall of web, thick as felt.",                 # CS-2 fix2: the web's hint
           "Charred strands cling at its edges, where someone once tried a torch.")
    f.look(21, 14, "A woodcutters' board, half webbed over. An arrow points west: CAMP.",
           "Under it, in a hurried hand: KEEP A TORCH LIT.")
    f.deco(cs2("cold_campfire"), 28, 7)
    f.look(28, 7, "A stump burned black. Torch ends lie round it in a ring.", "The woodcutters made their stand here.")
    for x, y in ((41, 5), (45, 7), (8, 5), (17, 29), (35, 23)):
        f.deco(cs2("cocoon", 1, 2), x, y - 1 if y > 5 else y, behind_rows=0)
    for x, y in ((40, 8), (6, 7), (19, 31), (34, 38), (38, 25)):
        place(f, "bone_pile", x, y)
    place(f, "skull", 47, 5)
    place(f, "mushrooms_glow", 15, 33)
    f.look(39, 22, "Dark trees, their crowns sheeted grey with web.", "Long bundles hang from the branches, very still.")
    f.look(36, 40, "A cart track runs north into the gloom under the webbed trees.",
           "Ruts are cut deep in the mud. No cart has passed in a long while.")
    f.npcs += [chest(N, "camp", 7, 20), chest(N, "cocoon_glade", 49, 6), chest(N, "nursery", 5, 6)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [45, H - 2], "from_b1": [23, 5], "clearing": [25, 9], "glade": [39, 6], "nursery": [7, 6], "hollow": [24, 3]}
    print(f.write_floor("Webwood: the webbed wood, the woodcutters' camp and the great oak.\n" + NOTE, ents,
                        table=THICKET, roots=["clearing", "glade", "nursery", "hollow"], backdrop="dark_forest"))


if __name__ == "__main__":
    main()
