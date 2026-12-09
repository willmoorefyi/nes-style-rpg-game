"""Pass MSR (docs/MONSTER_REGEN_PLAN.md 3.3): the parent sheet, the native scale, the cell placement and the G-A
palette mapping of gen/monster_sheet.py.

- The parent: the approved sheet the render redraws (its archive approved/_retired/<recipe parent>/ once retired,
  else the live approved/<id>/), loaded as monster_anim.load_entries loads it (grid sheet or per-pose boss cells,
  padded to one cell): its keys, cell, feet row, floating flag and size.
- The scale: k render px per native px, the guide's scale by default; the new idle's native height is held within
  +-10 % of the parent idle's (match_height), every other key takes the idle's k (a part-B render: its own idle,
  the prefilled copy of A's, sets its k so the two parts share one scale).
- The placement: monster_user.place's rule (every key's foot anchor at the idle's x, the feet on the feet row, the
  cell widened to span + 4 px, even, the idle centred) with two MSR additions: the cell is never narrower than the
  parent's and grows taller (the feet row moving down with it) when a key would reach the top border; a floater keeps
  its drawn hover offsets (EF-H B: the idle on the parent idle's lowest row, the other keys at their drawn gap
  difference, the kneel on the idle's row).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

MATCH = 0.10                     # the new idle within +-10 % of the parent idle's opaque height
ANCHOR_ROWS = 6
MAP_ERR = 20.0                   # G-A: a px further than this (CIELAB, lightness at half weight: MSR L3) from every approved colour cannot map
MAP_SHARE = 0.05                 # ... when more than this share of the key's interior px is that far


def parent_dir(gen: Path, sid: str, rec: dict) -> Path:
    """The parent sheet's folder: the recipe's retired archive when it exists, else the live approved folder (which
    must not be this pass's own sheet: after approve the parent lives only in its archive)."""
    rid = rec.get("parent")
    if rid and (gen / "approved" / "_retired" / rid).is_dir():
        return gen / "approved" / "_retired" / rid
    live = gen / "approved" / sid
    if rec.get("mode", "redraw") == "redraw" and any(
            json.loads(p.read_text()).get("tool") == TOOL for p in live.glob("monster_*.json")):
        raise SystemExit(f"{sid}: the parent archive approved/_retired/{rid} is missing (the live sheet is the MSR one)")
    return live


TOOL = "assets-src/gen/monster_sheet.py"


def parent(gen: Path, sid: str, rec: dict) -> dict:
    """{keys: {pose: RGBA array}, cell: (w, h), foot, floating, size, dir} of the parent sheet."""
    from gen import monster_anim as MA
    d = parent_dir(gen, sid, rec)
    keys, meta = {}, None
    for mp in sorted(d.glob("monster_*.json")):
        meta = json.loads(mp.read_text())
        sheet = Image.open(mp.with_suffix(".png")).convert("RGBA")
        cw, ch = meta["grid"]
        for i, p in enumerate(meta["poses"]):
            f = sheet.crop((i * cw, 0, (i + 1) * cw, ch))
            keys[p] = f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if i in meta.get("flip_frames", []) else f
    if meta is None:
        metas = {}
        for p in ("idle", "attack", "hurt", "cast", "attack_raise"):
            jp = d / f"boss_{p}.json"
            if jp.is_file():
                metas[p] = json.loads(jp.read_text())
                f = Image.open(jp.with_suffix(".png")).convert("RGBA")
                keys[p] = f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if 0 in metas[p].get("flip_frames", []) else f
        if "idle" not in metas:
            raise SystemExit(f"{sid}: no parent sheet in {d}")
        keys, meta = MA.pad_keyframes(keys, {**metas["idle"], "poses": list(keys)})
    if (d / "kneel.png").is_file():
        k = Image.open(d / "kneel.png").convert("RGBA")
        if k.size == keys["idle"].size:
            keys["kneel"] = k
    arrs = {p: np.asarray(v).copy() for p, v in keys.items()}
    return {"keys": arrs, "cell": tuple(keys["idle"].size), "foot": int(meta["bottom_row"]), "dir": str(d),
            "floating": bool(meta.get("floating")), "size": meta.get("size", rec.get("size", "large"))}


def opaque_height(a: np.ndarray) -> int:
    ys = np.nonzero((a[..., 3] > 0).any(1))[0]
    return int(ys.max() - ys.min() + 1)


def scale(h_render: int, guide_k: float, h_parent: int) -> tuple[float, str]:
    """(k, why): the guide's k when it puts the idle within MATCH of the parent idle's height, else the k that puts
    it on the nearer bound."""
    n = h_render / guide_k
    lo, hi = h_parent * (1 - MATCH), h_parent * (1 + MATCH)
    if lo <= n <= hi:
        return float(guide_k), "guide scale (idle within 10 % of the parent's)"
    want = lo if n < lo else hi
    return float(h_render / want), f"match_height (idle {n:.1f} px at the guide scale, parent {h_parent})"


def foot_anchor(a: np.ndarray) -> float:
    ys, xs = np.nonzero(a[..., 3] > 0)
    sel = ys > ys.max() - ANCHOR_ROWS
    return float(xs[sel].mean())


def _box(a: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(a[..., 3] > 0)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def place(figs: list[np.ndarray], names: list[str], cell: tuple[int, int], foot: int,
          modes: dict | None = None, rows: list[int] | None = None) -> tuple[list[np.ndarray], dict]:
    """Every key in one cell (idle first): anchors at the idle's x, lowest rows on `foot` (or `rows`, a floater's),
    the cell max(parent width, span + 4), even, the idle centred, clamped 2 px from the sides; taller (feet row down)
    when a key would reach row 0."""
    from gen import monster_user_frame as UF
    anchors = UF.anchors(figs, foot_anchor, dict(zip(names, [None] * len(names)), **(modes or {})))
    shift = [-int(round(x)) for x in anchors]
    boxes = [_box(f) for f in figs]
    lo_x = min(b[0] + s for b, s in zip(boxes, shift))
    hi_x = max(b[2] + s for b, s in zip(boxes, shift))
    cw = max(cell[0], hi_x - lo_x + 1 + 4)
    cw += cw % 2
    ix0, ix1 = boxes[0][0] + shift[0], boxes[0][2] + shift[0]
    dx = cw // 2 - (ix0 + ix1 + 1) // 2
    if lo_x + dx < 2 or hi_x + dx > cw - 3:
        dx = 2 - lo_x if lo_x + dx < 2 else cw - 3 - hi_x
    rows = [r if r <= cell[1] - 2 else foot for r in rows] if rows else [foot] * len(figs)   # a floater key below the cell lands on the ground
    grow = max(0, max(2 - (r - (b[3] - b[1])) for b, r in zip(boxes, rows)))
    ch, foot2 = cell[1] + grow, foot + grow
    rows = [r + grow for r in rows]
    out, offs = [], []
    for f, (x0, y0, x1, y1), s, r in zip(figs, boxes, shift, rows):
        a = np.zeros((ch, cw, 4), np.uint8)
        tx, ty = s + dx, r - y1
        if x0 + tx < 1 or x1 + tx > cw - 2 or y0 + ty < 1 or y1 + ty > ch - 2:
            raise SystemExit(f"msr sheet: a key does not fit the {cw}x{ch} cell clear of its border ({(x0 + tx, y0 + ty, x1 + tx, y1 + ty)}, row {r})")
        a[ty + y0:ty + y1 + 1, tx + x0:tx + x1 + 1] = f[y0:y1 + 1, x0:x1 + 1]
        out.append(a)
        offs.append((tx, ty))
    return out, {"cw": cw, "ch": ch, "foot": foot2, "grown": grow, "offsets": offs,
                 "anchors": [round(x, 2) for x in anchors], "anchor_x": round(anchors[0] + shift[0] + dx, 2)}


SLIDE_MAX = 32


def place_into(figs: list[np.ndarray], cell: tuple[int, int], anchor_x: float, rows: list[int]) -> list[np.ndarray]:
    """G-A: each new key in the approved cell, its foot anchor at the approved idle's, its lowest row on `rows`."""
    out = []
    for f, r in zip(figs, rows):
        x0, y0, x1, y1 = _box(f)
        tx, ty = int(round(anchor_x - foot_anchor(f))), r - y1
        # MSR L9: a wide new key (a lunge, a breath) that fits the cell's width but overhangs a side moves in by at
        # most SLIDE_MAX px, off its foot anchor
        over = max(0, 1 - (x0 + tx)) - max(0, x1 + tx - (cell[0] - 2))
        if over and abs(over) <= SLIDE_MAX and x1 - x0 <= cell[0] - 4:
            tx += over
        if x0 + tx < 1 or x1 + tx > cell[0] - 2 or y0 + ty < 1:
            raise SystemExit(f"msr sheet: a new key does not fit the approved {cell[0]}x{cell[1]} cell"
                             f" (key {len(out)}: x {x0 + tx}..{x1 + tx}, top {y0 + ty})")
        a = np.zeros((cell[1], cell[0], 4), np.uint8)
        a[ty + y0:ty + y1 + 1, tx + x0:tx + x1 + 1] = f[y0:y1 + 1, x0:x1 + 1]
        out.append(a)
    return out


def float_rows(gaps: list[float], names: list[str], idle_row: int) -> list[int]:
    """A floater's lowest rows: the idle on `idle_row`, the others at their drawn gap (native px above their box's
    ground line) relative to the idle's, the kneel on the idle's row (the floating K-ground gate)."""
    g0 = gaps[0]
    return [idle_row if n == "kneel" else int(round(idle_row - (g - g0))) for g, n in zip(gaps, names)]


def approved_palette(keys: dict[str, np.ndarray]) -> np.ndarray:
    """G-A: every colour of the approved keys (the sheet row and its kneel), sorted."""
    cols = np.unique(np.concatenate([a[a[..., 3] > 0][:, :3] for a in keys.values()]), axis=0)
    return cols.astype(np.float32)


def map_check(rgb: np.ndarray, m: np.ndarray, pal: np.ndarray, name: str) -> dict:
    """G-A (plan 2.6): the key's interior render px (the figure eroded by 1 px, so the antialias edge is left out)
    against the approved palette; when more than MAP_SHARE of them lie further than MAP_ERR from every approved
    colour, the key's colours cannot map onto the sheet's palette: a reject (SystemExit naming it)."""
    inner = m.copy()
    inner[1:] &= m[:-1]
    inner[:-1] &= m[1:]
    inner[:, 1:] &= m[:, :-1]
    inner[:, :-1] &= m[:, 1:]
    from gen.monster_sheet_review import lab
    w = np.array([0.5, 1.0, 1.0], np.float32)   # MSR L3: ChatGPT lifts highlights and smooths shading (a lightness
    px = lab(rgb[inner].astype(np.float32)) * w  # change the nearest-colour map posterizes away); a wrong hue or a
    pl = lab(pal.astype(np.float32)) * w        # missing colour family still lies far in a / b
    err = np.empty(len(px), np.float32)
    for i in range(0, len(px), 100000):
        c = px[i:i + 100000]
        err[i:i + 100000] = np.sqrt(((c[:, None] - pl[None]) ** 2).sum(-1).min(1))
    share = float((err > MAP_ERR).mean()) if len(err) else 0.0
    if share > MAP_SHARE:
        raise SystemExit(f"msr sheet: {name}'s colours do not map onto the approved palette ({share:.1%} of its px "
                         f"over max_err {MAP_ERR:g}; p90 error {np.percentile(err, 90):.1f})")
    return {"far_share": round(share, 4), "p90": round(float(np.percentile(err, 90)), 1) if len(err) else 0.0}
