"""D-HW44 (bare copies): a key's BODY comes from the "bare" copy of its sheet, its GRIP from the rod copy.

A rod copy shows where the hand holds the weapon, but what it leaves at the fist once the rod is erased is whatever
the model drew round it: a guard above the hand, a pommel below, a face or chest never drawn behind the weapon. The
bare copy is the same sheet with every weapon removed, the hands closed fists in place and what the weapon hid drawn
in. A render row names it:

    bare: {file: user_art/<class>/hw/hw-<class>-<job>-bare.png, sha256: ..., keys: [DEFEND, READY_GAUGE, ...]}

(`key_scale: {KEY: f}` in the row sizes a bare figure drawn a little taller than the cell allows down by f.)
(`wide: [KEY, ...]` in the row, hand-set, or `wide: true` for every key of the copy: the figure of that key lies on
the search bound, or further than REACH off the rod figure (the berserker's leap key 2); it is searched WIDE, see `wide_key`.)
`bare` may be a list of such rows, one copy per group of keys (two renders of the same sheet, each better on some keys).
A copy that came back smaller with the drawing's shape is sized to the rod copy's canvas (nearest).

For each named key the figure is cut from the bare copy (the same boxes, the job's own scale: the rod copy's READY
still sets it, so no other key is re-sized) and takes the rod figure's place; the grip read from the rod copy is moved
by the shift that lays the rod figure on the bare one (`align`), so it does not matter where the model put the figure
in its box. The class's `palette` and `hand_colours` must be locked in the recipe: a body from another render then
changes its own key only. A key from a bare copy needs no `clean` row.

The check (`report`, kept in the sheet's `bare` table and logged): `shift` the whole-figure shift, `drift` how far the
fist region's own best shift is from it (the arm redrawn elsewhere), `gap` the distance from the moved grip to the
nearest hand-coloured px of the bare figure. `drift` or `gap` over LIMIT px is flagged (`flag: true`).
`bare_hand_colours: [[r, g, b], ...]` in the class's recipe, hand-set: tones the fist is drawn in that are not hand
colours (the plague doctor's glove shadow is the coat's shadow too). They count for `gap` only, never for a grip's fit:
set it when a FLAG's grip is seen to lie on the drawn fist (see `check_colours`).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

from gen import monster_sheet_cut as C

REACH = 8       # px either way the whole figure may sit off the rod figure's crop
WIDE = 48       # a shared-rod class (ruling 2026-12-21): the rod figure's crop holds the erased rod's own reach (a long
                # gun or a pole out past the body), so a shift found on REACH's bound is searched again this far
                # (an older class: the bare row's hand-set `wide`, see `wide_key`)
LOCAL = 4       # px either way the fist region is searched round the whole-figure shift
WIN = 8         # half the fist region's side
LIMIT = 2.0


def load(here: Path, r: dict, o: dict, lay: dict, size: tuple[int, int], rec: dict) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """(the bare copy's RGB at the rod copy's size, {key: its figure mask})."""
    from gen import hero_grip_float as GF
    if not rec.get("palette") or not (rec.get("hand_colours") or GF.no_hands(rec)):     # (a float class has no hand on a rod)
        raise SystemExit(f"{o['file']}: a `bare` copy needs the class's `palette` and `hand_colours` locked in the recipe")
    data = (here / o["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != o["sha256"]:
        raise SystemExit(f"{o['file']}: sha256 does not match the recipe")
    im = Image.open(here / o["file"])
    if im.size != size:
        off = max(abs(im.size[0] - size[0]), abs(im.size[1] - size[1]))
        same_shape = abs(im.size[0] / im.size[1] - size[0] / size[1]) < 0.005
        if off > 2 and not same_shape:
            raise SystemExit(f"{o['file']}: {im.size}, not the size or the shape of {r['file']} {size}")
        im = im.resize(size, Image.NEAREST)     # a canvas 1-2 px off, or a smaller copy of the same shape (nearest: no new colours)
    rgb = C.render_rgb(im)
    if lay.get("ignore"):     # the sheet's figures the job does not import read as background, as in the rod copy
        from gen import hero_grip_rod as GR
        rgb = rgb.copy()
        for x0, y0, x1, y1 in lay["ignore"]:
            rgb[y0:y1, x0:x1] = GR.KEY
    keys = [k for k in o["keys"]]
    missing = [k for k in keys if k not in lay["keys"]]
    if missing:
        raise SystemExit(f"{o['file']}: `bare` keys {missing} are not keys of the job {r['job']}")
    boxes = C.scaled_boxes(lay, size)
    masks, _rep = C.assign(C.figure_mask(rgb), boxes, list(lay["keys"]))     # the whole sheet, as the rod copy is read
    return rgb, {k: masks[k] for k in keys}


def _canvas(f: np.ndarray, h: int, w: int, pad: int) -> np.ndarray:
    a = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
    a[pad:pad + f.shape[0], pad:pad + f.shape[1]] = f
    return a


def _score(a: np.ndarray, b: np.ndarray) -> float:
    oa, ob = a[..., 3] > 0, b[..., 3] > 0
    both = oa & ob
    same = both & (a[..., :3] == b[..., :3]).all(-1)
    return float(same.sum()) + 0.3 * float((both & ~same).sum()) - 0.5 * float((oa ^ ob).sum())


def align(rod: np.ndarray, bare: np.ndarray, at=None, base=(0, 0), reach: int = REACH) -> tuple[int, int]:
    """(sx, sy): the rod figure's px (x, y) is the bare figure's (x + sx, y + sy). With `at` only the WIN region round
    that rod px is scored, searched `reach` round `base`. Ties go to the smallest shift from `base`."""
    h, w = max(rod.shape[0], bare.shape[0]), max(rod.shape[1], bare.shape[1])
    pad = reach + max(abs(base[0]), abs(base[1])) + WIN + 1
    a, b = _canvas(rod, h, w, pad), _canvas(bare, h, w, pad)
    if at is not None:
        cx, cy = int(round(at[0])) + pad, int(round(at[1])) + pad
        y0, y1 = max(pad, cy - WIN), min(a.shape[0] - pad, cy + WIN + 1)
        x0, x1 = max(pad, cx - WIN), min(a.shape[1] - pad, cx + WIN + 1)
    else:
        y0, y1, x0, x1 = pad, a.shape[0] - pad, pad, a.shape[1] - pad
    best = None
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            sx, sy = base[0] + dx, base[1] + dy
            s = _score(a[y0:y1, x0:x1], b[y0 + sy:y1 + sy, x0 + sx:x1 + sx])
            key = (-s, dx * dx + dy * dy)
            if best is None or key < best[0]:
                best = (key, (sx, sy))
    return best[1]


def wide_key(rec: dict, o: dict, key: str) -> bool:
    """Whether key `key` of the bare copy row `o` is searched WIDE: every key of a shared-rod class, and the keys a
    row names by hand (`bare.wide: [KEY, ...]`, or `true` for the whole copy: an older class's figure drawn on
    REACH's bound, RA-I-110)."""
    w = o.get("wide")
    return bool(rec.get("shared_rod")) or w is True or key in (w or ())


def check_colours(rec: dict) -> list:
    """The colours `swap` measures `gap` to: the class's hand colours and its hand-set `bare_hand_colours` (tones
    the fist shares with the clothes, so the hand fitter must not take them)."""
    return list(rec.get("hand_colours") or []) + list(rec.get("bare_hand_colours") or [])


def swap(cls: str, name: str, figs: dict, bare: np.ndarray, grips: dict, hand_cols, log: list[str],
         wide: bool = False) -> dict:
    """figs[name] becomes the bare figure, grips[name] moves with it; the check row. `wide`: see WIDE."""
    rod = figs[name]
    sx, sy = align(rod, bare)
    if wide and max(abs(sx), abs(sy)) >= REACH:
        sx, sy = align(rod, bare, reach=WIDE)
    row = {"shift": [sx, sy], "height": [int((rod[..., 3] > 0).any(1).sum()), int((bare[..., 3] > 0).any(1).sum())]}
    g = grips.get(name)
    gg = g.get("drop") if g and "drop" in g else g
    if gg and "at" in gg:
        lx, ly = align(rod, bare, at=gg["at"], base=(sx, sy), reach=LOCAL)
        drift = float(np.hypot(lx - sx, ly - sy))
        at = [round(gg["at"][0] + sx, 2), round(gg["at"][1] + sy, 2)]
        gg["at"] = at
        if g is gg and "second" in g:
            g["second"] = [round(g["second"][0] + sx, 2), round(g["second"][1] + sy, 2)]
        op = bare[..., 3] > 0
        hand = op & np.isin(bare[..., :3].astype(np.int64) @ np.array([65536, 256, 1]),
                            [c[0] * 65536 + c[1] * 256 + c[2] for c in hand_cols])
        ys, xs = np.nonzero(hand)
        gap = float(np.sqrt(((xs - at[0]) ** 2 + (ys - at[1]) ** 2).min())) if len(xs) else 99.0
        row.update({"drift": round(drift, 2), "gap": round(gap, 2), "at": at})
        if "drop" not in g and not g.get("float") and (drift > LIMIT or gap > LIMIT):   # (a floating rod: no fist to be at)
            row["flag"] = True
    figs[name] = bare
    log.append(f"{cls}/{name}: body from the bare copy (D-HW44); the rod figure lies on it at {sx:+d}, {sy:+d}"
               + (f"; fist region drift {row['drift']} px, grip to hand {row['gap']} px" if "gap" in row else "")
               + ("; FLAG: the fist is not where the rod copy's grip is" if row.get("flag") else ""))
    return row
