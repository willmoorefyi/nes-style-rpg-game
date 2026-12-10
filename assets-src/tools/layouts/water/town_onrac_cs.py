"""Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 site 19, 9.7): what the Classic sites add to Onrac (`town_onrac.py`).

- Site 19's town door: a second plank from the dry dock's east walkway out over the basin to the diving bell, the
  Drowned Galleon's way down (entrance `galleon`, the plank `GALLEON_PLANK`). Like the submarine's gangway it is an
  oxyale gate (`keyItemGates` requiredItem oxyale, its message in the diver's voice); its transition leads to
  `wat-galleon-1` entrance `arrival`. The verifier never enters a site map, so the gate guards a dead end
  (`questMutateGeneric.siteExcuse`, CS-L101).
- The clue people (lesson L5): the diver by the bell (the galleon's two pumps), the tide reader on the quay (the
  lagoon's tide), the old whaler in Tar Lane (Hrimfell's cairns). Each speaks from the band's start.
"""
from __future__ import annotations

GALLEON_PLANK = (43, 30)                 # a plank cell over the basin, beside the east walkway
GALLEON = (44, 30)                       # the walkway cell in front of it (the return point)
BELL = (43, 28)                          # the diving bell, 1x2, on the basin water north of the plank


def cs6(piece: str, w: int, h: int) -> list[list[str]]:
    return [[f"cs6_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


GATE_MESSAGE = [{"text": [
    "The old diver steadies the bell's chain: \"Down there? The bell holds air for one man and an hour.\"",
    "\"You'd want air of your own. The fairies' oxyale, if such a thing is real.\""]}]
NPCS = [
    {"id": "onrac_diver", "sprite": "labourer", "x": 45, "y": 28, "dialog": [{"text": [
        "I've been down to the old galleon under the harbour, in the bell. Her lower decks are full of the sea.",
        "She had two pumps when she sank. Work one and the water runs into the other deck. Mind which you drain.",
        "The plank by me goes to the bell. Breathe oxyale and the sea's no wall at all."]}]},
    {"id": "onrac_tide_reader", "sprite": "young_woman", "x": 27, "y": 32, "dialog": [{"text": [
        "East along the cliffs there's a lagoon in a cleft. The sea goes in and out of it fast as breathing.",
        "Twelve steps it's low, twelve steps it's high, my father said. Cross the reef when it shows,",
        "and if it covers, stand on the rocks and count. It always comes back."]}]},
    {"id": "onrac_old_whaler", "sprite": "old_man", "x": 30, "y": 13, "dialog": [{"text": [
        "North in the snow is Hrimfell, the giants' hold. A white waste lies before it that turns men round.",
        "Walk cairn to cairn, the old ones said. Inside, the doors are sealed with ice. Fire opens them,",
        "but a flame burns out. Keep your fire lit and keep moving."]}]},
]


def apply(g, doc: dict, deco) -> None:
    """Lays the plank, places the bell and adds the entrance, gate, transition and people to Onrac's doc."""
    g.set(*GALLEON_PLANK, "=")
    deco(cs6("diving_bell", 1, 2), *BELL, on_water=True, collide="alpha")
    doc["entrances"]["galleon"] = list(GALLEON)
    doc["keyItemGates"].append({"x": GALLEON_PLANK[0], "y": GALLEON_PLANK[1], "requiredItem": "oxyale",
                                "permanent": False, "message": GATE_MESSAGE})
    doc["transitions"].append({"x": GALLEON_PLANK[0], "y": GALLEON_PLANK[1], "targetMap": "wat-galleon-1",
                               "targetEntrance": "arrival"})
    doc["inspect"].append({"x": BELL[0], "y": BELL[1] + 1, "text": [
        "A diving bell of riveted iron hangs on its chain over the basin, its glass port green with weed.",
        "Painted on its rim: \"TO THE GALLEON.\""]})
    doc["npcs"] += [dict(n) for n in NPCS]
