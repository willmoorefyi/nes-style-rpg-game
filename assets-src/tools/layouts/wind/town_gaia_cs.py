"""Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 sites 22, 23): the Classic sites' clue people in Gaia (lesson L5;
`town_gaia.py` adds them to its outdoor NPCs). Each speaks from the band's start, on no flag.

- the moor shepherd: Cairnmoor's four barrow mouths and its two wards (both needed, either order);
- the old rigger: the Windworks' sky-dock to the north-west and its turbines, which swing the bridges.
"""
from __future__ import annotations

NPCS = [
    {"id": "gaia_cs22_shepherd", "sprite": "farmer", "x": 8, "y": 14, "dialog": [{"text": [
        "Up on the moors east of here my flock won't graze near the four barrows. Cairnmoor, the old folk call it.",
        "Four mouths, one hall underneath. The dead kings sealed it with two wards, one east and one west.",
        "Wake both wards, in any order, and the capstone in the hall will lift. One alone does nothing."]}]},
    {"id": "gaia_cs23_rigger", "sprite": "labourer", "x": 29, "y": 25, "dialog": [{"text": [
        "I rigged sails at the Windworks once, the sky-dock on the isle north-west. Only an airship reaches it now.",
        "The bridges there hang on the wind. Set a turbine turning and its bridge swings across the gap.",
        "Stop it and the bridge swings back. Mind which turbine you leave turning."]}]},
]
