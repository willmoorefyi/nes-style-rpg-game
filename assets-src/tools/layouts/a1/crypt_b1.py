"""Erdrick's Crypt B1 (docs/CLASSIC_SITES_PLAN.md 7.1 site 1, cs01; band B1, S1-S3) -> assets-src/maps/a1-erdrick-crypt-b1.yaml.

  python3 -I assets-src/tools/layouts/a1/crypt_b1.py && python3 -I assets-src/tools/build_map.py a1-erdrick-crypt-b1

The stair in the tomb's clearing east of Cornelia leads down to the crypt's upper hall. Two levers (M2) open its two
sealed arches: the ossuary's lever lowers the slab into the east wing, and the east wing's lever lowers the slab
before the stair down to B2.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_a1_common import CRYPT, CRYPT_B1, OUT, SiteFloor, art, chest, place, table_lines  # noqa: E402

N = 1
NOTE = ("Concept: the burial crypt dug under Erdrick's tomb by the first settlers of Cornelia, where his companions "
        "and their kin were laid in stone, now walked by the restless dead.\n"
        "Distinct: an upper hall of sarcophagi in two ranks; an ossuary of bone niches; two stone slabs that sink into "
        "the floor when their levers are pulled, one opening the east wing and the other the stair down.\n"
        "Topology: B1 (the tomb stair) -> the ossuary lever opens the east wing -> the east wing's lever opens the stair "
        "room -> B2 (the plate, the bier hall and the boss).")
W, H = 44, 36
DOOR_A = [(27, 9), (28, 9), (29, 9)]
DOOR_B = [(34, 27), (35, 27), (36, 27)]
LEVER_A, LEVER_B = (8, 5), (35, 5)
FA, FB = f"CS{N:02d}_DOOR_A", f"CS{N:02d}_DOOR_B"


def lever(flag: str, before: list[str], after: list[str], pulled: list[str]) -> dict:
    return {"text": [{"condition": flag, "text": after}, {"text": before}], "setFlag": flag, "once": True,
            "onText": pulled}


def build() -> SiteFloor:
    f = SiteFloor(N, "a1-erdrick-crypt-b1", "Erdrick's Crypt B1", W, H, script="a1/crypt_b1.py", mats=CRYPT,
                  exit_to=(OUT, "a1_crypt"))
    g = f.g
    for x0, y0, x1, y1 in ((17, 6, 26, 12), (14, 9, 16, 9), (3, 6, 13, 17), (7, 18, 8, 21), (6, 22, 33, 31),
                           (30, 6, 40, 17), (37, 24, 41, 30)):
        g.carve(x0, y0, x1, y1, "-")
    for x, y in ((4, 7), (12, 15), (9, 30), (25, 23), (31, 29), (39, 7), (21, 11)):
        g.set(x, y, "%")
    g.faces(2)
    f.stairs_up(21, 4, OUT, "a1_crypt")
    f.deco([["stairwell_0_0", "stairwell_0_1"], ["stairwell_1_0", "stairwell_1_1"]], 39, 27, walkable_rows=[0])
    f.transitions += [{"x": x, "y": 27, "targetMap": "a1-erdrick-crypt-b2", "targetEntrance": "arrival"} for x in (39, 40)]
    for x in (10, 14, 18, 22, 26):             # CS-1 art: the pack's sarcophagi (their lids over the floor behind)
        f.deco(art("sarcophagus", 1, 2), x, 24, above_rows=1)
    for x in (12, 20, 28):
        place(f, "sealed_coffin", x, 28)
    for (lx, ly), flag, pid in ((LEVER_A, FA, "cs01_lever_a"), (LEVER_B, FB, "cs01_lever_b")):
        f.wall(art("wall_lever_up", 1, 2), lx, ly - 1)     # CS-1 art: up, then down once pulled (a patch on its flag)
        f.patch(pid, flag, [(lx, ly - 1), (lx, ly)], ground="F", terrain=1,
                objects=[{"type": "deco", "parts": art("wall_lever_down", 1, 2), "x": lx, "y": ly - 1, "on_wall": True}])
    place(f, "bone_pile", 3, 10)
    place(f, "skull", 11, 7)
    place(f, "cobweb", 40, 4)
    place(f, "wall_torch", 18, 4)
    place(f, "wall_torch", 25, 4)
    # CS-1 art: the carved slabs in their arches (the eye, the lion), sunk once their levers are pulled: the open arch
    # is drawn on the face the opening uncovers
    for door, flag, pid, slab in ((DOOR_A, FA, "cs01_door_a", "crypt_door_eye_closed"),
                                  (DOOR_B, FB, "cs01_door_b", "crypt_door_lion_closed")):
        mx, my = door[1]
        f.deco(art(slab), mx, my, on_wall=True)
        f.patch(pid, flag, door, face_objects=[{"type": "deco", "parts": art("crypt_door_open"), "x": mx, "y": my - 1,
                                                 "on_wall": True}])
    f.inspect += [
        {"x": LEVER_A[0], "y": LEVER_A[1], **lever(FA, [
            "A rusted lever is set into the ossuary wall under a carved hand.",
            "Pull it?"], ["The lever is down. Somewhere to the east, stone has settled into stone."],
            ["You haul the lever down. A grinding rumble runs through the wall to the east."])},
        {"x": LEVER_B[0], "y": LEVER_B[1], **lever(FB, [
            "A second lever, its handle wrapped in rotted cloth.", "Pull it?"],
            ["The lever is down. The slab to the south has sunk away."],
            ["You pull the lever. Far to the south a slab drops into the floor with a boom."])},
        {"x": DOOR_A[0][0], "y": DOOR_A[0][1], "text": [
            {"condition": FA, "text": ["The slab has sunk flush with the floor. The east wing lies open."]},
            {"text": ["A grey slab fills the arch, carved with a closed eye.", "No hand could move it. It must be worked from somewhere else."]}]},
        {"x": DOOR_B[0][0], "y": DOOR_B[0][1], "text": [
            {"condition": FB, "text": ["The slab is gone into the floor. Steps lead down beyond it."]},
            {"text": ["Another slab, carved with a sleeping lion.", "Cold air breathes through the crack under it."]}]},
    ]
    f.look(10, 5, "A carving over the niches shows a hand pulling a lever down, and a stone door opening far away.",
           "Under it: \"The keepers' way.\"")
    f.look(32, 5, "The same carved hand over a second lever. Beneath it a lion sleeps.",
           "The lion's slab, you guess, lies somewhere to the south.")
    f.look(19, 5, "Words are cut over the stair: \"Here sleep those who walked with Erdrick.\"",
           "Below, in smaller letters: \"Disturb them not, and they will not disturb you.\"")
    f.look(14, 25, "This lid bears a lute and a laurel: the bard who sang of Erdrick lies here.",
           "Fresh scratches run round its edge, from the inside.")
    f.look(2, 12, "Skulls are stacked in the niches by the hundred, each with a name scratched on its brow.",
           "Some of the niches are empty. Their skulls are somewhere else now.")
    f.npcs += [chest(N, "ossuary", 4, 16), chest(N, "east_wing", 39, 16), chest(N, "hall", 32, 30)]
    return f


def main() -> None:
    f = build()
    print(table_lines(f.npcs))
    ents = {"arrival": [21, 6], "from_b2": [38, 27], "east_wing": [35, 10], "cs01_anchor_bard": [16, 27]}
    print(f.write_floor("Erdrick's Crypt B1: the upper hall under the tomb; two levers, two slabs.\n" + NOTE, ents,
                        table=CRYPT_B1, roots=["east_wing", "from_b2"]))


if __name__ == "__main__":
    main()
