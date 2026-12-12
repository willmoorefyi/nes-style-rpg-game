"""Pass CS-2 fix (the user's playtest of sites 5 and 6, 2026-12-07; lessons L13-L20 of docs/CLASSIC_SITES_PLAN.md 18):
the construction rules every site floor obeys, applied by `SiteFloor.write_floor` before it writes, so every site of
every wave inherits them.

- `poses` (L14): every prop kind is `lying` (a tomb, a bier, a coffin, a well, a pool, a nest, a fallen stone, a heap:
  it blocks every cell it covers and nothing walks behind it), `floor` (walked on: a plate, a stair, a shaft, a landing;
  nothing walks behind it) or `standing` (a statue, a lamp, a pole, a stall, a tent: its upper rows may be walked
  behind). The table is `site_props.json` `poses`; an unclassified kind
  stops the build.
- `solid_states` (L15): a prop whose art a flag changes (one under a patch's cells, or a patch's own object) is drawn
  whole on the below layer (`behind_rows: 0`, no above rows), so the patch overlay, which is below-layer art, shows its
  whole ON frame (the incident: a standing lamp stand's top row stayed on the above layer, drawn OFF over the patch).
- `fix_faces` (L17): a wall face has a wall top directly above it, never floor: where a face run's top meets floor
  (a wall two rows thick between two halls) its top face cell becomes wall top, so the face shrinks to fit.
- `spread_looks` (L16): a multi-cell interactive prop answers from any side: its inspect text is copied onto each of its
  blocked cells that a walkable cell faces.
"""
from __future__ import annotations

import re

from sites import site_registry as REG

POSES = REG.props()["poses"]                        # T0 (CS-L203): site_props.json + site_props.d/*.json
FLOORS = "-_%+="
DIRS = ((0, 1), (-1, 0), (1, 0), (0, -1))


def kind(o: dict) -> str | None:
    """A placed deco's kind: its first part without the `_<r>_<c>` (or `_top` / `_bottom`) suffix."""
    first = next((p for r in (o.get("parts") or []) for p in r if p), None)
    if not first:
        return None
    grid = re.sub(r"(_\d+)+$", "", first)
    return grid if grid != first else re.sub(r"_(top|bottom)$", "", first)


def cells(o: dict) -> list[tuple[int, int]]:
    return [(o["x"] + i, o["y"] + j) for j, r in enumerate(o.get("parts") or []) for i, p in enumerate(r) if p]


def poses(objects: list[dict], where: str) -> None:
    """L14: lying props block every cell (no walk-behind, no above rows, no alpha collision); standing keep theirs."""
    unknown = sorted({k for o in objects if o.get("type") == "deco" and (k := kind(o)) and k not in POSES})
    if unknown:
        raise SystemExit(f"{where}: prop kinds without a pose in site_props.json `poses`: {unknown}")
    for o in objects:
        pose = POSES.get(kind(o)) if o.get("type") == "deco" and not o.get("on_wall") else None
        if pose in ("lying", "floor"):
            o["behind_rows"] = 0                       # nothing walks behind a prop on the ground
            o.pop("above_rows", None)
        if pose == "lying":                            # ... and a lying one blocks every cell it covers
            for key in ("collide", "walk_cells", "walkable_rows"):
                o.pop(key, None)


WET = "≈~"   # the water legend chars a patch floods with


def solid_states(objects: list[dict], patches: list[dict], npcs: list[dict] | None = None, g=None) -> None:
    """L15: every flag-driven prop drawn whole on the below layer, its OFF base and its ON patch object alike; and
    CS-L143 (rule 32): a chest in flood-toggled water is fully submerged and hidden while the water is up (a patch that
    floods its cell: `hideIf` its flag; one that drains it: `showIf`). A base object on a flooding patch's cells is
    already left out of the patch's art (build_hooks.bake_patches), so it sinks out of sight with the chest."""
    for p in patches:
        floods = p["ground"] in WET
        drains = g is not None and not floods and any(g[c[0], c[1]] in WET for c in p["cells"])
        for n in npcs or []:
            if (floods or drains) and [n["x"], n["y"]] in p["cells"]:
                key = "hideIf" if floods else "showIf"
                if n.get(key, p["flag"]) != p["flag"]:
                    raise SystemExit(f"{n['id']}: stands in {p['id']}'s water but already has {key} {n[key]}")
                n[key] = p["flag"]
    flagged = {tuple(c) for p in patches for c in p["cells"]}
    for o in objects + [q for p in patches for q in p.get("objects") or []]:
        if o.get("type") != "deco" or len(o.get("parts") or []) < 2 or o.get("on_wall"):
            continue
        if o in objects and not set(cells(o)) & flagged:
            continue
        o["behind_rows"] = 0
        o.pop("above_rows", None)


def fix_faces(g) -> int:
    """L17: no wall face with floor (or nothing) directly above it; returns the face cells turned to wall top."""
    n = 0
    changed = True
    while changed:
        changed = False
        for y in range(g.h):
            for x in range(g.w):
                if g[x, y] == "F" and (y == 0 or g[x, y - 1] not in "WF"):
                    g.set(x, y, "W")
                    n += 1
                    changed = True
    return n


def spread_looks(objects: list[dict], inspect: list[dict], walkable) -> list[dict]:
    """L16: copies of the inspect text of each multi-cell interactive prop onto its other blocked cells that a walkable
    cell faces (the cells that have none of their own)."""
    have = {(c["x"], c["y"]): c for c in inspect}
    out = []
    for o in objects:
        cs = cells(o)
        if len(cs) < 2:
            continue
        if POSES.get(kind(o)) == "standing" and o.get("behind_rows", 1) != 0 and not o.get("on_wall"):
            cs = [c for c in cs if c[1] == max(y for _, y in cs)]      # a standing prop's upper rows walk behind
        src = next((have[c] for c in cs if c in have), None)
        if src is None:
            continue
        text = {k: v for k, v in src.items() if k not in ("x", "y")}
        for x, y in cs:
            if (x, y) in have or walkable(x, y) or not any(walkable(x + dx, y + dy) for dx, dy in DIRS):
                continue
            c = {"x": x, "y": y, **text}
            out.append(c)
            have[(x, y)] = c
    return out
