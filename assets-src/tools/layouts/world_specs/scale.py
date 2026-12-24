"""Pass S1's world scale (docs/STEPS_ORIG_PLAN.md 5.3.1 and its "S1-3 implementation note"): every non-act-1 region
spec's Cornelia-relative geometry is scaled by `spec.GEOM_K` about Cornelia, once, when `world_specs.load()` builds
the specs; the worldgen modules stay unchanged.

Scaled: every field of `FIELDS` marked `pts` (a point list), `pt` (one point) or `opt` (a point or None), the
`routes` polylines, the region's `extra` sites (`common.sites`, through `spec.world_k`) and the canal patch
(translated by its saddle's scaled offset: a feature keeps its size, the spaces between features grow), the
`north_of` / `min_dist` values of `Relation` (distances between sites). Never
scaled: radii, widths, heights, wobbles, knobs, spot offsets (site-relative), `sites` (world cells from
`target(ref)`), `isle_sites` (radius, wobble), entrance names. A record type or field not in `FIELDS` fails the
transform (`unknown`), so a new record cannot slip through unscaled; `selftest_scale.py` checks every listed field
is scaled exactly once and that act 1 is never scaled.
"""
from __future__ import annotations

import dataclasses

from worldgen import spec as S
from worldgen.bundle import RegionSpec

# record type name -> {field: kind}; kinds: pts (point tuple; str entries are entrance names, kept), pt, opt (a point
# or None), dist (a distance between features: scaled, but a Relation's `bearing` value is degrees), keep
FIELDS: dict[str, dict[str, str]] = {
    "Continent": {"name": "keep", "region": "keep", "polygon": "pts", "fjord": "keep", "owner_line": "pts",
                  "owner_beyond": "keep", "knobs": "keep"},
    "Ridge": {"points": "pts", "height": "keep", "width": "keep", "name": "keep"},
    "Barrier": {"name": "keep", "points": "pts", "base": "keep", "rn": "keep", "warped": "keep"},
    "WallLine": {"id": "keep", "points": "pts", "wobble": "keep"},
    "Pass": {"at": "pt", "radius": "keep", "name": "keep"},
    "Cone": {"at": "pt", "height": "keep", "width": "keep"},
    "SeaLine": {"points": "pts", "radius": "keep", "fjord": "keep", "keep_wall": "keep"},
    "SeaDisc": {"centre": "pt", "radius": "keep"},
    "InlandSea": {"name": "keep", "polygon": "pts"},
    "Lake": {"centre": "pt", "radius": "keep", "name": "keep"},
    "DryDisc": {"centre": "pt", "radius": "keep", "fill": "keep"},
    "IsleField": {"centre": "pt", "radius": "keep", "count": "keep", "seed": "keep", "owner": "keep"},
    "ClimateHint": {"kind": "keep", "centre": "pt", "radius": "keep"},
    "Dock": {"id": "keep", "at": "pt", "basin": "keep", "town": "keep", "cove": "keep", "toward": "opt"},
    "Corridor": {"name": "keep", "points": "pts", "width": "keep", "max_fords": "keep"},
    "Road": {"name": "keep", "ends": "pts"},
    "SpotDef": {"name": "keep", "base": "keep", "offset": "keep", "kind": "keep"},
    "Gorge": {"route": "keep", "i0": "keep", "i1": "keep", "site": "keep", "stage": "keep", "dock": "keep"},
    "Hike": {"site": "keep", "landing": "keep", "fill": "keep"},
    "Relation": {"a": "keep", "b": "keep", "kind": "keep", "value": "dist", "deg": "keep"},
    "Apart": {"name": "keep", "a": "keep", "b": "keep", "canal": "keep"},
    "Shrink": {"line": "keep", "points": "pts", "steps": "keep"},
    "Approach": {"leg": "keep", "site": "keep", "start": "keep", "modes": "keep", "side": "keep",
                 "orig_steps": "keep", "orig_detour": "keep", "barrier": "keep", "about": "keep"},
}
LISTS = ("continents", "ridges", "barriers", "walls", "passes", "cones", "sea_lines", "sea_discs", "inland_seas",
         "lakes", "isles", "climate", "docks", "corridors", "roads", "spots", "gorges", "hikes", "relations", "apart",
         "approaches", "dry", "shrinks")
PLAIN = ("region", "sites", "towns", "dock_links", "isle_sites", "north", "ledges", "barrier_seeds", "links",
         "template", "ranges")     # ranges (PT3 R3): act 1's only, never scaled


# 5.3.1 "the seam": every scaled continent polygon is clamped to [SEAM_MARGIN + 2, W - SEAM_MARGIN - 3] on both axes
# (world cells) before shaping, so the k scale never pushes land into the seam band
from world_api import CORNELIA_NW, SEAM_MARGIN, WORLD_H, WORLD_W  # noqa: E402

CLAMP = ((SEAM_MARGIN + 2 - CORNELIA_NW[0], WORLD_W - SEAM_MARGIN - 3 - CORNELIA_NW[0]),
         (SEAM_MARGIN + 2 - CORNELIA_NW[1], WORLD_H - SEAM_MARGIN - 3 - CORNELIA_NW[1]))


def clamp(poly: tuple) -> tuple:
    """A Cornelia-relative polygon with each vertex clamped into the seam-free band (CLAMP)."""
    (x0, x1), (y0, y1) = CLAMP
    return tuple(p if isinstance(p, str) else (min(max(p[0], x0), x1), min(max(p[1], y0), y1)) for p in poly)


def moved(pts, d) -> tuple:
    """Unscaled offsets translated so that, after the scale, they sit d world cells further (a region's local move,
    5.3.2): p + d / GEOM_K. Entrance names pass through."""
    return tuple(p if isinstance(p, str) else (p[0] + d[0] / S.GEOM_K, p[1] + d[1] / S.GEOM_K) for p in pts)


def at(x: float, y: float) -> tuple:
    """A world cell -> the unscaled offset that the scale maps onto it (a spec point drawn in S1-3's world)."""
    return ((x - CORNELIA_NW[0]) / S.GEOM_K, (y - CORNELIA_NW[1]) / S.GEOM_K)


def pt(p, k: float):
    return (p[0] * k, p[1] * k)


def _pts(v, k: float) -> tuple:
    return tuple(p if isinstance(p, str) else pt(p, k) for p in v)


def record(r, k: float):
    """One record with its offset fields scaled by k (a new frozen copy)."""
    kinds = FIELDS.get(type(r).__name__)
    names = [f.name for f in dataclasses.fields(r)]
    if kinds is None or set(names) != set(kinds):
        raise SystemExit(f"world scale: unknown record or fields {type(r).__name__} {names} (add it to FIELDS)")
    new = {}
    for n in names:
        v, kind = getattr(r, n), kinds[n]
        if kind == "pts":
            new[n] = _pts(v, k)
        elif kind == "pt":
            new[n] = pt(v, k)
        elif kind == "opt" and v is not None:
            new[n] = pt(v, k)
        elif kind == "dist" and getattr(r, "kind", "") != "bearing":
            new[n] = v * k
    return dataclasses.replace(r, **new) if new else r


def canal(c, k: float):
    """The canal patch (rel rows, rel x range), moved with its centre's scaled offset, its size kept."""
    if c is None or k == 1.0:
        return c
    rows, (x0, x1) = c
    cx, cy = (x0 + x1) / 2, sum(rows) / len(rows)
    dx, dy = round(cx * k - cx), round(cy * k - cy)
    return (tuple(y + dy for y in rows), (x0 + dx, x1 + dx))


def region(s: RegionSpec, k: float = None, seam: bool = True) -> RegionSpec:
    """A region's spec with every offset scaled by k (default `spec.GEOM_K`), its continents clamped off the seam
    (`seam`, when k != 1); act 1 is never scaled."""
    k = S.GEOM_K if k is None else k
    if s.region == "a1":
        return s
    names = {f.name for f in dataclasses.fields(s)}
    unknown = names - set(LISTS) - set(PLAIN) - {"routes", "canal"}
    if unknown:
        raise SystemExit(f"world scale: unknown RegionSpec fields {sorted(unknown)} (classify them)")
    new = {f: [record(r, k) for r in getattr(s, f)] for f in LISTS if f in names}
    if seam and k != 1.0:
        new["continents"] = [dataclasses.replace(c, polygon=clamp(c.polygon)) for c in new["continents"]]
    new["routes"] = {n: _pts(v, k) for n, v in s.routes.items()}
    new["canal"] = canal(s.canal, k)
    return dataclasses.replace(s, **new)
