"""Depth layers under a chasm (playtest fix 2, 2026-12-10, CS-L150; first: the Duergar Deepmine B2).

A map source's `depth: {rects: [[x0, y0, x1, y1], ...], layers: [{image, factor}, ...]}` (cells, inclusive; images by
name in `assets/sprites/depth/`, far to near, each `factor` in (0, 1): the share of the map's motion the layer moves
with, so a smaller factor lies deeper) makes the void cells inside its rects see-through: the field draws the layers
(tiled, with parallax) under the map, and the chunks are clear there (`clear`). The compiler also paints the chasm's
rim, a rock face falling away under every void cell's north edge and a thin shadow on its sides (`paint`), so the
drop reads as depth before the deep works do. The rails over it are deckless open trestles (gen/cs3_art_make.py).

Deterministic: fixed dither, no randomness; 15-bit colours, binary alpha.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEPTH_DIR = ROOT / "assets" / "sprites" / "depth"
KEY = (255, 0, 255)                 # a depth void px until `clear` (no approved 15-bit art is pure magenta)
FACE_PX = 40                         # the rock face's height under a north rim, native px
SIDE_PX = 5                          # the shadow on a void cell's west / east rim
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def spec(src: dict) -> dict | None:
    """The checked `depth` of a source (None without one); a bad entry raises ValueError."""
    d = src.get("depth")
    if d is None:
        return None
    if not isinstance(d, dict) or set(d) - {"rects", "layers"}:
        raise ValueError(f"depth: expected {{rects, layers}}, got {d!r}")
    rows = src["ground"].rstrip("\n").split("\n")
    hgt, wid = len(rows), len(rows[0])
    rects = d.get("rects") or []
    if not rects:
        raise ValueError("depth.rects: expected at least one rect")
    for r in rects:
        if (not isinstance(r, list) or len(r) != 4 or not all(isinstance(v, int) for v in r)
                or not (0 <= r[0] <= r[2] < wid and 0 <= r[1] <= r[3] < hgt)):
            raise ValueError(f"depth.rects: {r!r} is not [x0, y0, x1, y1] on the {wid}x{hgt} map")
    layers = d.get("layers") or []
    if not layers:
        raise ValueError("depth.layers: expected at least one layer")
    for L in layers:
        if not isinstance(L, dict) or set(L) != {"image", "factor"} or not isinstance(L["image"], str):
            raise ValueError(f"depth.layers: expected {{image, factor}}, got {L!r}")
        if not (isinstance(L["factor"], (int, float)) and 0 < L["factor"] < 1):
            raise ValueError(f"depth.layers: factor {L['factor']!r} is not in (0, 1)")
        if not (DEPTH_DIR / f"{L['image']}.png").is_file():
            raise ValueError(f"depth.layers: no image assets/sprites/depth/{L['image']}.png")
    return d


def passthrough(src: dict, out: dict) -> None:
    """`art.depth` of the compiled map: the rects and the layers' image paths."""
    d = spec(src)
    if d is None or not isinstance(out.get("art"), dict):
        return
    out["art"]["depth"] = {"rects": [list(r) for r in d["rects"]],
                           "layers": [{"image": f"assets/sprites/depth/{L['image']}.png", "factor": float(L["factor"])}
                                      for L in d["layers"]]}


def _mask(src: dict, mat: np.ndarray, wx0: int, wy0: int) -> np.ndarray:
    """The window's depth void cells."""
    m = np.zeros(mat.shape, bool)
    hgt, wid = mat.shape
    for x0, y0, x1, y1 in spec(src)["rects"]:
        a, b = max(0, x0 - wx0), min(wid, x1 - wx0 + 1)
        c, e = max(0, y0 - wy0), min(hgt, y1 - wy0 + 1)
        if a < b and c < e:
            m[c:e, a:b] = True
    return m & (mat == "void")


def _snap(a: np.ndarray) -> np.ndarray:
    v = np.clip(a, 0, 255).astype(np.int32) & 0xF8
    return (v | (v >> 5)).astype(np.uint8)


def _lip(t: int, axis: int) -> int:
    """The rock lip's depth (px) at global px `t` along an edge: smooth, deterministic, 1..9."""
    a = 0.21 * t + 1.3 * axis
    return int(round(5 + 2.6 * math.sin(a) + 1.6 * math.sin(0.57 * t + 2.1 + axis)))


def paint(below: np.ndarray, mat: np.ndarray, face: np.ndarray, T: int, src: dict, wx0: int, wy0: int) -> None:
    """Key the window's depth void px and paint the rim (`face`: the rock texture of the cliff, the map's wall top, RGB or RGBA): a ragged
    rock lip on every side that meets rock (copied from the rock beside it), then under a north rim a lit edge and a
    rock face falling away into the drop, then a thin shadow on the west / east sides."""
    if src.get("depth") is None:
        return
    void = _mask(src, mat, wx0, wy0)
    if not void.any():
        return
    hgt, wid = mat.shape
    tex = face[..., :3].astype(np.float32)
    th, tw = tex.shape[:2]
    rock = lambda yy, xx: 0 <= yy < hgt and 0 <= xx < wid and mat[yy, xx] != "void"  # noqa: E731
    cells = list(zip(*np.nonzero(void)))
    for y, x in cells:
        below[y * T:(y + 1) * T, x * T:(x + 1) * T] = KEY
    for y, x in cells:                             # the lips, from the unkeyed rock beside (never another void)
        cell = below[y * T:(y + 1) * T, x * T:(x + 1) * T]
        gy, gx = (y + wy0) * T, (x + wx0) * T
        if rock(y, x - 1):
            src_px = below[y * T:(y + 1) * T, (x - 1) * T:x * T]
            for py in range(T):
                d = _lip(gy + py, 0)
                cell[py, :d] = src_px[py, T - d:][::-1]
        if rock(y, x + 1):
            src_px = below[y * T:(y + 1) * T, (x + 1) * T:(x + 2) * T]
            for py in range(T):
                d = _lip(gy + py, 1)
                cell[py, T - d:] = src_px[py, :d][::-1]
        if rock(y + 1, x):
            src_px = below[(y + 1) * T:(y + 2) * T, x * T:(x + 1) * T]
            for px in range(T):
                d = _lip(gx + px, 2)
                cell[T - d:, px] = src_px[:d, px][::-1]
        if rock(y - 1, x):
            src_px = below[(y - 1) * T:y * T, x * T:(x + 1) * T]
            for px in range(T):
                d = _lip(gx + px, 3) // 2
                top = d + FACE_PX
                cell[:d, px] = src_px[T - d:, px][::-1] if d else cell[:0, px]
                for py in range(d, min(T, top)):     # a lit edge, then the face darkening and dithering out
                    k = py - d
                    f = 1.1 if k < 2 else 0.78 - 0.40 * k / FACE_PX
                    keep = 16 * (1 - max(0, k - FACE_PX * 0.55) / (FACE_PX * 0.45))
                    if BAYER[py % 4, (gx + px) % 4] < keep:
                        cell[py, px] = _snap(tex[k % th, (gx + px) % tw] * f)
    for y, x in cells:                             # the side shadows on the still-clear px
        cell = below[y * T:(y + 1) * T, x * T:(x + 1) * T]
        for side, sign in ((rock(y, x - 1), 1), (rock(y, x + 1), -1)):
            if not side:
                continue
            for py in range(T):
                d = _lip((y + wy0) * T + py, 0 if sign > 0 else 1)
                for i in range(SIDE_PX):
                    px = d + i if sign > 0 else T - 1 - d - i
                    if 0 <= px < T and (cell[py, px] == KEY).all() and BAYER[py % 4, px % 4] < 16 * (1 - i / SIDE_PX):
                        cell[py, px] = _snap(tex[py % th, px % tw] * (0.45 - 0.06 * i))


def clear(below: np.ndarray, src: dict) -> np.ndarray:
    """The compiled below layer as RGBA, the keyed px clear (0, 0, 0, 0); unchanged (RGB) without a depth."""
    if src.get("depth") is None:
        return below
    key = (below[..., 0] == KEY[0]) & (below[..., 1] == KEY[1]) & (below[..., 2] == KEY[2])
    out = np.zeros(below.shape[:2] + (4,), np.uint8)
    out[..., :3] = below
    out[..., 3] = 255
    out[key] = 0
    return out
