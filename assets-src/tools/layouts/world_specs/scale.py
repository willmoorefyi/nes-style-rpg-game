"""Pass S1's world scale (docs/STEPS_FF1_PLAN.md 5.3.1 and its "S1-3 implementation note"): every non-act-1 region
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
    "Approach": {"leg": "keep", "site": "keep", "start": "keep", "modes": "keep", "side": "keep",
                 "ff1_steps": "keep", "ff1_detour": "keep", "barrier": "keep", "about": "keep"},
}
LISTS = ("continents", "ridges", "barriers", "walls", "passes", "cones", "sea_lines", "sea_discs", "inland_seas",
         "lakes", "isles", "climate", "docks", "corridors", "roads", "spots", "gorges", "hikes", "relations", "apart",
         "approaches")
PLAIN = ("region", "sites", "towns", "dock_links", "isle_sites", "north", "ledges", "barrier_seeds", "links",
         "template")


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


def region(s: RegionSpec, k: float = None) -> RegionSpec:
    """A region's spec with every offset scaled by k (default `spec.GEOM_K`); act 1 is never scaled."""
    k = S.GEOM_K if k is None else k
    if s.region == "a1":
        return s
    names = {f.name for f in dataclasses.fields(s)}
    unknown = names - set(LISTS) - set(PLAIN) - {"routes", "canal"}
    if unknown:
        raise SystemExit(f"world scale: unknown RegionSpec fields {sorted(unknown)} (classify them)")
    new = {f: [record(r, k) for r in getattr(s, f)] for f in LISTS if f in names}
    new["routes"] = {n: _pts(v, k) for n, v in s.routes.items()}
    new["canal"] = canal(s.canal, k)
    return dataclasses.replace(s, **new)
