"""The `sites` line's airship reach (docs/CLASSIC_SITES_PLAN.md 7.2, 9.6; joined at int-cs56).

CS-5: ORDEAL's Stormspire (a sea stack in the north sea), Roc's Eyrie (on the arc's spine) and the hermit's hut are
airship-only doors: a world door with `vehicle: airship` in `sites.yaml` is reached when one of its band's stages owns
the airship (`air_bands`) and a landing spot (kind `landing`, on grass) lies within AIR_STEPS steps on foot of the
door's entrance (`air_door`).

CS-6 (CS-L100): WATER's sites lie on the north-west continent, reached only by air (S17 on); the hike rule keeps every
landing there 25 steps or more from its sites, so the party sets down on open grass and walks (and paddles) in. A
band whose first stage owns the airship (`air_bands(..., first_only=True)`) reaches its doors on foot and by canoe
from any grass cell (the airship lands on grass only, `fieldRulesVehicles.canLand`; `air_reach`)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

AIR_STEPS = 12


def air_bands(data: dict, quest_file: Path, quest: dict | None = None, first_only: bool = False) -> set[str]:
    """The bands one of whose stages (with `first_only`, whose first stage) has the airship among its own or its
    ancestors' vehicle grants."""
    quest = quest or yaml.safe_load(quest_file.read_text())
    st = {s["id"]: s for s in quest["stages"]}
    out = set()
    for b, rec in (data.get("bands") or {}).items():
        seen, todo = set(), list(rec["stages"][:1] if first_only else rec["stages"])
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += list(st[i].get("after") or ())
        if any("airship" in (st[a]["grants"].get("vehicles") or ()) for a in seen):
            out.add(b)
    return out


def landing_steps(g: np.ndarray, walk: np.ndarray, spots: dict, start: tuple[int, int]) -> int | None:
    """Steps on foot from `start` to the nearest grass landing spot (None when none is within AIR_STEPS)."""
    want = {tuple(s["at"]) for s in spots.values() if s.get("kind") == "landing" and g[s["at"][1], s["at"][0]] == "."}
    seen, frontier = {start}, [start]
    for d in range(AIR_STEPS + 1):
        if any(c in want for c in frontier):
            return d
        nxt = []
        for x, y in frontier:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in seen and 0 <= ny < walk.shape[0] and 0 <= nx < walk.shape[1] and walk[ny, nx]:
                    seen.add((nx, ny))
                    nxt.append((nx, ny))
        frontier = nxt
    return None


def air_door(why: list, site: str, door: dict, band: str, owns: bool, g: np.ndarray, walk: np.ndarray, spots: dict,
             at: tuple[int, int]) -> int:
    """CS-5: 1 when a `vehicle: airship` door is reached (its band owns the airship and a grass landing is near), else
    0 with the reason appended to `why`."""
    if owns and landing_steps(g, walk, spots, at) is not None:
        return 1
    why.append(f"{site}: door {door['entrance']} has no grass landing within {AIR_STEPS} steps"
               + ("" if owns else f" (band {band} has no airship)"))
    return 0


def landings(h: np.ndarray, reach: np.ndarray) -> list[tuple[int, int]]:
    """Every grass cell of the ground the walk + canoe mask holds (where the airship may set down)."""
    return [(int(x), int(y)) for y, x in np.argwhere((h == ".") & reach)]


def air_reach(data: dict, quest_file: Path, through, cut: np.ndarray, cover, ents: dict) -> tuple[set[str], np.ndarray]:
    """CS-6: the first-stage airship bands and the cells they reach: on foot and by canoe on the canal-cut ground from
    Cornelia and from every grass cell (`through`: gates_sites' walk through the PASSES maps)."""
    from worldgen.gates_sites_canoe import canoe_cut  # noqa: PLC0415
    walk = canoe_cut(cut, cover)
    return air_bands(data, quest_file, first_only=True), through(walk, ents, [tuple(ents["cornelia"])] + landings(cut, walk))
