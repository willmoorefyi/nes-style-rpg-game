"""The Undercroft's gutter joins made from its straights (playtest fix 2, 2026-12-10, CS-L145; gen/cs3_art_cut.py).

The user: the drains "are not exactly the same width + water colour as the other channels". The straights
(`gutter_ns_*`, `gutter_ew_*`, render cs3-undercroft-fix1) are the master; every other piece is built from them:

- `gutter_t_<dry|wet>`: the cross channel (`gutter_ew`) whole, with the north straight's columns pasted over its
  rows above the cross channel's floor, so the north kerb opens where the channel from the north comes in.
- `gutter_end_<s|e|w>_<dry|wet>`: the drain grate of the fix1209 render (its round rim and iron bars), its stone
  recoloured onto the straight's kerb colours and its water onto the straight's water by luma, then the straight's own
  channel pasted over it up to the grate's middle; `_w` is `_e` mirrored. Same channel px as the straights, so the
  width and the water colour match at every join. No new colour outside the straights' and the grate's own bars.
"""
from __future__ import annotations

import numpy as np

T = 48
KERB = 4          # the straights' kerb, px: the cross channel's north kerb the T opens
REACH = 27        # the straight's channel runs this far into the drain's cell (to the grate's middle)


def _luma(c: np.ndarray) -> np.ndarray:
    c = c.astype(int)
    return (299 * c[..., 0] + 587 * c[..., 1] + 114 * c[..., 2]) // 1000


def _classes(a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(water, stone) masks: water is blue-led, stone a low-spread grey; the rest (iron, wood, moss) is neither."""
    c = a[..., :3].astype(int)
    on = a[..., 3] > 0
    water = on & (c[..., 2] - c[..., 0] >= 18)
    stone = on & ~water & (c.max(-1) - c.min(-1) <= 40) & (c[..., 0] <= c[..., 2] + 30)
    return water, stone


def _remap(a: np.ndarray, mask: np.ndarray, palette: np.ndarray) -> None:
    if not mask.any() or not len(palette):
        return
    pl = _luma(palette)
    src = a[mask][:, :3]
    a[mask, :3] = palette[np.abs(_luma(src)[:, None] - pl[None, :]).argmin(1)].astype(np.uint8)


def _palettes(straight: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    w, s = _classes(straight)
    return (np.unique(straight[w][:, :3], axis=0), np.unique(straight[s | ((straight[..., 3] > 0) & ~w)][:, :3], axis=0))


def drain(old: np.ndarray, straight: np.ndarray, way: str) -> np.ndarray:
    """A drain cell: `old`'s grate (its cells past the channel's first REACH - 4 px) in the straight's colours, the
    straight's channel over it from the open side to REACH. `way` is the side the channel comes from: n (end_s) or w (end_e)."""
    o = old.copy()
    if way == "n":
        o[:REACH - 4] = 0
    else:
        o[:, :REACH - 4] = 0
    water, stone = _classes(o)
    wpal, spal = _palettes(straight)
    _remap(o, water, wpal)
    _remap(o, stone, spal)
    ch = straight.copy()
    if way == "n":
        ch[REACH:] = 0
    else:
        ch[:, REACH:] = 0
    on = ch[..., 3] > 0
    o[on] = ch[on]
    return o


def tee(ns: np.ndarray, ew: np.ndarray) -> np.ndarray:
    """The T: the cross channel, the north channel's columns over it above the cross channel's water."""
    floor = int(np.nonzero(ew[..., 3].any(1))[0].min()) + KERB
    t = ew.copy()
    part = ns[:floor]
    on = part[..., 3] > 0
    t[:floor][on] = part[on]
    return t


def gutters(pieces: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    out = {}
    for st in ("dry", "wet"):
        ns, ew = pieces[f"gutter_ns_{st}"], pieces[f"gutter_ew_{st}"]
        out[f"gutter_t_{st}"] = tee(ns, ew)
        out[f"gutter_end_s_{st}"] = drain(pieces[f"gutter_end_s_{st}"], ns, "n")
        e = drain(pieces[f"gutter_end_e_{st}"], ew, "w")
        out[f"gutter_end_e_{st}"] = e
        out[f"gutter_end_w_{st}"] = np.ascontiguousarray(e[:, ::-1])
    return out


def selftest() -> list[str]:
    bad = []
    ns = np.zeros((T, T, 4), np.uint8)
    ns[:, 17:31] = (90, 90, 99, 255)
    ns[:, 21:27] = (60, 100, 140, 255)
    ew = np.ascontiguousarray(np.transpose(ns, (1, 0, 2)))
    t = tee(ns, ew)
    if not (t[5, 21:27, 2] == 140).all() or not (t[24, :, 2] == 140).any():
        bad.append("tee: the north channel's water does not run into the cross channel")
    old = np.zeros((T, T, 4), np.uint8)
    old[22:46, 10:38] = (150, 150, 150, 255)
    old[0:30, 17:33] = (40, 90, 120, 255)
    d = drain(old, ns, "n")
    if not np.array_equal(d[:REACH][ns[:REACH, :, 3] > 0], ns[:REACH][ns[:REACH, :, 3] > 0]):
        bad.append("drain: the channel above the grate is not the straight's")
    if {tuple(c) for c in d[REACH:][d[REACH:, :, 3] > 0][:, :3]} - {tuple(c) for c in ns[ns[..., 3] > 0][:, :3]}:
        bad.append("drain: a grate px outside the straight's colours")
    return bad
