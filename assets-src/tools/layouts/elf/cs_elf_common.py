"""Pass CS-2 (docs/CLASSIC_SITES_PLAN.md 7.1 ELF; the user-approved design sheets docs/sites/design/): what
the ELF region's four Classic sites share: their bands (sites 5 and 6 B2, S4-S6; sites 7 and 8 B3, S7-S10), their
fight tables (placeholders by theme from the bands' pools, D-CS8) and the import paths of the site helpers
(`layouts/sites/`). Each site script imports `SiteFloor`, `art`, `cs2`, `chest`, `place` and its table from here.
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
BANDS = {5: "B2", 6: "B2", 7: "B3", 8: "B3"}

# Site 5, the Elfheim Royal Barrow: the band's undead (shadows suit the dark)
BARROW_B1 = table([[("skeleton", 2, 4)], [("zombie", 2, 3), ("ghoul", 1, 1)], [("ghoul", 2, 3)], [("ghast", 1, 2)],
                   [("shadow", 1, 2)]])
BARROW_B2 = table([[("ghast", 2, 3)], [("ghoul", 2, 4)], [("skeleton", 3, 4), ("ghast", 1, 1)], [("shadow", 2, 2)],
                   [("bloodbones", 1, 1)]])
BARROW_B3 = table([[("ghast", 2, 3)], [("ghoul", 3, 4)], [("shadow", 2, 2), ("ghast", 1, 1)], [("skeleton", 4, 5)],
                   [("bloodbones", 1, 1), ("shadow", 1, 1)]])
# Site 6, the Moonwell Circle: forest beasts in the grove, stone guardians in the well cave
GROVE = table([[("wolf", 2, 4)], [("gr_wolf", 1, 2)], [("werewolf", 1, 2)], [("cobra", 1, 2), ("wolf", 1, 1)],
               [("gargoyle", 1, 1)]])
WELL_CAVE = table([[("gargoyle", 1, 2)], [("crawler", 1, 2)], [("gray_ooze", 1, 1)], [("gargoyle", 2, 2)],
                   [("gargoyle", 1, 1), ("crawler", 1, 1)]])
# Site 7, Webwood: the brood's insects
THICKET = table([[("black_widow", 2, 4)], [("tarantula", 1, 2)], [("crawler", 1, 2)],
                 [("cobra", 1, 1), ("tarantula", 1, 1)], [("scorpion", 1, 1)]])
HOLLOW = table([[("black_widow", 3, 5)], [("tarantula", 2, 3)], [("crawler", 2, 2)], [("scorpion", 1, 2)],
                [("gigas_worm", 1, 1)]])
# Site 8, the Gloam Caverns: undead and winged things (no bat enemy of the original: the gargoyle is the band's flier)
GLOAM_B1 = table([[("skeleton", 3, 4)], [("shadow", 1, 3)], [("ghoul", 2, 3)], [("gargoyle", 1, 2)], [("crawler", 1, 1)]])
GLOAM_B2 = table([[("ghast", 2, 3)], [("shadow", 2, 2), ("ghast", 1, 1)], [("gray_ooze", 1, 2)], [("gargoyle", 2, 2)],
                  [("bloodbones", 1, 1)]])
GLOAM_B3 = table([[("ghast", 2, 3)], [("skeleton", 4, 5)], [("shadow", 2, 2)], [("ghoul", 3, 3), ("ghast", 1, 1)],
                  [("bloodbones", 1, 1), ("shadow", 2, 2)]])


def cs2(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a CS-2 pack piece (gen/approved/town/cs2_sites: `cs2_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="cs2")


def chest(n: int, cid: str, x: int, y: int, **kw) -> dict:
    """A chest of ELF site n in its band (site_loot's draw)."""
    return chest_npc(n, cid, BANDS[n], x, y, **kw)
