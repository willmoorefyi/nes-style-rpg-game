"""Pass HW, D-HW44 (item 2): weapon remnants a rod copy left on a cut key (a guard's ears beside the fist, a pommel or
blade stub past it) are removed at import by a recipe row, never by editing an approved sheet.

`hero_hw.yaml` `<class>.clean.<key>: {half, along, max, at?}`: in the key's final cell, in rod coordinates about the
grip (or `at: [dx, dy]` off it), the strip |perp| <= `half`, |along| <= `along` is the fist the hand keeps. Every piece
of the figure outside the strip that is at most `max` px and lies wholly within the strip's reach of the grip is a
remnant: its px become transparent, and the px they bared (figure px 4-adjacent to an erased px) take the outline
colour, so the fist keeps a closed edge. A piece joined to the body (the wrist, a sleeve) is never touched: a remnant
that overlaps the body cannot be removed this way: it is repainted by `fill`, or needs a redraw.

`fill: [from, to, half]` (optional, same row): the rod's corridor over the body, `from`..`to` px along the rod from
the grip (negative = the other way) and |perp| <= `half`. Every figure px in it takes the colour of the nearest
figure px just outside the corridor on its own side of the rod line (the other side when its side is empty), so a
staff or a dark streak left across a robe becomes the robe. Runs before the erase. A row with `fill` and no `half`
does the fill alone. `skin` (see `skin()`) rebuilds a fist the rod erase left in pieces or with a guard's bars
inside it. `erase` clears boxes named off the grip. Order: fill, skin, erase, the piece rule. Deterministic; `check` re-imports byte for byte.
"""
from __future__ import annotations

import math

import numpy as np

from gen import monster_sheet_cut as C

DEFAULT = {"half": 4.0, "along": 8.0, "max": 30}


def remnant(cell: np.ndarray, g: dict, row: dict) -> np.ndarray:
    """The remnant mask of one key (bool, cell-sized)."""
    p = {**DEFAULT, **(row or {})}
    a = math.radians(g["angle"])
    d = (-math.cos(a), -math.sin(a))
    op = cell[..., 3] > 0
    yy, xx = np.mgrid[0:op.shape[0], 0:op.shape[1]]
    out = np.zeros(op.shape, bool)
    for pt in [g["at"]] + ([g["second"]] if "second" in g else []):
        ox, oy = p.get("at", (0.0, 0.0))
        qx, qy = xx - (pt[0] + ox), yy - (pt[1] + oy)
        al = qx * d[0] + qy * d[1]
        pe = qx * -d[1] + qy * d[0]
        strip = (np.abs(al) <= p["along"]) & (np.abs(pe) <= p["half"])
        near = (np.abs(al) <= p["along"] + 1.0) & (np.abs(pe) <= p["half"] + 6.0)
        lab, k = C.label8(op & ~strip)
        for i in range(1, k + 1):
            m = lab == i
            if int(m.sum()) <= p["max"] and near[m].all():
                out |= m
    return out


def fill(cell: np.ndarray, g: dict, span: list) -> tuple[np.ndarray, int]:
    """(the cell with the rod's corridor repainted from its two sides, the px repainted)."""
    lo, hi, half = float(span[0]), float(span[1]), float(span[2])
    a = math.radians(g["angle"])
    d = (-math.cos(a), -math.sin(a))
    n = (-d[1], d[0])
    op = cell[..., 3] > 0
    h, w = op.shape
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = xx - g["at"][0], yy - g["at"][1]
    al = qx * d[0] + qy * d[1]
    pe = qx * n[0] + qy * n[1]
    cor = op & (al >= min(lo, hi)) & (al <= max(lo, hi)) & (np.abs(pe) <= half)
    out = cell.copy()
    cnt = 0
    for y, x in zip(*np.nonzero(cor)):
        s = 1.0 if pe[y, x] >= 0 else -1.0
        got = None
        for sg in (s, -s):
            for t in range(1, 5):
                dist = (half + t) - sg * pe[y, x]
                sx, sy = int(round(x + sg * n[0] * dist)), int(round(y + sg * n[1] * dist))
                if 0 <= sx < w and 0 <= sy < h and op[sy, sx] and not cor[sy, sx]:
                    got = cell[sy, sx]
                    break
            if got is not None:
                break
        if got is not None and (out[y, x] != got).any():
            out[y, x] = got
            cnt += 1
    return out, cnt


def skin(cell: np.ndarray, g: dict, spec, hand_cols) -> tuple[np.ndarray, int]:
    """(the cell with the fist rebuilt, the px repainted). `skin: r` or `[r, dx, dy]` or `[r, dx, dy, tones]`: in the
    disc of radius r about the grip (moved by dx, dy), the hand is flattened to its `tones` (default 2) most common
    hand colours there: every other px that is no outline (a guard's bar in a darker shade, a hilt's stub, a stray
    colour), and every outline px closed in by the hand on three sides (the slot the rod left), takes the colour of
    the nearest px of those tones. Px outside the hand's own piece (a sleeve, the body) are never touched: only px
    8-joined to the tones through non-outline px inside the disc are."""
    spec = list(spec) if isinstance(spec, (list, tuple)) else [spec]
    r, dx, dy = float(spec[0]), (float(spec[1]) if len(spec) > 1 else 0.0), (float(spec[2]) if len(spec) > 2 else 0.0)
    tones = int(spec[3]) if len(spec) > 3 else 2
    op = cell[..., 3] > 0
    h, w = op.shape
    yy, xx = np.mgrid[0:h, 0:w]
    disc = op & ((xx - (g["at"][0] + dx)) ** 2 + (yy - (g["at"][1] + dy)) ** 2 <= r * r)
    rgb = cell[..., :3].astype(int)
    allc = rgb[op]
    dark = allc[np.argmin(allc.sum(1))]
    is_dark = op & (np.abs(rgb - dark).sum(-1) <= 30)
    hand = np.zeros(op.shape, bool)
    for c in hand_cols or []:
        hand |= (rgb == np.array(c, int)).all(-1)
    hand &= disc
    if not hand.any():
        return cell, 0
    cols, cnt = np.unique(rgb[hand], axis=0, return_counts=True)
    keep = cols[np.argsort(-cnt)[:tones]]
    tone = np.zeros(op.shape, bool)
    for c in keep:
        tone |= hand & (rgb == c).all(-1)
    lab, k = C.label8(disc & ~is_dark)
    ids = set(np.unique(lab[tone])) - {0}
    piece = np.isin(lab, list(ids))
    target = piece & ~tone
    full = piece.copy()
    for _ in range(2):      # the rod's slot: outline px closed in by the hand's piece on three of four sides
        n4 = np.zeros(op.shape, int)
        n4[1:] += full[:-1]
        n4[:-1] += full[1:]
        n4[:, 1:] += full[:, :-1]
        n4[:, :-1] += full[:, 1:]
        slot = disc & is_dark & ~full & (n4 >= 3)
        target |= slot
        full |= slot
    out = cell.copy()
    ty, tx = np.nonzero(tone)
    n = 0
    for y, x in zip(*np.nonzero(target)):
        i = int(np.argmin((ty - y) ** 2 + (tx - x) ** 2))
        out[y, x] = cell[ty[i], tx[i]]
        n += 1
    return out, n


def apply(cell: np.ndarray, g: dict, row: dict, hand_cols=None) -> tuple[np.ndarray, int]:
    """(the cleaned cell, the px erased or repainted)."""
    row = row or {}
    painted = 0
    if row.get("fill"):
        cell, painted = fill(cell, g, row["fill"])
    if row.get("skin"):
        cell, n = skin(cell, g, row["skin"], hand_cols)
        painted += n
    if row.get("erase"):
        # `erase: [[dx0, dy0, dx1, dy1], ...]`: boxes in px off the grip (rounded), inclusive: their px go transparent
        # (stray outline px a thin rod left hanging off a sleeve, which no piece rule can tell from the sleeve's edge)
        cell = cell.copy()
        gx, gy = int(round(g["at"][0])), int(round(g["at"][1]))
        for dx0, dy0, dx1, dy1 in row["erase"]:
            box = cell[max(0, gy + dy0):gy + dy1 + 1, max(0, gx + dx0):gx + dx1 + 1]
            painted += int((box[..., 3] > 0).sum())
            box[...] = 0
    if (row.get("fill") or row.get("skin") or row.get("erase")) and not any(k in row for k in ("half", "along", "max", "at")):
        return cell, painted
    m = remnant(cell, g, row)
    if not m.any():
        return cell, painted
    out = cell.copy()
    out[m] = 0
    op = out[..., 3] > 0
    cols = out[op][:, :3].astype(int)
    dark = cols[np.argmin(cols.sum(1))]
    grown = np.zeros_like(m)
    grown[1:] |= m[:-1]
    grown[:-1] |= m[1:]
    grown[:, 1:] |= m[:, :-1]
    grown[:, :-1] |= m[:, 1:]
    edge = grown & op
    out[edge, :3] = dark
    return out, int(m.sum()) + painted
