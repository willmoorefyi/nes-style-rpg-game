"""Pass CS-3 (docs/CLASSIC_SITES_PLAN.md 7.1 EARTH; the user-approved design sheets ~/temp/ff-game/cs3/design/): what
the EARTH region's four Classic sites share: their band (B4, S11-S14; boss levels L14 / L14 / L16 / L13 by distance,
L29), their fight tables (placeholders by theme from the band's pool, D-CS8), the CS-3 art pack's cells
(`gen/approved/town/cs3_sites`, `cs3_<piece>_<r>_<c>`) and the lock-chamber and rail helpers the Millrace and the
Deepmine share. Each site script imports `SiteFloor`, `cs3`, `chest`, `place` and its table from here.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from props_ar import place  # noqa: E402,F401
from sites.site_floor import SiteFloor, art  # noqa: E402,F401
from sites.site_loot import chest_npc, table_lines  # noqa: E402,F401
from sites.site_tables import table  # noqa: E402

OUT = "overworld"
BAND = "B4"
WALL = 1                      # TerrainType.Wall: a patch that keeps a repainted prop's cells solid

# Site 9, the Duergar Deepmine: the miners' dead and the dwarves' golems
DEEP_B1 = table([[("mummy", 2, 3)], [("wraith", 1, 3)], [("wight", 2, 3)], [("mummy", 1, 1), ("wraith", 1, 2)],
                 [("cockatrice", 2, 2)]])
DEEP_B2 = table([[("wight", 3, 4)], [("mummy", 2, 4)], [("troll", 1, 2)], [("ochre_jelly", 1, 2)], [("minotaur", 1, 1)]])
DEEP_B3 = table([[("minotaur", 1, 2)], [("troll", 2, 2)], [("earth_elemental", 1, 1)], [("wraith", 3, 3)],
                 [("ochre_jelly", 2, 2)]])
DEEP_B4 = table([[("earth_elemental", 1, 1)], [("hill_gigas", 1, 1)], [("minotaur", 2, 2)], [("mummy", 3, 4)],
                 [("wight", 2, 2), ("wraith", 1, 1)]])
# Site 10, the Melmond Undercroft: the plague dead
CROFT_B1 = table([[("ghoul", 3, 4)], [("ghast", 2, 3)], [("wight", 2, 3)], [("ochre_jelly", 1, 2)],
                  [("zombie", 3, 3), ("ghast", 1, 1)]])
CROFT_B2 = table([[("mummy", 2, 3)], [("wraith", 2, 2)], [("wight", 3, 3), ("ghast", 1, 1)], [("ochre_jelly", 2, 2)],
                  [("mummy", 1, 1), ("wraith", 2, 2)]])
# Site 11, the Basilisk Mire: reptiles and gazers (one temple row holds the temple's own basilisk, tableExceptions)
FEN = table([[("cockatrice", 2, 2)], [("anaconda", 1, 2)], [("ogre_mage", 1, 1)], [("sphinx", 1, 1)],
             [("cockatrice", 1, 1), ("anaconda", 1, 1)]])
TEMPLE = table([[("cockatrice", 2, 3)], [("sphinx", 1, 2)], [("anaconda", 2, 2)], [("earth_elemental", 1, 1)],
                [("basilisk", 1, 1), ("cockatrice", 1, 1)]])
# Site 28, Nerrick's Millrace: water and cave things
RACE_B1 = table([[("sahagin_chief", 2, 3)], [("anaconda", 1, 2)], [("hyenadon", 2, 2)], [("ochre_jelly", 1, 2)],
                 [("bigeyes", 2, 3)]])
RACE_B2 = table([[("sahagin_chief", 3, 3)], [("ochre_jelly", 2, 2)], [("anaconda", 2, 2)], [("troll", 1, 1)],
                 [("wraith", 2, 2)]])
RACE_B3 = table([[("hyenadon", 2, 3)], [("troll", 1, 2)], [("anaconda", 2, 2)], [("ochre_jelly", 2, 2)],
                 [("hyenadon", 1, 1), ("troll", 1, 1)]])


def cs3(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-3 pack piece (gen/approved/town/cs3_sites: `cs3_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs3")


def chest(n: int, cid: str, x: int, y: int, **kw) -> dict:
    """A chest of EARTH site n (band B4, site_loot's draw)."""
    return chest_npc(n, cid, BAND, x, y, **kw)


def deco_at(piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
    """A placed object (for a patch's `objects`)."""
    return {"type": "deco", "parts": cs3(piece, w, h), "x": x, "y": y, **kw}
