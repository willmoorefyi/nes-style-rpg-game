"""Pass CS-7 site 23, the Windworks (docs/CLASSIC_SITES_PLAN.md 7.1, cs23; band B7): what its four floors share
(`windworks_lower.py` floors 1-2, `windworks_upper.py` floors 3-4). The turbines (M2 toggles + M6 patches, D-CS16;
design sheet ~/temp/ff-game/cs7/design/site_23.md 3): a turbine's lever sets it turning, and its wind swings a plank
bridge over the open sky from one landing to another; stopped, the bridge swings back. Of each pair one bridge spans
the gap and one hangs folded. The turbine's blades show its state (L4); the rigger's plate by each lever says what it
does (L5).
"""
from __future__ import annotations

from cs_wnd_common import cs7, swap

N = 23
EXIT = ("overworld", "wnd_windworks")
NOTE = ("Concept: a sky-dock the old airship builders hung off a peak in the north, its gantries over open sky; long "
        "derelict, its wind turbines still turn when set going, and its machines still walk.\n"
        "Distinct: plank decks and iron gantries over the void, wind turbines and their levers, swinging bridges, "
        "gear walls, steam pipes, golem cradles, blueprint tables, signal lamps, wind socks, an airship's wreck.\n"
        "Topology: the gangway -> floor 1 the landing deck (turbine one: the north bridge) -> floor 2 the gear hall -> "
        "floor 3 the mooring gantries (turbine two: the east bridge) -> floor 4 the flight deck -> the Gear Colossus.\n")


def turbine(f, flag: str, lever: tuple[int, int], blades: tuple[int, int], off_bridge: list, on_bridge: list,
            off_name: str, on_name: str, plate: tuple[int, int]) -> None:
    """A turbine's lever at `lever` (1x2, its look on the foot), its blades (2x2) at `blades`; unset, `off_bridge`
    spans the sky and `on_bridge` hangs folded; set, they trade. The rigger's plate (a blueprint table, 2x1) at `plate`."""
    swap(f, flag, off_bridge, on_bridge, open_="_", shut="≈", props=[
        ("turbine_lever", "turbine_lever_on", lever[0], lever[1], 1, 2, {"behind_rows": 0}),
        ("turbine", "turbine_on", blades[0], blades[1], 2, 2, {"behind_rows": 0})])
    f.look(lever[0], lever[1] + 1,
           {"condition": flag, "text": ["The turbine spins, roaring. Its lever is thrown to GO.", "Throw it to STOP?"]},
           {"text": ["A turbine lever, thrown to STOP. The blades beside it hang still.", "Throw it to GO?"]},
           toggleFlag=flag,
           onText=["The blades catch the wind and roar. With a groan of chains the " + off_name + " bridge folds",
                   "up out of the sky, and the " + on_name + " bridge swings down across the gap."],
           offText=["The blades slow and stop. The " + on_name + " bridge folds up out of the sky,",
                    "and the " + off_name + " bridge swings back down across the gap."])
    f.look(blades[0], blades[1] + 1,       # the blades answer too (L16 spreads it over their faced cells)
           {"condition": flag, "text": ["The turbine's sails spin in a roaring blur. The whole gantry hums."]},
           {"text": ["A great wind turbine, its sails hanging still. Its lever stands beside it."]})
    f.deco(cs7("blueprint_table", 2, 1), *plate)
    f.look(plate[0], plate[1], "A rigger's table, a plan of the bridges pinned to it:",
           f"\"TURBINE STILL: THE {off_name.upper()} BRIDGE. TURBINE TURNING: THE {on_name.upper()} BRIDGE.\"")
