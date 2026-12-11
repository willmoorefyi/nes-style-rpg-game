"""The Shadow Glen's homes (docs/CLASSIC_SITES_PLAN.md 7.1 site 13, cs13; band B5; round 4, CS-L175) ->
assets-src/maps/fir-shadow-glen-homes.yaml.

  python3 -I assets-src/tools/layouts/fire/shadow_glen_homes.py && python3 -I assets-src/tools/build_map.py fir-shadow-glen-homes

The playtest asked why the glen's four houses stay shut after Mistfang falls. Once CS13_BOSS is set the village is
freed: each house's door opens (`fire/shadow_glen.py` `homes`) on its own room here, four rooms side by side, each
reached only by its own door and left by its own doorway back to the glen. The elder by his hearth, a family whose girl
lost a sandal when they ran, the guild's armourer (the one chest: a modest gift) and a grandmother who hid under the
floor from the tiger, her shutters still clawed. A quiet map (no battles), the place type `glen_home` (polished cedar
boards, tatami, plaster and timber walls).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_fir_common import SiteFloor, chest, cs4  # noqa: E402

N, BAND = 13, "B5"
GLEN = "fir-shadow-glen"
NOTE = ("Concept: the homes of the ninja guild's hidden village, lived in again once the weretiger is gone.\n"
        "Distinct: an elder's room round an irori hearth; a family's room with a futon, a tea table and a girl's toys; "
        "the armourer's room with a ninja's garb on its stand; a grandmother's room behind clawed shutters.\n"
        "Topology: four rooms, each its own house's door in the glen and back (no way between them); one chest.")
W, H = 80, 11       # the rooms 20 cells apart: the 20x11 view never shows a neighbour
ROOMS = 4


def x0(i: int) -> int:
    """Room i's west wall; its floor is x0 + 1 .. x0 + 7, rows 4 .. 9, the doorway (x0 + 4, H - 1)."""
    return 1 + 20 * i


def say(nid: str, sprite: str, x: int, y: int, lines: list[str], **kw) -> dict:
    return {"id": f"cs13_home_{nid}", "sprite": sprite, "x": x, "y": y, "dialog": [{"text": lines}], **kw}


def build() -> SiteFloor:
    f = SiteFloor(N, "fir-shadow-glen-homes", "The Shadow Glen", W, H, script="fire/shadow_glen_homes.py",
                  place="glen_home", exit_to=("overworld", "fir_mistwood"))
    g = f.g
    for i in range(ROOMS):
        a = x0(i)
        g.carve(a + 1, 4, a + 7, 7, "_")                       # the raised tatami floor
        g.carve(a + 1, 8, a + 7, 9, "-")                       # the cedar boards inside the door
        g.carve(a + 4, H - 1, a + 4, H - 1, "-")               # the doorway
    g.faces(2)
    # every room's doorway back out to its house's door in the glen (the first is the map's door, L2)
    f.transitions += [{"x": x0(i) + 4, "y": H - 1, "targetMap": GLEN, "targetEntrance": f"home_{i}"}
                      for i in range(ROOMS)]
    for i in range(ROOMS):
        f.deco(cs4("genkan_step"), x0(i) + 4, H - 1, block=False)   # on the doorway: the way out is drawn
    # 0: the elder's room
    a = x0(0)
    f.deco(cs4("irori_hearth", 2, 2), a + 3, 5)
    f.deco(cs4("hanging_scroll", 1, 2), a + 2, 2, on_wall=True)
    f.deco(cs4("kamidana_shelf", 2, 1), a + 5, 3, on_wall=True)
    f.deco(cs4("andon_lamp", 1, 2), a + 7, 4)
    f.look(a + 3, 6, "An irori hearth. The kettle over it is warm again.",
           "Ash in its bed has been raked into a cloud and a shuriken.")
    f.npcs.append(say("elder", "old_man", a + 5, 5, [
        "The guild hid in the cliffs while the tiger slept on our stair. You did what forty of us could not.",
        "Long ago a thief came down this ravine and went away a ninja. The dragon king makes such people; "
        "we only teach them to be quiet.",
        "Sit by the fire a while. You have earned that much."]))
    # 1: the family's room
    a = x0(1)
    f.deco(cs4("futon_laid", 2, 1), a + 1, 4)
    f.deco(cs4("low_table_tea", 2, 1), a + 3, 6)
    f.deco(cs4("tansu_chest", 2, 2), a + 6, 4)
    f.deco(cs4("child_toys"), a + 2, 8, block=False)
    f.npcs += [say("mother", "villager_f", a + 4, 5, [
                   "When the tiger came we ran for the cliffs. My girl lost a sandal on the step.",
                   "Thank you. We have rice again, and smoke from the roof."]),
               say("girl", "girl", a + 6, 8, [
                   "Did you fight the tiger? Was it big? Did it have stripes?",
                   "My sandal is still by the step. I'm leaving it there, so the tiger knows we came back."])]
    # 2: the armourer's room
    a = x0(2)
    f.deco(cs4("ninja_garb_stand", 1, 2), a + 1, 4)
    f.deco(cs4("weapon_rack", 2, 1), a + 3, 4)
    f.deco(cs4("shoji_screen", 2, 2), a + 6, 4)
    armourer = say("armourer", "ninja", a + 4, 6, [
        "The guild's blades stayed here when we ran. What is in the chest is yours; it is little enough.",
        "A ninja walks where the light does not. You walked into the tiger's den with a lantern."])
    armourer["dialog"].insert(0, {"text": ["Use it well. The guild will know you by it."],
                                  "condition": "CHEST_CS13_ARMOURER"})     # once looted (T6)
    f.npcs += [armourer,
               chest(N, BAND, "armourer", a + 7, 7)]
    # 3: the grandmother's room
    a = x0(3)
    f.deco(cs4("futon_laid", 2, 1), a + 5, 4)
    f.deco(cs4("andon_lamp", 1, 2), a + 1, 4)
    f.deco(cs4("hanging_scroll", 1, 2), a + 3, 2, on_wall=True)
    f.deco(cs4("low_table_tea", 2, 1), a + 2, 7)
    f.npcs += [say("grandmother", "old_woman", a + 3, 5, [
                   "The tiger's claws came through the shutters. I hid under the floor with the boy.",
                   "My husband carved those shutters. I'll keep the marks; they will teach the boy to be brave."]),
               say("boy", "boy", a + 6, 8, [
                   "Grandmother says you're heroes. Are you ninjas? You're too loud for ninjas."])]
    return f


def main() -> None:
    f = build()
    ents = {f"room_{i}": [x0(i) + 4, 9] for i in range(ROOMS)}
    print(f.write_floor("The Shadow Glen's homes: the four houses' rooms, open once Mistfang falls.\n" + NOTE, ents,
                        table=None, roots=[f"room_{i}" for i in range(1, ROOMS)], backdrop="forest"))


if __name__ == "__main__":
    main()
