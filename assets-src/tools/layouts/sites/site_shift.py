"""Classic pass T0 (CS-L201): move every place a map source's `extra` holds down by `k` rows (SiteFloor's `pad_top`,
the L23 wall rows grown on top). Before, pad_top moved the floor's own lists but only some of `extra`'s keys, so the
hazards, the scripted encounters and key-item gates a script passed through `extra`, and the mist banks stayed where
they were while the map moved under them.

One table says how each key holds its places; a key that is not in it stops the build (a new key must say whether it
holds a place), so nothing is left behind silently:

- `XY` lists of records with `x` / `y` (a record's nested `doors` / `steps` / `objects` too);
- `RECTS` lists of [x0, y0, x1, y1] (or records whose `rects` are);
- `CELLS` lists of [x, y] (or records whose `cells` / `path` / `placements` are);
- `ROWS` records whose `rows` are [y, x0, x1] (the mist banks);
- `NONE` keys with no place (flags, timings, names, styles).
"""
from __future__ import annotations

XY = {"scriptedEncounters", "keyItemGates", "inspect", "npcs", "transitions", "ambient", "objects", "vehicles",
      "sequences", "rooms"}
RECTS = {"hazards", "refusals", "slick", "gusts", "dark"}
CELLS = {"cracks", "noWander", "conveyors"}
ROWS = {"mist"}
NONE = {"exit", "face_phase", "edge_blend", "blinks", "timers", "tide", "noCanoe", "refusals_note", "music", "name",
        "camp", "canSave", "lightFlag", "depth", "depth_art", "sky", "fog", "whiteout", "ambient_style", "contrast"}


def _xy(node, k: int) -> None:
    if isinstance(node, list):
        for v in node:
            _xy(v, k)
        return
    if not isinstance(node, dict):
        return
    if isinstance(node.get("x"), int) and isinstance(node.get("y"), int):
        node["y"] += k
    for key in ("doors", "steps", "objects", "cells", "rects", "placements"):
        v = node.get(key)
        if key == "rects" and isinstance(v, list):
            node[key] = [[a, b + k, c, d + k] for a, b, c, d in v]
        elif key in ("cells", "placements") and isinstance(v, list):
            node[key] = [[c[0], c[1] + k] if isinstance(c, list) else c for c in v]
            _xy([c for c in v if isinstance(c, dict)], k)
        elif v is not None:
            _xy(v, k)


def _rects(v, k: int):
    if isinstance(v, dict):
        if v.get("rects"):
            v["rects"] = _rects(v["rects"], k)
        return v
    if v and isinstance(v[0], list):
        return [[a, b + k, c, d + k] for a, b, c, d in v]
    return [_rects(r, k) for r in v]


def _cells(v, k: int):
    if isinstance(v, dict):
        for key in ("cells", "path", "placements"):
            if v.get(key):
                v[key] = [[x, y + k] for x, y in v[key]]
        return v
    if v and isinstance(v[0], list) and v[0] and isinstance(v[0][0], int):
        return [[x, y + k] for x, y in v]
    return [_cells(c, k) for c in v]


def shift_extra(extra: dict, k: int, where: str = "") -> None:
    """Move every place in `extra` down `k` rows, in place; an unknown key raises."""
    for key in list(extra):
        v = extra[key]
        if key in NONE or v in (None, [], {}):
            continue
        if key in XY:
            _xy(v, k)
        elif key in RECTS:
            extra[key] = _rects(v, k)
        elif key in CELLS:
            extra[key] = _cells(v, k)
        elif key in ROWS:
            for m in v:
                m["rows"] = [[y + k, x0, x1] for y, x0, x1 in m["rows"]]
        else:
            raise SystemExit(f"{where}: site_shift does not know whether extra[{key!r}] holds a place; add it to "
                             "XY, RECTS, CELLS, ROWS or NONE in layouts/sites/site_shift.py")


def extra_cells(extra: dict) -> set[tuple[int, int]]:
    """Every cell a *point* place of `extra` stands on (thicken never grows a wall over one): the XY records (a
    gate, an encounter, an inspect cell, a room door) and the CELLS lists (a crack, a rail line). Areas (the RECTS and
    ROWS keys: hazards, dark halls, glare ice, gusts, mist) are not places a wall would cut off, so they are left out."""
    out: set[tuple[int, int]] = set()

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("x"), int) and isinstance(node.get("y"), int):
                out.add((node["x"], node["y"]))
            for kk, vv in node.items():
                if kk in ("cells", "path", "placements") and isinstance(vv, list):
                    out.update((c[0], c[1]) for c in vv if isinstance(c, list))
                elif kk != "rects":
                    walk(vv)
        elif isinstance(node, list):
            for vv in node:
                walk(vv)
    for key, v in extra.items():
        if key in XY:
            walk(v)
        elif key in CELLS:
            if key == "noWander":
                out.update((c[0], c[1]) for c in v)
            else:
                walk(v)
    return out
