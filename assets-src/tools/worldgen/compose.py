"""The generator pipeline (docs/NATURAL_WORLD_PLAN.md 3.1): shape -> relief -> hydro -> climate -> biomes -> stamps
-> roads -> finish -> owners, for one merged spec bundle (`bundle.merge` of the seven region specs), one preset and
one seed. Returns the char grid (`ground`, 256x256 legend chars) and the meta the checks, the metrics and the source
writer read. Deterministic (2.5): seeded numpy only, row-major loops, no set iteration.

NW-0's pilot pipeline (`terminal-fantasy-tools/deprecated/worldplan/nw0/scripts/compose.py`), split into the stage
modules; at preset B and seed 1987 it reproduces the pilot's world cell for cell (`selftest.py`'s reproduction case).
"""
from __future__ import annotations

import time

import numpy as np

from . import climate, finish, gorges, harbour, hydro, massif, owners, relief, roads, shape, stamps
from . import spec as S
from .bundle import RegionSpec
from .geom import disc, raster_line, ring1
from .noise import N

PIN_R = 2.5                                  # every site is pinned land within this radius
FROZEN_R = 1.6                               # ... and frozen against the tidy and the jogs within this one


def _near_land(land: np.ndarray) -> np.ndarray:
    """Cells within 3 of land (a dry disc fills ponds and inlets, never open sea far from a coast)."""
    m = land.copy()
    for _ in range(3):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def resolve(points, sites: dict) -> list:
    """A corridor's or road's points: entrance names -> their site cells, rel points -> world cells (unrounded)."""
    return [tuple(sites[p]) if isinstance(p, str) else S.poly([p])[0] for p in points]


def _harbour_banned(keep: np.ndarray, b: RegionSpec, doors: dict, rmask: np.ndarray, canal: list) -> np.ndarray:
    """The cells a harbour never touches: kept cells, every site and its door, the pinned routes, the canal."""
    out = keep | rmask
    for e, (x, y) in b.sites.items():
        dx, dy = doors.get(e, (0, -1))
        out[y, x] = out[y + dy, x + dx] = True
    for x, y in canal:
        out[y, x] = True
    return out


def compose(b: RegionSpec, preset: S.Preset = S.PRESET, seed: int = S.SEED, doors: dict | None = None,
            regions: tuple[str, ...] = ("a1", "elf", "earth", "fire", "ordeal", "water", "wind"),
            a1_sites: tuple[str, ...] = (), harbours: tuple = ()) -> tuple[np.ndarray, dict]:
    """(ground, meta). `doors`: entrance -> door offset (default (0, -1)); `a1_sites`: the entrances whose cells are
    kept from the template (not stamped); `harbours`: PT3 R4's `harbour.Harbour` records (`layouts/world_harbours`)."""
    t0 = time.time()
    doors = doors or {}
    t = b.template
    sh = shape.shape(b, preset, seed)
    seeds = [(2, 2), t.seed_cell]
    pinned = sh["keep"].copy()
    for x, y in b.sites.values():
        pinned |= disc(x, y, PIN_R)
    for lk in b.lakes:
        pinned |= disc(*S.poly([lk.centre])[0], lk.radius)
    land = sh["land"] | (pinned & ~sh["keep"])
    corr = {c.name: raster_line(resolve(c.points, b.sites)) for c in b.corridors}
    for name in b.dock_links:                # a dock's walk to its town is land (2.4 rule 4b)
        for x, y in corr[name][1:]:
            land[y - 1:y + 2, x - 1:x + 2] |= ~sh["sea"][y - 1:y + 2, x - 1:x + 2]
            land[y, x] = True
    land = np.where(sh["keep"], sh["keepch"] != "o", land)
    dry, fill = np.zeros((N, N), bool), np.zeros((N, N), bool)
    for dd in b.dry:                         # pass S1: a dry disc has no generated river or pit lake; a `fill`
        m = disc(*S.poly([dd.centre])[0], dd.radius)      # one is dry ground too (no inlet pond) where land meets it
        dry |= m
        fill |= m if dd.fill else False
    land |= fill & ~sh["hard"] & ~sh["keep"] & _near_land(land)
    land, lake0 = shape.tidy_land(land, pinned, seeds)
    elev = relief.relief(sh, b, seed, land)
    routes = {k: raster_line(S.poly(v)) for k, v in b.routes.items()}
    rmask = np.zeros((N, N), bool)
    for cells in routes.values():
        for x, y in cells:
            rmask[y, x] = True
    bank = gorges.banks(b, routes, (N, N))   # NW2: the gorges' rock banks (raised here, stamped after the routes)
    high = gorges.banks(b, routes, (N, N), gorges.RAISE_R)
    cmask = relief.corridor_mask(corr)
    elev = relief.carve(elev, land, sh, rmask, cmask, b.sites, high)
    mkeep = relief.massif_keep(sh, b, land, rmask, cmask, doors)      # PT3 R3: the massif pass (`massif.py`)
    mass, mm = relief.massifs(sh, b, routes, mkeep, land, rmask)
    elev = np.where(mm, np.maximum(elev, relief.MASSIF_ELEV), elev)
    moist, cold, wet = climate.climate(b, land, elev, sh["field"], seed)
    banned = relief.walls_all(sh) | sh["keep"] | pinned | gorges.banks(b, routes, (N, N), gorges.DRY_R)
    banned |= dry                            # pass S1: the spec's dry discs
    banned |= mm                             # PT3 R3: no generated river through a massif
    river, lake, _acc = hydro.rivers(land, elev, moist, seed, banned)
    g = climate.biomes(land, elev, moist, cold, wet, river, lake, seed)
    g[lake0] = "≈"
    g = climate.tidy_blobs(g, pinned | rmask | sh["hard"])
    keepch = sh["keepch"].copy()             # today's roads stay only by Cornelia's gates (the rest are routed)
    (rx, ry), rr = t.road_keep
    keepch[np.isin(keepch, [",", ":"]) & ~disc(rx, ry, rr)] = "."
    g = np.where(sh["keep"], keepch, g)
    g[mm] = "m"                              # PT3 R3: every massif cell is rock (the tidy left its peaks)
    skirt = massif.skirts(g, mm, mkeep)
    exempt = np.zeros((N, N), bool)
    stamps.sites(g, exempt, b, doors, a1_sites)
    for x, y in t.icons:
        exempt[y, x] = True
    stamps.lakes_routes(g, b, routes)
    gorges.stamp(g, bank, b)
    stamps.ledges(g, b, routes, doors)
    canal = stamps.canal_cells(b)
    for x, y in canal:
        g[y, x] = "."
        exempt[y, x] = True
    docks = stamps.docks(g, exempt, b, sh["hard"], sh["keep"])
    rock = relief.walls_all(sh) | mm | bank  # the wall lines, massifs and gorge banks: no bay carved, no water paved
    hb = harbour.harbours(g, docks, harbours, _harbour_banned(sh["keep"], b, doors, rmask, canal), rock)   # PT3 R4
    for r in hb:                             # an act-1 harbour claims its kept rectangle for a1 (owners.claim)
        bx, by = r["berth"]
        r["claim"] = [(x, y) for x0, y0, x1, y1 in t.keep_rects if r["hand"] and x0 <= bx <= x1 and y0 <= by <= y1
                      for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if g[y, x] != "o"]
    limits = {c.name: c.max_fords for c in b.corridors}
    fl, cut, dry_cut = hydro.fords(g, corr, [c for v in routes.values() for c in v], sh["keep"], limits)
    for cells in fl.values():
        for x, y in cells:
            exempt[y, x] = True
    for x, y in t.exempt:
        exempt[y, x] = True
    roads_ok = roads.lay(g, [[tuple(int(v) for v in p) for p in resolve(r.ends, b.sites)] for r in b.roads])
    exempt = ring1(exempt)
    hcells, hex_ = harbour.mask(hb, (N, N))
    exempt |= hex_                           # PT3 R4: the quay edges (unringed: at most 20 cells per dock)
    frozen = sh["keep"] | exempt | rmask | sh["inner"] | high | hcells
    for x, y in b.sites.values():
        frozen |= disc(x, y, FROZEN_R)
    gap = list(t.bridge[:4])
    sealed = finish.seal(g, gap, seeds)
    jogs = finish.jog(g, exempt, sh["keep"], frozen, sh["cores"])
    sealed += finish.seal(g, gap, seeds)
    tarns = hydro.tarns(g, elev, frozen | dry)    # pass S1: no pit lake (tarn) in a dry disc either
    named = dict(t.named)                    # a local copy: the shared Template is never mutated (repeat composes)
    for r in b.ranges:                       # PT3 R3: a massif-only range's cells, an Approach's barrier
        named[r.name] = sorted(set(named.get(r.name, [])) |       # ... with its kept cells, if any
                               {(int(x), int(y)) for y, x in np.argwhere(mass[r.name] & (g == "m"))})
    region = owners.claim(owners.owners(sh, g, b, regions), hb, regions)   # PT3 R4: a harbour is its dock's
    meta = dict(entrances={e: [int(x), int(y)] for e, (x, y) in b.sites.items()}, docks=docks, routes=routes,
                corridors=corr, fords=fl, ford_cuts=cut, ford_dry=dry_cut, canal=canal, bridge=list(t.bridge),
                exempt=exempt,
                region=region, regions=regions, roads_ok=roads_ok, elev=elev, cold=cold, walls=sh["walls"],
                barriers=relief.with_massif(sh["barriers"], mass), keep=sh["keep"], wall_masks=sh["wall_masks"],
                inner=sh["inner"],
                sealed=sealed, jogs=jogs, tarns=tarns, hard=sh["hard"], seeds={"aldi": t.seed_cell, "ocean": (2, 2)},
                frozen=frozen, ledges=list(b.ledges), named=named,   # named: act 1's walls and the ranges (R3)
                piers=[c for r in hb for c in r["pier"]], harbours=hb, massif=mm, massif_skirt=skirt,
                range_zone=mm | bank | relief.walls_all(sh),   # PT3 R3: the `ranges` gate's cells
                gen_s=time.time() - t0)   # piers, harbours: PT3 R4's stamp
    return g, meta
