"""The Lost Oasis's buried city: the ruin B1, B2 and the vault (docs/CLASSIC_SITES_PLAN.md 7.1 site 20, cs20; band
B6) -> assets-src/maps/wat-lost-oasis-ruin-b1.yaml, -ruin-b2.yaml, -vault.yaml.

  python3 -I assets-src/tools/layouts/water/oasis_ruin.py && python3 -I assets-src/tools/build_map.py wat-lost-oasis-ruin-b1

B1, the hall of the sun (design sheet ~/temp/ff-game/cs6/design/site_20.md 4): the stair foot under the true door ->
the dark hall (M7) with its sundial; a chain at the north wall opens the gilded sun shutter (`CS20_SHUTTER`, once):
the sunbeam lights the hall and falls on the sun door in the south wall, which opens (a gate on the flag, like the
true door above) -> the lower hall and the stair down. B2, the tomb rows: sarcophagi, urns and scroll niches (the
beastmaster's floor) -> the stair down. The vault: the Mirage Sphinx and two cobras before the city's treasure.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cs_wat_common import TOMB, SiteFloor, chest, cs6, deco_at, pair, table_lines  # noqa: E402

N = 20
SHUTTER = "CS20_SHUTTER"
EXIT = ("overworld", "wat_oasis")
NOTE = ("Concept: the city under the oasis, its halls sealed by sand for a hundred years; its builders worshipped the "
        "sun and let it in through gilded shutters.\n"
        "Distinct: sandstone halls, a sundial and a sun shutter, sarcophagi in rows, canopic urns and scroll niches, a "
        "sphinx carved at the vault's door.\n"
        "Topology: the true door -> B1 the dark hall (the sun shutter) -> the sun door -> the stair down -> B2 the tomb "
        "rows -> the vault -> the Mirage Sphinx.\n")


def b1() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-lost-oasis-ruin-b1", "The Lost Oasis, the hall of the sun", 48, 38,
                  script="water/oasis_ruin.py", place="sandtomb", exit_to=EXIT)
    g = f.g
    for r in ((6, 6, 41, 14),                                  # the hall of the sun
              (2, 8, 5, 12),                                   # the west niche
              (24, 15, 24, 19),                                # the sun door's passage
              (6, 20, 41, 32)):                                # the lower hall
        g.carve(*r, "-")
    g.carve(18, 22, 29, 30, "_")
    g.faces(2)
    f.stairs_up(22, 4, "wat-lost-oasis", "from_ruin")
    pair(f, SHUTTER, "sun_shutter_shut", "sun_shutter_open", 30, 4, on_wall=True)
    f.look(30, 5, {"condition": SHUTTER, "text": ["The gilded shutter stands open. Sunlight falls through it in a bar."]},
           {"text": ["A gilded shutter high in the wall, a chain hanging from it.", "Pull the chain?"]},
           setFlag=SHUTTER, once=True,
           onText=["The chain runs and the shutter swings open. A bar of sunlight crosses the hall to the south wall,",
                   "and the sun carved there blazes. Stone grinds; the sun door slides into the floor."])
    f.deco(cs6("sundial"), 27, 9)
    f.look(27, 9, "A sundial in the dark. Its gnomon points at the south wall, where a sun is carved over a door.",
           "Words round its rim: \"THE SUN OPENS WHAT THE SUN MADE.\"")
    f.deco(cs6("true_door_hidden", 1, 2), 24, 15, block=False)
    f.patch("cs20_sun_door", SHUTTER, [(24, 15), (24, 16)], objects=[deco_at("true_door_open", 24, 15, 1, 2, block=False)])
    f.gates.append({"x": 24, "y": 15, "requiredFlag": SHUTTER, "permanent": False, "message": [
        {"text": ["A sun carved over a sealed door. The stone is cold and does not move."]}]})
    for x in (9, 16, 33, 39):
        f.deco(cs6("broken_obelisk", 1, 2), x, 6)
    f.deco(cs6("canopic_urns"), 3, 9)
    f.deco(cs6("sphinx_statue", 2, 2), 7, 21)
    f.deco(cs6("sphinx_statue", 2, 2), 39, 21)
    f.deco(cs6("fallen_column", 2, 1), 12, 28)
    f.stairs_down(34, 27, "wat-lost-oasis-ruin-b2", "arrival")
    chests = [chest(N, "niche", 2, 11), chest(N, "lower_west", 7, 31), chest(N, "lower_east", 40, 31)]
    extra = {"dark": {"lightFlag": SHUTTER, "radius": 4, "radiusUnlit": 1, "rects": [[2, 6, 41, 14]]}}
    return f, {"arrival": [22, 6], "from_b2": [34, 29], "r_lower": [24, 24]}, chests, extra


def b2() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-lost-oasis-ruin-b2", "The Lost Oasis, the tomb rows", 44, 34, script="water/oasis_ruin.py",
                  place="sandtomb", exit_to=EXIT)
    g = f.g
    for r in ((4, 4, 13, 9),                                   # the stair foot
              (8, 10, 9, 12), (4, 13, 39, 22),                 # the tomb rows
              (34, 23, 35, 25), (24, 26, 39, 30)):             # the priests' passage to the stair down
        g.carve(*r, "-")
    g.faces(2)
    f.stairs_up(6, 2, "wat-lost-oasis-ruin-b1", "from_b2")
    for x in (7, 13, 19, 25, 31):
        f.deco(cs6("sarcophagus", 1, 2), x, 15)
        f.deco(cs6("sarcophagus", 1, 2), x, 19)
    for x in (16, 28, 36):
        f.deco(cs6("scroll_niche", 1, 2), x, 11, on_wall=True)
    f.deco(cs6("canopic_urns"), 38, 14)
    f.deco(cs6("canopic_urns"), 5, 21)
    f.look(22, 13, "Sarcophagi stand in rows, their lids carved with faces turned up to a sun they cannot see.",
           "The sand has been swept from the aisle between them. Something walks here.")
    f.stairs_down(36, 27, "wat-lost-oasis-vault", "arrival")
    chests = [chest(N, "rows_west", 4, 17), chest(N, "rows_east", 39, 21), chest(N, "passage", 25, 30)]
    return f, {"arrival": [6, 4], "from_vault": [36, 29], "cs20_anchor_beastmaster": [22, 21]}, chests, {}


def vault() -> tuple[SiteFloor, dict, list]:
    f = SiteFloor(N, "wat-lost-oasis-vault", "The Lost Oasis, the vault", 40, 30, script="water/oasis_ruin.py",
                  place="sandtomb", exit_to=EXIT)
    g = f.g
    for r in ((15, 20, 24, 25),                                # the stair foot
              (19, 16, 20, 19),                                # the guardian's door
              (8, 4, 31, 15)):                                 # the vault
        g.carve(*r, "-")
    g.carve(14, 6, 25, 12, "_")
    g.faces(2)
    f.stairs_up(22, 18, "wat-lost-oasis-ruin-b2", "from_vault")
    f.deco(cs6("sphinx_statue", 2, 2), 15, 23)
    f.deco(cs6("sphinx_statue", 2, 2), 23, 23)
    for (x, y) in ((9, 5), (29, 5), (9, 13), (29, 13)):
        f.deco(cs6("canopic_urns"), x, y)
    f.deco(cs6("sarcophagus", 1, 2), 19, 5)
    f.look(19, 6, "The city's last king, in a coffin of gold leaf. His mask smiles at the ceiling.",
           "The treasure of his city is heaped round him.")
    f.boss(20, 15, ["mirage_sphinx", "cobra", "cobra"],
           "The air over the gold shimmers and takes a shape, a sphinx of shifting light: the Mirage Sphinx!")
    chests = [chest(N, "vault_west", 10, 7, last=True), chest(N, "vault_king", 24, 7, boss=True)]
    return f, {"arrival": [22, 20], "cs20_anchor_ninja": [28, 10]}, chests, {}


def main() -> None:
    for build, head, roots in (
            (b1, "The Lost Oasis, B1: the hall of the sun and the lower hall.\n", ["from_b2", "r_lower"]),
            (b2, "The Lost Oasis, B2: the tomb rows.\n", None),
            (vault, "The Lost Oasis, the vault: the king's treasure and its guardian.\n", None)):
        f, ents, chests, extra = build()
        f.npcs += chests
        print(table_lines(chests))
        print(f.write_floor(head + NOTE, ents, table=TOMB, roots=roots, backdrop="desert", extra=extra))


if __name__ == "__main__":
    main()
