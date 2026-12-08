"""The decoder of the user's ChatGPT sprite sheets drawn as true pixel art on an exact grid (passes TDU, OWA).

A sheet is flat #FF00FF with one 8-connected figure per sprite, in reading order over `rows` equal bands. The grid
pitch is the commonest colour-run length of the sheet, its phase per figure the commonest edge column / row mod the
pitch; every block must be one colour (nothing is guessed), and its colour, snapped to 15 bits, is one art px
(alpha binary, the figure's own mask). The figure is placed in its footprint (cells x 48 px) centred, its bottom on
the second-last row (the Bedrock cuts' `bottom_pad` 1), or on the last row when it is the footprint's full height
(pass DPU). A figure larger than its footprint is reduced by the smallest integer factor that fits (whole k x k blocks, each taking its majority opaque colour; `shrink` records k);
`shrink=False` refuses it instead.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

from gen.landmark_pix import components, snap15

T = 48
KEY = (255, 0, 255)


def pitch_of(a: np.ndarray) -> int:
    runs = []
    for y in range(0, a.shape[0], 3):
        idx = np.flatnonzero(np.any(np.diff(a[y], axis=0) != 0, axis=1))
        runs.append(np.diff(idx))
    h = np.bincount(np.concatenate(runs))
    return int(np.argmax(h[2:]) + 2)


def _phase(edges: np.ndarray, p: int) -> int:
    return int(np.argmax(np.bincount(edges % p, minlength=p)))


def _reduce(art: np.ndarray, k: int) -> np.ndarray:
    h, w = art.shape[:2]
    H, W = -(-h // k), -(-w // k)
    out = np.zeros((H, W, 4), np.uint8)
    for r in range(H):
        for c in range(W):
            blk = art[r * k:(r + 1) * k, c * k:(c + 1) * k].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) * 2 < len(blk):
                continue
            cols, n = np.unique(op[:, :3], axis=0, return_counts=True)
            out[r, c, :3] = cols[np.argmax(n)]
            out[r, c, 3] = 255
    return out


def decode(path: Path, sha: str, rows: int, sizes: list[tuple[str, tuple[int, int]]], shrink: bool = False,
           tag: str = "user_grid", pitch: int | None = None, speck: int = 0) -> dict[str, dict]:
    """{id: {"frame": RGBA footprint image, "pitch", "art_px": [w, h], "index", "shrink"}} for the sheet at path,
    whose figures are `sizes` (id, (cells w, h)) in reading order; raises SystemExit on any defect."""
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"{tag}: {path} does not match its recorded sha256")
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    fg = ~np.all(a == KEY, axis=2)
    lab, n = components(fg)
    if speck:                                          # BDU: drop stray pieces under `speck` px (a 1 px fleck)
        for i in range(1, n + 1):
            if (lab == i).sum() < speck:
                fg &= lab != i
        lab, n = components(fg)
    if n != len(sizes):
        raise SystemExit(f"{tag}: {path.name} has {n} pieces, its layout {len(sizes)}")
    band = a.shape[0] / rows
    figs = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        figs.append((int((ys.min() + ys.max()) / 2 // band), int(xs.min()), i, ys, xs))
    figs.sort(key=lambda f: (f[0], f[1]))
    p = pitch or pitch_of(a)                            # BDU: a sheet drawn at native size states pitch 1
    out = {}
    for k, ((pid, (cw, ch)), (_, _, i, ys, xs)) in enumerate(zip(sizes, figs)):
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = a[y0:y1, x0:x1]
        ex = np.nonzero(np.any(np.diff(sub, axis=1) != 0, axis=2))[1] + 1 + x0
        ey = np.nonzero(np.any(np.diff(sub, axis=0) != 0, axis=2))[0] + 1 + y0
        fx, fy = _phase(ex, p), _phase(ey, p)
        bx0, by0 = x0 - ((x0 - fx) % p), y0 - ((y0 - fy) % p)
        cols, rws = np.arange(bx0, x1, p), np.arange(by0, y1, p)
        m = lab == i
        art = np.zeros((len(rws), len(cols), 4), np.uint8)
        for r, yy in enumerate(rws):
            for c, xx in enumerate(cols):
                blk, bm = a[yy:yy + p, xx:xx + p], m[yy:yy + p, xx:xx + p]
                if not bm.any():
                    continue
                if not bm.all() or (blk != blk[0, 0]).any():
                    raise SystemExit(f"{tag}: {path.name} {pid}: block at ({xx}, {yy}) is not one colour")
                art[r, c, :3] = snap15(blk[0, 0].astype(np.float32)[None])[0]
                art[r, c, 3] = 255
        rr, cc = np.nonzero(art[..., 3] > 0)
        art = art[rr.min():rr.max() + 1, cc.min():cc.max() + 1]
        W, H = cw * T, ch * T
        kf = 1
        while art.shape[1] / kf > W or art.shape[0] / kf > H:     # a figure the footprint's full height sits on
            kf += 1                                                  # its bottom row (no pad); only a bigger one shrinks
        if kf > 1:
            if not shrink:
                raise SystemExit(f"{tag}: {path.name} {pid}: {art.shape[1]}x{art.shape[0]} art px over its {W}x{H} "
                                 "footprint")
            art = _reduce(art, kf)
            rr, cc = np.nonzero(art[..., 3] > 0)
            art = art[rr.min():rr.max() + 1, cc.min():cc.max() + 1]
        h, w = art.shape[:2]
        frame = np.zeros((H, W, 4), np.uint8)
        ox, oy = (W - w) // 2, H - min(1, H - h) - h
        frame[oy:oy + h, ox:ox + w] = art
        out[pid] = {"frame": Image.fromarray(frame, "RGBA"), "pitch": p, "art_px": [w, h], "index": k, "shrink": kf}
    return out
