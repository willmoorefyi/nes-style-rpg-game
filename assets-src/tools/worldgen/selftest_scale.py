"""Pass S1's scale selftests (docs/STEPS_ORIG_PLAN.md 5.3.1; `layouts/world_specs/scale.py`), run by `selftest.py`:

  python3 -I assets-src/tools/worldgen/selftest_scale.py   # one OK line per case; exit 1 on a failure

1. every record type and field of `scale.FIELDS` matches its dataclass (no field unclassified, none stale);
2. on a synthetic spec holding every scaled field, k = 2 doubles each offset exactly once and keeps every other field;
3. on the real specs, `load()` is exactly one transform of each raw spec, and the transform at k = 2 doubles every
   non-act-1 offset exactly once; act 1's spec is unchanged;
4. with the real GEOM_K, act 1 is never scaled: every act-1 site, spot, dock, template cell list, road and corridor
   point equals `world()` / the hand-drawn source of `a1/world_a1_pins.py`, and `KEEP_RECTS`' and `TOMB_END`'s
   world cells are `world()` of the source.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "layouts"))
from worldgen import bundle as B  # noqa: E402
from worldgen import spec as S  # noqa: E402
from world_specs import scale as SC  # noqa: E402


def _types() -> dict:
    return {n: getattr(B, n) for n in SC.FIELDS if hasattr(B, n)}


def case_fields() -> str:
    for n, t in _types().items():
        got = {f.name for f in dataclasses.fields(t)}
        assert got == set(SC.FIELDS[n]), f"{n}: fields {sorted(got)} vs FIELDS {sorted(SC.FIELDS[n])}"
    missing = [n for n in SC.FIELDS if not hasattr(B, n)]
    assert missing in ([], ["Approach"]), f"FIELDS names unknown records {missing}"
    return f"scale fields: {len(_types())} record types classified"


def _sample(t):
    """A record with every point field set to distinct sentinels and the rest to type defaults."""
    kw = {}
    for f in dataclasses.fields(t):
        kind = SC.FIELDS[t.__name__][f.name]
        if kind == "pts":
            kw[f.name] = ((1.0, 2.0), "an_entrance", (3.0, -4.0))
        elif kind in ("pt", "opt"):
            kw[f.name] = (5.0, -6.0)
        elif f.default is not dataclasses.MISSING:
            kw[f.name] = f.default
        elif f.default_factory is not dataclasses.MISSING:
            kw[f.name] = f.default_factory()
        else:
            kw[f.name] = {str: "x", int: 1, float: 1.5, bool: False}.get(f.type if isinstance(f.type, type) else None, "x")
    return t(**kw)


def case_synthetic() -> str:
    lists = {"continents": B.Continent, "ridges": B.Ridge, "barriers": B.Barrier, "walls": B.WallLine,
             "passes": B.Pass, "cones": B.Cone, "sea_lines": B.SeaLine, "sea_discs": B.SeaDisc,
             "inland_seas": B.InlandSea, "lakes": B.Lake, "isles": B.IsleField, "climate": B.ClimateHint,
             "docks": B.Dock, "corridors": B.Corridor, "roads": B.Road, "spots": B.SpotDef}
    s = B.RegionSpec(region="test", routes={"R": ((1.0, 1.0), (2.0, 3.0))}, canal=((-15, -14, -13), (-53, -46)),
                     **{f: [_sample(t)] for f, t in lists.items()})
    out = SC.region(s, 2.0, seam=False)
    for f, t in lists.items():
        a, b = getattr(s, f)[0], getattr(out, f)[0]
        for fd in dataclasses.fields(t):
            kind, va, vb = SC.FIELDS[t.__name__][fd.name], getattr(a, fd.name), getattr(b, fd.name)
            if kind == "pts":
                want = tuple(p if isinstance(p, str) else (p[0] * 2, p[1] * 2) for p in va)
            elif kind in ("pt", "opt"):
                want = (va[0] * 2, va[1] * 2)
            elif kind == "dist":
                want = va * 2
            else:
                want = va
            assert vb == want, f"{t.__name__}.{fd.name}: {vb} != {want}"
    assert out.routes == {"R": ((2.0, 2.0), (4.0, 6.0))}, out.routes
    assert out.canal == ((-29, -28, -27), (-103, -96)), out.canal      # moved by its centre's offset, size kept
    rel = SC.region(B.RegionSpec(region="t", relations=[B.Relation("a", "b", "north_of", 40),
                                                        B.Relation("a", "b", "bearing", 30, 0)]), 2.0).relations
    assert [r.value for r in rel] == [80, 30], rel
    assert SC.region(B.RegionSpec(region="a1", ridges=[_sample(B.Ridge)]), 2.0).ridges[0].points[0] == (1.0, 2.0)
    return f"scale synthetic: {len(lists)} record lists, routes and canal scaled once at k 2"


def _flat(s) -> list:
    """Every scaled offset of a spec, in a fixed order (record lists, routes, canal centre)."""
    out = []
    for f in SC.LISTS:
        for r in getattr(s, f, []):
            for fd in dataclasses.fields(r):
                kind, v = SC.FIELDS[type(r).__name__][fd.name], getattr(r, fd.name)
                if kind == "pts":
                    out += [p for p in v if not isinstance(p, str)]
                elif kind == "pt" or (kind == "opt" and v is not None):
                    out.append(v)
    for v in s.routes.values():
        out += list(v)
    return out


def case_real() -> str:
    """The loader applies the transform exactly once to every non-act-1 spec (`load()` equals `region()` of each raw
    spec), and on the raw specs k = 2 doubles every offset exactly once (continent clamps aside). Pass S1's spec-time
    helpers (`scale.at`, `scale.moved`) name S1-3 world cells, so they read the real GEOM_K by design: this case
    transforms the raw specs, it does not re-run them at another GEOM_K."""
    import world_specs
    from world_api import REGIONS
    from world_specs import a1, earth, elf, fire, ordeal, water, wind
    mods = {"a1": a1, "elf": elf, "earth": earth, "fire": fire, "ordeal": ordeal, "water": water, "wind": wind}
    raw = [mods[r].spec() for r in REGIONS]
    loaded = world_specs.load()
    n = 0
    for a, got in zip(raw, loaded):
        once = SC.region(a)
        assert _flat(once) == _flat(got) and once.sites == got.sites, f"{a.region}: load() is not one transform"
        two = SC.region(a, 2.0, seam=False)
        fa, fb = _flat(a), _flat(two)
        assert len(fa) == len(fb), f"{a.region}: {len(fa)} vs {len(fb)} offsets"
        if a.region == "a1":
            assert fa == fb and a.sites == two.sites, "act 1's spec changed with k"
            continue
        for p, q in zip(fa, fb):
            assert abs(q[0] - 2 * p[0]) < 1e-9 and abs(q[1] - 2 * p[1]) < 1e-9, f"{a.region}: {p} -> {q} (not x2)"
        assert a.sites == two.sites, f"{a.region}: the transform moved a site"
        n += len(fa)
    return f"scale real specs: load() is one transform; {n} non-act-1 offsets doubled exactly once at k 2; act 1 unchanged"


def case_act1() -> str:
    """At GEOM_K 2 (so a scaled act-1 path would show) act 1's spec and world.py's kept rects are the hand source."""
    import world_specs
    from a1 import world_a1_pins as P
    k0 = S.GEOM_K
    try:
        S.GEOM_K = 2.0
        return _act1(world_specs, P)
    finally:
        S.GEOM_K = k0


def _act1(world_specs, P) -> str:
    a1 = next(s for s in world_specs.load() if s.region == "a1")
    assert a1.sites == {e: S.world(c) for e, c in P.ENTRANCES.items()}, "act-1 sites moved"
    assert {d.name: d.offset for d in a1.spots} == {k: S.world(v["at"]) for k, v in P.SPOTS.items()}, "act-1 spots"
    assert [d.at for d in a1.docks] == [P.PRAVOKA_DOCK], "act-1 dock"
    assert [r.ends for r in a1.roads] == [tuple(r) for r in P.ROADS], "act-1 roads"
    t = a1.template
    assert t.bridge == tuple(S.world(q) for q in P.BRIDGE_PATCH) and t.seed_cell == S.world(P.ALDI_SEED)
    import world
    assert world._kept_rects() == [(*S.world((x0, y0)), *S.world((x1, y1))) for x0, y0, x1, y1 in P.KEEP_RECTS.values()]
    return f"scale act 1: never scaled (checked at GEOM_K {S.GEOM_K:.1f}): {len(a1.sites)} sites, {len(a1.spots)} spots"


# every S.world / S.poly call outside act 1's modules, with its form (pass S1: `_k` = a scaled non-act-1 offset)
UNSCALED = {   # call sites that convert act-1 offsets (never scaled) or are the transform itself (PT3 R2: world.py's
    # ford_exempt converts the act-1 bridge pins; PT3 R3: relief's massif pass reads the scaled walls, barriers,
    # ranges, shrinks, docks, passes and lakes, and a1.py converts its kept rectangles)
    "layouts/world_source.py": 2, "layouts/world.py": 3, "worldgen/compose.py": 4, "worldgen/relief.py": 10,
    "worldgen/shape.py": 10, "worldgen/gorges.py": 1, "worldgen/climate.py": 1, "worldgen/stamps.py": 4,
    "worldgen/owners.py": 1, "layouts/world_specs/a1.py": 12, "worldgen/gates_route.py": 5,
}


def case_callers() -> str:
    """The grep gate: every plain `S.world(` / `S.poly(` outside act 1's own modules is in UNSCALED (the generator
    reads the already-scaled records; world_source / world.py convert act-1 pins); the rest of the region modules use
    the `_k` forms."""
    import re
    pat = re.compile(r"\b(?:S|spec)\.(world|poly)\(")
    seen = {}
    for p in sorted(TOOLS.glob("**/*.py")):
        rel = p.relative_to(TOOLS).as_posix()
        if rel.startswith(("layouts/a1/", "worldgen/selftest")) or "/_retired" in rel:
            continue
        n = len(pat.findall(p.read_text()))
        if n:
            seen[rel] = n
    assert seen == UNSCALED, f"plain world()/poly() callers changed: {seen} (convert to _k or list them in UNSCALED)"
    return f"scale callers: {sum(seen.values())} plain calls in {len(seen)} generator / act-1 modules, the rest _k"


def main() -> int:
    fails = 0
    cases = (case_fields, case_synthetic, case_real, case_act1, case_callers)
    for c in cases:
        try:
            print("OK", c())
        except AssertionError as e:
            fails += 1
            print("FAIL", c.__name__, e)
    print(f"scale selftest: {len(cases) - fails} of {len(cases)} OK")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
