"""The giant's tunnel under the western range (docs/WORLD_PLAN.md 4.3; ERT-O) -> assets-src/maps/giant-tunnel.yaml.
One 32x20 cave map from the east mouth (`arrival`, overworld `ert_giant`) to the west mouth (`west`, overworld
`ert_giant_west`, Sarda's coast). Pass S1 (S1-4b): the original's battles (8/256, the badlands table) and four chests. Its
only way through is the one-cell throat where the giant lies; he takes the ruby in his cutscene `ert_giant_feast`
(TITAN_FED) and is gone after it (`hideIf: TITAN_FED`). GT-36 removes him; GT-15 his `requiredItem`.

  python3 -I assets-src/tools/layouts/earth/giant.py && python3 -I assets-src/tools/build_map.py giant-tunnel

Classic pass tranche B (CS-L240+): on ClassicFloor (place type `earth_cave`, raw cave: the dwarf masonry is gone). The
giant is drawn (the Cavern of Earth pack's `giant_wedged`, 2x1, lying) over the throat's bend: his body on the throat
cell (15, 10), which his talk-only NPC (`sprite: none`) blocks, so only the NPC gates the way (GT-36 still opens it),
and his head jammed into the dead-end cell (16, 10), which the prop blocks. Once fed he curls up asleep in his niche
(`giant_asleep`): both are patches on TITAN_FED. The blind bore moved from the cavern's north (25, 1) to its south
(25, 18): a classic floor never pads its top (the pin fixture's `moved`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402
from sites.site_floor import art  # noqa: E402
from world_earth_sites import TABLES  # noqa: E402  (pass S1: the badlands roster, the original's battles in the tunnel)

NOTE = ("Concept: a raw tunnel bored straight through the western range, two caverns joined by a gallery that "
        "narrows to a single bent throat where a hungry giant has wedged himself.\n"
        "Distinct: two caverns joined by a gallery that narrows to a one-cell throat; once fed, the giant sleeps on in "
        "a niche off the west gallery (he is there, snoring, after TITAN_FED); a prospector camps by the east mouth; "
        "a dead-end pocket with a chest off the west cavern, a blind bore south of the east one.\n"
        "Topology: one map, no stairs: east mouth (ert_giant) -> east cavern -> throat (the giant) -> west gallery "
        "-> west cavern -> west mouth (ert_giant_west); a dead-end pocket with a chest off the west cavern.")
GIANT = (15, 10)                                         # the throat: the only cell joining the two halves
HEAD = (16, 10)                                          # where his head is jammed (a dead end, the prop blocks it)
FED = "TITAN_FED"
WALL = 1


def erc(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    return art(piece, w, h, pack="erc")


def build() -> ClassicFloor:
    r = ClassicFloor("giant-tunnel", "Giant's Tunnel", 32, 20, script="earth/giant.py", place="earth_cave",
                     exit_to=("overworld", "ert_giant"), pack="erc")
    g = r.g
    g.carve(22, 4, 30, 15)                               # east cavern
    g.carve(30, 9, 31, 10)                               # east mouth (the map's east edge)
    g.carve(17, 8, 22, 12)                               # east gallery
    g.carve(16, 11, 16, 11)                              # the throat bends: east gallery -> (16, 11) -> (15, 11) ...
    g.carve(15, 10, 15, 11)                              # ... -> the giant's cell (15, 10) -> the west gallery
    g.carve(*HEAD, *HEAD)
    g.carve(14, 10, 14, 10)
    g.carve(8, 8, 13, 12)                                # west gallery
    g.carve(12, 5, 14, 6)                                # the giant's niche (west side only)
    g.carve(12, 7, 13, 7)
    g.carve(1, 5, 8, 15)                                 # west cavern
    g.carve(0, 11, 1, 12)                                # west mouth (the west edge)
    g.carve(3, 16, 5, 18)                                # a dead-end pocket
    g.carve(25, 16, 26, 18)                              # a blind bore south of the east cavern
    g.carve(9, 13, 10, 14)                               # pass S1: a spoil nook under the west gallery
    for x0, y0, x1, y1 in ((24, 13, 26, 14), (10, 11, 11, 12), (2, 6, 3, 6)):
        g.carve(x0, y0, x1, y1, "%")
    g.rect(23, 8, 29, 11, "_", only="-")                 # the prospector's trodden camp
    g.faces(2)
    r.keep([GIANT, HEAD, (15, 11), (16, 11), (14, 10)])
    # the giant: body on the throat (his NPC blocks it), head jammed into the dead end (the prop blocks it)
    r.deco([[erc("giant_wedged", 2, 1)[0][0]]], *GIANT, block=False)
    r.deco([[erc("giant_wedged", 2, 1)[0][1]]], *HEAD)
    r.patch("ert_giant_moved", FED, [GIANT, HEAD])       # fed, he leaves the throat (the head's cell opens)
    r.patch("ert_giant_sleeps", FED, [(13, 6), (14, 6)], terrain=WALL,
            objects=[{"type": "deco", "parts": erc("giant_asleep", 2, 1), "x": 13, "y": 6}])
    for pid, x, y in (("stalagmite", 24, 3), ("wall_torch", 1, 3), ("wall_torch", 10, 6), ("mine_cart_ore", 27, 14),
                      ("barrels", 3, 14), ("barrel_tipped", 19, 9), ("cage_floor", 24, 7), ("wall_torch", 23, 2),
                      ("skull", 29, 14), ("skull", 22, 5), ("bone_pile", 5, 7)):
        place(r, pid, x, y)
    r.prop("ore_vein", 26, 2, 1, 2, on_wall=True)
    r.prop("timber_shoring", 18, 6, 1, 2, on_wall=True)
    r.prop("timber_shoring", 6, 3, 1, 2, on_wall=True)
    r.look(6, 4, "Shoring from an old dig, the timbers split.", "Whoever bored this tunnel left in a hurry.")
    r.prop("rot_seep", 25, 17, block=False)
    r.npcs.append({"id": "ert_giant", "sprite": "none", "x": GIANT[0], "y": GIANT[1],
                   "requiredItem": "ruby", "hideIf": FED,
                   "cutscene": {"id": "ert_giant_feast", "onceFlag": FED}, "dialog": [
                       {"condition": "item:ruby", "text": [
                           "The giant's nostrils flare. \"That smell... a fire-stone! Give it! GIVE IT!\""]},
                       {"text": ["A giant lies wedged in the throat of the tunnel like a stopper in a bottle.",
                                 "\"HUNGRY. Rock is cold. Rock is dull. Bring a stone that tastes of fire, then I move.\""]}]})
    r.npcs.append({"id": "ert_giant_asleep", "sprite": "none", "x": 14, "y": 6, "showIf": FED,
                   "dialog": ["The giant is curled up in his niche, snoring like a rockslide. A red glow fades on his lips."]})
    r.npcs.append({"id": "ert_tunnel_prospector", "sprite": "farmer", "tint": "#b08860", "x": 27, "y": 9, "dialog": [
        {"condition": FED, "text": ["He's gone into his hole, snoring. The coast beyond the range is yours."]},
        {"text": ["Don't wake him, friend. He only eats stones, but he likes the burning kind best.",
                  "The thing that rules the Cavern of Earth is said to keep such a stone."]}]})
    for cid, item, label, x, y in (("tunnel_axe", "great_axe", "a Great Axe", 4, 18),
                                   ("tunnel_bore", "ether", "an Ether", 25, 18),     # pass S1 (S1-4b): the original's 4 chests
                                   ("tunnel_dig", "hi_potion", "a Hi-Potion", 30, 15),
                                   ("tunnel_spoil", "phoenix_down", "a Phoenix Down", 8, 12)):
        r.npcs.append({"id": f"chest_ert_o_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
                       "chestFlag": f"CHEST_ERT_O_{cid.upper()}", "dialog": [f"You found {label}!"]})
    r.transitions += [{"x": 31, "y": y, "targetMap": "overworld", "targetEntrance": "ert_giant"} for y in (9, 10)]
    r.transitions += [{"x": 0, "y": y, "targetMap": "overworld", "targetEntrance": "ert_giant_west"} for y in (11, 12)]
    print(r.write_classic(NOTE, {"arrival": [30, 9], "west": [1, 11]}, chance=8, table=TABLES["ert_badlands"],
                          backdrop="cave", roots=["west"]))
    return r


if __name__ == "__main__":
    build()
