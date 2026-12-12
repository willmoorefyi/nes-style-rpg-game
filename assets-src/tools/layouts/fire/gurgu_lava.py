"""Gurgu's lava shapes (tranche C review, CS-L280): every pool, stream and field is drawn with an organic outline, never
a pasted rectangle, and banked with a cooling crust where it meets the basalt.

  pool(g, box, seed)      a warped ellipse in the box: the rim bites in and out by 1-2 cells (seeded low-frequency
                          noise on the radius), so the corners round off
  stream(g, x, y0, y1, seed, ...)  a band 2-3 cells wide that meanders a cell left or right from row to row; it spans
                          its rows wall to wall, so it stays a barrier but at its `ford` row (bare stone)
  limit_runs(g, ...)      no straight lava / basalt edge along a row or column longer than `MAX_RUN` (4) cells: a long
                          run is broken by one cell of basalt bitten in, or for a stream (a barrier) by one cell of
                          lava pushed out into the basalt (never into a kept cell)
  crust(g, seed)          the cooling bank: most basalt cells beside the lava, and a few one cell further
                          out, take the crust ground `%` (the set's rubble decals over its basalt: cooled clumps, a
                          magma crystal where two stand side by side), over the set's soft lava cross-fade (a cell of
                          another material would show a hard square edge); walkable and no hazard, so the hazard and
                          the lava's motion stay exactly the `_` cells

All seeded (random.Random(seed)), so the layouts stay deterministic.
"""
from __future__ import annotations

import math
import random

LAVA = "_"
CRUST = "%"
DRY = "-%"                                      # the basalt grounds a pool may take and the crust may bank
MAX_RUN = 4


def _noise(rnd: random.Random, amp: float, freq=(2, 3, 5)):
    terms = [(k, rnd.uniform(0.5, 1.0) * amp / k ** 0.6, rnd.uniform(0, 2 * math.pi)) for k in freq]
    norm = sum(a for _, a, _ in terms)
    return lambda t: amp * sum(a * math.sin(k * t + p) for k, a, p in terms) / norm


def pool(g, x0: int, y0: int, x1: int, y1: int, seed: int, *, only: str = DRY, keep=(), amp: float = 1.4,
         ch: str = LAVA, freq=(2, 3, 5)) -> set:
    """Lava (or `ch`: B4's rock shelves and basalt bays) over the warped ellipse inscribed in the inclusive box (cells
    outside the box never; `keep` never)."""
    rnd = random.Random(seed)
    n = _noise(rnd, amp, freq)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 + 0.6, (y1 - y0) / 2 + 0.6
    keep, cells = set(keep), set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx, dy = x - cx, y - cy
            t = math.atan2(dy, dx)
            r = rx * ry / math.hypot(ry * math.cos(t), rx * math.sin(t))
            if math.hypot(dx, dy) <= r + n(t) and (x, y) not in keep and g[x, y] in only + ch:
                g.set(x, y, ch)
                cells.add((x, y))
    return cells


def stream(g, x: int, y0: int, y1: int, seed: int, *, ford: int | None = None, widths=(2, 3), only: str | None = None) -> set:
    """A meandering band from row y0 to y1 (each row overlapping the last), bare stone at row `ford`."""
    rnd = random.Random(seed)
    cells, left, last = set(), x, None
    for y in range(y0, y1 + 1):
        w = rnd.choice(widths)
        if last is not None:
            left = max(last[0] - w + 2, min(last[1] - 1, left + rnd.choice((-1, 0, 0, 1))))
            left = max(x - 1, min(x + 1, left))
        for i in range(w):
            if y != ford and (only is None or g[left + i, y] in only + LAVA):
                g.set(left + i, y, LAVA)
                cells.add((left + i, y))
        if y == ford:
            for i in range(-1, w + 1):
                g.set(left + i, y, "-", only=LAVA)
        last = (left, left + w - 1)
    return cells


def ford_stream(g, x: int, y0: int, y1: int, ford: int, seed: int, *, half: int = 3) -> list:
    """A lava stream across a reach, wall to wall (rows y0..y1): a ragged pool about 2 x `half` cells wide centred on
    columns x, x + 1, every row of it lava, crossed dry only by its ford, a path of bare stone that enters on row
    `ford` and steps one row up or down in the middle (no straight causeway). Returns the ford's cells."""
    rnd = random.Random(seed)
    pool(g, x + 1 - half, y0 - 2, x + half, y1 + 2, rnd.randrange(1 << 30), amp=1.2)
    for y in range(y0, y1 + 1):
        g.set(x, y, LAVA)                         # every row is lava, so the stream is a barrier ...
        g.set(x + 1, y, LAVA)
    lo = min(c for c in range(x + 1 - half, x + half + 1) if any(g[c, y] == LAVA for y in range(y0, y1 + 1)))
    hi = max(c for c in range(x + 1 - half, x + half + 1) if any(g[c, y] == LAVA for y in range(y0, y1 + 1)))
    turn = rnd.choice([y for y in (ford - 1, ford + 1) if y0 <= y <= y1])
    mid = rnd.choice((x, x + 1))
    path = [(c, ford) for c in range(lo - 1, mid + 1)] + [(mid, turn)] + [(c, turn) for c in range(mid, hi + 2)]
    for c in path:
        g.set(*c, "-", only=LAVA + DRY)           # ... but at its ford
    return path


def _runs(g, dry: str):
    """Every straight lava / basalt edge: (cells of the lava side, cells of the dry side) per maximal run."""
    out = []
    for (ox, oy), (ax, ay) in (((0, -1), (1, 0)), ((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((1, 0), (0, 1))):
        seen = set()
        for y in range(g.h):
            for x in range(g.w):
                if (x, y) in seen:
                    continue
                run = []
                cx, cy = x, y
                while (g.inside(cx, cy) and g.inside(cx + ox, cy + oy) and g[cx, cy] == LAVA
                       and g[cx + ox, cy + oy] in dry):
                    run.append((cx, cy))
                    seen.add((cx, cy))
                    cx, cy = cx + ax, cy + ay
                if run:
                    out.append((run, [(px + ox, py + oy) for px, py in run]))
    return out


def limit_runs(g, seed: int, *, keep=(), barrier: bool = True, dry: str = DRY + CRUST, max_run: int = MAX_RUN) -> int:
    """Break every straight edge over `max_run` cells; returns the longest edge left (only kept cells can hold one)."""
    rnd, keep = random.Random(seed), set(keep)
    for _ in range(200):
        long = [r for r in _runs(g, dry) if len(r[0]) > max_run]
        changed = False
        for lava, side in long:
            mid = list(range(1, len(lava) - 1))
            rnd.shuffle(mid)
            for i in mid:
                if not barrier and lava[i] not in keep:
                    g.set(*lava[i], "-")             # a bite of basalt into the pool (a pool, not a barrier)
                    changed = True
                    break
                if barrier and side[i] not in keep and g[side[i]] in dry:
                    g.set(*side[i], LAVA)           # a tongue of lava out into the basalt (a stream stays whole)
                    changed = True
                    break
        if not changed:
            break
    return max((len(r[0]) for r in _runs(g, dry)), default=0)


def shore(g, x0: int, y0: int, x1: int, y1: int, seed: int, *, keep=(), inlets=(6, 10)) -> None:
    """A ragged basalt shore round a lava field filling the inclusive box: along each wall the bank is 1-3 cells deep,
    its depth stepping every 1-3 cells (so the lava's edge never runs straight), and every `inlets` cells the lava
    reaches the wall for 2 cells, so the shore is no dry way round the field."""
    rnd, keep = random.Random(seed), set(keep)
    for side in range(4):
        n = (x1 - x0 + 1) if side < 2 else (y1 - y0 + 1)
        depth, run, inlet = rnd.choice((1, 2)), 0, rnd.randint(2, inlets[1])
        for i in range(n):
            if run <= 0:
                depth = max(1, min(3, depth + rnd.choice((-1, 1))))
                run = rnd.randint(1, 3)
            run -= 1
            inlet -= 1
            d = 0 if inlet in (0, -1) else depth
            if inlet == -1:
                inlet = rnd.randint(*inlets)
            for k in range(d):
                x, y = ((x0 + i, y0 + k), (x0 + i, y1 - k), (x0 + k, y0 + i), (x1 - k, y0 + i))[side]
                if (x, y) not in keep:
                    g.set(x, y, "-", only=LAVA)


def dry_crossing(g, a, b, box, dry: str = DRY + CRUST) -> bool:
    """Whether `b` is reached from `a` over dry ground (no lava; or any of `dry`) inside the inclusive box."""
    x0, y0, x1, y1 = box
    seen, todo = {a}, [a]
    while todo:
        x, y = todo.pop()
        if (x, y) == b:
            return True
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (x0 <= nx <= x1 and y0 <= ny <= y1 and (nx, ny) not in seen and g[nx, ny] in dry):
                seen.add((nx, ny))
                todo.append((nx, ny))
    return False


def crust(g, seed: int, *, keep=(), near: float = 0.7, far: float = 0.2, pairs: float = 0.25) -> int:
    """Bank the lava with its cooled crust: a basalt cell beside it at `near`, one cell further out at `far`, takes the
    crust ground `%` (the set's rubble decals over the basalt: cooled clumps; two side by side, at `pairs`, the
    set's magma crystal), so the bank reads in the set's own art over its soft lava cross-fade."""
    rnd, keep, n = random.Random(seed), set(keep), 0

    def beside(x, y, ch):
        return any(g.inside(x + dx, y + dy) and g[x + dx, y + dy] == ch for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    for ch, p in ((LAVA, near), (CRUST, far)):
        ring = [(x, y) for y in range(g.h) for x in range(g.w) if g[x, y] == "-" and (x, y) not in keep and beside(x, y, ch)]
        for x, y in ring:
            if rnd.random() < p and (not (g.inside(x - 1, y) and g[x - 1, y] == CRUST) or rnd.random() < pairs) \
                    and not (g.inside(x + 1, y) and g[x + 1, y] == CRUST and rnd.random() >= pairs):
                g.set(x, y, CRUST)
                n += 1
    return n
