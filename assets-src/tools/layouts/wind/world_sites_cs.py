"""The WIND region's Classic site doors on the world map (docs/CLASSIC_SITES_PLAN.md 7.1 WIND, 7.2; pass CS-7; the
self-approved design sheets ~/temp/ff-game/cs7/design/site_22.md .. site_27.md, under the user's 2026-12-10 ruling).
World cells throughout, pinned by hand on the composed ground as the other regions' are (CS-L38, CS-L56). `world.py`
adds the entrances and transitions after the compose, places the icons and look cells in its content step and adds
the spots (`LATE_SPOTS`) and the landings (`LATE_LANDINGS`). Site 24, the Star Vaults, is a town door under Lufenia's
observatory (`wind/lufenia_vaults.py`).

- Site 22, Cairnmoor: four barrow mouths (2x2 each) on the taiga moors east of Gaia, all in one walking component
  with Gaia's meadow, its landing and each other (M12: every mouth leads into the one hub `wnd-cairnmoor-b1`). Each
  door is its icon's bottom-left cell, the arrival south of it, a boulder west of the door.
- Site 23, the Windworks: the derelict sky-dock (3x3) on a new isle in the north sea north-west of Gaia (the user's
  ruling 2026-12-10: new land, an `IsleField` in `world_specs/wind.py`, `WINDWORKS`, at least 4 cells from the seam);
  its door the icon's bottom-middle cell, the arrival south of it; this module stamps the isle's south rows to grass
  (land cells only), where the airship lands (`wnd_s_windworks_airship`).
- Site 25, Castle Nocturne: the ruined moon castle (3x3) on a second new isle west of the sky-dock (`NOCTURNE`), its
  door bottom-middle, the arrival south, the meadow and landing (`wnd_s_nocturne_airship`) stamped the same way.
- Site 27, the Tusk Barrens: an arch of mammoth tusks (2x2) on the snow of Lufenia's mesa above the frozen lake, a
  short walk west of Lufenia's landing meadow; door bottom-left, arrival south, a boulder west of the door.
"""
from __future__ import annotations

CAIRNS = {1: (236, 15), 2: (244, 21), 3: (234, 26), 4: (226, 21)}     # the icons' top-left cells (N, E, S, W)
WORKS, NOCT, TUSK = (179, 7), (165, 12), (231, 68)
ENTRANCES = {**{f"wnd_cairn_{n}": (x, y + 2) for n, (x, y) in CAIRNS.items()},
             "wnd_windworks": (WORKS[0] + 1, WORKS[1] + 3), "wnd_nocturne": (NOCT[0] + 1, NOCT[1] + 3),
             "wnd_barrens": (TUSK[0], TUSK[1] + 2)}
HUB = {1: "from_n", 2: "from_e", 3: "from_s", 4: "from_w"}
TRANSITIONS = [
    *({"x": x, "y": y + 1, "targetMap": "wnd-cairnmoor-b1", "targetEntrance": HUB[n]} for n, (x, y) in CAIRNS.items()),
    {"x": WORKS[0] + 1, "y": WORKS[1] + 2, "targetMap": "wnd-windworks-1", "targetEntrance": "arrival"},
    {"x": NOCT[0] + 1, "y": NOCT[1] + 2, "targetMap": "wnd-nocturne-1f", "targetEntrance": "arrival"},
    {"x": TUSK[0], "y": TUSK[1] + 1, "targetMap": "wnd-tusk-barrens", "targetEntrance": "arrival"},
]
# the isles' meadows (land cells only; a stamp never makes land) and their landings
MEADOWS = {WORKS: [(x, 10) for x in range(176, 186)], NOCT: [(x, 15) for x in range(161, 171)]}
# the castle's crag: its top-right cell has no art (walkable under alpha collision) and no land beside it, so it is
# rock (no stranded walkable cell; the crag shows through the empty corner)
CRAG = {NOCT: [(NOCT[0] + 2, NOCT[1])]}
LATE_LANDINGS = {"wnd_s_windworks_airship": (181, 10), "wnd_s_nocturne_airship": (167, 15)}
LATE_SPOTS = {f"wnd_s_cairn_{n}": ENTRANCES[f"wnd_cairn_{n}"] for n in CAIRNS} | {
    "wnd_s_windworks": ENTRANCES["wnd_windworks"], "wnd_s_nocturne": ENTRANCES["wnd_nocturne"],
    "wnd_s_barrens": ENTRANCES["wnd_barrens"]}
MOUTH = {1: "n", 2: "e", 3: "s", 4: "w"}


def cs7(piece: str, w: int, h: int) -> list[list[str]]:
    """The parts grid of a CS-7 pack piece (gen/approved/town/cs7_sites)."""
    return [[f"cs7_{piece}_{r}_{c}" for c in range(w)] for r in range(h)]


ICONS = [
    *({"type": "deco", "name": f"cs22_cairn_{n}", "parts": cs7(f"cairn_mouth_{MOUTH[n]}", 2, 2), "x": x, "y": y,
       "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[0, 1]]} for n, (x, y) in CAIRNS.items()),
    {"type": "deco", "name": "cs23_windworks", "parts": cs7("windworks", 3, 3), "x": WORKS[0], "y": WORKS[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[1, 2]]},
    {"type": "deco", "name": "cs25_nocturne", "parts": cs7("nocturne", 3, 3), "x": NOCT[0], "y": NOCT[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[1, 2]]},
    {"type": "deco", "name": "cs27_tusk_gate", "parts": cs7("barrens_gate", 2, 2), "x": TUSK[0], "y": TUSK[1],
     "collide": "alpha", "alpha_min": 0.05, "walk_cells": [[0, 1]]},
]
# every door a doorway with one open side, its arrival (overworldLayout OW-2): a boulder west of each 2x2 door
OBJECTS = ICONS + [
    *({"type": "deco", "name": f"cs22_door_west_{n}", "parts": [["boulder"]], "x": x - 1, "y": y + 1,
       "collide": "alpha", "style": "snow"} for n, (x, y) in CAIRNS.items()),
    {"type": "deco", "name": "cs27_door_west", "parts": [["boulder"]], "x": TUSK[0] - 1, "y": TUSK[1] + 1,
     "collide": "alpha", "style": "snow"},
]
# the clues beside the doors (sites.yaml `clues`, lesson L5)
INSPECT = [
    {"x": CAIRNS[1][0] + 1, "y": CAIRNS[1][1] + 1, "text": [
        "A barrow mouth in the moor, its lintel cut with a ward sign. Four such mouths ring the old thane's mound.",
        "A shepherd's mark is scratched beside it: light both wards, then the capstone lifts."]},
    {"x": WORKS[0] + 2, "y": WORKS[1] + 2, "text": [
        "The Windworks: gantries and turbines bolted to the rock, a sky-dock no ship has used in an age.",
        "A brass plate by the door: TURBINE ON, BRIDGE SWINGS. MIND THE GAP."]},
    {"x": NOCT[0] + 2, "y": NOCT[1] + 2, "text": [
        "Castle Nocturne. Its windows face the moon and its door is shut against the sun.",
        "Over the arch: the moonlight must be led, mirror to mirror, before the moon doors open."]},
    {"x": TUSK[0] + 1, "y": TUSK[1] + 1, "text": [
        "An arch of two mammoth tusks. Beyond it the tundra runs down to a frozen lake.",
        "A trapper's sign hangs from it: THIN ICE where it is dark. Mind the herd."]},
]
GROUND = "tn.fs"                                  # an icon stands on walkable land


def entrances() -> dict[str, list[int]]:
    return {e: list(c) for e, c in ENTRANCES.items()}


def transitions() -> list[dict]:
    return [dict(t) for t in TRANSITIONS]


def stamp(g) -> list[str]:
    """(Idempotent: WIND's region content runs it before its zones, `content` again for the errors.) The isles' meadows (land cells only) and the ground under the isle icons and their doors."""
    errors = []
    for top, cells in MEADOWS.items():
        for x, y in cells:
            if g[y, x] != "o":
                g[y, x] = "."
        for x, y in CRAG.get(top, ()):
            g[y, x] = "m"
        for j in range(3):
            for i in range(3):
                if g[top[1] + j, top[0] + i] == "o":
                    errors.append(f"wind: the site icon at {top} has sea at {(top[0] + i, top[1] + j)}")
                elif (i, j) == (1, 2):
                    g[top[1] + j, top[0] + i] = "."
        # the isle's land the icon cuts off from its door turns to rock (no stranded walkable cell)
        icon = {(top[0] + i, top[1] + j) for j in range(3) for i in range(3)}
        seen, todo = set(), [(top[0] + 1, top[1] + 3)]
        while todo:
            c = todo.pop()
            if c in seen or c in icon or g[c[1], c[0]] in "om":
                continue
            seen.add(c)
            todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
        # only the isle's own land: a cut-off piece that reaches the window's edge is other land (the mainland east of
        # the sky-dock, CS-L140), left as it is
        x0, x1, y0, y1 = top[0] - 5, top[0] + 8, top[1] - 5, top[1] + 8
        done = set(seen) | icon
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x, y) in done or g[y, x] in "om":
                    continue
                piece, todo, edge = set(), [(x, y)], False
                while todo:
                    c = todo.pop()
                    if c in piece or c in done or g[c[1], c[0]] in "om":
                        continue
                    if not (x0 <= c[0] <= x1 and y0 <= c[1] <= y1):
                        edge = True
                        continue
                    piece.add(c)
                    edge |= c[0] in (x0, x1) or c[1] in (y0, y1)
                    todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
                done |= piece
                if not edge:
                    for cx, cy in piece:
                        g[cy, cx] = "m"
    return errors


def content(g) -> dict:
    """The doors' objects and look cells (after the isles' stamp); every door and arrival is checked walkable, each
    icon on walkable land, each landing on grass."""
    errors = stamp(g)
    errors += [f"site door {e} at {c} is {g[c[1], c[0]]!r}" for e, c in ENTRANCES.items() if g[c[1], c[0]] in "omWr≈"]
    errors += [f"site door at {(t['x'], t['y'])} is {g[t['y'], t['x']]!r}" for t in TRANSITIONS
               if g[t["y"], t["x"]] in "omWr≈"]
    errors += [f"landing {k} at {c} is {g[c[1], c[0]]!r}, not grass" for k, c in LATE_LANDINGS.items()
               if g[c[1], c[0]] != "."]
    for o in ICONS:
        errors += [f"the WIND site icon {o['name']} at {(o['x'] + i, o['y'] + j)} is on {g[o['y'] + j, o['x'] + i]!r}"
                   for j, row in enumerate(o["parts"]) for i, _ in enumerate(row)
                   if [i, j] not in o["walk_cells"] and g[o["y"] + j, o["x"] + i] not in GROUND
                   and (o["x"] + i, o["y"] + j) not in [c for cs in CRAG.values() for c in cs]]
    return {"objects": [dict(o) for o in OBJECTS], "inspect": [dict(i) for i in INSPECT], "errors": errors}


def patches() -> list[dict]:
    return []


def ambient() -> list[dict]:
    return []
