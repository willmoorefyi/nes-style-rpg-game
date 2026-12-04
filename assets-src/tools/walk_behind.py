"""QOL walk-behind (2026-12-03; the default since pass TDR, user ruling 2026-12-04): "any standing sprite that is
multiple rows tall should allow the main character to walk 'behind' it on the 2nd+ row (similar to how a house
works)". The upper rows of a standing object (a pillar's capital, a statue's head, a fountain's spout, a lamp head, a
well's roof, a stall's awning, a set piece's crown) are drawn over characters and stay walkable, so the player can
step behind them the way they step behind a house's ridge row; the base row blocks.

Every deco two or more rows tall on a non-world map walks behind all its rows but the last (`behind_rows` h - 1) by
default, unless
  - it sets `behind_rows: k` itself (`behind_rows: 0` keeps it solid: the explicit opt-out);
  - it sets one of the options that already decide its layers or move its art off its cells (OWN_LAYERS: above,
    above_rows, walkable_rows, on_wall, on_water, passage, waterline, offset);
  - it is `block: false` (already walkable art: flat by design, a rug, a sky ring, a bridge gap);
  - its family is in EXCEPT (not "standing": flat furniture seen from above, floes, vehicles wider than tall ...,
    each with its reason), or in ROWS (a building whose lower rows are its facade: the house rule, its top row only).
A `fountain` object takes 1 (its spout row; the basin blocks). World maps (the overworld) take no default: every
object there is a landmark symbol drawn at map scale (the towns, castles, caves, towers, the ruin's pillars), which
the town-icon exception covers; an explicit `behind_rows` still works there.

A cell of the top k rows walks behind only when (resolve, then settle):
  - its ground is walkable (a prop set against a wall keeps that cell solid and drawn under characters);
  - it is not an NPC, inspect, entrance or transition cell (nothing is hidden behind art);
  - it is reachable on foot from the map's entrances once every candidate is open (an unreachable pocket behind a
    prop stays blocked, never exempted from no_unreachable_walkable);
  - opening it joins no cells that are far apart (settle: no way through a wall, a sealed dais or a gate, no new
    shortcut between areas).
Every other cell of those rows blocks and is drawn under characters as before. A base cell right under a walk-behind
cell with art blocks too (a character standing in front must not have its head drawn under the capital).
"""
from __future__ import annotations

import re

# family -> walk-behind rows where fewer than h - 1 (a building's facade rows block, as a house's walls do)
ROWS = {
    "cor_hall": 1,          # Cornelia's market hall: a roofed building; its arcade row is the hall's front (house rule)
}
# families that are not "standing" in the walk-behind sense: no default (an explicit behind_rows still applies)
EXCEPT = {
    "bed_long": "a bed seen from above: flat furniture, its top row is the pillow end on the floor",
    "bed_long_prince": "a bed seen from above: flat furniture",
    "drg_nest": "a dragon's nest seen from above: a flat ring of straw and eggs on the floor",
    "dwf_cart": "a mine cart wider than it is tall: a low vehicle on its rails, nothing to stand behind",
    "ice_floe_icon": "ice floes lying flat on the water",
    "cave_mouth_icon": "a cave mouth set into a rock face: an entrance in the ground, not a standing object",
}
# the families listed by the QOL table before the default (kept as documentation: each now takes h - 1)
LISTED_BEFORE_TDR = (
    "pillar", "statue", "tpillar", "tpillar_broken", "fiend_statue", "drg_pillar", "drg_pillar_slim", "drg_statue",
    "drg_statue_big", "drg_perch", "dwf_pillar", "dwf_pillar_slim", "dwf_king", "cor_well", "cor_haycart", "elf_lamp",
    "elf_moongate", "elf_tree", "cre_wellhead", "luf_pylon", "luf_legionary", "luf_forum", "onr_lantern",
    "onr_netrack", "gai_shrine", "gai_glass", "gai_kite", "stall", "tower", "windmill_icon", "dome_icon",
    "bell_tower_icon", "lighthouse_icon", "tent_icon",
)
# options that already decide a deco's layers or move its art off its cells: no default there
OWN_LAYERS = ("above", "above_rows", "walkable_rows", "on_wall", "on_water", "passage", "waterline", "offset")
FOUNTAIN = [["fountain_00", "fountain_01"], ["fountain_10", "fountain_11"]]
_GRID = re.compile(r"^(.+)_\d+_\d+$")


def family(parts: list[list[str | None]]) -> str | None:
    """The family of a deco's parts: `pillar` for [[pillar_top], [pillar_bottom]], `cor_well` for cor_well_<r>_<c>."""
    names = [n for row in parts for n in row if n]
    if not names:
        return None
    fams = set()
    for n in names:
        m = _GRID.match(n)
        fams.add(m.group(1) if m else re.sub(r"_(top|bottom)$", "", n))
    return fams.pop() if len(fams) == 1 else None


def rows_of(o: dict, world: bool) -> int:
    """The walk-behind rows of an object (0: none)."""
    if o.get("type") == "fountain":
        k = o.get("behind_rows", 0 if world else 1)
        h = 2
    elif o.get("type") == "deco":
        h = len(o["parts"])
        if "behind_rows" in o:
            k = o["behind_rows"]
            clash = [key for key in OWN_LAYERS if o.get(key)] if k else []
            if clash:
                raise ValueError(f"deco at ({o['x']}, {o['y']}): behind_rows with {', '.join(clash)}")
        elif world or h < 2 or o.get("block") is False or any(o.get(key) for key in OWN_LAYERS):
            return 0
        else:
            fam = family(o["parts"]) or ""
            k = 0 if fam in EXCEPT else ROWS.get(fam, h - 1)
    else:
        return 0
    if not isinstance(k, int) or not 0 <= k < h:
        raise ValueError(f"{o['type']} at ({o.get('x')}, {o.get('y')}): behind_rows must be 0..{h - 1}, not {k!r}")
    return k


def parts_of(o: dict) -> list[list[str | None]]:
    return FOUNTAIN if o["type"] == "fountain" else o["parts"]


def resolve(src: dict, objects: list[dict], walkable_ground) -> list[dict]:
    """Copies of the objects, each walk-behind prop with `_behind`: its candidate cells [i, j] (relative)."""
    world = bool(src.get("regions") or src.get("world") or src.get("terrain") == "organic")
    keep = {(n["x"], n["y"]) for n in src.get("npcs") or []}
    keep |= {(c["x"], c["y"]) for c in src.get("inspect") or []}
    keep |= {tuple(v) for v in (src.get("entrances") or {}).values()}
    keep |= {(t["x"], t["y"]) for t in src.get("transitions") or []}
    out = []
    for o in objects:
        k = rows_of(o, world)
        if not k:
            out.append(o)
            continue
        x, y, parts = o["x"], o["y"], parts_of(o)
        cand = [[i, j] for j in range(k) for i, name in enumerate(parts[j])
                if (name or o.get("collide") == "alpha") and walkable_ground(x + i, y + j)
                and (x + i, y + j) not in keep]
        out.append({**o, "_behind": cand})
    return out


def settle(objects: list[dict], collide, starts: list, reach, walkable) -> None:
    """Keep the candidates that are safe to open. `collide(objects)` is the map's collision with those objects;
    a candidate is dropped (it stays blocked and drawn under characters) when no start reaches it with every
    candidate open, or when its cluster (4-connected candidate cells) brings two cells round it more than DETOUR
    steps closer than they are with every candidate closed: walking behind a prop never opens a way through a wall,
    a sealed dais or a gate (the step behind a pillar saves 4 steps; the walk round its front is 6)."""
    opened = collide(objects)
    closed = collide([{**o, "_behind": []} if "_behind" in o else o for o in objects])
    seen = reach(opened, starts)
    cand = {(o["x"] + i, o["y"] + j) for o in objects for i, j in o.get("_behind") or []}
    keep = {c for c in cand if c in seen}
    for cluster in _clusters(keep):
        edge = {(x + dx, y + dy) for x, y in cluster for dx, dy in STEPS} - cluster
        edge = sorted(c for c in edge if walkable(opened, *c))
        for k, a in enumerate(edge):
            rest = edge[k + 1:]
            near = _dist(opened, a, walkable, FAR)
            far = _dist(closed, a, walkable, max([near.get(b, FAR) for b in rest], default=0) + DETOUR)
            if any(far.get(b, FAR + DETOUR + 1) > near.get(b, FAR) + DETOUR for b in rest):
                keep -= cluster
                break
    for o in objects:
        if "_behind" in o:
            o["_behind"] = [[i, j] for i, j in o["_behind"] if (o["x"] + i, o["y"] + j) in keep]


DETOUR = 8
FAR = 64
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _clusters(cells_: set) -> list[set]:
    out, left = [], set(cells_)
    while left:
        stack = [min(left)]
        group = {stack[0]}
        left.discard(stack[0])
        while stack:
            x, y = stack.pop()
            for dx, dy in STEPS:
                n = (x + dx, y + dy)
                if n in left:
                    left.discard(n)
                    group.add(n)
                    stack.append(n)
        out.append(group)
    return sorted(out, key=min)


def _dist(coll, a, walkable, limit: int) -> dict:
    """Steps on foot from a to every cell within `limit` steps over `coll`."""
    dist, frontier = {a: 0}, [a]
    for d in range(1, limit + 1):
        nxt = []
        for x, y in frontier:
            for dx, dy in STEPS:
                n = (x + dx, y + dy)
                if n not in dist and walkable(coll, *n):
                    dist[n] = d
                    nxt.append(n)
        frontier = nxt
    return dist


def cells(objects: list[dict]) -> set[tuple[int, int]]:
    """Every walk-behind cell of the map (absolute)."""
    return {(o["x"] + i, o["y"] + j) for o in objects for i, j in o.get("_behind") or []}
