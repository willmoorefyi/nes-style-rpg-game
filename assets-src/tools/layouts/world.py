"""The world composer (pass NW: docs/NATURAL_WORLD_PLAN.md 3.1, 3.3, 3.8) -> assets-src/maps/overworld.yaml.

  python3 -I assets-src/tools/layouts/world.py                     # compose, check, write the world source
  python3 -I assets-src/tools/layouts/world.py --metrics           # ... and print the metrics (0.1.1, 2.5)
  python3 -I assets-src/tools/layouts/world.py --json FILE         # ... and write the metrics json (B's NW-0 shape)
  python3 -I assets-src/tools/layouts/world.py --check             # compose and check only (writes nothing)
  python3 -I assets-src/tools/layouts/world.py --out FILE          # ... and write the source to FILE instead
  python3 -I assets-src/tools/layouts/world.py --owned-chunks <r>  # region r's chunks on the owner grid (3.4)

It merges the seven region specs (`world_specs/`), runs the generator (`tools/worldgen/compose.py`) at preset B and
seed 1987 (D-NW11), places the content (`world_source.py`, each region's `content` hook through `world_content.py`),
resolves the spots, runs the checks of 3.8 (one line each) and the metrics, and writes the 256x256 world source. It is
the only writer of `overworld.yaml` (NW-5: it replaced pass W's 192x192 composer); `overworld.py` is a shim that runs
it. Exit 1 on a failed check.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent))
import numpy as np  # noqa: E402

import world_balance  # noqa: E402
import world_checks as WC2  # noqa: E402
import world_content as RC  # noqa: E402
import world_harbours as WH  # noqa: E402
import world_specs  # noqa: E402
import world_source as SRC  # noqa: E402
from a1 import world_a1_checks as A1C  # noqa: E402
from a1 import world_a1_pins as P  # noqa: E402
from world_sites_all import CSA1, CSW  # noqa: E402,F401  (pass CS: the Classic sites' world doors, by region)
from world_api import (BARRIERS, CANOE_BARRIERS, DOCKS_ALLOWED, EXEMPT_CAP, G2_MIN, LAND_TARGET,  # noqa: E402
                          NORTH_REGIONS, REGIONS, SEA_CLASS, SEAM_MARGIN, TAIGA_MIN)
from worldgen import (bundle, compose, gates, gates_berths, gates_canoe, gates_orig, gates_fords, gates_hike, gates_ranges,  # noqa: E402
                      gates_reach, gates_route, gates_sites, gates_wrap,
                      hikes, metrics, owners, prewalk, spots)
from world_specs.common import hike  # noqa: E402
from worldgen import spec as S  # noqa: E402

CHECKS = ("world", "basins", "docks", "walls", "barriers", "routes", "north", "landings", "straits", "prewalk", "act1",
          "walks", "detours", "pins", "coverage", "canoe_gates", "gorges", "relations", "duergar_south", "hikes",
          "dock_towns", "taiga_share", "wrap", "orig_legs", "approaches", "fords", "ranges", "berths", "sites",
          "sites_basins")  # sites, sites_basins: pass CS (worldgen/gates_sites.py); berths: PT3 R4 (Rev 2.1); ranges: PT3 R3; fords: PT3 R2; orig_legs: pass S1 (STEPS_ORIG_PLAN 3.3); dock_towns and the five before it: NW2 (docs/NW2_EDITS_PLAN.md 8), over
                                         # declared records only; taiga_share: NW2-T (D-NW2-8)


def build(preset: S.Preset = S.PRESET, seed: int = S.SEED):
    """(ground, meta, the merged spec, the source document, the check results). The document carries each region's
    raster (`regions.<r>.raster`, 3.4) and the walls' and barriers' minimal cuts (`world.cuts`, 3.8)."""
    b = bundle.merge(world_specs.load())
    door_off, ent_map = SRC.doors()
    g, meta = compose.compose(b, preset, seed, door_off, REGIONS, tuple(P.ENTRANCES), WH.HARBOURS)  # PT3 R4
    meta["ford_exempt"] = ford_exempt(meta)
    meta["entrances"].update({e: c for m in CSW for e, c in m.entrances().items()})   # pass CS: the site doors
    trans = SRC.transitions(b.sites) + [t for m in CSW for t in m.transitions()]
    blocked = {(t["x"], t["y"]) for t in trans} | {(k["x"], k["y"]) for k in SRC.gates()}
    blocked |= {tuple(v) for v in meta["entrances"].values()}
    docks = {d["id"]: (d["x"], d["y"]) for d in meta["docks"]}
    # NW-R: each region's own content, in REGIONS order (it may stamp its own cells first; world_content)
    harb = {tuple(c) for r in meta["harbours"] for c in r["cells"]}   # PT3 R4: no region edits a harbour
    rc = RC.merge(g, meta, RC.Ctx(door_off, b, trans, frozenset(blocked | set(docks.values()) | harb)))
    sdefs = {d.name: d for d in b.spots}              # NW2 (7): the hike pass, after the content, before the spots
    hk = hikes.apply(g, meta, b, hike(), {r.site: spots.target(sdefs[r.landing], b.sites, docks) for r in b.hikes})
    objs, insp = SRC.act1_content(meta["keep"])
    objs, insp = objs + rc["objects"] + WH.content(g, meta, set(blocked)), insp + rc["inspect"]   # PT3 R4: harbours
    for cs in (m.content(g) for m in CSW):            # pass CS: the sites' icons, door stones and look cells
        objs, insp, rc["errors"] = objs + cs["objects"], insp + cs["inspect"], rc["errors"] + cs["errors"]
    people = {(n["x"], n["y"]) for n in rc["npcs"]}
    sp, sp_err = spots.resolve(g, b.spots, b.sites, docks, blocked, SRC.covered(objs) | people)
    sp.update({k: {"at": list(c), "kind": "land"} for m in CSW for k, c in getattr(m, "LATE_SPOTS", {}).items()})  # CS-3
    sp.update({k: {"at": list(c), "kind": "landing"} for m in CSW for k, c in getattr(m, "LATE_LANDINGS", {}).items()})  # CS-5
    doc = SRC.document(g, meta, trans, objs, insp, sp, rc)
    doc["patches"] += [p for m in CSW for p in m.patches()]   # pass CS-1: the causeway and the lit tower
    doc["ambient"] = [*(doc.get("ambient") or []), *(a for m in CSW for a in m.ambient())]
    world_balance.apply(doc)                         # NW-5: the step-mean scaling (4.4)
    doc["regions"] = {r: {"raster": [list(x) for x in owners.raster(meta["region"], i)], **rc["regions"].get(r, {})}
                      for i, r in enumerate(REGIONS)}
    ch = run_checks(g, meta, b, doc, ent_map, sp, sp_err + rc["errors"], blocked)
    if hk and ch["hikes"]["ok"]:
        ch["hikes"]["note"] += "; converted " + ", ".join(f"{s} {v['converted']}" for s, v in hk.items())
    ch["coverage"] = RC.coverage(g, meta, doc.get("encounterZones") or [], rc["zones_of"], rc["fallback"])
    doc["world"]["cuts"] = {**ch["walls"]["cuts"], **ch["barriers"]["cuts"]}
    doc["world"]["fordExempt"] = [list(c) for c in meta["ford_exempt"]]   # PT3 R2: worldFords.test.ts reads it
    return g, meta, b, doc, ch


def run_checks(g, meta, b, doc, ent_map, sp, sp_err, blocked) -> dict:
    walk = gates.walk(g)
    pins_bad = list(sp_err)
    pins_bad += [f"entrance {e} at {tuple(c)} is not walkable" for e, c in meta["entrances"].items()
                 if not walk[c[1], c[0]] and e not in P.ENTRANCES]
    doors = np.zeros(g.shape, bool)                    # no cut runs through a door or an arrival (INT-W2c)
    for x, y in blocked:
        doors[y, x] = True
    taken, cs = set(blocked) | {(n["x"], n["y"]) for n in doc.get("npcs") or []}, gates_sites.load()   # cs: sites.yaml
    werr, wsum = WC2.check(g, meta, doc, tuple(P.ENTRANCES))
    return {"world": {"ok": not werr, "why": werr, "summary": wsum},
            "basins": gates.basins(g, meta), "docks": gates.docks(g, meta, DOCKS_ALLOWED),
            "walls": gates.walls(g, meta, doors),
            "barriers": gates_reach.barriers(g, meta, {"barriers": b.barrier_seeds, "links": b.links}, CANOE_BARRIERS,
                                             doors, sp),
            "routes": gates_reach.routes(g, meta, tuple(n for n in BARRIERS if n not in CANOE_BARRIERS)),
            "north": gates_reach.north(g, meta, NORTH_REGIONS),
            "landings": gates_reach.landings(g, meta, b.north, hike(), sp, taken), "straits": gates.straits(g, meta),
            "prewalk": prewalk.prewalk(g, meta, ent_map, sp),
            "act1": A1C.act1(g, meta, doc["transitions"], SRC.gates()), "walks": A1C.walks(g, meta),
            "detours": gates_reach.detours(g, meta), "pins": {"ok": not pins_bad, "bad": pins_bad},
            "canoe_gates": gates_canoe.canoe_gates(g, meta, b.gorges, sp),
            "gorges": gates_canoe.gorges(g, meta, b.gorges, sp, doc), "relations": gates_canoe.relations(meta, b.relations),
            "duergar_south": gates_canoe.duergar_south(g, meta, b.apart),
            "hikes": gates_hike.hikes(g, meta, b.hikes, hike(), sp, doc, taken),
            "dock_towns": prewalk.dock_towns(g, meta, ent_map),
            "taiga_share": metrics.taiga_share(g, meta["region"], REGIONS, NORTH_REGIONS, TAIGA_MIN),
            "wrap": gates_wrap.wrap_check(g, meta, SEAM_MARGIN),   # WR: the torus (docs/WORLD_WRAP_PLAN.md 6.1)
            "orig_legs": gates_orig.orig_legs(g, meta, doc["transitions"]),
            "approaches": gates_route.approaches(g, meta, b, doc["transitions"]),   # pass S1 5.3.5 (D-S13)
            "fords": gates_fords.fords(g, meta),
            "ranges": gates_ranges.ranges(g, meta["range_zone"], gates_ranges.route_cells(meta)),
            "berths": gates_berths.berths(g, meta, doc["transitions"], SRC.gates(), doc["patches"]),
            "sites": gates_sites.sites(g, meta, doc, cs), "sites_basins": gates_sites.sites_basins(g, meta, doc, cs)}


def ford_exempt(meta: dict) -> list[tuple[int, int]]:
    """PT3 R2: the `=` cells the `fords` line exempts, sorted: the act-1 bridge patch, jetty, footbridges and Pravoka's
    quay (pins: since R4 its pier), and the harbour piers the stamp lists in `meta["piers"]` (R4)."""
    pins = P.BRIDGE_PATCH + P.JETTY + P.FOOTBRIDGE + [P.CITY_FOOTBRIDGE] + P.PRAVOKA_QUAY
    return sorted({tuple(int(v) for v in S.world(q)) for q in pins} | {tuple(c) for c in meta["piers"]})


def figures(g, meta, ch) -> dict:
    """The metrics in B's NW-0 json shape (`B_classic_metrics.json`), plus NW-2's G-NW3 (rev 3.2 classes)."""
    nw0 = metrics.gates(g, meta["exempt"], nw0=True)
    return {"generation_s": round(meta["gen_s"], 2), "gates": nw0, "gates_rev32": metrics.gates(g, meta["exempt"]),
            "shares_pct_of_land": metrics.shares(g),
            "coast_index_by_region": metrics.region_index(g, meta["region"], REGIONS),
            "exempt_cells": int(meta["exempt"].sum()), "jogs": meta["jogs"], "tarns": meta["tarns"],
            "ford_cuts": meta["ford_cuts"], "ford_dry": meta["ford_dry"],
            "fords": {k: v for k, v in meta["fords"].items() if v}, "checks": ch,
            "kept_rects_on_chunk_lines": metrics.kept_rect_edges(_kept_rects()), "anchors": anchor_table(meta)}


def anchor_table(meta: dict) -> dict:
    """Each anchor's cell against its s* target (NW-0's table; act 1's are pins by rule, not targets)."""
    from world_specs.common import anchors
    rows = {}
    for e, a in anchors().items():
        (tx, ty), (x, y) = S.target(tuple(a["ref"])), meta["entrances"][e]
        rows[a["name"]] = {"cell": [x, y], "s*_target": [tx, ty], "dx": x - tx, "dy": y - ty,
                           "rule": "act-1 pin (today's cell relative to Cornelia)" if e in P.ENTRANCES else "anchor"}
    return rows


def _kept_rects() -> list:
    # act 1's keep rects (its template's forced cells), in world cells
    return [(*S.world((x0, y0)), *S.world((x1, y1))) for x0, y0, x1, y1 in P.KEEP_RECTS.values()]


def gate_lines(fig: dict) -> list[str]:
    """G-NW1-3 and the land, exemption and jog figures (0.1.1, D-NW12), one line each; `FAIL` marks a gate."""
    r, j = fig["gates_rev32"], fig["jogs"]
    lo, hi = LAND_TARGET
    return [f"G-NW1: {'OK' if not r['G1_fail_runs_gt6'] else 'FAIL'} (longest non-exempt coast run "
            f"{r['G1_longest_nonexempt']}; {r['G1_fail_list']})",
            f"G-NW2: {'OK' if r['G2_index'] >= G2_MIN else 'FAIL'} (coast index {r['G2_index']} >= {G2_MIN}; "
            f"{r['coast_edges']} coast edges, {r['land']} land cells)",
            f"G-NW3: {'OK' if not r['G3_fail_runs_gt6'] else 'FAIL'} (longest chunk-line class run "
            f"{r['G3_longest']}; NW-0's measure {fig['gates']['G3_longest']}; {r['G3_fail_list']})",
            f"land: {'OK' if lo <= r['land'] <= hi else 'FAIL'} ({r['land']} in [{lo}, {hi}])",
            f"exempt: {'OK' if fig['exempt_cells'] <= EXEMPT_CAP else 'FAIL'} ({fig['exempt_cells']} cells, "
            f"cap {EXEMPT_CAP})",
            f"kept: {'FAIL' if fig['kept_rects_on_chunk_lines'] else 'OK'} (no kept rectangle with an edge on a "
            f"chunk line; {fig['kept_rects_on_chunk_lines']})",
            f"jogs: {j}{' (WARNING: over 100, a spec has a straight edge)' if j > 100 else ''}; "
            f"tarns: {fig['tarns']}; ford cuts: {fig['ford_cuts']} ({fig['ford_dry']} dry tails)"]


def _ok_note(k: str, v: dict) -> str:
    """The figures after a check's OK (G-NW4's lines: `basins: OK (...)`, `barriers: OK (walk, canoe)`)."""
    if k == "world":
        return f" ({v['summary']})"
    if k == "basins":
        return (f" (aldi {v['aldi_cells']} cells, ocean {v['ocean_cells']} cells; canal joins; the canal pass "
                f"{v['canal']['length']} cells long)")
    if k == "walls":
        return " (minimal water cuts " + ", ".join(f"{w} {r['cut']}" + (f" (mask grown {r['grown']})" if r["grown"]
                                                                          else "") for w, r in v["walls"].items()) + ")"
    if k == "barriers":
        return " (walk, canoe; cuts " + ", ".join(f"{b} {len(c)}" for b, c in v["cuts"].items()) + ")"
    if k == "prewalk":
        return f" ({prewalk.STAGES[0]}-{prewalk.STAGES[-1]})"
    if "note" in v:                          # NW2's checks and `landings`: their own figures
        return f" ({v['note']})"
    if k == "coverage":
        return f" ({', '.join(v['regions']) or 'no region'}; zones pending: {', '.join(v['pending']) or 'none'})"
    return ""


def check_lines(ch: dict, meta: dict | None = None) -> list[str]:
    out = []
    for k in CHECKS:
        v = ch[k]
        if v["ok"]:
            out.append(f"{k}: OK{_ok_note(k, v)}")
        elif k == "prewalk":
            out.append(f"prewalk: FAIL ({'; '.join(prewalk.details(v, meta) if meta else prewalk.failures(v))})")
        else:
            out.append(f"{k}: FAIL" + ("\n  " + "\n  ".join(v["why"]) if v.get("why") else f" {_brief(v)}"))
    return out


def _brief(v: dict) -> str:
    return json.dumps({a: b for a, b in v.items() if a != "ok"}, default=str)[:400]


def main(argv: list[str]) -> int:
    if argv[:1] == ["--owned-chunks"]:
        if len(argv) != 2 or argv[1] not in REGIONS:
            print(f"usage: world.py --owned-chunks <{'|'.join(REGIONS)}>", file=sys.stderr)
            return 2
        _g, meta, _b, doc, _ch = build()
        print("\n".join(SRC.owned_files(meta, doc, argv[1])))
        return 0
    g, meta, _b, doc, ch = build()
    fig = figures(g, meta, ch)
    seam = gates_wrap.seam_report(g, doc.get("encounterZones") or [], SEA_CLASS)   # WR: report-only (Q4 (b))
    lines = check_lines(ch, meta) + [f"seam_zones: REPORT ({seam['note']})"] + gate_lines(fig)
    print("\n".join(lines))
    if "--metrics" in argv:
        print(json.dumps({k: v for k, v in fig.items() if k != "checks"}, indent=1, default=_plain))
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(fig, indent=1, default=_plain))
    bad = [ln for ln in lines if ": FAIL" in ln]
    if "--out" in argv:
        print(SRC.write(g, doc, Path(argv[argv.index("--out") + 1])))
    elif "--check" not in argv:
        print(SRC.write(g, doc))
    return 1 if bad else 0


def _plain(o):
    return o.item() if hasattr(o, "item") else (o.tolist() if isinstance(o, np.ndarray) else str(o))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
