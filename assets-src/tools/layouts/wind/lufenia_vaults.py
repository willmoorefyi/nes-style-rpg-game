"""Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 24, the CS-7 design sheet ~/temp/ff-game/cs7/design/site_24.md):
what the Classic sites add to Lufenia (`lufenia_town.py`).

- Site 24's town door: a marble stair between two armillary posts in the scholars' quarter, beside the west
  observatory dome, going down to the Star Vaults (entrance `lufenia_vaults`, the stair `STAIR`, art `cs7_vault_stair`
  2x2; its bottom row is the steps). The transition leads to `wnd-star-vaults-b1` entrance `arrival`.
- The clue people (lesson L5), visitors who speak the common tongue (the Lufenians speak the old tongue until
  LUFENIAN_LEARNED, so a clue never waits on it): a stargazer by the stair (the vault floor's three constellations, in
  order), a night watcher by the sky-glass (Castle Nocturne's two mirrors), a trapper on the gate road (the Tusk
  Barrens' thin ice).
"""
from __future__ import annotations

STAIR = (11, 4)                          # the art's top-left (2 wide, 2 tall); the bottom row is the steps
ENTRANCE = "lufenia_vaults"
ARRIVAL = (STAIR[0], STAIR[1] + 2)       # the cell before the steps (the return point)


def cs7(piece: str, w: int, h: int) -> list[list[str]]:
    return [[f"cs7_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


NPCS = [
    {"id": "luf_cs24_stargazer", "sprite": "mage", "x": 13, "y": 6, "dialog": [{"text": [
        "I came to Lufenia for its sky. The scholars let me read their vault stair's lintel, the one by the dome.",
        "Down there the floor is a star map. Step its signs in the old order: Lantern, Wheel, Crown.",
        "The Serpent is the false sign. Step on it and the sky goes dark again."]}]},
    {"id": "luf_cs25_watcher", "sprite": "young_woman", "x": 44, "y": 6, "dialog": [{"text": [
        "From this glass you can see a black castle on an isle far to the north-west, where only an airship goes.",
        "Castle Nocturne. Its doors open to moonlight alone, and the moonlight comes in by mirrors.",
        "Turn both mirrors of a hall to its moon door, or it stays shut. One is never enough."]}]},
    {"id": "luf_cs27_trapper", "sprite": "labourer", "x": 26, "y": 33, "dialog": [{"text": [
        "I trap the Tusk Barrens, the ice east of here where the mammoths graze. They wander; never the same place twice.",
        "Mind the thin ice by the frozen pool. It cracks and drops you into the caves under the snow.",
        "There's an old rope down there. Throw it up the crevasse and you've a way back."]}]},
]
INSPECT = [
    {"x": STAIR[0], "y": STAIR[1], "text": [
        "A marble stair between two armillary posts goes down under the observatory.",
        "The lintel is carved in the old tongue with three signs: a lantern, a wheel, a crown."]},
]


def apply(g, doc: dict, deco) -> None:
    """Places the stair and adds the entrance, transition, inspect cell and people to Lufenia's doc."""
    for x in (STAIR[0], STAIR[0] + 1):
        g.set(x, STAIR[1] + 1, ".")
        g.set(x, ARRIVAL[1], ",")
    deco(cs7("vault_stair", 2, 2), *STAIR, walk_cells=[[0, 1], [1, 1]], behind_rows=0)
    doc["entrances"][ENTRANCE] = list(ARRIVAL)
    doc["transitions"] += [{"x": x, "y": STAIR[1] + 1, "targetMap": "wnd-star-vaults-b1", "targetEntrance": "arrival"}
                           for x in (STAIR[0], STAIR[0] + 1)]
    doc["inspect"] += [dict(i) for i in INSPECT]
    doc["npcs"] += [dict(n) for n in NPCS]
