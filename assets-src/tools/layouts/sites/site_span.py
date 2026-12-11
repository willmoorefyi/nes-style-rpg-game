"""Playtest fix 4 (docs/CLASSIC_SITES_PLAN.md CS-L160..169; the user's rule 37, "a boss can never be walked past"): a
boss's single-file approach. A pit fills the ground between the last room and the boss's hall, and one span crosses
it, one cell wide, north to south: a rope bridge, a gangway, a fallen column, a catwalk ... Each site has its own piece
of the playtest-fix-4 pack (`gen/approved/town/r4b_sites`): a north anchor, two middles that repeat in turn (a, b,
a, ...) and a south anchor, cells `r4b_<piece>_<n|a|b|s>_0_0`.

Fix round 1 (CS-L163, CS-L164): the span is long (its open rows plus an anchor on the floor at each end: 7-8 cells),
the pit is not a rectangle but a ragged hollow (`pit`: each side widens to a seeded row and narrows again, the rims bite
into the rooms beyond, the three columns under the span always open; every column's pit rows are one run and the wall
left over or under it is 0 rows or a top and its 2-row face), and its kind is the place's:
  - `water` (the place's `≈`: a pool, sifting sand, a bog, the melt) carved before the faces, so a wall over it takes
    its face, the shore blends (`edge_blend`) and the water shimmers;
  - `void` (`x`: a drop to the map's depth layers, tools/depth_bake.py: the ragged rock lip, the cliff face) set after
    the faces (`span` does it), and `depth(f, images)` gives the map's `depth` entry.
The solver's S7 (`src/sites/siteBoss.ts`) finds the trigger on a cut cell with no walkable side cell.
"""
from __future__ import annotations

import random

def parts(piece: str, n: int) -> list[list[str]]:
    """The parts grid of an n-cell span: its north anchor, n - 2 middles (a, b, a, ...) and its south anchor."""
    rows = ["n"] + ["ab"[k % 2] for k in range(n - 2)] + ["s"]
    return [[f"r4b_{piece}_{r}_0_0"] for r in rows]


def pit(f, x: int, y0: int, y1: int, left: int, right: int, *, kind: str = "water", seed: int = 0,
        keep: set[tuple[int, int]] | None = None) -> set[tuple[int, int]]:
    """The ragged pit round the span's column `x`, rows y0 .. y1 (its open rows, the wall band between two rooms),
    `left` / `right` cells wide at most each side. Seeded (the same every run): each side wanders a cell at a time
    (never a straight run of more than 3 rows), and each rim bites into the room beyond in one or two short runs
    (2-4 cells, only where the floor behind the bite is two rows deep, so no wall is left a cell thick). The span's
    column and the columns beside it are always open, its anchors (x, y0 - 1), (x, y1 + 1) and their side cells always
    floor, and `keep` (stairs, props) is never taken. Water is carved now; a void is set by `span`."""
    g = f.g
    rng = random.Random(seed or (x * 1009 + y0 * 31 + y1))
    keep = set(keep or ())
    keep |= {(x + d, y) for d in (-1, 0, 1) for y in (y0 - 1, y1 + 1)}
    floor = lambda cx, cy: 0 <= cx < g.w and 0 <= cy < g.h and g[cx, cy] in "-_%"   # noqa: E731
    cells = set()
    def walk(most: int) -> list[int]:                            # a side: widening to a seeded row, then narrowing
        least, n = max(2, most - 3), y1 - y0 + 1                 # (each column's pit rows stay one run: no wall is
        peak, out = rng.randint(1, n - 2), []                    # left hanging between them), a step of 0 or 1 a row,
        w, held = rng.randint(least, most - 1), 0                # never held over 2 rows
        for i in range(n):
            if i:
                grow = 1 if i <= peak else -1
                if held >= 2 or rng.random() < 0.5:
                    if least <= w + grow <= most:
                        w, held = w + grow, 0
            out.append(w)
            held += 1
        return out
    los, his = walk(left), walk(right)
    for y in range(y0, y1 + 1):
        lo, hi = los[y - y0], his[y - y0]
        cells |= {(c, y) for c in range(x - lo, x + hi + 1) if g[c, y] == "W" or abs(c - x) <= 1}
    for rim, back in ((y0 - 1, -1), (y1 + 1, 1)):                # the rims undulate: a bite of one cell into the room
        row = sorted(c for c, y in cells if y == rim - back)     # beyond, on and off in seeded runs of 1-4 columns,
        on, left_ = rng.random() < 0.5, 0                        # only where the floor behind it is two rows deep
        for c in row:
            if left_ <= 0:
                on, left_ = not on, rng.randint(1, 4)
            left_ -= 1
            if on and abs(c - x) >= 2 and floor(c, rim) and floor(c, rim + back) and (c, rim) not in keep:
                cells.add((c, rim))
    cells = {c for c in cells if c not in keep and 1 <= c[0] < g.w - 1 and 1 <= c[1] < g.h - 1}
    cells |= {(x + d, y) for d in (-1, 0, 1) for y in range(y0, y1 + 1)}
    for c in sorted({cx for cx, _ in cells}):                    # each column's pit rows are one run, and the wall
        ys = [y for y in range(y0, y1 + 1) if (c, y) in cells]  # left over it (at the far rim) or under it (over the
        if not ys:                                               # next room's floor) is 0 rows or 3 and more: a wall
            continue                                             # top and its 2-row face, never a loose face
        top, bot = ys[0], ys[-1]
        if not floor(c, y0 - 1):
            pass
        elif top - y0 == 1 or (top - y0 == 2 and bot - top < 3):
            top = y0
        elif top - y0 == 2:
            top = y0 + 3
        if floor(c, y1 + 1) and y1 - bot in (1, 2):
            if y1 - bot == 1 and all((c, y) not in keep for y in range(bot, y1 + 1)):
                bot = y1
            else:
                bot = min(bot, y1 - 3)
        run = {(c, y) for y in range(top, bot + 1)}
        if abs(c - x) > 1 and any(p in keep for p in run):
            run -= keep
        cells = {p for p in cells if p[0] != c or not y0 <= p[1] <= y1} | run
        if top != y0:
            cells.discard((c, y0 - 1))
        if bot != y1:
            cells.discard((c, y1 + 1))
    f.pit_ = (kind, cells)
    if kind == "water":
        for cx, cy in sorted(cells):
            g.set(cx, cy, "≈")
    elif kind != "void":
        raise SystemExit(f"{f.id}: pit kind {kind!r} is not water or void")
    return cells


def span(f, piece: str, x: int, y0: int, y1: int, approach: str) -> tuple[int, int]:
    """The span over the pit's open rows y0 .. y1 at column x, with its anchors on the floor at (x, y0 - 1) and
    (x, y1 + 1); call after `g.faces` (a void pit is set here). Returns the boss's trigger: a cell partway along the
    open rows whose cell before it (the approach) is a span cell over the pit too."""
    g = f.g
    if y1 - y0 < 3:
        raise SystemExit(f"{f.id}: span {piece} has under 4 open rows")
    kind, cells = getattr(f, "pit_", (None, set()))
    if kind == "void":
        cells = set(cells)
        while True:                                              # a face is void through both its rows or neither,
            more = set()                                         # and a face left standing keeps its wall top
            for cx, cy in cells:
                for k in (1, 2, 3):
                    run = [(cx, cy + j) for j in range(k, k + 2)]
                    if all(0 <= yy < g.h and g[xx, yy] == "F" for xx, yy in run) and (k == 1 or (cx, cy + 1) in cells):
                        more |= {c for c in run if c not in cells}
                if g[cx, cy] == "F":
                    more |= {(cx, cy + d) for d in (-1, 1) if 0 <= cy + d < g.h and g[cx, cy + d] == "F"} - cells
            if not more:
                break
            cells |= more
        f.pit_ = (kind, cells)
        for cx, cy in sorted(cells):
            g.set(cx, cy, "x")
    over = "x" if kind == "void" else "≈"
    for y in range(y0, y1 + 1):
        if g[x, y] != over:
            raise SystemExit(f"{f.id}: span {piece} at ({x}, {y}) is not over {over}")
    for y in (y0 - 1, y1 + 1):
        if g[x, y] not in "-_%":
            raise SystemExit(f"{f.id}: span {piece}'s anchor ({x}, {y}) is not on the floor")
    n = y1 - y0 + 3
    lay = {"on_void": True} if kind == "void" else {"on_water": True}
    f.deco(parts(piece, n), x, y0 - 1, walkable_rows=list(range(n)), behind_rows=0, **lay)
    return (x, (y0 + y1) // 2) if approach == "south" else (x, (y0 + y1 + 1) // 2)


def depth(f, far: str, mid: str) -> dict:
    """The map's `depth` entry over its void pit (tools/depth_bake.py): the pit's box plus two cells, the two layers
    (assets/sprites/depth/<far>.png at factor 0.4, <mid>.png at 0.65)."""
    _, cells = f.pit_
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    box = [max(0, min(xs) - 2), max(0, min(ys) - 2), min(f.g.w - 1, max(xs) + 2), min(f.g.h - 1, max(ys) + 2)]
    return {"rects": [box],
            "layers": [{"image": far, "factor": 0.4}, {"image": mid, "factor": 0.65}]}
