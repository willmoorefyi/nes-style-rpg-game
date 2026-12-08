"""Webwood B1, the hollow (docs/CLASSIC_SITES_PLAN.md 7.1 site 7, cs07; band B3) -> assets-src/maps/elf-webwood-b1.yaml.

  python3 -I assets-src/tools/layouts/elf/webwood_b1.py && python3 -I assets-src/tools/build_map.py elf-webwood-b1

The roots under the great hollow oak: the root steps come down from its hollow into a tunnel. The hollow web (east,
optional) closes the burned hollow where webwort grows; the root cellar and the deep tunnel are open side ways; the
nest web (south) closes the Broodmother's nest. Both webs burn with the torch from the thicket's camp (M2).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_elf_common import HOLLOW, OUT, SiteFloor, chest, cs2, place, table_lines  # noqa: E402
from webwood import WEB_TEXT, burn  # noqa: E402

N = 7
NOTE = ("Concept: the root tunnels under the great hollow oak of Webwood, where the Broodmother made her nest among "
        "the bones of the woodcutters.\n"
        "Distinct: walls of living wood grain and roots; root steps climbing to the oak's hollow; a burned hollow where "
        "bitter webwort grows from the ash; a silk nest wider than a cart behind the last web.\n"
        "Topology: the root steps (from the oak) -> the root tunnel (the root cellar west, the deep tunnel far west, the "
        "east cave) -> the hollow web east (the burned hollow) and the nest web south -> the boss's passage -> the nest.")
W, H = 40, 32
HOLLOW_WEB, NEST_WEB = (22, 4), (18, 13)
BOSS = (18, 15)


def web(f: SiteFloor, flag: str, pid: str, x: int, y: int) -> None:
    f.deco(cs2("web_whole"), x, y, behind_rows=0, on_wall=True)
    f.patch(pid, flag, [(x, y)], objects=[{"type": "deco", "parts": cs2("web_burned"), "x": x, "y": y, "block": False}])
    f.inspect.append({"x": x, "y": y, **burn(flag, WEB_TEXT["before"], WEB_TEXT["blocked"], WEB_TEXT["pulled"],
                                            WEB_TEXT["after"])})


def build() -> SiteFloor:
    f = SiteFloor(N, "elf-webwood-b1", "Webwood: the Hollow", W, H, script="elf/webwood_b1.py", place="hollow",
                  exit_to=(OUT, "elf_webwood"))
    g = f.g
    for r in ((16, 2, 20, 4), (21, 4, 21, 4), (23, 3, 33, 5), (18, 5, 19, 12), (10, 7, 16, 9), (17, 8, 17, 8),
              (3, 11, 7, 13), (8, 12, 17, 12), (20, 10, 25, 10), (26, 8, 34, 14), (18, 14, 18, 15), (13, 16, 24, 20)):
        g.carve(*r, "-")
    for x, y in ((24, 5), (12, 9), (4, 13), (30, 13), (14, 20), (33, 9)):
        g.set(x, y, "%")
    g.faces(2)
    # the root steps up into the oak's hollow (walkable, drawn: the way back up)
    f.deco(cs2("root_steps_up"), 18, 2, block=False)
    f.transitions.append({"x": 18, "y": 2, "targetMap": "elf-webwood", "targetEntrance": "from_b1"})
    web(f, f"CS{N:02d}_WEB_HOLLOW", "cs07_web_hollow", *HOLLOW_WEB)
    web(f, f"CS{N:02d}_WEB_NEST", "cs07_web_nest", *NEST_WEB)
    f.boss(*BOSS, ["broodmother", "black_widow", "black_widow"], "The Broodmother drops from the dark above her nest!")
    f.deco(cs2("brood_nest", 2, 2), 15, 17)
    f.deco(cs2("webwort"), 27, 3)
    f.look(27, 3, "Pale, bitter-smelling fronds push up through the ash where the web burned.",
           "Webwort. Elfheim's gardener would want some.")
    f.deco(cs2("cocoon", 1, 2), 30, 8)
    f.deco(cs2("cocoon", 1, 2), 22, 16)
    for x, y in ((11, 8), (5, 11), (28, 13), (24, 19), (13, 19), (32, 4)):
        place(f, "bone_pile", x, y)
    place(f, "skull", 6, 13)
    place(f, "mushrooms_glow", 34, 11)
    f.look(17, 2, "Roots as thick as a man climb to the oak's hollow overhead.", "Grey daylight shows at the top.")
    f.look(20, 2, "The tunnel walls are living wood, the grain curling round you like water.",
           "Threads of web run along every crack.")
    f.look(17, 13, "Beyond the web the tunnel drops away into a reek of old blood.",
           "Something vast shifts its weight in the dark below.")
    f.look(9, 11, "A tunnel bored by roots runs west into the dark.", "Bones lie in it, still in woodcutters' boots.")
    f.npcs += [chest(N, "burned_hollow", 33, 4), chest(N, "root_cellar", 11, 7), chest(N, "deep_tunnel", 3, 12, last=True),
               chest(N, "nest", 21, 17, boss=True)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [18, 3], "burned_hollow": [25, 4], "nest_passage": [18, 14], "nest": [19, 17],
            "cs07_anchor_apothecary": [29, 4], "cs07_anchor_beastmaster": [19, 18]}
    print(f.write_floor("Webwood B1: the hollow under the great oak; the Broodmother's nest.\n" + NOTE, ents,
                        table=HOLLOW, roots=["burned_hollow", "nest_passage", "nest"], backdrop="dark_forest"))


if __name__ == "__main__":
    main()
