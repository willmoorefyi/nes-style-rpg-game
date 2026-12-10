"""Pass CS (docs/CLASSIC_SITES_PLAN.md 4.2 items 1, 2, 4 and 7.2 item 2): the world checks of the Classic sites.

`sites`: every world door of `assets/data/sites.yaml` is an entrance on its region's walkable land with a transition
into its site map; it is reached in its band's mode from Cornelia (the bridge patch on: every site band starts after
S0; on foot, plus, CS-2, the ship from Pravoka's dock to every dock of its sea when the band's first stage owns the
ship: ELF's sites lie over the Aldi; CS-3, through the Giant's Tunnel between its two mouths, `PASSES`; CS-4, the
canoe on rivers and lakes when the band's first stage owns it: FIRE's sites; CS-5, the airship to a `vehicle: airship`
door with a landing near it: ORDEAL's; CS-6, from any grass landing when the band's first stage owns it: WATER's;
both `gates_sites_air`) with the site's own world elements off, unless the door lists `reachNeeds`; at least one door
of each site is so reached; all doors of a site share one walking component with its elements on; no door or icon cell
splits a walking (or walk+canoe) component; its spots exist with the door's entrance cell.

`sites_basins`: each site patch on the world (a `worldElements` patch), on with the canal off: the Water cells a ship
reaches from each dock and berth equal the set with it off, minus its cells and its listed `pocket` (no dock, berth
or lane in a pocket); the walking components change only by that site's own join (one merge, its doors on it); the
ship lanes (`straits`) still hold."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from worldgen import gates
from worldgen.geom import components, flood
from worldgen.gates_sites_air import air_bands, air_door, air_reach
from worldgen.gates_sites_canoe import canoe_bands, canoe_cut

SITES_FILE = Path(__file__).resolve().parents[3] / "assets" / "data" / "sites.yaml"
QUEST_FILE = SITES_FILE.with_name("quest.yaml")


def ship_bands(data: dict, quest: dict | None = None) -> set[str]:
    """CS-2: the bands whose first stage has the ship among its ancestors' (or its own) grants."""
    quest = quest or yaml.safe_load(QUEST_FILE.read_text())
    st = {s["id"]: s for s in quest["stages"]}

    def anc(i: str, seen: set) -> set:
        for a in st[i].get("after") or ():
            if a not in seen:
                seen.add(a)
                anc(a, seen)
        return seen
    out = set()
    for b, rec in (data.get("bands") or {}).items():
        first = rec["stages"][0]
        if any("ship" in (st[a]["grants"].get("vehicles") or ()) for a in anc(first, {first})):
            out.add(b)
    return out


def canal_bands(data: dict, quest: dict | None = None) -> set[str]:
    """CS-3: the bands whose first stage has CANAL_OPEN among its ancestors' (or its own) grants: their doors are
    reached with the canal cut (EARTH's sites, B4 on)."""
    quest = quest or yaml.safe_load(QUEST_FILE.read_text())
    st = {s["id"]: s for s in quest["stages"]}
    out = set()
    for b, rec in (data.get("bands") or {}).items():
        seen, todo = set(), [rec["stages"][0]]
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += list(st[i].get("after") or ())
        if any("CANAL_OPEN" in (st[a]["grants"].get("flags") or ()) for a in seen):
            out.add(b)
    return out


def ship_landfall(h: np.ndarray, meta: dict, walk: np.ndarray) -> list:
    """CS-2: the walkable cells beside every dock and berth whose water the ship reaches from Pravoka's dock."""
    home = next((d for d in meta["docks"] if d["id"] == "a1_pravoka"), None)
    if home is None:
        return []
    sea = flood(h == "o", [(home["x"], home["y"])])
    berths = [(d["x"], d["y"]) for d in meta["docks"]] + [tuple(b) for r in meta.get("harbours") or () for b in r["berths"]]
    out = []
    for x, y in berths:
        if not sea[y, x]:
            continue
        out += [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if walk[y + dy, x + dx]]
    return out


# CS-3: the passes through a map between two world entrances (a walk through an interior map from one mouth to the
# other): the Giant's Tunnel, open at S12 (TITAN_FED), the way onto the cape (site 11, the Basilisk Mire)
PASSES = (("ert_giant", "ert_giant_west"),)


def through(walk: np.ndarray, ents: dict, seeds: list) -> np.ndarray:
    """The cells reached on foot from `seeds`, walking through each `PASSES` map once its mouth is reached."""
    seeds = list(seeds)
    out = flood(walk, seeds)
    for _ in PASSES:
        more = [tuple(ents[b]) for a, b in PASSES + tuple((b, a) for a, b in PASSES)
                if a in ents and b in ents and out[ents[a][1], ents[a][0]] and not out[ents[b][1], ents[b][0]]]
        if not more:
            break
        seeds += more
        out = flood(walk, seeds)
    return out


def load(path: Path = SITES_FILE) -> dict:
    return yaml.safe_load(path.read_text()) if path.exists() else {"sites": []}


def _patched(h: np.ndarray, patch: dict) -> np.ndarray:
    out = h.copy()
    ch = {9: "=", 1: "m", 0: "."}.get(patch.get("terrain"), patch.get("ground", "="))   # an explicit terrain wins
    for x, y in patch["cells"]:
        out[y, x] = ch
    return out


def _cells_of(obj: dict) -> set:
    parts = obj.get("parts") or [[None]]
    walk = {tuple(c) for c in obj.get("walk_cells") or ()}
    return {(obj["x"] + i, obj["y"] + j) for j, r in enumerate(parts) for i, p in enumerate(r)
            if p is not None and (i, j) not in walk}


def same_partition(a: np.ndarray, b: np.ndarray, ignore: set) -> list:
    """Cells (outside `ignore`) whose components differ between the two walk masks: a pair joined in one, split in
    the other. Empty when the two labellings agree."""
    la, _ = components(a)
    lb, _ = components(b)
    mask = a & b
    for x, y in ignore:
        mask[y, x] = False
    pairs: dict = {}
    back: dict = {}
    bad = []
    for y, x in np.argwhere(mask):
        ka, kb = int(la[y, x]), int(lb[y, x])
        if pairs.setdefault(ka, kb) != kb or back.setdefault(kb, ka) != ka:
            bad.append((int(x), int(y)))
    return bad


def sites(g: np.ndarray, meta: dict, doc: dict, data: dict) -> dict:
    ents, why = doc["entrances"], []
    trans = {(t["x"], t["y"]): t for t in doc["transitions"]}
    patches = {p["id"]: p for p in doc["patches"]}
    on = gates.with_patches(g, meta, True, False)
    walk = gates.walk(on)
    objs = [o for o in doc["objects"] if str(o.get("name", "")).startswith("cs")]
    cover = set().union(*(_cells_of(o) for o in objs)) if objs else set()
    blocked = walk.copy()
    cut = gates.with_patches(g, meta, True, True)              # CS-3: the canal cut (S10 on)
    cut_walk = gates.walk(cut)
    for x, y in cover:
        blocked[y, x] = cut_walk[y, x] = False
    start = through(blocked, ents, [tuple(ents["cornelia"])])
    by_ship = through(blocked, ents, [tuple(ents["cornelia"])] + ship_landfall(on, meta, blocked))
    ships, canals = ship_bands(data), canal_bands(data)
    by_canal = through(cut_walk, ents, [tuple(ents["cornelia"])] + ship_landfall(cut, meta, cut_walk))
    canoes, air_any = canoe_bands(data, QUEST_FILE), air_bands(data, QUEST_FILE)   # CS-4 walk + canoe (S14), CS-5 air (S17)
    by_canoe = through(canoe_cut(cut, cover), ents, [tuple(ents["cornelia"])] + ship_landfall(cut, meta, cut_walk))
    airs, by_air = air_reach(data, QUEST_FILE, through, cut, cover, ents)   # CS-6: from any grass landing (S17 on)
    doors = 0
    for s in data["sites"]:
        world = [d for d in s["doors"] if d["kind"] == "world"]
        if not world:
            continue
        el = _patched(on, patches[e["id"]]) if (e := next(iter(s.get("worldElements") or []), None)) else on
        joined = gates.walk(el)
        for cx, cy in cover:
            joined[cy, cx] = False
        reached, comps = 0, set()
        lab, _ = components(joined)
        for d in world:
            doors += 1
            c = ents.get(d["entrance"])
            if c is None:
                why.append(f"{s['id']}: no entrance {d['entrance']}")
                continue
            x, y = c
            if not walk[y, x]:
                why.append(f"{s['id']}: door {d['entrance']} at {(x, y)} is not walkable")
            if gates.owner(meta, x, y) != s["region"]:
                why.append(f"{s['id']}: door {d['entrance']} at {(x, y)} is {gates.owner(meta, x, y)}'s land")
            if not any(t["targetMap"] == d["target"] for (tx, ty), t in trans.items() if abs(tx - x) + abs(ty - y) <= 1):
                why.append(f"{s['id']}: no transition into {d['target']} beside {d['entrance']}")
            if (doc.get("spots") or {}).get(d.get("spot"), {}).get("at") != [x, y]:
                why.append(f"{s['id']}: spot {d.get('spot')} is not at its door {(x, y)}")
            b = s.get("band")
            if d.get("vehicle") == "airship":                  # CS-5: a landing within AIR_STEPS, the band's airship
                reached += air_door(why, s["id"], d, b, b in air_any, on, walk, doc.get("spots") or {}, (x, y))
            elif (by_air if b in airs else by_canoe if b in canoes else by_canal if b in canals else by_ship if b in ships else start)[y, x]:
                reached += 1
            elif not d.get("reachNeeds"):
                how = "by air" if b in airs else "by canoe" if b in canoes else "on foot or by ship" if b in ships else "on foot"
                why.append(f"{s['id']}: door {d['entrance']} is not reached {how} from Cornelia")
            comps.add(int(lab[y, x]))
        if not reached:
            why.append(f"{s['id']}: no door reached with its elements off")
        if len(comps) > 1:
            why.append(f"{s['id']}: its doors lie in {len(comps)} walking components with its elements on")
    split = same_partition(walk, blocked, cover | {tuple(ents[d["entrance"]]) for s in data["sites"]
                                                  for d in s["doors"] if d["kind"] == "world" and d["entrance"] in ents})
    canoe = gates.canoe(on)
    cblocked = canoe.copy()
    for x, y in cover:
        cblocked[y, x] = False
    split += same_partition(canoe, cblocked, cover)
    if split:
        why.append(f"the sites' doors and icons split a component at {split[:6]}")
    return {"ok": not why, "why": why, "note": f"{len(data['sites'])} sites, {doors} world doors, {len(objs)} icons; "
                                                 "no component split"}


def _ship(h: np.ndarray, meta: dict) -> np.ndarray:
    seeds = [(d["x"], d["y"]) for d in meta["docks"]] + [tuple(b) for r in meta.get("harbours") or () for b in r["berths"]]
    return flood(h == "o", seeds)


def sites_basins(g: np.ndarray, meta: dict, doc: dict, data: dict) -> dict:
    why, notes = [], []
    patches = {p["id"]: p for p in doc["patches"]}
    off = gates.with_patches(g, meta, True, False)
    for s in data["sites"]:
        for e in s.get("worldElements") or ():
            p = patches.get(e["id"])
            if p is None:
                why.append(f"{s['id']}: no patch {e['id']} on the world")
                continue
            on = _patched(off, p)
            pocket = {tuple(c) for c in e.get("pocket") or ()}
            cells = {tuple(c) for c in p["cells"]}
            a, b = _ship(off, meta), _ship(on, meta)
            want = {(int(x), int(y)) for y, x in np.argwhere(a)} - cells - pocket
            got = {(int(x), int(y)) for y, x in np.argwhere(b)}
            if want != got:
                why.append(f"{s['id']} {e['id']}: the ship's water changes beyond its cells and pocket "
                           f"({len(want - got)} lost, {len(got - want)} gained)")
            seeds = {(d["x"], d["y"]) for d in meta["docks"]}
            if pocket & seeds:
                why.append(f"{s['id']} {e['id']}: a dock in its pocket")
            _, n_off = components(gates.walk(off))
            _, n_on = components(gates.walk(on))
            if len(n_off) - len(n_on) > 1:
                why.append(f"{s['id']} {e['id']}: joins {len(n_off) - len(n_on) + 1} walking components (one join allowed)")
            st = gates.straits(on, meta)
            if not st["ok"]:
                why.append(f"{s['id']} {e['id']}: straits fail with it on: {st.get('why')}")
            notes.append(f"{e['id']} on: ship water -{len(cells)} cells, pocket {len(pocket)}, "
                         f"{len(n_off) - len(n_on)} walking join")
    return {"ok": not why, "why": why, "note": "; ".join(notes) or "no site patch"}
