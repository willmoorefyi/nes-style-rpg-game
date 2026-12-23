"""Pass RA, RA3 (docs/REMIX_ATTACK_PLAN.md 5.2 `place: dual`, 6): the second rod of a dual class's renders (the
barbarian line: a weapon in each hand). The recipe form is hero_hw_newclass.py; the engine reads the result as the
atlas grip's `off: {x, y, angle, a, z}` (src/scenes/battle/weapon/gripPlacement.ts `OffGrip`).

A rod drawing of such a class holds two rods a figure: the first green with a cyan tip (the main hand: read as every
rod is), the second in the card's own colours (`second_rod`: yellow with a blue tip), on the keys the recipe row's
`second_rod.keys` names. The two are read apart:

- `swap`: the render with the two rods' colours exchanged (a px near the second rod's shaft / tip colour takes the
  first rod's, and the reverse), so the second rod reads as a first rod does, with the same reader.
- `split`: (the render with the second rod erased, the swapped render with the first rod erased). An erased rod px
  with figure on both sides takes the figure's colour (hero_grip_rod.erase: where one rod crosses the other, the
  other rod's own colour, so a crossed rod reads whole), any other the key colour.
- `read`: the second rod's grip on one key, off the second image: its fist (or, on a `drop` key, the butt of the rod
  lying on the ground: the engine places an off-hand weapon by its grip point), its angle and its layer.
- `settle`: once the keys are placed, each off grip is put where its main grip went (the same body, the same shift).
- `through`: a bridge's or a breathing frame's off grip, carried as its main grip is (hero_drawn).
- `entry`: the atlas grip's `off` field. The off hand's fist patch over a front off weapon: hero_hw_dual_over.py.
"""
from __future__ import annotations

import math

import numpy as np

NEAR = 120.0      # RGB distance from a rod colour that is still that rod's (the card keeps the outfit farther off)
EDGE = 3          # render px round a rod px its edge blends are looked for
EDGE_OFF = 48.0   # RGB distance from the rod-to-key line a px counts as an edge blend


def _rgb(hexc: str) -> np.ndarray:
    h = hexc.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def swap(raw: np.ndarray, sr: dict) -> np.ndarray:
    """The render with the first rod's colours and the second rod's exchanged (an involution on the four pure colours)."""
    from gen import hero_grip_rod as GR
    c = raw.astype(np.float32)
    cols = [GR.GREEN, GR.CYAN, _rgb(sr["shaft"]), _rgb(sr["tip"])]
    to = [cols[2], cols[3], cols[0], cols[1]]
    d = np.stack([np.sqrt(((c - col) ** 2).sum(-1)) for col in cols])
    near = float(sr.get("near", NEAR))       # RA5: a hand-set `near` on a row whose outfit comes within NEAR of a rod colour
    i = d.argmin(0)
    out = c.copy()
    for n in range(4):
        m = (i == n) & (d[n] <= near)
        out[m] = c[m] + (to[n] - cols[n])       # the px keeps its own shade off the rod colour (an antialias blend)
    # a rod over the background is edged by blends of its colour and the key colour (yellow and magenta: salmon), far
    # from every rod colour: within EDGE px of a rod px, a px on a rod-to-key line takes the other rod's blend, so
    # that the reader's edge rule (hero_hw._marker_all) sees the second rod's edge as it sees the first's
    pure = d.min(0) <= near
    ring = GR._grow(pure, EDGE) & ~pure
    key = np.array(GR.KEY, np.float32)
    ys, xs = np.nonzero(ring)
    if len(ys):
        px = c[ys, xs]
        best, val = np.full(len(ys), EDGE_OFF, np.float32), px.copy()
        for n in range(4):
            ax = key - cols[n]
            t = np.clip(((px - cols[n]) * ax).sum(-1) / float((ax * ax).sum()), 0.0, 1.0)[:, None]
            dist = np.sqrt(((px - (cols[n] + t * ax)) ** 2).sum(-1))
            hit = dist < best
            best[hit] = dist[hit]
            val[hit] = (to[n] + t * (key - to[n]))[hit]
        out[ys, xs] = val
    return np.clip(out, 0, 255).astype(np.uint8)


def split(raw: np.ndarray, sr: dict, k: float) -> tuple[np.ndarray, np.ndarray]:
    """(the first rod's render: the second rod erased; the second rod's render: colours swapped, the first erased)."""
    from gen import hero_grip_rod as GR
    from gen import hero_hw as HW
    from gen import monster_sheet_cut as C
    sw = swap(raw, sr)
    fg = C.figure_mask(raw)
    main, _f = GR.erase(raw, fg, HW._marker_all(sw, fg, "rod"), k)
    off, _f = GR.erase(sw, fg, HW._marker_all(raw, fg, "rod"), k)
    return main, off


def read(off: np.ndarray, box, own: np.ndarray, kind: str, k: float, name: str, log: list[str],
         tip: float | None = None, known=None) -> dict | None:
    """The second rod's grip on one key, render px: {x, y, angle, over_len, behind, drop}; None with a log line when
    the key shows no second rod that can be read. `known`: the recipe's hand-set `grips.<key>.off_known`, a render
    px point the off fist is by (a rod whose tip end lies on the figure was read with the fist at that end)."""
    from gen import hero_grip as G
    from gen import hero_grip_rod as GR
    from gen import monster_sheet_cut as C
    try:
        g = GR.find(off, C.figure_mask(off), box, "drop" if kind == "drop" else "front", k, f"{name} (second rod)",
                    None, own=own, known=known, hidden=True, tip=tip)
    except G.GripError as e:
        log.append(f"{name}: the second rod is not read ({e}): no off-hand grip on this key")
        return None
    log += g["log"]
    if g["drop"]:
        d = g["drop"]
        a = math.radians(d["angle"])     # hero_grip angles: 0 left, 90 up; the butt is half a length behind the middle
        half = d["length"] * k / 2.0
        return {"x": d["x"] + math.cos(a) * half, "y": d["y"] + math.sin(a) * half, "angle": d["angle"],
                "over_len": 0.0, "behind": 0.0, "drop": True}
    if not g["grips"]:
        log.append(f"{name}: the second rod shows no fist: no off-hand grip on this key")
        return None
    q = g["grips"][0]
    return {"x": q["x"], "y": q["y"], "angle": q["angle"], "over_len": g.get("over_len"),
            "behind": g.get("behind", 0.0), "drop": False}


def settle(grips: dict, rel: dict[str, dict], log: list[str], cls: str, zs: dict | None = None) -> None:
    """`rel[name] = {d: (dx, dy) from the main grip's point as read, angle, z}`: each key's `off` grip, at its main
    grip's placed point plus that offset. `zs` (RA5): the recipe's hand-set `grips.<key>.off_z`, the off grip's layer."""
    for n, o in rel.items():
        if n in (zs or {}):
            log.append(f"{cls}/{n}: off grip read as held {o['z']}; the recipe's `off_z` says {zs[n]}")
            o = {**o, "z": zs[n]}
        g = grips.get(n)
        if not g:
            continue
        at = (g.get("drop") or g)["at"]
        g["off"] = {"at": [round(float(at[0] + o["d"][0]), 2), round(float(at[1] + o["d"][1]), 2)],
                    "angle": round(float(o["angle"]), 2),
                    "z": o["z"]}
        log.append(f"{cls}/{n}: off-hand grip {g['off']['at']} at {g['off']['angle']} deg, held {o['z']}")


def through(out: dict, g: dict, gb: dict | None, carry, u: float) -> None:
    """hero_drawn._grip_through for the off grip: `carry(point)` is the frame's warp of a source point."""
    if "off" not in g:
        return
    if gb is not None and "off" not in gb:
        out.pop("off", None)     # RA5: a bridge into a key that holds no second weapon (the sky captain's CAST, its
        return                   # one-rod moves): the off weapon is already put away, as on that key
    o = dict(g["off"])
    o["at"] = carry(o["at"]) or o["at"]
    if gb and "off" in gb:
        d = ((gb["off"]["angle"] - o["angle"] + 180.0) % 360.0) - 180.0
        o["angle"] = round((o["angle"] + d * u) % 360.0, 2)
    out["off"] = o


def entry(g: dict) -> dict | None:
    """The atlas grip's `off` field ({x, y, angle, a, z}), or None."""
    from gen.hero_hw_atlas import angle_index
    o = g.get("off")
    return {"x": o["at"][0], "y": o["at"][1], "angle": o["angle"], "a": angle_index(o["angle"]), "z": o["z"]} if o else None


def row_field(lay: dict) -> dict:
    """The recipe row's `second_rod` ({shaft, tip, keys}) from a pack's layout: its colours and the keys whose
    figure holds a second rod."""
    nc = lay.get("newclass") or {}
    sr, figs = nc.get("second_rod"), nc.get("figures") or {}
    keys = [x for x in lay["keys"] if (figs.get(x) or {}).get("rod2")]
    return {"second_rod": {"shaft": sr["shaft"], "tip": sr["tip"], "keys": keys}} if sr and keys else {}


def selftest() -> list[str]:
    from gen import hero_grip_rod as GR
    bad = []
    sr = {"shaft": "#FFFF00", "tip": "#0000FF"}
    raw = np.full((120, 160, 3), (255, 0, 255), np.uint8)
    raw[40:100, 60:100] = (150, 100, 80)                       # the figure
    raw[70:78, 60:68] = (240, 190, 140)                        # a fist at its left edge, one at its right
    raw[50:58, 92:100] = (240, 190, 140)
    raw[72:76, 10:60] = (0, 255, 0)                            # the first rod: level, pointing left, its tip cyan
    raw[72:76, 10:18] = (0, 255, 255)
    raw[52:56, 100:150] = (250, 250, 20)                       # the second rod: level, pointing right, its tip blue
    raw[52:56, 142:150] = (10, 10, 250)
    pure = raw.copy()
    pure[52:56, 100:150] = (255, 255, 0)
    pure[52:56, 142:150] = (0, 0, 255)
    if not (swap(swap(pure, sr), sr) == pure).all():
        bad.append("swap: not an involution on a render of pure rod colours")
    main, off = split(raw, sr, 4.0)
    g1, c1 = GR.masks(main)
    g2, c2 = GR.masks(off)
    if g1[52:56, 100:150].any() or not g1[72:76, 20:58].all() or not c1[72:76, 10:18].all():
        bad.append("split: the first image keeps the first rod and loses the second")
    if g2[72:76, 10:60].any() or not g2[52:56, 102:140].all() or not c2[52:56, 142:150].all():
        bad.append("split: the second image shows the second rod as a first rod, the first gone")
    if (main[45, 70] != raw[45, 70]).any() or (off[45, 70] != raw[45, 70]).any():
        bad.append("split: a figure px far from both rods' colours is untouched")
    edged = raw.copy()
    edged[51, 110:140] = edged[56, 110:140] = (255, 128, 128)  # the second rod's edge: yellow blended into the key
    from gen import hero_hw as HW
    from gen import monster_sheet_cut as C
    sw = swap(edged, sr)
    if not HW._marker_all(sw, C.figure_mask(edged), "rod")[51, 112:138].all():
        bad.append("swap: the second rod's edge blends are not read as the rod's edge")
    if (sw[45, 70] != edged[45, 70]).any():
        bad.append("swap: a figure px away from the rods changed")
    warm = raw.copy()
    warm[45, 70] = (255, 200, 60)              # an outfit px within NEAR of the yellow rod: a row's `near` keeps it
    if (swap(warm, sr)[45, 70] == warm[45, 70]).all() or (swap(warm, {**sr, "near": 60.0})[45, 70] != warm[45, 70]).any():
        bad.append("swap: a row's `near` narrows the colours taken as a rod's")
    lay = {"keys": ["A", "B", "C"], "newclass": {"second_rod": {"shaft": "#FFFF00", "tip": "#0000FF", "names": ["y", "b"]},
                                                  "figures": {"A": {"rod2": "sword"}, "B": {"rod2": None}, "C": {}}}}
    if row_field(lay) != {"second_rod": {"shaft": "#FFFF00", "tip": "#0000FF", "keys": ["A"]}}:
        bad.append(f"row_field: {row_field(lay)}")
    if row_field({"keys": ["A"], "newclass": {"figures": {"A": {"rod": "sword"}}}}) != {}:
        bad.append("row_field: a pack with no second rod gives no field")
    grips = {"ready": {"at": [20.0, 40.0], "angle": 45.0, "z": "back"}, "down": {"drop": {"at": [30.0, 70.0], "angle": 5.0}}}
    settle(grips, {"ready": {"d": (30.0, 2.0), "angle": 200.0, "z": "front"},
                   "down": {"d": (-4.0, 3.0), "angle": 185.0, "z": "front"}}, [], "x", {"down": "back"})
    if grips["ready"].get("off") != {"at": [50.0, 42.0], "angle": 200.0, "z": "front"} or grips["down"]["off"]["z"] != "back" \
            or grips["down"].get("off", {}).get("at") != [26.0, 73.0]:
        bad.append(f"settle: the off grip follows its main grip's placed point ({grips})")
    e = entry(grips["ready"])
    if not e or (e["x"], e["y"], e["z"]) != (50.0, 42.0, "front") or "a" not in e or entry({"at": [1, 1]}) is not None:
        bad.append(f"entry: {e}")
    gone = {"at": [1.0, 1.0], "off": {"at": [2.0, 2.0]}}
    through(gone, grips["ready"], {"at": [9.0, 9.0], "angle": 10.0}, lambda p: p, 0.5)     # the next key holds no second weapon
    if "off" in gone:
        bad.append(f"through: a bridge into a key with no off grip keeps one ({gone})")
    out: dict = {}
    through(out, grips["ready"], {"off": {"angle": 220.0}}, lambda p: [p[0] + 1.0, p[1]], 0.5)
    if out.get("off") != {"at": [51.0, 42.0], "angle": 210.0, "z": "front"}:
        bad.append(f"through: the off grip is carried and turned half way ({out})")
    return bad


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    fails = selftest()
    print("\n".join(fails) if fails else "hero_hw_dual selftest: OK")
    sys.exit(1 if fails else 0)
