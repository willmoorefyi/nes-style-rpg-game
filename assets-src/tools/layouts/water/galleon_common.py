"""Pass CS-6 site 19, the Drowned Galleon (docs/CLASSIC_SITES_PLAN.md 7.1, cs19; band B6): what its four decks share
(`galleon_upper.py` decks 1-2, `galleon_lower.py` decks 3-4). The flood pumps (M2 toggles + M6 patches, D-CS16;
design sheet ~/temp/ff-game/cs6/design/site_19.md 3): a pump wheel on a deck moves the sea from one compartment into
the other, so of each pair one is flooded (`≈`) and one drained (`_`). The plate by each wheel says so (L5); the sea
cocks on the face above each compartment's passage show which is open (L4).
"""
from __future__ import annotations

from cs_wat_common import cs6, swap

N = 19
NOTE = ("Concept: a treasure galleon that went down in Onrac's bay a hundred years ago, sitting upright on the sea bed "
        "with her decks full of the sea; the diving bell hangs over her hatch.\n"
        "Distinct: tarred plank decks, gun carriages, hammocks and barrels, hull breaches on the walls, brass sea cocks "
        "and pump wheels that send the sea from one compartment to another.\n"
        "Topology: the bell's ladder -> deck 1 -> the main hatch -> deck 2 (pump A: the port passage) -> deck 3 (pump B: "
        "the bilge walk) -> the hold -> the Wreck Naga.\n")


def pump(f, flag: str, x: int, y: int, dry_cells: list, wet_cells: list, a: str, b: str, cocks: tuple) -> None:
    """A pump wheel at (x, y) (its look on the foot (x, y + 1)): unset, `a` is drained and `b` flooded; set, they trade.
    `cocks`: the two sea cocks (x, y) on the faces above `a`'s and `b`'s passages (open over the flooded one)."""
    (ax, ay), (bx, by) = cocks
    swap(f, flag, dry_cells, wet_cells, open_="_", shut="≈", props=[
        ("pump_wheel_a", "pump_wheel_b", x, y, 1, 2, {"behind_rows": 0}),
        ("sea_cock_shut", "sea_cock_open", ax, ay, 1, 2, {"on_wall": True}),
        ("sea_cock_open", "sea_cock_shut", bx, by, 1, 2, {"on_wall": True})])
    f.look(x, y + 1, {"condition": flag, "text": [f"A ship's pump wheel. Its lever is thrown toward the {b}.",
                                                  f"Throw it back toward the {a}?"]},
           {"text": [f"A ship's pump wheel. Its lever is thrown toward the {a}.", f"Throw it toward the {b}?"]},
           toggleFlag=flag,
           onText=[f"The pump groans and the deck shudders. Water drains out of the {b} and floods the {a}."],
           offText=[f"The pump groans and the deck shudders. Water drains out of the {a} and floods the {b}."])


def plate(f, x: int, y: int, text: str) -> None:
    """The bosun's brass plate on a face (x, y) over its foot, the pumps' hint (L5)."""
    f.deco(cs6("pump_plate", 1, 2), x, y)
    f.look(x, y + 1, "A brass plate, green with age: \"ONE PUMP, TWO HOLDS. WHAT IT DRAINS, IT FLOODS THE OTHER.\"", text)
