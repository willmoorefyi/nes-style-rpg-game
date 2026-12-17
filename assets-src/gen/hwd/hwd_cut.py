"""HW-D (docs/HW_DOWEL_PLAN.md 3): the dowel cut. Finds the green dowel in a render, measures the hold (grip point,
angle, layer), removes the dowel (local image editing), downscales the cleaned body with pass HW's own resample and
palette, places it in the 80 x 80 cell, and checks every key.

  python3 -I assets-src/gen/hwd/hwd_cut.py cut <class> <set> <render.png> <layout.json> [<render> <layout> ...]
        writes $TF_WIP_DIR/hw/dowel/cut/<class>/<set>/battle.{png,json} (+ clean_<job>.png, the cleaned renders)
  python3 -I assets-src/gen/hwd/hwd_cut.py selftest
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GEN = Path(__file__).resolve().parents[1]
if str(GEN.parent) not in sys.path:
    sys.path.insert(0, str(GEN.parent))

from gen import monster_sheet_cut as C       # noqa: E402
from gen import monster_sheet_place as P     # noqa: E402
from gen import hero_hw as HW                # noqa: E402

WIP = Path(os.environ.get("TF_WIP_DIR", Path.home() / "personal/terminal-fantasy-wip")) / "hw/dowel"
GREEN = np.array([0, 255, 0], np.float32)
CYAN = np.array([0, 255, 255], np.float32)
KEY = np.array([255, 0, 255], np.float32)
CORE_TOL = 60.0          # render RGB distance: still the flat dowel colour (ChatGPT's px wobble a little)
TOL_MAX, TOL_SHARE = 120.0, 0.6    # 3.1: per-class fringe tolerance min(120, 0.6 d)
GROW = 6                 # render px: HW's MARK_GROW
PAL_NEAR = 60.0          # 3.2: a render px maps to its nearest palette colour within this, else unclassified
FILL_MAX = 40            # 3.3: native px
SEAM_MAX = 4             # D-HWD-11: native hole px along the dowel that fail check 12 (pilot: art pockets give 0-3)
GREEN_SHIFT, GREEN_SHIFT_MAX = 60, 4
HAND_SHARE = 0.5
TWO_HAND_SPLIT = 1.6
SET_GRIP = {"blade": "plain", "haft": "plain", "flail": "plain", "staff": "middle"}
FAMILY = {"blade": "sword", "staff": "staff", "haft": "hammer", "flail": "nunchaku"}


class KeyFail(Exception):
    pass


def dist(rgb: np.ndarray, c: np.ndarray) -> np.ndarray:
    return np.sqrt(((rgb.astype(np.float32) - c) ** 2).sum(-1))


def grow(m: np.ndarray, n: int) -> np.ndarray:
    g = m.copy()
    for _ in range(n):
        h = g.copy()
        h[1:] |= g[:-1]
        h[:-1] |= g[1:]
        h[:, 1:] |= g[:, :-1]
        h[:, :-1] |= g[:, 1:]
        g = h
    return g


def hw_meta(cls: str) -> tuple[dict, np.ndarray]:
    d = GEN / "approved" / cls / "hw"
    return json.loads((d / "battle.json").read_text()), np.asarray(Image.open(d / "battle.png").convert("RGBA"))


def hw_key(meta: dict, im: np.ndarray, name: str) -> np.ndarray | None:
    if name not in meta["poses"]:
        return None
    i, cols = meta["poses"].index(name), meta["layout"][0]
    c, r = i % cols, i // cols
    return im[r * 80:(r + 1) * 80, c * 80:(c + 1) * 80]


def tolerances(pal: np.ndarray) -> dict[str, float]:
    p = pal.astype(np.float32)
    return {n: min(TOL_MAX, TOL_SHARE * float(np.sqrt(((p - c) ** 2).sum(-1)).min())) for n, c in
            (("green", GREEN), ("cyan", CYAN))}


def dowel_mask(rgb: np.ndarray, fg: np.ndarray, pal: np.ndarray, tol: dict) -> tuple[np.ndarray, np.ndarray]:
    """(dowel px, cap px). Core: within CORE_TOL of #00FF00 / #00FFFF. Fringe (3.1): within GROW of the core, closer
    to a dowel colour than to every palette colour, within the class's tolerance."""
    dg, dc = dist(rgb, GREEN), dist(rgb, CYAN)
    core_g, core_c = (dg <= CORE_TOL) & fg, (dc <= CORE_TOL) & fg
    core = core_g | core_c
    if not core.any():
        return core, core_c
    flat = rgb.reshape(-1, 3).astype(np.float32)
    dp = np.full(len(flat), np.inf, np.float32)
    zone = (grow(core, GROW) & fg & ~core).ravel()
    idx = np.nonzero(zone)[0]
    if len(idx):
        q = flat[idx]
        dp[idx] = np.sqrt(((q[:, None, :] - pal.astype(np.float32)[None]) ** 2).sum(-1)).min(1)
    dp = dp.reshape(rgb.shape[:2])
    fr_g = grow(core, GROW) & fg & ~core & (dg < dp) & (dg <= tol["green"])
    fr_c = grow(core, GROW) & fg & ~core & (dc < dp) & (dc <= tol["cyan"])
    return core | fr_g | fr_c, core_c | fr_c


def palette_index(rgb: np.ndarray, pal: np.ndarray) -> np.ndarray:
    """Nearest palette index per px within PAL_NEAR, else -1."""
    f = rgb.reshape(-1, 3).astype(np.float32)
    d = np.sqrt(((f[:, None, :] - pal.astype(np.float32)[None]) ** 2).sum(-1))
    i = d.argmin(1)
    i[d.min(1) > PAL_NEAR] = -1
    return i.reshape(rgb.shape[:2])


def dot(q: np.ndarray, v) -> np.ndarray:
    """q @ v for (n, 2) points without BLAS (numpy's Accelerate matmul raises spurious FP warnings)."""
    return q[:, 0] * float(v[0]) + q[:, 1] * float(v[1])


def fit_line(ys: np.ndarray, xs: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    pts = np.stack([xs, ys], 1).astype(np.float64)
    c = pts.mean(0)
    q = pts - c
    cov = np.array([[np.sum(q[:, 0] ** 2), np.sum(q[:, 0] * q[:, 1])], [np.sum(q[:, 0] * q[:, 1]), np.sum(q[:, 1] ** 2)]])
    w, v = np.linalg.eigh(cov)
    d = v[:, int(np.argmax(w))]
    perp = dot(pts - c, (-d[1], d[0]))
    return c, d, float(np.sqrt((perp ** 2).mean()))


def groups(dm: np.ndarray, k: float) -> list[np.ndarray]:
    """Dowel pieces joined into collinear groups (one per stick)."""
    lab, n = C.label8(dm)
    pieces = [lab == i for i in range(1, n + 1)]
    pieces = [p for p in pieces if p.sum() >= max(3, int(k * k * 0.5))]
    out: list[np.ndarray] = []
    for p in sorted(pieces, key=lambda m: -m.sum()):
        for gi, g in enumerate(out):
            ys, xs = np.nonzero(g | p)
            _c, _d, res = fit_line(ys, xs)
            if res <= 1.5 * k * 0.6:
                out[gi] = g | p
                break
        else:
            out.append(p)
    return out


def measure(rgb, fg, body, dm, cap, box, kind, st, k, pal, hand_idx, fist_w) -> dict:
    """3.2 for one key: line, direction, grip(s), layer. Raises KeyFail."""
    x0, y0, x1, y1 = box
    sub = np.zeros_like(dm)
    sub[y0:y1, x0:x1] = dm[y0:y1, x0:x1]
    if kind == "guided":
        if sub.sum() > k * k * 2:
            raise KeyFail("dowel drawn on a bare-fist key")
        return {"guided": True}
    gs = groups(sub, k)
    if not gs:
        raise KeyFail("dowel not found")
    if len(gs) > 1 and st != "flail":
        big = [g for g in gs if g.sum() >= 0.15 * max(x.sum() for x in gs)]
        if len(big) > 1:
            raise KeyFail(f"{len(big)} dowels (not collinear)")
        gs = big
    cands = []
    for g in gs:
        ys, xs = np.nonzero(g)
        c, d, res = fit_line(ys, xs)
        capg = g & cap
        if not capg.any():
            cands.append(("nocap", g, c, d, res))
            continue
        cy, cx = np.nonzero(capg)
        cc = np.array([cx.mean(), cy.mean()])
        if float((cc - c)[0] * d[0] + (cc - c)[1] * d[1]) < 0:
            d = -d
        cands.append(("ok", g, c, d, res))
    out = None
    errs = []
    for status, g, c, d, res in cands:
        try:
            r = _one(rgb, fg, body, g, c, d, res, status, kind, st, k, hand_idx, fist_w)
        except KeyFail as e:
            errs.append(str(e))
            continue
        if out is None or (r.get("held") and not out.get("held")):
            out = r
    if out is None:
        raise KeyFail("; ".join(errs))
    out["sticks"] = len(gs)
    return out


def _one(rgb, fg, body, g, c, d, res, status, kind, st, k, hand_idx, fist_w) -> dict:
    if res > 1.0 * k:
        raise KeyFail(f"residual {res / k:.2f} native px > 1.0")
    if status == "nocap":
        raise KeyFail("no cyan cap")
    ys, xs = np.nonzero(g)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    t = dot(pts - c, d)
    tmin, tmax = float(t.min()), float(t.max())
    L = tmax - tmin
    nrm = np.array([-d[1], d[0]])
    perp = dot(pts - c, nrm)
    half = max(1.0, float(np.percentile(np.abs(perp), 90)))
    angle = math.degrees(math.atan2(-d[1], -d[0])) % 360.0
    H, W = fg.shape

    def at(tt, pp=0.0):
        p = c + d * tt + nrm * pp
        return int(round(p[0])), int(round(p[1]))

    if kind == "drop":
        mid = c + d * ((tmin + tmax) / 2)
        return {"drop": True, "at": [float(mid[0]), float(mid[1])], "angle": angle, "length": L / k, "residual": res / k}
    # coverage along the line, 1 render px bins, extended up to 2 fist widths past the plain end (D-HWD-4)
    ext = 2.0 * fist_w
    bins = np.arange(math.floor(tmin - ext), math.ceil(tmax) + 1)
    covered = np.zeros(len(bins), bool)
    tb = np.round(t).astype(int) - bins[0]
    covered[np.clip(tb, 0, len(bins) - 1)] = True

    def hand_share(lo, hi):
        n = h = 0
        for tt in range(lo, hi + 1):
            for pp in np.linspace(-half, half, 3):
                x, y = at(tt, pp)
                if 0 <= x < W and 0 <= y < H:
                    n += 1
                    h += bool(hand_idx[y, x])
        return h / max(1, n)

    def is_body(tt, pp):
        x, y = at(tt, pp)
        return 0 <= x < W and 0 <= y < H and bool(body[y, x])

    first = int(np.argmax(covered))
    gaps = []                                  # (t_lo, t_hi) in t units
    i = first
    while i < len(bins):
        if not covered[i]:
            j = i
            while j < len(bins) and not covered[j]:
                j += 1
            if j < len(bins) and (j - i) >= k:      # interior gap of at least 1 native px
                gaps.append((bins[i], bins[j - 1]))
            i = j
        else:
            i += 1
    # an end gap past the plain end: the fist round the very end of the dowel
    lo_end = int(math.floor(tmin))
    run = miss = 0
    for tt in range(lo_end - 1, int(lo_end - ext) - 1, -1):
        x, y = at(tt)
        if 0 <= x < W and 0 <= y < H and hand_idx[y, x]:
            run += 1 + miss
            miss = 0
        elif miss < k:          # an inner line of the glove (1 native px) does not end the fist
            miss += 1
        else:
            break
    if run >= 0.5 * fist_w:
        gaps.append((lo_end - run, lo_end - 1))
    hand_gaps, occl = [], []
    for lo, hi in gaps:
        if hand_share(lo, hi) >= HAND_SHARE:
            hand_gaps.append((lo, hi))
            continue
        # D-HWD-7: a gap that is a fist run at one end and body beyond (the dowel passing behind the body from the
        # fist) splits into its hand run and an occlusion
        flags = [hand_share(tt, tt) >= HAND_SHARE for tt in range(int(lo), int(hi) + 1)]
        split = None
        for side in (0, 1):
            fl = flags if side == 0 else flags[::-1]
            n = 0
            while n < len(fl) and fl[n]:
                n += 1
            if n >= 0.5 * fist_w and (split is None or n > split[1]):
                split = (side, n)
        if split is None:
            occl.append((lo, hi))
        elif split[0] == 0:
            hand_gaps.append((lo, lo + split[1] - 1))
            occl.append((lo + split[1], hi))
        else:
            hand_gaps.append((hi - split[1] + 1, hi))
            occl.append((lo, hi - split[1]))
    if not hand_gaps:
        raise KeyFail("not held (no hand gap)")
    two = kind == "two_hand"
    if SET_GRIP[st] == "middle":
        midt = (tmin + tmax) / 2
        hand_gaps.sort(key=lambda gp: abs((gp[0] + gp[1]) / 2 - midt))
    else:
        hand_gaps.sort(key=lambda gp: (gp[0] + gp[1]) / 2)
    pts_t = []
    if two:
        if len(hand_gaps) >= 2:
            a, b = sorted(hand_gaps[:2])
            pts_t = [(a[0] + a[1]) / 2, (b[0] + b[1]) / 2]
        else:
            lo, hi = hand_gaps[0]
            if hi - lo + 1 >= TWO_HAND_SPLIT * fist_w:
                q = (hi - lo) / 4
                pts_t = [lo + q, hi - q]
            else:
                pts_t = [(lo + hi) / 2]
    else:
        lo, hi = hand_gaps[0]
        pts_t = [(lo + hi) / 2]
    # layer: front evidence = dowel px over body next to the fist; back = an occlusion gap touching a hand gap
    glo, ghi = hand_gaps[0]
    front = 0
    near = range(int(ghi) + 1, int(ghi + 3 * k) + 1)
    near2 = range(int(glo - 3 * k), int(glo))
    for tt in list(near) + list(near2):
        if 0 <= tt - bins[0] < len(bins) and covered[tt - bins[0]]:
            if is_body(tt, half + k * 0.75) and is_body(tt, -(half + k * 0.75)):
                front += 1
    back = any(abs(o[0] - ghi) <= k + 1 or abs(glo - o[1]) <= k + 1 for o in occl)
    free = False
    if front >= 2 and back:
        raise KeyFail("layer: both front and back evidence")
    if back:
        z = "back"
    elif front >= 2:
        z = "front"
    else:
        z, free = "front", True
    g = {"pts": [[float((c + d * tt)[0]), float((c + d * tt)[1])] for tt in pts_t], "angle": angle, "z": z,
         "free": free, "residual": res / k, "length": L / k, "half": half, "held": True,
         "frac": float(min(1.0, max(0.0, (pts_t[0] - tmin) / L))) if L else 0.0, "line": [c.tolist(), d.tolist()], "tmin": tmin,
         "tmax": tmax}
    if two:
        g["two_hand"] = True
    return g


def remove(rgb: np.ndarray, fg: np.ndarray, dm: np.ndarray, pal: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """3.3: (cleaned rgb, cleaned figure mask, filled mask). A dowel px with body on both sides across its local
    dowel run (searched along x and y) is filled from the two sides (equal colours, else the darker); else it becomes
    background."""
    out = rgb.copy()
    body = fg & ~dm
    H, W = dm.shape
    filled = np.zeros_like(dm)
    ys, xs = np.nonzero(dm)
    for y, x in zip(ys, xs):
        best = None
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = b = None
            for s in range(1, 16):
                yy, xx = y - dy * s, x - dx * s
                if not (0 <= yy < H and 0 <= xx < W) or not dm[yy, xx]:
                    a = (yy, xx) if 0 <= yy < H and 0 <= xx < W else None
                    sa = s
                    break
            for s in range(1, 16):
                yy, xx = y + dy * s, x + dx * s
                if not (0 <= yy < H and 0 <= xx < W) or not dm[yy, xx]:
                    b = (yy, xx) if 0 <= yy < H and 0 <= xx < W else None
                    sb = s
                    break
            if a is None or b is None:
                continue
            span = sa + sb
            if best is None or span < best[0]:
                best = (span, a, b)
        if best is None:
            continue
        _s, a, b = best
        if body[a] and body[b]:
            ca, cb = rgb[a].astype(int), rgb[b].astype(int)
            out[y, x] = ca if np.abs(ca - cb).sum() < 24 or ca.sum() <= cb.sum() else cb
            filled[y, x] = True
        elif body[a] or body[b]:
            # the dowel crossed the silhouette edge: one side body, one background -> close with the darker colour
            # only where the px touches the body directly (the outline), else background
            pass
    bgpx = dm & ~filled
    out[bgpx] = KEY.astype(np.uint8)
    return out, (fg & ~bgpx), filled


def fist_px(cell: np.ndarray, g: dict, hand_set: set, r: float) -> tuple[list[list[int]], int]:
    """D-HWD-12 (judges, round 1: "the pole is pasted over the fingers"): the px drawn over a front weapon are the
    WHOLE fist round each grip point: the hand-coloured px (hand colours and the outline colour) of the 8-connected
    hand pieces that reach within 2 px of the point, cut to a disc of radius r. (pieces, count). Back grips: none."""
    if g.get("z") != "front" or "drop" in g:
        return [], 0
    rgb = cell[..., :3].astype(int)
    m = (cell[..., 3] > 0) & np.zeros(cell.shape[:2], bool)
    for c in hand_set:
        m |= (cell[..., 3] > 0) & np.all(rgb == np.array(c), -1)
    lab, n = C.label8(m)
    yy, xx = np.mgrid[:cell.shape[0], :cell.shape[1]]
    keep = np.zeros_like(m)
    pieces = 0
    for pt in [g["at"]] + ([g["second"]] if g.get("second") else []):
        dd = (xx + 0.5 - pt[0]) ** 2 + (yy + 0.5 - pt[1]) ** 2
        ids = {int(i) for i in np.unique(lab[m & (dd <= 4.0)]) if i}
        if not ids and m.any():                    # the point fell on the weapon's gap: the nearest hand piece
            j = int(np.argmin(np.where(m, dd, np.inf)))
            if dd.ravel()[j] <= r * r:
                ids = {int(lab.ravel()[j])}
        for i in ids:
            keep |= (lab == i) & (dd <= r * r)
        pieces += len(ids)
    ys, xs = np.nonzero(keep)
    return sorted([[int(x), int(y)] for x, y in zip(xs, ys)]), pieces


def cut(cls: str, st: str, jobs: list[tuple[Path, Path]], outdir: Path | None = None) -> dict:
    meta, im = hw_meta(cls)
    pal = np.array(meta["palette"], np.uint8)
    hand_cols = [tuple(c) for c in meta["hand_colours"]]
    dark = tuple(int(v) for v in pal[int(pal.astype(int).sum(1).argmin())])
    hand_set = {tuple(int(v) for v in c) for c in hand_cols} | {dark}
    pal_l = [tuple(int(v) for v in c) for c in pal]
    is_hand_pi = np.array([p in hand_set for p in pal_l] + [False])
    tol = tolerances(pal)
    h_ready = P.opaque_height(hw_key(meta, im, "ready"))
    fp = meta["grips"].get("ready", {}).get("fist") or []
    fist_w_nat = (max(max(p[0] for p in fp) - min(p[0] for p in fp), max(p[1] for p in fp) - min(p[1] for p in fp)) + 1
                  if fp else 6)
    outdir = outdir or WIP / "cut" / cls / st
    outdir.mkdir(parents=True, exist_ok=True)
    lays = [(r, json.loads(Path(l).read_text())) for r, l in jobs]
    lays.sort(key=lambda x: (x[1]["job"] != "a1", x[1]["job"]))
    figs, grips, checks, counts, kmap = {}, {}, {}, {}, {}
    k_a1 = None
    for rpath, lay in lays:
        rgb = C.render_rgb(Image.open(rpath))
        fg = C.figure_mask(rgb)
        dm, cap = dowel_mask(rgb, fg, pal, tol)
        boxes = C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0]))
        keys = list(lay["keys"])
        masks, _rep = C.assign(fg & ~dm, boxes, keys)
        rs = rgb.shape[1] / lay["canvas"][0]
        gk = float(lay["scale"]) * rs
        if "READY" in keys:
            k, why = P.scale(C.height(masks["READY"]), gk, h_ready)
            k_a1 = k
        else:
            k, why = (k_a1, "a1's") if k_a1 else (gk, "guide")
            seen = []
            for x in keys:
                ref = hw_key(meta, im, x.lower())
                if ref is not None and (ref[..., 3] > 0).any():
                    seen.append(C.height(masks[x]) / P.opaque_height(ref))
            if seen:
                kf = float(np.median(seen))
                if abs(kf / k - 1) > HW.FIX_SCALE_TOL:
                    k, why = kf, "own keys vs the HW heights"
        kmap[lay["job"]] = {"k": round(k, 4), "why": why}
        pi = palette_index(rgb, pal)
        hand_idx = is_hand_pi[np.where(pi < 0, len(pal_l), pi)] & fg & ~dm
        fist_w = fist_w_nat * k
        clean, fgc, filled = remove(rgb, fg, dm, pal)
        Image.fromarray(clean).save(outdir / f"clean_{lay['job']}.png")
        for x in keys:
            name = x.lower()
            kind = lay["grips"][x]
            ck = {}
            box = boxes[x]
            sub = np.zeros_like(dm)
            sub[box[1]:box[3], box[0]:box[2]] = dm[box[1]:box[3], box[0]:box[2]]
            body = fg & ~dm
            try:
                g = measure(rgb, fg, body, dm, cap, box, kind, st, k, pal, hand_idx, fist_w)
                ck["measure"] = "ok"
            except KeyFail as e:
                g, ck["measure"] = None, f"FAIL {e}"
            # the key's cleaned figure: its body mask plus its filled px
            m = (masks[x] | (filled & sub))
            nfill = int((filled & sub).sum() / (k * k))
            nbg = int((sub & ~filled).sum() / (k * k))
            ck["filled"] = "ok" if nfill <= FILL_MAX else f"FAIL {nfill} px > {FILL_MAX}"
            # 3.4 checks 8 and 9 on the cleaned render, inside the dowel band
            band = grow(sub, 2)
            left, _ = dowel_mask(clean, fgc, pal, tol)
            ck["no_dowel_left"] = "ok" if not (left & band).any() else f"FAIL {int((left & band).sum())} render px"
            # check 12 (D-HWD-11): no background left inside the figure along the dowel (a key-coloured seam the
            # render drew beside the dowel, through the body): a band px that is background with figure px on both
            # sides within 1.5 native px, along x or along y
            r = max(2, int(round(1.5 * k)))
            hole = band & ~fgc
            seam = np.zeros_like(hole)
            ys_, xs_ = np.nonzero(hole)
            H_, W_ = hole.shape
            for yy, xx in zip(ys_, xs_):
                v = fgc[max(0, yy - r):yy, xx].any() and fgc[yy + 1:min(H_, yy + r + 1), xx].any()
                h = fgc[yy, max(0, xx - r):xx].any() and fgc[yy, xx + 1:min(W_, xx + r + 1)].any()
                seam[yy, xx] = v or h
            nseam = int(seam.sum() / (k * k))
            seam_render = nseam
            cf = clean.astype(int)
            shift = (cf[..., 1] - np.maximum(cf[..., 0], cf[..., 2]) > GREEN_SHIFT) & band & fgc & ~left
            ns = int(shift.sum() / (k * k))
            ck["green_shift"] = "ok" if ns <= GREEN_SHIFT_MAX else f"FAIL {ns} px"
            pre = masks[x]
            if pre.any() and m.any():
                bx = C.bbox(pre)
                bc = C.bbox(m)
                inside = bc[0] >= bx[0] - 1 and bc[1] >= bx[1] - 1 and bc[2] <= bx[2] + 1 and bc[3] <= bx[3] + 1
                ck["bbox"] = "ok" if inside else f"FAIL cleaned box {bc} outside {bx}+1"
                gain = m & ~pre & ~grow(sub, 1)
                ck["no_gain"] = "ok" if not gain.any() else f"FAIL {int(gain.sum())} render px"
            f = HW._main_piece(C.native(clean, m, k, pal.astype(np.float32)))
            figs[name] = f
            ox, oy = HW._crop_origin(m, k)
            # check 12 (D-HWD-11), on the native figure: a transparent px inside the dowel band with opaque px on
            # both sides (left and right, or above and below): a hole the removal or a key-coloured seam left
            al = f[..., 3] > 0
            bys, bxs = np.nonzero(seam | (band & ~fgc & grow(sub, 1)))
            nb = np.zeros_like(al)
            for yy, xx in zip(bys, bxs):
                ny, nx = int((yy - oy) / k) + 1, int((xx - ox) / k) + 1
                if 0 <= ny < al.shape[0] and 0 <= nx < al.shape[1]:
                    nb[ny, nx] = True
            hole_n = 0
            for ny, nx in zip(*np.nonzero(nb & ~al)):
                lr = 0 < nx < al.shape[1] - 1 and al[ny, nx - 1] and al[ny, nx + 1]
                ud = 0 < ny < al.shape[0] - 1 and al[ny - 1, nx] and al[ny + 1, nx]
                hole_n += bool(lr or ud)
            ck["no_seam"] = "ok" if hole_n < SEAM_MAX else f"FAIL {hole_n} native px of hole inside the figure along the dowel"
            counts_seam = {"seam_render_px": seam_render, "seam_native_px": hole_n}
            tc = lambda px, py: [round((px - ox) / k + 1, 2), round((py - oy) / k + 1, 2)]   # noqa: E731
            if g and g.get("drop"):
                grips[name] = {"drop": {"at": tc(*g["at"]), "angle": round(g["angle"], 2), "length": round(g["length"], 1)},
                               "z": "back", "residual": round(g["residual"], 3)}
            elif g and not g.get("guided"):
                pts = [tc(*p) for p in g["pts"]]
                grips[name] = {"at": pts[0], "angle": round(g["angle"], 2), "hand": "n", "z": g["z"],
                               "residual": round(g["residual"], 3), "free": g["free"], "frac": round(g["frac"], 3),
                               "length": round(g["length"], 1), "sticks": g.get("sticks", 1),
                               "foot": round(g["frac"] * g["length"], 2)}
                if g.get("two_hand") and len(pts) > 1:
                    grips[name]["two_hand"] = True
                    grips[name]["second"] = pts[1]
            if kind == "guided":
                for kk in ("measure", "filled", "no_dowel_left", "green_shift"):
                    ck[kk] = ck.get(kk) if kk in ("no_dowel_left", "green_shift") else "n/a"
                ck["measure"] = "n/a (bare fist)" if not ck.get("measure", "").startswith("FAIL") else ck["measure"]
            checks[name] = ck
            counts[name] = {"filled_px": nfill, "bg_px": nbg, "job": lay["job"], **counts_seam}
    names = [n for n in HW.ORDER if n in figs]
    errors: list[str] = []
    if "ready" not in figs:                       # D-HWD-2: a set without READY is placed on the HW READY's anchor
        figs["ready"] = hw_key(meta, im, "ready")
        placed, info = HW.place(figs, ["ready"] + names, errors, cls)
        # D-HWD-10: the HW READY stays in the sheet, body only and with no grip, so hero_drawn can build the
        # bridges out of it; it is never judged or compared (a later job's dowel READY replaces it)
        names = ["ready"] + names
        offs = info["offsets"]
        borrowed = ["ready"]
    else:
        borrowed = []
    if not borrowed:
        placed, info = HW.place(figs, names, errors, cls)
        offs = info["offsets"]
    frames = dict(zip(names, placed))
    for n, (tx, ty) in zip(names, offs):
        g = grips.get(n)
        if not g:
            continue
        sh = lambda p: [round(p[0] + tx, 2), round(p[1] + ty, 2)]   # noqa: E731
        if "drop" in g:
            g["drop"]["at"] = sh(g["drop"]["at"])
        else:
            g["at"] = sh(g["at"])
            if "second" in g:
                g["second"] = sh(g["second"])
    fist_r = max(4.0, 0.75 * fist_w_nat)
    for n, g in grips.items():                     # 3.3 / D-HWD-12: the fist patch, the whole fist round the grip
        if "drop" in g:
            continue
        g["fist"], pieces = fist_px(frames[n], g, hand_set, fist_r)
        if g["fist"]:
            checks[n]["fist_piece"] = "ok" if pieces <= (2 if "second" in g else 1) else f"FAIL {pieces} pieces"
    for e in errors:
        n = e.split(":")[0].split("/")[-1]
        if n in checks:
            checks[n]["place"] = f"FAIL {e}"
    sheet = HW.sheet(frames, names)
    sheet.save(outdir / "battle.png")
    meta_out = {"backend": "user", "tool": "ChatGPT (Drive) dowel render, hwd_cut", "pass": "HW-D", "faces": "left",
                "cell": [80, 80], "foot_row": 76, "grid": [80, 80], "layout": [HW.COLS, (len(names) + HW.COLS - 1) // HW.COLS],
                "poses": names, "grips": grips, "palette": meta["palette"], "hand_colours": meta["hand_colours"],
                "k": kmap, "checks": checks, "fist_r": round(fist_r, 2), "counts": counts, "set": st, "class": cls,
                "tolerance": {kk: round(v, 1) for kk, v in tol.items()}, "borrowed": borrowed}
    (outdir / "battle.json").write_text(json.dumps(meta_out, indent=1))
    return meta_out


def passed(ck: dict) -> bool:
    return all(not str(v).startswith("FAIL") for v in ck.values())


# ---------------------------------------------------------------- selftest (3.4)
def _synth(angle: float, kind: str = "front", st: str = "blade", cap: bool = True, held: bool = True,
           two: bool = False, costume=None, armour: bool = False) -> tuple[np.ndarray, tuple]:
    """A 3-px-grid render: a body blob, a fist, a dowel through it at `angle` (0 = left, 90 = up)."""
    S = 3
    H = W = 400
    rgb = np.zeros((H, W, 3), np.uint8)
    rgb[:] = (255, 0, 255)
    body_c, hand_c, ink = (49, 99, 165), (198, 140, 90), (16, 16, 24)
    yy, xx = np.mgrid[0:H, 0:W]
    torso = ((xx - 200) / 40.0) ** 2 + ((yy - 210) / 70.0) ** 2 <= 1
    rgb[torso] = body_c
    if costume is not None:
        rgb[(np.abs(xx - 200) < 30) & (np.abs(yy - 170) < 10)] = costume
    gx, gy = {"free": (110, 200), "back": (170, 215)}.get(kind, (200, 215))
    a = math.radians(angle)
    d = np.array([-math.cos(a), -math.sin(a)])
    L = 34 * S if st == "blade" else 57 * S
    t0 = -3 * S if st == "blade" else -L / 2
    if kind == "back":
        t0 = -8 * S
    line_t = np.arange(t0, t0 + L)
    fist_r = 9
    dowel = np.zeros((H, W), bool)
    capm = np.zeros((H, W), bool)
    for t in line_t:
        for p in np.linspace(-S, S, 7):
            x = int(round(gx + d[0] * t - d[1] * p))
            y = int(round(gy + d[1] * t + d[0] * p))
            if 0 <= x < W and 0 <= y < H:
                dowel[y, x] = True
                if t >= t0 + L - 2 * S:
                    capm[y, x] = True
    fist = ((xx - gx) ** 2 + (yy - gy) ** 2) <= fist_r ** 2
    if two:
        g2 = (gx + d[0] * 18, gy + d[1] * 18)
        fist |= ((xx - g2[0]) ** 2 + (yy - g2[1]) ** 2) <= fist_r ** 2
    if kind == "back":
        rgb[dowel & ~torso] = (0, 255, 0)
        rgb[capm & ~torso] = (0, 255, 255)
    else:
        rgb[dowel] = (0, 255, 0)
        if cap:
            rgb[capm] = (0, 255, 255)
    if armour:
        arm = (np.abs(xx - (gx + d[0] * 30)) < 8) & (np.abs(yy - (gy + d[1] * 30)) < 8)
        rgb[arm] = hand_c
    if held:
        rgb[fist] = hand_c
    rgb[grow(~torso, 1) & torso] = ink
    return rgb, (0, 0, W, H)


def selftest() -> int:
    pal = np.array([(16, 16, 24), (49, 99, 165), (198, 140, 90), (90, 132, 82), (240, 240, 240)], np.uint8)
    tol = tolerances(pal)
    hand_cols = {(198, 140, 90), (16, 16, 24)}
    fails = 0

    def run(rgb, box, kind, st="blade"):
        fg = C.figure_mask(rgb)
        dm, cap = dowel_mask(rgb, fg, pal, tol)
        pi = palette_index(rgb, pal)
        ish = np.array([tuple(int(v) for v in c) in hand_cols for c in pal] + [False])
        hand_idx = ish[np.where(pi < 0, len(pal), pi)] & fg & ~dm
        return measure(rgb, fg, fg & ~dm, dm, cap, box, kind, st, 3.0, pal, hand_idx, 6 * 3.0), dm, fg

    def safe(name, f):
        try:
            f()
        except KeyFail as e:
            check(name, False, str(e))

    def check(name, ok, msg=""):
        nonlocal fails
        print(("ok   " if ok else "FAIL ") + name + (f"  {msg}" if msg else ""))
        fails += 0 if ok else 1

    for i in range(32):
        a = i * 11.25
        try:
            g, _dm, _fg = run(*_synth(a), "front")
            da = abs((g["angle"] - a + 180) % 360 - 180)
            pt = g["pts"][0]
            check(f"angle {a:6.2f}", da <= 1.0 and abs(pt[0] - 200) <= 6 and abs(pt[1] - 215) <= 6,
                  f"got {g['angle']:.2f} at {pt[0]:.0f},{pt[1]:.0f} z {g['z']}")
        except KeyFail as e:
            check(f"angle {a:6.2f}", False, str(e))
    g, _, _ = run(*_synth(200, "front"), "front")
    check("front over the torso", g["z"] == "front" and not g["free"], g["z"])
    g, _, _ = run(*_synth(20, "free"), "front")
    check("free (over magenta)", g["z"] == "front" and g["free"], f"{g['z']} free {g['free']}")
    try:
        g, _, _ = run(*_synth(180, "back"), "back")
        check("back (behind the torso)", g["z"] == "back", g["z"])
    except KeyFail as e:
        check("back (behind the torso)", False, str(e))
    g, _, _ = run(*_synth(70, "front", two=True), "two_hand")
    check("two hands", len(g["pts"]) == 2, str(g["pts"]))
    g, _, _ = run(*_synth(90, "front", st="staff"), "front", "staff")
    check("staff mid grip", abs(g["frac"] - 0.5) < 0.1, f"frac {g['frac']:.2f}")
    for name, kw, want in (("missing cap", {"cap": False}, "cap"), ("unheld", {"held": False}, "not held")):
        try:
            run(*_synth(30, **kw), "front")
            check(name, False, "no failure")
        except KeyFail as e:
            check(name, want in str(e), str(e))
    g, _, _ = run(*_synth(5, "free", held=False), "drop")
    check("drop on the ground", g.get("drop") and abs((g["angle"] - 5 + 180) % 360 - 180) < 1.5, str(g))
    rgb, box = _synth(30)
    fg = C.figure_mask(rgb)
    core, _ = dowel_mask(rgb, fg, pal, tol)
    ring = grow(core, 1) & ~core & fg
    bl = rgb.copy()
    bl[ring] = ((rgb[ring].astype(int) + 3 * np.array([0, 255, 0])) // 4).astype(np.uint8)   # a 3/4 green blend
    dm2, _ = dowel_mask(bl, C.figure_mask(bl), pal, tol)
    blend = ring & (dist(bl, GREEN) <= tol["green"])
    check("fringe blend joins the dowel", bool((dm2 & blend).sum() >= 0.9 * blend.sum()), f"{int((dm2 & blend).sum())}/{int(blend.sum())}")
    rgb, box = _synth(30, costume=(90, 132, 82))
    fg = C.figure_mask(rgb)
    dm, _ = dowel_mask(rgb, fg, pal, tol)
    costume = np.all(rgb == (90, 132, 82), -1)
    check("green costume never dowel", not (dm & costume).any(), f"{int((dm & costume).sum())} px")
    rgb, box = _synth(0, armour=True)
    try:
        g, _, _ = run(rgb, box, "front")
        check("armoured arm is not a second grip", abs(g["pts"][0][0] - 200) <= 6, str(g["pts"]))
    except KeyFail as e:
        check("armoured arm is not a second grip", False, str(e))
    rgb, box = _synth(200, "front")
    fg = C.figure_mask(rgb)
    dm, _ = dowel_mask(rgb, fg, pal, tol)
    clean, fgc, filled = remove(rgb, fg, dm, pal)
    left, _ = dowel_mask(clean, fgc, pal, tol)
    check("removal leaves no dowel", not left.any() and filled.any(), f"{int(left.sum())} left, {int(filled.sum())} filled")
    two = rgb.copy()
    two[20:26, 60:200] = (0, 255, 0)
    two[20:26, 60:66] = (0, 255, 255)
    two[20:26, 200:205] = (198, 140, 90)
    try:
        run(two, box, "front")
        check("two dowels fail", False, "no failure")
    except KeyFail as e:
        check("two dowels fail", "dowels" in str(e), str(e))
    print(f"{fails} failures")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "selftest":
        return selftest()
    if len(argv) >= 5 and argv[0] == "cut":
        cls, st = argv[1], argv[2]
        rest = argv[3:]
        jobs = [(Path(rest[i]), Path(rest[i + 1])) for i in range(0, len(rest), 2)]
        m = cut(cls, st, jobs)
        bad = {n: {k: v for k, v in c.items() if str(v).startswith("FAIL")} for n, c in m["checks"].items()}
        bad = {n: v for n, v in bad.items() if v}
        print(f"{cls}/{st}: {len(m['checks'])} keys, {len(m['checks']) - len(bad)} pass; k {m['k']}")
        for n, v in bad.items():
            print(f"  {n}: {v}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
