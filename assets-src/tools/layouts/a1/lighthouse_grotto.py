"""The beacon tower's sea grotto (docs/CLASSIC_SITES_PLAN.md 7.1 site 3, cs03; band B1; CS-1 fix, CS-L26; the
grotto raft, branch beacon-2x3) -> assets-src/maps/a1-lighthouse-grotto.yaml.

  python3 -I assets-src/tools/layouts/a1/lighthouse_grotto.py && python3 -I assets-src/tools/build_map.py a1-lighthouse-grotto

The keepers' old stair under the tower ends on a rock ledge over the cove's black water. Across it lies the islet,
its smugglers' cave mouth and the keepers' raft drawn up on its bank in plain view; nothing crosses from the ledge
(user playtest 2026-12-05: the tower's stair must not bypass the beacon). The islet bank is real ground: its cave
mouth is the passage up from Smugglers' Cove B1 (the keepers' stair, a same-site transition), so a party that came
in by the beacon's causeway reaches it from below. There the keepers' windlass (M2, `requiredFlag: CS03_BEACON`,
once) hauls the raft across the narrows and sets CS03_RAFT: the raft lies across the water (the patch
`cs03_raft_across`) and the ledge and the islet join, a two-way shortcut tower <-> cove from then on (sites.yaml
`shortcuts`). The windlass is reached only from the islet.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import OUT, SiteFloor, art, place, table_lines  # noqa: E402

N = 3
NOTE = ("Concept: the sea grotto under Pravoka's signal tower, where the keepers once hauled a raft across to the "
        "islet on a chain; the water is too deep to wade.\n"
        "Distinct: a rock ledge at the foot of the keepers' stair; the cove's black water; the islet bank across it "
        "with the smugglers' cave mouth, the keepers' windlass and their raft drawn up beside it.\n"
        "Topology: the tower's stair -> the ledge (a dead end until the raft is across); the islet bank is reached "
        "only from Smugglers' Cove B1 (the keepers' stair up through the cave mouth), itself entered only over the "
        "beacon's causeway; the islet's windlass (beacon lit, once) lays the raft across: ledge <-> islet, a "
        "two-way shortcut.")
W, H = 30, 20
BEACON, RAFT = f"CS{N:02d}_BEACON", f"CS{N:02d}_RAFT"
# the islet bank (rows 11-15, its four corners left to the water): real ground since the raft (beacon-2x3)
ISLET = [(x, y) for y in range(11, 16) for x in range(9, 21) if (x, y) not in ((9, 11), (20, 11), (9, 15), (20, 15))]
CROSSING = [(x, y) for y in (9, 10) for x in (11, 12)]     # the narrows between the ledge (row 8) and the islet (row 11)
WINDLASS = (13, 11)                                        # the keepers' chain windlass on the islet's north edge
RAFT_AT = (14, 11)                                         # the raft drawn up on the bank (2 x 2), beside the windlass
MOUTH = (17, 11)                                           # the smugglers' cave mouth (2 x 2): its door (17, 12)


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-lighthouse-grotto", "Beacon Tower Grotto", W, H, script="a1/lighthouse_grotto.py", place="sea_cave",
                  exit_to=(OUT, "a1_lighthouse"))
    g = f.g
    g.carve(4, 4, 25, 8, "-")                    # the ledge
    g.rect(2, 9, 27, 17, "≈")                    # the cove's water
    for x, y in ISLET:
        g.set(x, y, "-")                         # the islet bank
    g.faces(2)
    f.stairs_up(14, 2, "a1-lighthouse-1f", "from_cove")
    mx, my = MOUTH                               # the passage down to the cove (B1's keepers' stair)
    f.deco([["cave_mouth_icon_0_0", "cave_mouth_icon_0_1"], ["cave_mouth_icon_1_0", "cave_mouth_icon_1_1"]], mx, my,
           offset=[-24, 0], walk_cells=[[0, 1]], behind_rows=0)
    f.transitions.append({"x": mx, "y": my + 1, "targetMap": "a1-cove-b1", "targetEntrance": "grotto_stair"})
    wx, wy = WINDLASS
    rx, ry = RAFT_AT
    f.deco(art("grotto_chain", 1, 1, "cs2"), wx, wy)
    f.deco(art("grotto_raft", 2, 2, "cs2"), rx, ry)
    place(f, "stalagmite", wx, wy + 1)          # the windlass is wound from the west, the narrows' side, in full view
    # CS03_RAFT: the raft hauled across the narrows (a walkable crossing), gone from the bank, the chain taut
    # (its ground the bank's rock under the raft: a placed object may not stand on a bridge cell, and a wet patch
    # would draw the water's shimmer over the logs)
    f.patch("cs03_raft_across", RAFT, CROSSING, ground="-",
            objects=[{"type": "deco", "parts": art("grotto_raft", 2, 2, "cs2"), "x": CROSSING[0][0], "y": CROSSING[0][1]}])
    f.patch("cs03_raft_bank", RAFT, [(rx + i, ry + j) for j in (0, 1) for i in (0, 1)], ground="-")
    f.patch("cs03_raft_chain", RAFT, [WINDLASS], ground="-", terrain=1,
            objects=[{"type": "deco", "parts": art("grotto_chain_taut", 1, 1, "cs2"), "x": wx, "y": wy}])
    f.inspect.append({"x": wx, "y": wy, "text": [
        {"condition": RAFT, "text": ["The keepers' chain is wound tight on the windlass, the raft lying across the narrows.",
                                     "It will stay there: the tower ledge and the islet are one shore now."]},
        {"text": ["The keepers' windlass. Its chain runs slack to the raft drawn up beside it, and on under the water",
                  "to an iron ring on the tower ledge. Wind it and haul the raft across?"]}],
        "setFlag": RAFT, "requiredFlag": BEACON, "once": True,
        "blockedText": ["The windlass will not turn. Its chain runs out under the black water, too dark to follow.",
                        "The keepers' marks say: \"Wind only while the beacon burns.\""],
        "onText": ["You wind the windlass. The chain comes up dripping and the raft slides off the bank,",
                   "swings round on its chain and grounds across the narrows, its far end against the tower ledge."]})
    place(f, "bone_pile", 5, 5)
    place(f, "wall_torch", 10, 2)
    place(f, "wall_torch", 19, 2)
    # the ledge's view across (the water cells it faces), true before and after the raft
    f.inspect.append({"x": 14, "y": 9, "text": [
        {"condition": RAFT, "text": ["The ledge ends at black water. Across it lies the islet, the smugglers' cave mouth",
                                     "dark in its side. The keepers' raft lies across the narrows to the west."]},
        {"text": ["The ledge ends at black water. Across it lies the islet, the smugglers' cave mouth dark in its side,",
                  "and a raft of logs drawn up on its bank. There is no way across from this side."]}]})
    f.inspect.append({"x": 10, "y": 9, "text": [
        {"condition": RAFT, "text": ["The keepers' raft lies across the narrows, grounded on the ledge, its chain taut",
                                     "to the islet's windlass. The tower ledge and the islet are one shore now."]},
        {"text": ["Here the water is narrowest. A chain runs from the islet's windlass down under the water to a ring",
                  "in the ledge. Whoever hauled a raft across here wound it from the islet."]}]})
    f.look(23, 9, "An iron mooring ring is fixed in the rock at the water's edge, its chain long rusted away.",
           "Pravoka's fishers say a causeway once rose to the islet whenever the beacon burned.")
    f.look(4, 3, "Steps worn by the keepers' boots climb back to the tower.", "Salt has crusted the rock white.")
    # the islet bank's view back (L5: a hint within 6 cells of the windlass)
    f.look(10, 10, "Across the narrows the tower ledge rises out of the water, the keepers' stair climbing from it.",
           "An iron ring in the ledge holds the end of a chain that runs to the windlass beside you.")
    f.look(mx + 1, my + 1, "Marks are cut in the rock by the cave mouth: a raft, a chain, a winding handle.",
           "Beneath them: \"Haul the raft to the ledge. Wind only while the beacon burns.\"")
    f.look(15, 16, "The water slaps at the islet's south bank. Far off the cove's wider sea glimmers grey.",
           "The cave mouth behind you leads down into the smugglers' cove.")
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    print(f.write_floor("Beacon Tower Grotto: the ledge under the tower, the cove's water and the islet beyond.\n" + NOTE,
                        {"arrival": [14, 4], "islet": [MOUTH[0], MOUTH[1] + 2]}, table=None, backdrop="shoreline",
                        roots=["islet"]))


if __name__ == "__main__":
    main()
