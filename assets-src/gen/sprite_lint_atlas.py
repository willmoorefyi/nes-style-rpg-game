"""sprite_lint's atlas side: the monster atlas index and pages read into native-px RGBA frames, the sequences it
checks, and the small mask tools (8-connected labels, a 4-neighbour erode / dilate, component shape) the checks use.

A sheet on a hi-res page (`texScale` > 1, `filter: linear`) is brought back to native px by sampling each native
pixel's centre on the page (the page is a Scale2x / nearest upscale of the native frames, so the centre sample is the
native colour but on a few outline corners)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ATLAS = ROOT / "assets" / "sprites" / "monsters-ai.json"

# The sequences in play order (AGENTS.md "Monster animation"; MSR's charge / special). idle leads each one so a
# sequence's first key is compared with the rest pose.
SEQUENCES: dict[str, list[str]] = {
    "attack": ["idle", "atk_wind1", "atk_wind2", "atk_mid", "attack", "atk_follow", "atk_recover"],
    "heavy": ["idle", "atk_raise_in", "attack_raise", "atk_raise_b", "atk_swing", "atk_swing2", "attack"],
    "hurt": ["idle", "hurt_in1", "hurt_in2", "hurt"],
    "cast": ["idle", "cast_gather", "cast_rise", "cast", "cast_release"],
    "kneel": ["idle", "kneel_in1", "kneel_in2", "kneel", "kneel_b"],
    "charge": ["idle", "charge", "charge_b"],
    "special": ["idle", "spc_wind", "special", "spc_release", "spc_recover"],
    # pass RA: a hero move of more than three keys (gen/hero_hw_newmoves.py): its keys 4 to 6, after the third
    "attack_tail": ["atk_follow", "atk_k4", "atk_k5", "atk_k6"],
}
# The drawn keys (the rest are cut-out in-betweens of them).
KEYS = {"idle", "atk_wind2", "attack", "attack_raise", "hurt", "cast", "kneel", "charge", "special"}


class Atlas:
    """The atlas index plus lazily opened pages; `frame(sheet, name)` is a native RGBA array."""

    def __init__(self, path: Path | str = ATLAS):
        self.path = Path(path)
        self.meta = json.loads(self.path.read_text())
        self.sheets: dict = self.meta["sheets"]
        self._pages: dict[int, np.ndarray] = {}

    def page(self, i: int) -> np.ndarray:
        if i not in self._pages:
            pages = self.meta.get("pages") or [{"file": "monsters-ai.png"}]
            with Image.open(self.path.parent / pages[i]["file"]) as im:
                self._pages[i] = np.asarray(im.convert("RGBA"))
        return self._pages[i]

    def frame(self, sheet: str, name: str) -> np.ndarray:
        e = self.sheets[sheet]
        ts = float(e.get("texScale", self.meta.get("texScale", 1)))
        x, y = e["frames"][name]
        w, h = e["cell"]
        p = self.page(int(e.get("page", 0)))
        xs = np.floor((x + np.arange(w) + 0.5) * ts).astype(int).clip(0, p.shape[1] - 1)
        ys = np.floor((y + np.arange(h) + 0.5) * ts).astype(int).clip(0, p.shape[0] - 1)
        return p[ys][:, xs].copy()

    def sequences(self, sheet: str) -> dict[str, list[str]]:
        have = self.sheets[sheet]["frames"]
        return sequences_of(have)


def sequences_of(have) -> dict[str, list[str]]:
    """The sequences a frame set has (idle plus at least one of its frames; heavy only with its raise key)."""
    out = {}
    for name, seq in SEQUENCES.items():
        got = [f for f in seq if f in have]
        if "idle" in have and len(got) >= 2 and (name != "heavy" or "attack_raise" in have) \
                and (name != "attack_tail" or "atk_k4" in have):
            out[name] = got
    return out


def shift(m: np.ndarray, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(m)
    h, w = m.shape
    dst = (slice(max(0, dy), h + min(0, dy)), slice(max(0, dx), w + min(0, dx)))
    out[dst] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return out


def dilate(m: np.ndarray, n: int = 1) -> np.ndarray:
    for i in range(n):
        if i % 2:   # alternate the cross and the square: an octagon, close to a disc
            m = m | shift(m, 1, 1) | shift(m, -1, -1) | shift(m, 1, -1) | shift(m, -1, 1) | \
                shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
        else:
            m = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    return m


def erode(m: np.ndarray, n: int = 1) -> np.ndarray:
    return ~dilate(~m, n)


def opening(m: np.ndarray, r: int) -> np.ndarray:
    return dilate(erode(m, r), r) & m


def label8(m: np.ndarray) -> tuple[np.ndarray, int]:
    """8-connected labels (1..n, 0 = background), by row runs and union-find."""
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    parent = [0]

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    prev: list[tuple[int, int, int]] = []
    for y in range(h):
        d = np.diff(np.concatenate([[0], m[y].astype(np.int8), [0]]))
        cur = []
        for s, e in zip(np.nonzero(d == 1)[0].tolist(), np.nonzero(d == -1)[0].tolist()):
            ids = [p[2] for p in prev if p[1] >= s and p[0] <= e]     # runs touching [s - 1, e] (8-connected)
            if ids:
                r = min(find(i) for i in ids)
                for i in ids:
                    parent[find(i)] = r
            else:
                parent.append(len(parent))
                r = len(parent) - 1
            cur.append((s, e, r))
            lab[y, s:e] = r
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    _, dense = np.unique(roots, return_inverse=True)
    return dense.astype(np.int32).reshape(-1)[lab], int(dense.max())


CHAMFER_CAP = 40             # px: distances beyond this count as this (the chamfer's cap)


def bbox(m: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(m)
    return int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())


def _dist(m: np.ndarray) -> np.ndarray:
    d = np.full(m.shape, CHAMFER_CAP, np.int32)
    cur = m.copy()
    d[cur] = 0
    for k in range(1, CHAMFER_CAP):
        nxt = dilate(cur, 1)
        d[nxt & ~cur] = k
        cur = nxt
        if cur.all():
            break
    return d


def chamfer(a: np.ndarray, b: np.ndarray) -> float:
    """Symmetric mean distance (px) between two silhouettes with their bottom rows and x centroids aligned."""
    h, w = a.shape
    dy = bbox(a)[1] - bbox(b)[1]
    dx = int(round(np.nonzero(a)[1].mean() - np.nonzero(b)[1].mean()))
    pad = max(h, w)
    dy, dx = max(-pad, min(pad, dy)), max(-pad, min(pad, dx))
    P = np.zeros((h + 2 * pad, w + 2 * pad), bool)
    Q = P.copy()
    P[pad:pad + h, pad:pad + w] = a
    Q[pad + dy:pad + dy + h, pad + dx:pad + dx + w] = b
    return 0.5 * (float(_dist(P)[Q].mean()) + float(_dist(Q)[P].mean()))


def shape_of(ys: np.ndarray, xs: np.ndarray) -> tuple[float, float, float, float]:
    """(length, thickness, cx, cy) of a pixel set: length along its principal axis, thickness = area / length."""
    cx, cy = float(xs.mean()), float(ys.mean())
    if len(xs) < 2:
        return 1.0, 1.0, cx, cy
    c = np.cov(np.stack([xs - cx, ys - cy]).astype(np.float64))
    val, vec = np.linalg.eigh(c)
    ax = vec[:, 1]
    proj = (xs - cx) * ax[0] + (ys - cy) * ax[1]
    length = float(proj.max() - proj.min() + 1)
    return length, len(xs) / length, cx, cy
