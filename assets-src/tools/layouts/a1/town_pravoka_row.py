"""Pravoka's door into site 2, Rotting Row (docs/CLASSIC_SITES_PLAN.md 7.1 site 2; pass CS-1): a ruined house, its
roof half fallen in, on the meadow under the north cliffs at the head of Lantern Street (the south lane has no free
lot: decision CS-L5 of the plan's implementation log). Its door is the named entrance `pravoka_row` of the `pravoka`
map (a town door, never a world spot) into `a1-rotting-row`. Classic shows an empty ruin; the Coven's hall below is
a Remix matter (atlas 3.2). CS-1 art: the user's ruined-house render (6x4 cells, gen/approved/town/cs1_sites), its
door on the bottom row's third cell. `town_pravoka.py` calls `add` (the icon, its crate and inspect cell) and
`door` (the transition and the entrance the town map's doc takes)."""
from __future__ import annotations

RUIN = (12, 2)                       # the art's top-left (6 wide, 4 tall)
DOOR = (RUIN[0] + 2, RUIN[1] + 3)    # the open door, on the bottom row
ENTRANCE = "pravoka_row"
INSPECT = [{"x": RUIN[0] + 1, "y": RUIN[1] + 3, "text": [
    "The house on the cliff lane stands empty. Its roof has fallen in at the back, and the shutters hang loose.",
    "The neighbours call the lane Rotting Row. Nobody has lived here since the fever, they say."]}]


def add(obj, deco) -> list[dict]:
    """The ruin and its dressing; returns its inspect cells."""
    x, y = RUIN
    deco([[f"cs1_ruined_house_pravoka_{r}_{c}" for c in range(6)] for r in range(4)], x, y, walk_cells=[[2, 3]],
         collide="alpha", behind_rows=0)    # a ruin: its broken walls stay solid, no walk-behind
    obj(type="crate", x=x + 7, y=y + 3)
    return INSPECT


def door() -> tuple[dict, list[dict]]:
    """The entrance (the cell before the door) and the door's transition into the ruin."""
    return ({ENTRANCE: [DOOR[0], DOOR[1] + 1]},
            [{"x": DOOR[0], "y": DOOR[1], "targetMap": "a1-rotting-row", "targetEntrance": "door", "effect": "door"}])
