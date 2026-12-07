"""Pass CS-1 (docs/CLASSIC_SITES_PLAN.md 7.1 A1): what act 1's four Classic sites share: the band (B1, S1-S3), their
fight tables (placeholders by theme, D-CS8; `sites.yaml` lists the enemies outside the band's tables with reasons) and
the import paths of the site helpers (`layouts/sites/`). Each site script imports `SiteFloor`, `chest`, `place` and its
table from here.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from props_ar import place  # noqa: E402,F401
from sites.site_floor import CAVE, CRYPT, HOUSE, HOUSE_KITS, SiteFloor, art  # noqa: E402,F401
from sites.site_loot import chest_npc, table_lines  # noqa: E402,F401
from sites.site_tables import table  # noqa: E402

BAND = "B1"
OUT = "overworld"

# Site 1, Erdrick's Crypt: the first band's dead (the temple's skeletons, the mainland's zombies and ghouls)
CRYPT_B1 = table([[("skeleton", 2, 3)], [("zombie", 1, 3)], [("skeleton", 1, 2), ("gr_imp", 1, 2)],
                  [("ghoul", 1, 1), ("zombie", 0, 1)], [("wolf", 2, 3)]])
CRYPT_B2 = table([[("zombie", 2, 4)], [("ghoul", 1, 2)], [("skeleton", 2, 4)], [("ghoul", 1, 1), ("skeleton", 1, 2)],
                  [("zombie", 1, 2), ("ghoul", 1, 1)]])
# Site 2, Rotting Row: vermin and the restless dead of a fever house
ROW_1 = table([[("gr_imp", 2, 3)], [("wolf", 1, 2)], [("skeleton", 1, 2)], [("gr_imp", 1, 2), ("wolf", 1, 1)],
               [("skeleton", 2, 3)]])
ROW_B1 = table([[("skeleton", 2, 3)], [("gr_imp", 2, 4)], [("zombie", 1, 2)], [("skeleton", 1, 2), ("gr_imp", 1, 2)],
                [("zombie", 2, 3)]])
# Site 3, the lighthouse and the cove: Bikke's deserters, and the Aldi's sea things in the cave
TOWER = table([[("pirate", 2, 3)], [("gr_imp", 2, 3)], [("pirate", 1, 2), ("gr_imp", 1, 1)], [("wolf", 1, 2)],
               [("pirate", 3, 4)]])
COVE = table([[("sahagin", 1, 2)], [("pirate", 2, 4)], [("bigeyes", 2, 3)], [("sahagin", 1, 1), ("pirate", 1, 2)],
              [("buccaneer", 1, 1)]])
# Site 4, Howling Hollow: the beasts of the first band
HOLLOW = table([[("wolf", 2, 3)], [("black_widow", 1, 3)], [("gr_imp", 2, 3)], [("wolf", 1, 2), ("gr_wolf", 0, 1)],
                [("crazy_horse", 1, 1)]])
DEN = table([[("wolf", 3, 4)], [("gr_wolf", 1, 1)], [("black_widow", 2, 3)], [("wolf", 2, 3), ("black_widow", 1, 1)],
             [("werewolf", 1, 1)]])


def chest(n: int, cid: str, x: int, y: int, **kw) -> dict:
    """A B1 chest of site n (site_loot's draw)."""
    return chest_npc(n, cid, BAND, x, y, **kw)
