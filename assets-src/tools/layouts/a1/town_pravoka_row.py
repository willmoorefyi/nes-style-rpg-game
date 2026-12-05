"""Pravoka's door into site 2, Rotting Row (docs/CLASSIC_SITES_PLAN.md 7.1 site 2; pass CS-1): a ruined house, its
roof half fallen in, on the meadow under the north cliffs at the head of Lantern Street (the south lane has no free
lot: decision CS-L5 of the plan's implementation log). Its door is the named entrance `pravoka_row` of the `pravoka`
map (a town door, never a world spot) into `a1-rotting-row`. Classic shows an empty ruin; the Coven's hall below is
a Remix matter (atlas 3.2). `town_pravoka.py` calls `add`."""
from __future__ import annotations

RUIN = (13, 2)                       # the house's top-left (5 wide, 4 tall, door at x + 2 on its bottom row)
ENTRANCE = "pravoka_row"
INSPECT = [{"x": RUIN[0] + 1, "y": RUIN[1] + 3, "text": [
    "The house on the cliff lane stands empty. Its roof has fallen in at the back, and the shutters hang loose.",
    "The neighbours call the lane Rotting Row. Nobody has lived here since the fever, they say."]}]


def add(obj, deco) -> list[dict]:
    """The ruin and its dressing; returns its inspect cells."""
    x, y = RUIN
    obj(type="house", name=ENTRANCE, x=x, y=y, w=5, h=4, door=2, windows=[], storeys=1, roof="slate", wall="stone",
        enter={"map": "a1-rotting-row", "entrance": "door"})
    for cx, cy in ((x - 1, y + 3), (x + 5, y + 3)):
        obj(type="crate", x=cx, y=cy)
    return INSPECT
