"""Pass CS (docs/CLASSIC_SITES_PLAN.md D-CS8, 6): the site encounter tables. `band_pool(stages)` reads the compiled
maps' tables of the stages a band spans (their `maps` globs and their `zones` on the world map), so a site's rows are
drawn from what its band already fights; `table(rows)` writes classic-style five-row tables with the weights 3, 2, 2, 2, 1.
An enemy outside the pool is a `tableExceptions` entry in sites.yaml with its reason (tests/data/siteTables.test.ts).

Decision CS-L3 (the plan's implementation log): the pool of a band also holds the stages before it (a site may field
the weaker kin of its band) and the world map's default table (act 1's fields, the Cornelia domain)."""
from __future__ import annotations

import fnmatch
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
WEIGHTS = (3, 2, 2, 2, 1)


def group(*ids_counts) -> list[dict]:
    return [{"id": i, "min": lo, "max": hi} for i, lo, hi in ids_counts]


def table(rows: list[list[tuple[str, int, int]]]) -> list[dict]:
    """Five formations (each a list of (enemy, min, max)) with the weights 3, 2, 2, 2, 1."""
    assert len(rows) == len(WEIGHTS), "a site table has five rows"
    return [{"groups": group(*r), "weight": w} for r, w in zip(rows, WEIGHTS)]


@lru_cache(maxsize=None)
def _compiled(map_id: str) -> dict | None:
    p = ROOT / "assets" / "maps" / "ai" / f"{map_id}.yaml"
    return yaml.safe_load(p.read_text()) if p.exists() else None


def _enemies(entries) -> set[str]:
    out = set()
    for e in entries or ():
        out |= {g["id"] for g in e.get("groups") or ()} | set(e.get("enemies") or ())
    return out


@lru_cache(maxsize=None)
def _quest() -> dict:
    return yaml.safe_load((ROOT / "assets" / "data" / "quest.yaml").read_text())


def band_pool(stages: tuple[str, ...]) -> set[str]:
    """Every enemy the band's stages (and the stages before them) fight: their maps' tables and their world zones."""
    order = [s["id"] for s in _quest()["stages"]]
    last = max(order.index(s) for s in stages)
    want = {s for s in order[:last + 1]} | set(stages)
    ids = [p.stem for p in (ROOT / "assets" / "maps" / "ai").glob("*.yaml") if p.stem != "index"]
    world = _compiled("overworld") or {}
    zones = {z["id"]: z for z in world.get("encounterZones") or ()}
    out = _enemies(world.get("encounters"))
    for s in _quest()["stages"]:
        if s["id"] not in want:
            continue
        for g in s.get("maps") or ():
            for mid in ids:
                if fnmatch.fnmatchcase(mid, g):
                    out |= _enemies((_compiled(mid) or {}).get("encounters"))
        for z in s.get("zones") or ():
            mid, _, zid = z.partition(":")
            if mid == "overworld" and zid in zones:
                out |= _enemies(zones[zid].get("encounters"))
    return out
