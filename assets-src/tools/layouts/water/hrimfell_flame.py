"""Hrimfell 2, the ice-sealed halls (docs/CLASSIC_SITES_PLAN.md 7.1 site 26, cs26; band B6) ->
assets-src/maps/wat-hrimfell-2.yaml.

  python3 -I assets-src/tools/layouts/water/hrimfell_flame.py && python3 -I assets-src/tools/build_map.py wat-hrimfell-2

The flame timer (M11; design sheet ~/temp/ff-game/cs6/design/site_26.md 4): three doorways north through the halls are
sealed with glacier ice. Lighting a giant's brazier (`CS26_KINDLE`, a timer's start flag, never a game flag) starts
the flame (`timers: flame`, 30 steps): while it burns (`CS26_FLAME`) every seal on the floor is melted (the gates and
patches read the flag), and when it goes out they freeze again. Every hall past a seal has its own brazier, so a
party whose flame went out relights it where it stands (S2 and S2' in every state; a reload starts with the flame
out). The stair foot (brazier 0) -> seal 1 -> the feast hall (brazier 1) -> the wide seal 2 -> the armoury (brazier
2) -> seal 3 -> the jarl's stair (brazier 3).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import FORT, SiteFloor, chest, cs6, deco_at, pair, table_lines  # noqa: E402

N = 26
KINDLE, FLAME = "CS26_KINDLE", "CS26_FLAME"
NOTE = ("Concept: the giants' hold inside the crag, whose doors the cold has sealed with ice; the giants kept fire in "
        "great braziers in every hall.\n"
        "Distinct: grey stone halls under snow-crusted beams, doorways sealed with blue glacier ice, giants' braziers "
        "of black iron, frozen banners and giant weapons on the walls.\n"
        "Topology: the stair foot (brazier 0) -> seal 1 -> the feast hall (brazier 1) -> seal 2 (wide) -> the "
        "armoury (brazier 2) -> seal 3 -> the jarl's stair (brazier 3). The seals stand open while a flame burns (30 steps).")
W, H = 46, 50
# the halls, south to north, and the seals between them: (columns, the hall row the seal opens from)
HALLS = {"foot": (4, 41, 40, 47), "feast": (4, 28, 40, 35), "armoury": (4, 15, 40, 22), "stair": (8, 4, 30, 9)}
SEALS = [((30,), 41), ((24, 25), 28), ((19,), 15)]
BRAZIERS = [(26, 42), (12, 29), (36, 16), (16, 5)]


def seal(f, xs: tuple, y0: int, i: int) -> None:
    """A sealed doorway north out of the hall whose top row is y0: a passage through the wall, the ice on its face
    cells (y0 - 2, y0 - 1), a gate on its first cell, melted while the flame burns."""
    wide = len(xs) == 2
    piece = "ice_seal_wide" if wide else "ice_seal"
    for x in xs:
        f.g.carve(x, y0 - 5, x, y0 - 1, "-")
    f.deco(cs6(piece, len(xs), 2), xs[0], y0 - 2, block=False)
    f.patch(f"cs26_seal_{i}", FLAME, [(x, y) for y in (y0 - 2, y0 - 1) for x in xs],
            objects=[deco_at(f"{piece}_melted", xs[0], y0 - 2, len(xs), 2, block=False)])
    msg = [{"text": ["Glacier ice fills the doorway, blue and hard as stone.",
                     "Fire would loosen it. Your breath only frosts it."]}]
    f.gates += [{"x": x, "y": y0 - 1, "requiredFlag": FLAME, "permanent": False, "message": msg} for x in xs]


def build() -> SiteFloor:
    f = SiteFloor(N, "wat-hrimfell-2", "Hrimfell, the sealed halls", W, H, script="water/hrimfell_flame.py",
                  place="hrimfell", exit_to=("overworld", "wat_hrimfell"))
    g = f.g
    for r in HALLS.values():
        g.carve(*r, "-")
    for x0, y0, x1, y1 in list(HALLS.values())[:3]:
        g.carve(x0 + 2, y0 + 1, x1 - 2, y1 - 1, "_")
    for i, (xs, y0) in enumerate(SEALS):
        seal(f, xs, y0, i)
    g.faces(2)
    f.stairs_up(8, 39, "wat-hrimfell-1", "from_2")
    for i, (x, y) in enumerate(BRAZIERS):
        pair(f, FLAME, "brazier_cold", "brazier_lit", x, y)
        f.look(x, y + 1, {"condition": FLAME, "text": ["The brazier roars. Feed it again?"]},
               {"text": ["A giant's brazier of black iron, heaped with pitch-soaked wood.", "Light it?"]},
               setFlag=KINDLE, onText=["The pitch catches with a roar. Heat rolls through the halls,",
                                       "and somewhere water begins to drip."])
    f.deco(cs6("runestone", 1, 2), 22, 42)
    f.look(22, 43, "A runestone. The giants' runes, and under them a whaler's scratched letters:",
           "\"ICE YIELDS TO FIRE. THE FIRE LASTS THIRTY PACES. EVERY HALL HAS ITS BRAZIER.\"")
    for x in (6, 14, 34):
        f.deco(cs6("frozen_banner", 1, 2), x, 26, on_wall=True)
    f.deco(cs6("frozen_banner", 1, 2), 33, 13, on_wall=True)   # the armoury's hint by brazier 2 (L5)
    f.look(33, 14, "A frozen banner, a flame woven on it, and under it the giants' runes:",
           "\"FEED THE FIRE AND THE ICE GIVES WAY.\"")
    f.deco(cs6("frozen_banner", 1, 2), 14, 2, on_wall=True)    # the stair room's hint by brazier 3 (L5)
    f.look(14, 3, "A frozen banner over the jarl's stair. Its runes say:", "\"THE JARL SLEEPS BELOW. LIGHT HIS WAY DOWN.\"")
    f.deco(cs6("long_table", 3, 1), 18, 32)
    f.deco(cs6("mead_barrels"), 38, 34)
    f.deco(cs6("giant_weapons", 2, 2), 8, 13, on_wall=True)
    f.deco(cs6("giant_weapons", 2, 2), 28, 13, on_wall=True)
    f.deco(cs6("ice_pillar_carved", 1, 2), 25, 4)
    f.stairs_down(10, 5, "wat-hrimfell-3", "arrival")
    f.npcs += [chest(N, "feast", 39, 34), chest(N, "armoury", 5, 21), chest(N, "stair", 29, 8)]
    return f


def main() -> None:
    f = build()
    print(table_lines([n for n in f.npcs if "chestFlag" in n]))
    ents = {"arrival": [8, 41], "from_3": [10, 7], "r_feast": [20, 30], "r_armoury": [20, 18]}
    print(f.write_floor("Hrimfell 2: the sealed halls and their braziers.\n" + NOTE, ents, table=FORT,
                        roots=["from_3", "r_feast", "r_armoury"], backdrop="ice_cave",
                        extra={"timers": [{"id": "flame", "startFlag": KINDLE, "litFlag": FLAME, "steps": 30}]}))


if __name__ == "__main__":
    main()
