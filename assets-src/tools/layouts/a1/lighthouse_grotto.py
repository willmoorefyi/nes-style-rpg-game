"""The beacon tower's sea grotto (docs/CLASSIC_SITES_PLAN.md 7.1 site 3, cs03; band B1; CS-1 fix, CS-L26) ->
assets-src/maps/a1-lighthouse-grotto.yaml.

  python3 -I assets-src/tools/layouts/a1/lighthouse_grotto.py && python3 -I assets-src/tools/build_map.py a1-lighthouse-grotto

The keepers' old stair under the tower ends on a rock ledge over the cove's black water. Across it the islet and the
smugglers' cave mouth are in plain view, and nothing crosses: the cove is entered only from the islet's own door,
once the beacon has raised the causeway (user playtest 2026-12-05: the tower's stair must not bypass the beacon).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import OUT, SiteFloor, place, table_lines  # noqa: E402

N = 3
NOTE = ("Concept: the sea grotto under Pravoka's signal tower, where the keepers once kept a boat to row out to the "
        "islet; the boat is gone and the water is too deep to wade.\n"
        "Distinct: a rock ledge at the foot of the keepers' stair; the cove's black water; the islet and the smugglers' "
        "cave mouth in plain view across it, out of reach.\n"
        "Topology: the tower's stair -> the ledge (a dead end); the cove beyond the water is entered only from the "
        "islet's own door, over the beacon's causeway.")
W, H = 30, 20
ISLET = [(x, y) for y in (13, 14, 15) for x in range(11, 19)]


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-lighthouse-grotto", "Beacon Tower Grotto", W, H, script="a1/lighthouse_grotto.py", place="sea_cave",
                  exit_to=(OUT, "a1_lighthouse"))
    g = f.g
    g.carve(4, 4, 25, 8, "-")                    # the ledge
    g.rect(2, 9, 27, 17, "≈")                    # the cove's water
    for x, y in ISLET:
        g.set(x, y, "%")                         # the islet's rock, out of reach
    g.faces(2)
    f.stairs_up(14, 2, "a1-lighthouse-1f", "from_cove")
    f.deco([["cave_mouth_icon_0_0", "cave_mouth_icon_0_1"], ["cave_mouth_icon_1_0", "cave_mouth_icon_1_1"]], 14, 13)
    place(f, "bone_pile", 5, 5)
    place(f, "wall_torch", 10, 2)
    place(f, "wall_torch", 19, 2)
    f.look(14, 9, "The ledge ends at black water. Across it lies the islet, the smugglers' cave mouth dark in its side.",
           "The cove lies across the water. There is no way across from here.")
    f.look(23, 9, "An iron mooring ring is fixed in the rock at the water's edge. The keepers' boat is long gone.",
           "Pravoka's fishers say a causeway once rose to the islet whenever the beacon burned.")
    f.look(4, 3, "Steps worn by the keepers' boots climb back to the tower.", "Salt has crusted the rock white.")
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    print(f.write_floor("Beacon Tower Grotto: the ledge under the tower, the cove's water and the islet beyond.\n" + NOTE,
                        {"arrival": [14, 4]}, table=None, backdrop="shoreline",
                        extra={"unreachable_ok": [list(c) for c in ISLET]}))


if __name__ == "__main__":
    main()
