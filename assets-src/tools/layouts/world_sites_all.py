"""Pass CS (docs/CLASSIC_SITES_PLAN.md 7.2): the Classic sites' world-door modules by region, joined in `world.py`'s
content step (`CSW`): act 1's (`a1/world_a1_sites.py`), Elfland's (`elf/world_sites_cs.py`) and, since CS-3, the
EARTH region's (`earth/world_sites_cs.py`) and, since CS-4, the FIRE region's (`fire/world_sites_cs.py`). Each module gives its entrances, transitions, content (objects, inspect
cells, errors), patches and ambient entries.
"""
from __future__ import annotations

from a1 import world_a1_sites as CSA1  # noqa: F401
from earth import world_sites_cs as CSERT  # noqa: F401
from elf import world_sites_cs as CSELF  # noqa: F401
from fire import world_sites_cs as CSFIR  # noqa: F401

CSW = (CSA1, CSELF, CSERT, CSFIR)
