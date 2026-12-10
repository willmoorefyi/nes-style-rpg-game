"""Pass CS-2 fix2 (the user's playtest round 3, 2026-12-07; lessons L23, L25 of docs/CLASSIC_SITES_PLAN.md 18): every
wall between two floors on a site map is at least three rows thick, a wall top over a two-row face, so

- no face run is a single row (L23: a 1-row trunk face looked squashed; the face cut's 1-row step is gone), and
- no wall top stands on the floor with no face below it (L25: the Moonwell cave's ceiling tiles in the floor).

`thicken` finds each column's stack of wall cells (`W` / `F`) with floor (or water) below it and floor, or the map's
top edge, above it, shorter than three rows. Runs of neighbouring columns with the same stack are grown together, so a
wall stays straight: up into the room north of it when that row is free floor (the face keeps its row, so the props on
it and the cells they are inspected from stay put), else down into the room south of it (the stack's wall props, inspect
cells and lights move down with the face), else down pushing what stands on the eaten row one row on (a rope top, a
brazier against the wall) where it lands on free floor. A cell is free when no object, NPC, entrance, transition, inspect cell,
patch, encounter, sequence step or light stands on it (a stack drawn over by a prop, a great oak or root steps, is
the prop's and is left alone), and a run grows only if every two places that were joined
(entrances, transitions, NPCs, encounters) stay joined. The grown stack is `W` above `F F`. A run that can grow neither
way is reported, and the caller stops the build.
"""
from __future__ import annotations

FLOOR = set("-_%+=")
OPEN = FLOOR | {"≈"}


def _comps(g) -> dict[tuple[int, int], int]:
    lab: dict[tuple[int, int], int] = {}
    n = 0
    for y in range(g.h):
        for x in range(g.w):
            if g[x, y] in FLOOR and (x, y) not in lab:
                n += 1
                stack = [(x, y)]
                lab[(x, y)] = n
                while stack:
                    cx, cy = stack.pop()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        q = (cx + dx, cy + dy)
                        if g.inside(*q) and q not in lab and g[q] in FLOOR:
                            lab[q] = n
                            stack.append(q)
    return lab


def _joined(g, points) -> set[tuple[int, int]]:
    lab = _comps(g)
    ids = [lab.get(p) for p in points]
    return {(i, j) for i in range(len(points)) for j in range(i + 1, len(points)) if ids[i] and ids[i] == ids[j]}


def stacks(g) -> list[tuple[int, int, int]]:
    """Each thin stack (x, y0, y1): wall cells y0..y1 of column x, under floor or the top edge, over floor or water."""
    out = []
    for x in range(g.w):
        y = 0
        while y < g.h:
            if g[x, y] in OPEN:
                y += 1
                continue
            y1 = y
            while y1 + 1 < g.h and g[x, y1 + 1] not in OPEN:
                y1 += 1
            if y1 + 1 < g.h and y1 - y + 1 < 3 and (y == 0 or g[x, y - 1] in OPEN):
                out.append((x, y, y1))
            y = y1 + 1
    return out


def _runs(st):
    st = sorted(st, key=lambda s: (s[1], s[2], s[0]))
    run: list = []
    for s in st:
        if run and (s[1], s[2]) == (run[-1][1], run[-1][2]) and s[0] == run[-1][0] + 1:
            run.append(s)
        else:
            if run:
                yield run
            run = [s]
    if run:
        yield run


def thicken(f, entrances: dict) -> list[str]:
    """Grow every thin wall stack of the floor `f` (a SiteFloor) to three rows; returns the runs it could not grow."""
    g = f.g
    busy = {(c[0], c[1]) for c in entrances.values() if isinstance(c, list)}
    busy |= {(n["x"], n["y"]) for n in f.npcs} | {(t["x"], t["y"]) for t in f.transitions}
    busy |= {(c["x"], c["y"]) for c in f.inspect} | {(e["x"], e["y"]) for e in f.encounters_ + f.gates}
    busy |= {tuple(c) for p in f.patches for c in p["cells"]} | {(a["x"], a["y"]) for a in f.ambient}
    busy |= {tuple(c) for s in f.sequences for c in (s.get("cells") or [])}
    busy |= {(s["x"], s["y"]) for q in f.sequences for s in q.get("steps") or [] if isinstance(s, dict) and "x" in s}
    for o in f.objects:
        busy |= {(o["x"] + i, o["y"] + j) for j, r in enumerate(o.get("parts") or []) for i, p in enumerate(r) if p}
    points = sorted({(c[0], c[1]) for c in entrances.values() if isinstance(c, list)}
                    | {(t["x"], t["y"]) for t in f.transitions} | {(n["x"], n["y"]) for n in f.npcs}
                    | {(e["x"], e["y"]) for e in f.encounters_})
    joined = _joined(g, points)
    bad = []
    patched = {tuple(c) for p in f.patches for c in p["cells"]}
    covered = set()
    for o in f.objects:                    # a wall prop hangs on the wall and does not hide it, but a web across a way does
        cs = {(o["x"] + i, o["y"] + j) for j, r in enumerate(o.get("parts") or []) for i, p in enumerate(r) if p}
        if not o.get("on_wall") or cs & patched:
            covered |= cs
    for run in _runs([s for s in stacks(g) if not all((s[0], r) in covered for r in range(s[1], s[2] + 1))]):
        x0, y0, y1 = run[0][0], run[0][1], run[0][2]
        xs = [s[0] for s in run]
        need = 3 - (y1 - y0 + 1)
        done = False
        for way in ("up", "down", "push"):
            rows = list(range(y0 - need, y0)) if way == "up" else list(range(y1 + 1, y1 + 1 + need))
            dest = [(x, r + need) for x in xs for r in rows]
            if way == "up" and y0 - need < 0:
                continue
            if any(not g.inside(x, r) or g[x, r] not in FLOOR - {"="} for x in xs for r in rows):
                continue
            if way != "push" and any((x, r) in busy for x in xs for r in rows):
                continue
            if way == "push" and any(not g.inside(*c) or g[c] not in FLOOR - {"="} or c in busy for c in dest
                                     if (c[0], c[1] - need) in busy):
                continue                                   # a pushed thing needs a free floor cell to land on
            if way != "up" and any(g[x, r] not in FLOOR for x in xs for r in range(y1 + need + 1, y1 + need + 2)
                                   if g.inside(x, r)):
                continue                                   # growing down onto water would put the face's foot in it
            before = [row[:] for row in g.g]
            top, bot = (y0 - need, y1) if way == "up" else (y0, y1 + need)
            for x in xs:
                for r in range(top, bot + 1):
                    g.set(x, r, "W" if r < bot - 1 else "F")
            if _joined(g, points) != joined:
                g.g = before
                continue
            if way != "up":
                _shift(f, set(xs), y0, y1, need)
            if way == "push":
                _shift(f, set(xs), y1 + 1, y1 + need, need, entrances)
            done = True
            break
        if not done:
            ctx = "\n".join(f"  {r:2d} " + "".join(g[x, r] if (x, r) not in busy else "o" for x in range(max(0, xs[0] - 4), min(g.w, xs[-1] + 5)))
                            for r in range(max(0, y0 - 3), min(g.h, y1 + 4)))
            bad.append(f"x {xs[0]}-{xs[-1]}, rows {y0}-{y1}\n{ctx}")
    patched = {tuple(c) for p in f.patches for c in p["cells"]}
    for x in range(g.w):                                   # every stack of three or more: W above F F
        for y in range(2, g.h - 1):
            if g[x, y + 1] in OPEN and g[x, y] in "WF" and g[x, y - 1] in "WF" and g[x, y - 2] in "WF" \
                    and not {(x, y), (x, y - 1)} & patched:
                g.set(x, y, "F")
                g.set(x, y - 1, "F")
                g.set(x, y - 2, "W", only="F") if y < 3 or g[x, y - 3] not in "WF" else None
    return bad


def _shift(f, xs: set[int], y0: int, y1: int, need: int, entrances: dict | None = None) -> None:
    """A face grown down: the wall props, inspect cells and lights on its old rows move down with it (`push`: so do the
    props, NPCs, inspect cells, lights and entrances standing on the floor row it grew over)."""
    inside = lambda x, y: x in xs and y0 <= y <= y1   # noqa: E731
    for o in f.objects:
        cs = [(o["x"] + i, o["y"] + j) for j, r in enumerate(o.get("parts") or []) for i, p in enumerate(r) if p]
        if cs and all(inside(*c) for c in cs):
            o["y"] += need
    for c in f.inspect + f.ambient + (f.npcs if entrances is not None else []):
        if inside(c["x"], c["y"]):
            c["y"] += need
    for k, c in (entrances or {}).items():
        if isinstance(c, list) and inside(c[0], c[1]):
            entrances[k] = [c[0], c[1] + need]


def top_deficit(g) -> int:
    """How many wall rows the map lacks over its topmost floor for a wall top over a 2-row face (L23)."""
    first = min((y for y in range(g.h) for x in range(g.w) if g[x, y] in OPEN), default=3)
    return max(0, 3 - first)


def pad_top(f, k: int, entrances: dict, extra: dict) -> None:
    """Grow the map by `k` wall rows on top (every place on it moves down `k` rows): a floor whose top rooms start on
    its third row has no room for a wall top over their 2-row face (L23)."""
    g = f.g
    g.g = [["W"] * g.w for _ in range(k)] + g.g
    g.h += k

    def down(c):
        c["y"] += k
    for c in f.objects + f.npcs + f.transitions + f.inspect + f.ambient + f.encounters_ + f.gates:
        down(c)
    for o in [o for p in f.patches for o in p.get("objects") or []] + [o for v in f.face_objects.values() for o in v]:
        down(o)
    for p in f.patches:
        p["cells"] = [[x, y + k] for x, y in p["cells"]]
    for s in f.sequences:
        for key in ("cells", "steps"):
            for c in s.get(key) or []:
                if isinstance(c, dict) and "y" in c:
                    down(c)
                elif isinstance(c, list):
                    c[1] += k
    for r in f.rooms:
        r["rects"] = [[a, b + k, c, d + k] for a, b, c, d in r["rects"]]
        for d in r["doors"]:
            down(d)
    for key, c in entrances.items():
        if isinstance(c, list):
            entrances[key] = [c[0], c[1] + k]
    dark = extra.get("dark")
    if isinstance(dark, dict) and dark.get("rects"):
        dark["rects"] = [[a, b + k, c, d + k] for a, b, c, d in dark["rects"]]
    if extra.get("slick"):                             # CS-4: the glare ice's rects (M5)
        extra["slick"] = [[a, b + k, c, d + k] for a, b, c, d in extra["slick"]]
    for g in extra.get("gusts") or []:                    # CS-5: the Stormspire's gusts (M5)
        g["rects"] = [[a, b + k, c, d + k] for a, b, c, d in g["rects"]]
    for c in extra.get("cracks") or []:                   # CS-5: the Eyrie's cracks (M9)
        c["cells"] = [[x, y + k] for x, y in c["cells"]]
    if extra.get("noWander"):
        extra["noWander"] = [[x, y + k] for x, y in extra["noWander"]]
    for c in extra.get("conveyors") or []:                  # M5's lines (the Gloam's chute, 2026-12-09)
        c["path"] = [[x, y + k] for x, y in c["path"]]
