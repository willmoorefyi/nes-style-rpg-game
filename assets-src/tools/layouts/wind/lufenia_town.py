"""Lufenia, the sky-folk's town on the mesa (docs/WORLD_PLAN.md 4.0.1, 4.7; WND-O) -> assets-src/maps/lufenia.yaml.

  python3 -I assets-src/tools/layouts/wind/lufenia_town.py && python3 -I assets-src/tools/build_map.py lufenia

An original layout: the mesa top inside a low cliff rim (wall), entered by one cut in the south rim (the airship lands
below the cliffs; the cut is the only way in). LUFENIA (user ruling 2026-12-04) grew it from a 36x32 village into a
town of five quarters round two squares:
  - the star-court at the heart, a paved square with the brass orrery and its armillary lecterns, the elder's hall
    (the chime, S26) closing its north side;
  - the senate forum on the gate road, the forum fountain between the senate's legionaries and light pylons, the
    senator's villa on its north side and the inn, the moon-lily garden and the white magic shop round it;
  - the scholars' quarter west of the star-court: the stargazer's villa and the Hall of Copies on the scholars' lane;
  - the sky-watch garden on the north-east cliff edge: the watch lodge, flower beds, the sky-glass on the rim;
  - the terraces on the east: three steps of the mesa cut into rock ledges, the healer, the black magic shop, the
    terrace houses and the aqueduct of light, joined by stairs.
The people are in `lufenia_people.py`, the old rooms in `lufenia_interiors.py`, the four new homes in
`lufenia_homes.py`. The keepers appear only once the party can read Lufenian (`showIf: LUFENIAN_LEARNED`).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
from common import Grid, polygon_mask, write_map  # noqa: E402
from town_common import Outdoor  # noqa: E402
import town_theme as THEME  # noqa: E402
import lufenia_people  # noqa: E402
import lufenia_vaults  # noqa: E402

W, H = 48, 44
GATE_X = 23                                      # the gate cut and the gate road: columns 23-24
DOME = [["dome_icon_0_0", "dome_icon_0_1"], ["dome_icon_1_0", "dome_icon_1_1"]]
NOTE = """Concept: a sky-folk town on a cliff-rimmed mesa: pale domed villas round a star-court with a brass orrery and a
senate forum on the gate road, a scholars' quarter, a sky-watch garden on the cliff edge and terraces stepped into the rock.
Distinct: a brass orrery and armillary lecterns in the star-court; the forum fountain between legionary statues and
light pylons; observatory domes on the rim; three terraces cut by rock ledges with stairs; the aqueduct of light; a
sky-glass on the north-east rim; a single cut through the south rim as the only way in; a moon-lily garden by the inn.
Topology: one outdoor map, gate in the south rim -> the gate road -> the forum -> the star-court; 7 homes (stargazer,
elder, healer, archive, senator, terrace, skywatch), 2 magic shops and the inn open off the squares and lanes; the
terraces join by two stairs; no stairs to other maps."""

g = Grid(W, H, "#")
RIM = [(5, 3), (42, 3), (46, 7), (46, 37), (42, 41), (5, 41), (1, 37), (1, 7)]
inside = polygon_mask(W, H, RIM)
for y in range(H):
    for x in range(W):
        if inside[y][x]:
            g.set(x, y, ".")
# ── the terraces: two stone ledges (retaining walls) across the east, each with its stair ──
g.rect(32, 21, 45, 22, "#")                      # the upper ledge (stair x 33-34)
g.rect(33, 30, 45, 31, "#")                      # the lower ledge (stair x 44-45)
# ── streets ──
g.rect(GATE_X, 40, GATE_X + 1, H - 1, ":")       # the gate cut
g.rect(GATE_X, 32, GATE_X + 1, 39, ":")          # the gate road
g.rect(15, 24, 32, 31, ":")                      # the senate forum
g.rect(GATE_X, 19, GATE_X + 1, 23, ":")          # the forum road up to the star-court
g.rect(17, 12, 30, 18, ":")                      # the star-court
g.rect(GATE_X, 10, GATE_X + 1, 11, ":")          # to the elder's door
g.rect(5, 13, 16, 13, ":")                       # the scholars' lane
g.rect(31, 13, 41, 13, ":")                      # the garden lane, east to the sky-watch
g.rect(40, 10, 41, 12, ":")
g.rect(25, 19, 45, 20, ":", only=".")            # the terrace street (upper terrace)
g.rect(33, 21, 34, 22, ":")                      # ... its stair down the upper ledge
g.rect(33, 28, 45, 28, ":")                      # the middle terrace's walk, off the forum
g.rect(44, 29, 45, 31, ":")                      # ... its stair down the lower ledge
g.rect(25, 37, 45, 37, ":")                      # the lower terrace's walk, off the gate road
g.rect(44, 32, 45, 36, ":")
g.rect(10, 29, 14, 29, ":")                      # the white magic lane, off the forum
g.rect(20, 39, 22, 39, ":")                      # the inn's step
g.rect(3, 19, 14, 19, ",")                       # the scholars' garden walk
g.rect(9, 14, 9, 18, ",")
g.rect(5, 35, 9, 37, "~")                       # the reflecting pool in the west garden
for x, y in [(34, 9), (35, 9), (36, 9), (34, 7), (34, 8), (34, 10), (34, 11), (34, 12), (37, 9)]:
    g.set(x, y, ",")                             # the garden's gravel walks

town = Outdoor()
obj, deco, fir = town.obj, town.deco, town.fir
HOUSE = dict(type="house", wall="white")
obj(**HOUSE, name="house_elder", x=20, y=5, w=8, h=5, door=4, windows=[1, 3, 5, 6], storeys=2, roof="slate",
    enter={"map": "lufenia-house-elder", "entrance": "door"})
obj(**HOUSE, name="house_stargazer", x=3, y=9, w=5, h=4, door=2, windows=[1, 3], roof="blue",
    enter={"map": "lufenia-house-stargazer", "entrance": "door"})
obj(**HOUSE, name="house_archive", x=9, y=8, w=7, h=5, door=3, windows=[1, 2, 4, 5], storeys=2, roof="slate",
    enter={"map": "lufenia-house-archive", "entrance": "door"})
obj(**HOUSE, name="house_skywatch", x=38, y=5, w=5, h=5, door=2, windows=[1, 3], roof="blue",
    enter={"map": "lufenia-house-skywatch", "entrance": "door"})
obj(**HOUSE, name="house_healer", x=35, y=15, w=5, h=4, door=2, windows=[1, 3], roof="teal", sign="shrine",
    enter={"map": "lufenia-house-healer", "entrance": "door"})
obj(type="house", wall="ochre", name="house_terrace", x=40, y=14, w=6, h=5, door=2, windows=[1, 4], storeys=2,
    roof="red", enter={"map": "lufenia-house-terrace", "entrance": "door"})
obj(**HOUSE, name="house_senator", x=16, y=19, w=5, h=5, door=2, windows=[1, 3], roof="red",
    enter={"map": "lufenia-house-senator", "entrance": "door"})
obj(**HOUSE, name="white_magic", x=8, y=25, w=5, h=4, door=2, windows=[1, 3], roof="blue", sign="white_magic",
    enter={"map": "lufenia-white-magic", "entrance": "door"})
obj(**HOUSE, name="black_magic", x=35, y=24, w=5, h=4, door=2, windows=[1, 3], roof="slate", sign="black_magic",
    enter={"map": "lufenia-black-magic", "entrance": "door"})
obj(type="prefab", prefab="inn", name="inn", x=18, y=34, w=4, h=5, door=2, sign="inn",
    enter={"map": "lufenia-inn", "entrance": "door"})
# the terrace row houses (shut: the families' homes the party does not enter)
obj(type="house", wall="ochre", name="row_middle", x=41, y=24, w=5, h=4, windows=[1, 2, 3], roof="red")
obj(type="house", wall="white", name="row_lower_w", x=28, y=32, w=5, h=5, windows=[1, 3], storeys=2, roof="red",
    door=None)
obj(type="house", wall="ochre", name="row_lower_e", x=36, y=33, w=6, h=4, windows=[1, 2, 3, 4], roof="red")

for x, y in [(4, 4), (16, 4), (2, 31), (43, 11)]:     # the observatory domes on the rim
    deco(DOME, x, y, collide="alpha")
deco([["globe"]], GATE_X, 15)                    # the brass orrery and its armillary lecterns
deco([["globe"]], GATE_X + 1, 15)
for x, y in [(18, 13), (29, 13), (18, 17), (29, 17)]:
    deco([["lectern"]], x, y)
for x, y in [(6, 15), (12, 15)]:                 # the scholars' reading lecterns
    deco([["lectern"]], x, y)
deco([["globe"]], 9, 16)
SKYGLASS = (43, 5)                               # the sky-watch's glass on the rim
deco([["lectern"]], *SKYGLASS)
for x, y in [(32, 6), (33, 6), (35, 6), (36, 6), (32, 11), (33, 11), (35, 11), (36, 11), (36, 8), (37, 7),
             (32, 8), (32, 9), (42, 11), (14, 37), (15, 38), (14, 39), (16, 39), (26, 39), (27, 38), (28, 39),
             (5, 22), (6, 22), (7, 22), (30, 9), (30, 10), (12, 38), (7, 39), (16, 34)]:
    obj(type="flowers", x=x, y=y)                # the sky-watch beds, the moon-lily garden, the west border
for x in [2, 3, 4, 5, 8, 9, 10, 11, 12, 13]:     # the scholars' garden hedge, open at the white magic lane
    deco([["hedge"]], x, 23)
for x, y in [(6, 36), (8, 36)]:
    deco([["lilies"]], x, y, on_water=True)
obj(type="house", wall="white", name="row_west", x=10, y=30, w=5, h=4, windows=[1, 3], roof="red")
for x, y in [(13, 15), (2, 20), (2, 33), (39, 38), (30, 21)]:
    town.oak(x, y)
obj(type="bench", x=7, y=20)
obj(type="bench", x=11, y=20)
obj(type="bench", x=8, y=33)
for x in (31, 37):
    deco([["topiary"]], x, 5)
obj(type="bench", x=35, y=12)
obj(type="bench", x=19, y=32)
for x, y in [(42, 39), (3, 26), (6, 19), (3, 16), (14, 20), (31, 4), (8, 6), (13, 5), (3, 39), (10, 39), (29, 5)]:
    if g[x, y] == "." and g[x, y - 1] == ".":
        fir(x, y)

FORUM_PLATE = (GATE_X, 28)                       # LANDMARKS: the plate on the forum fountain's basin
SIGN = (25, 39)                                  # LANDMARKS: the gate sign, by the road inside the cut
obj(type="signpost", x=SIGN[0], y=SIGN[1])
INSPECT = lufenia_people.landmarks(SIGN, (GATE_X, 15), (18, 13), FORUM_PLATE, SKYGLASS)

doc = {
    "id": "lufenia",
    "name": "Lufenia",
    "kits": ["town", "castle"],
    "music": "town",
    "entrances": {"gate": [GATE_X, 41]},
    "objects": town.objects,
    "npcs": lufenia_people.outdoor(),
    "inspect": INSPECT,
    "transitions": [{"x": x, "y": H - 1, "targetMap": "overworld", "targetEntrance": "wnd_lufenia"}
                    for x in (GATE_X, GATE_X + 1)],
    "encounterChance": 0,
    "encounters": [],
    "canSave": True,
    "no_static_chokepoints": True,
    "no_unreachable_walkable": True,
}
HEADER = f"""GENERATED by assets-src/tools/layouts/wind/lufenia_town.py - edit the script, not this file.
{NOTE}
ground legend: . grass  : cobble  , gravel  # wall (the mesa's cliff rim and the terrace ledges)"""

lufenia_vaults.apply(g, doc, deco)     # CS-7: the Star Vaults' stair and the sites' clue people
THEME.apply(doc, "lufenia", g)               # AR-W2: the approved town theme (docs/TOWN_THEMES.md)
if __name__ == "__main__":
    print(write_map("lufenia", HEADER, doc, g.text()))
