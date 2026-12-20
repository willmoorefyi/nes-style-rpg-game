"""sprite_lint's four checks (motion jump, prop side swap, limb count, stray strip) over one sheet's native frames.

Every threshold below was calibrated on the committed monster atlas of 2026-12-09 (int-msr, 140 sheets): the 13
defects the user found by eye as the positives, the other sheets (less the palette variants of a defective base) as the
negatives; the calibration report is /tmp/sprite_lint/calibration.md (not tracked). Values are fractions of the idle's
opaque height H or width W unless noted. A flag is `{check, severity, reason, value}`; severity `error`, `warn`
or `info` (a weak signal, listed but not counted as a flag)."""
from __future__ import annotations

import numpy as np

from gen.sprite_lint_atlas import KEYS, bbox, chamfer, erode, label8, opening, shape_of

# --- motion jump: symmetric mean chamfer distance between consecutive frames (bottom row and x centroid aligned) / H,
# divided by the transition's 90th percentile over the calibration atlas (the pipeline's own key -> tween jumps, e.g.
# atk_mid > attack, are normal; a pair is flagged when it jumps clearly more than most sheets' same pair).
MOTION_P90 = {"idle>atk_wind1": 0.0028, "atk_wind1>atk_wind2": 0.0292, "atk_wind2>atk_mid": 0.0258,
              "atk_mid>attack": 0.0626, "attack>atk_follow": 0.0214, "atk_follow>atk_recover": 0.0174,
              "idle>hurt_in1": 0.0035, "hurt_in1>hurt_in2": 0.0298, "hurt_in2>hurt": 0.0012,
              "idle>kneel_in1": 0.0096, "kneel_in1>kneel_in2": 0.0247, "kneel_in2>kneel": 0.0068,
              "kneel>kneel_b": 0.0004, "idle>cast_gather": 0.0015, "cast_gather>cast_rise": 0.0235,
              "idle>charge": 0.0402, "idle>spc_wind": 0.0031, "spc_wind>special": 0.0212,
              "spc_release>spc_recover": 0.0027}
MOTION_P90_DEFAULT = 0.025
MOTION_MIN = 0.030          # an absolute floor (fraction of H): small pairs never flag however rare
MOTION_ERR, MOTION_WARN = 2.0, 1.6   # x the pair's P90: pirate wind2>mid 2.2, white_shark 9-11; 1.6 lets grey_alpha in
# the kneel bridge's swap step (kneel_in1 -> kneel_in2) is a reviewed 0.65 x idle-key jump by design (KT2-A): warn only
MOTION_WARN_ONLY = ("kneel",)

# --- prop side swap: per palette colour (>= 12 px and 0.4 % of the figure in both frames), the centroid's x offset
# from the torso (the opened core of the silhouette) / its width, idle vs each attack frame; a colour that crosses the
# torso by SIDE_ERR (both sides at least SIDE_MIN) is a prop (or arm) that changed hands. Legit over-the-shoulder
# wind-ups also cross (minotaur, ogre): the reason names the colour so the reviewer can tell.
# measured: fire_gigas 0.50, ogre_mage 0.57, minotaur_zombie 0.43, sahagin_chief 0.26; the top negatives 0.75-0.78
SIDE_MIN, SIDE_ERR, SIDE_WARN = 0.04, 0.38, 0.25
SIDE_FRAMES = ("atk_wind2", "atk_mid", "attack", "atk_follow", "atk_recover", "attack_raise", "atk_swing", "special")
CORE_R = 0.06

# --- limb count: extremity tips of the silhouette (peaks of the max radius per 64 angle bins around the torso with a
# prominence of LIMB_PROM x H), and opaque pieces; a drawn key whose count is off by LIMB_DELTA from the idle AND from
# every other drawn key by LIMB_MARGIN (so a pose that merely folds a limb is not flagged) is suspicious. On this
# art the counts are close to noise (a sweep of prominence 0.05-0.10 x delta 1-3 x margin 1-2 caught at best 2 of the
# 4 limb defects for 36-49 negative sheets, or 1 for 16), so the check reports `info` only; the reviewer counts limbs.
LIMB_PROM, LIMB_DELTA, LIMB_MARGIN, LIMB_BINS = 0.07, 2, 2, 64
PIECE_MIN = 0.003           # share of the figure: a smaller detached piece is a speck (reported by the strip check)

# --- stray strip: per non-outline colour, the longest thin component (thickness = area / length <= STRIP_T px) as a
# fraction of H; a frame whose strip is STRIP_ERR longer than the idle's same-colour strip has a band the idle lacks.
STRIP_T, STRIP_ERR, STRIP_WARN = 4.0, 0.55, 0.40
SPECK_MAX = 3               # px: detached pieces this small that the idle lacks are specks


class Sheet:
    """One sheet's frames (native RGBA by name) and sequences, plus the idle's size."""

    def __init__(self, sid: str, frames: dict[str, np.ndarray], sequences: dict[str, list[str]], floating=False):
        self.sid, self.frames, self.sequences, self.floating = sid, frames, sequences, floating
        self.grips: dict[str, dict] = {}        # pass HW sheets only (sprite_lint.dir_sheet)
        self.masks = {k: v[..., 3] > 0 for k, v in frames.items()}
        y0, y1, x0, x1 = bbox(self.masks["idle"])
        self.H, self.W = y1 - y0 + 1, x1 - x0 + 1


def flag(check: str, severity: str, reason: str, value: float) -> dict:
    return {"check": check, "severity": severity, "reason": reason, "value": round(float(value), 3)}


def check_motion(s: Sheet) -> list[tuple[str, dict]]:
    out = []
    for seq, names in s.sequences.items():
        for a, b in zip(names, names[1:]):
            d = chamfer(s.masks[a], s.masks[b]) / s.H
            ratio = d / MOTION_P90.get(f"{a}>{b}", MOTION_P90_DEFAULT)
            if d < MOTION_MIN or ratio < MOTION_WARN:
                continue
            sev = "error" if ratio >= MOTION_ERR and seq not in MOTION_WARN_ONLY else "warn"
            out.append((b, flag("motion", sev, f"{seq}: {a} -> {b} jumps {d:.3f} H ({ratio:.1f}x the usual)", ratio)))
    return out


def _colour_key(a: np.ndarray) -> np.ndarray:
    return (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]


def _colour_sides(rgba: np.ndarray) -> dict[int, float]:
    m = rgba[..., 3] > 0
    ys, xs = np.nonzero(m)
    core = opening(m, max(2, int(CORE_R * (np.ptp(ys) + 1))))
    cx_ = np.nonzero(core if core.sum() > 0.2 * m.sum() else m)[1]
    cx, w = cx_.mean(), np.ptp(cx_) + 1
    key = _colour_key(rgba)
    k = key[m]
    out = {}
    for col, n in zip(*np.unique(k, return_counts=True)):
        if n >= max(12, 0.004 * m.sum()):
            out[int(col)] = float((np.nonzero((key == col) & m)[1].mean() - cx) / w)
    return out


def check_side(s: Sheet) -> list[tuple[str, dict]]:
    base = _colour_sides(s.frames["idle"])
    out = []
    for f in SIDE_FRAMES:
        if f not in s.frames:
            continue
        cur, best = _colour_sides(s.frames[f]), (0.0, 0, 0.0, 0.0)
        for col, a in base.items():
            b = cur.get(col)
            if b is not None and a * b < 0 and min(abs(a), abs(b)) >= SIDE_MIN and abs(a - b) > best[0]:
                best = (abs(a - b), col, a, b)
        if best[0] >= SIDE_WARN:
            sev = "error" if best[0] >= SIDE_ERR else "warn"
            side = lambda v: "left" if v < 0 else "right"   # noqa: E731
            why = (f"colour #{best[1]:06x} moves from the torso's {side(best[2])} ({best[2]:+.2f} W) in idle to its "
                   f"{side(best[3])} ({best[3]:+.2f} W): a prop changing hands?")
            out.append((f, flag("side", sev, why, best[0])))
    return out


def tips(m: np.ndarray, H: int) -> int:
    """Silhouette extremities: prominent peaks of the max boundary radius per angle bin around the torso."""
    core = opening(m, max(2, int(0.12 * H)))
    cy, cx = np.nonzero(core if core.sum() > 0.1 * m.sum() else m)
    by, bx = np.nonzero(m & ~erode(m, 1))
    ang = ((np.arctan2(by - cy.mean(), bx - cx.mean()) + np.pi) / (2 * np.pi) * LIMB_BINS).astype(int) % LIMB_BINS
    r = np.zeros(LIMB_BINS)
    np.maximum.at(r, ang, np.hypot(by - cy.mean(), bx - cx.mean()))
    for i in range(LIMB_BINS):
        if r[i] == 0:
            r[i] = max(r[i - 1], r[(i + 1) % LIMB_BINS])
    n, thr = 0, LIMB_PROM * H
    for i in range(LIMB_BINS):
        if r[i] >= r[i - 1] and r[i] > r[(i + 1) % LIMB_BINS]:
            drop = []
            for step in (1, -1):
                lo, j = r[i], i
                for _ in range(LIMB_BINS):
                    j = (j + step) % LIMB_BINS
                    lo = min(lo, r[j])
                    if r[j] > r[i]:
                        break
                drop.append(r[i] - lo)
            n += min(drop) >= thr
    return n


def pieces(m: np.ndarray, min_px: int) -> int:
    lab, _ = label8(m)
    return int((np.bincount(lab.ravel())[1:] >= min_px).sum())


def check_limbs(s: Sheet) -> list[tuple[str, dict]]:
    keys = [k for k in s.frames if k in KEYS and k != "kneel"]
    area = int(s.masks["idle"].sum())
    t = {k: tips(s.masks[k], s.H) for k in keys}
    p = {k: pieces(s.masks[k], max(4, int(PIECE_MIN * area))) for k in keys}
    out = []
    for k in keys:
        if k == "idle":
            continue
        for name, val in (("extremities", t), ("pieces", p)):
            others = [val[g] for g in keys if g != k]
            d = val[k] - val["idle"]
            m = LIMB_MARGIN if name == "extremities" else 1
            outlier = val[k] - max(others) >= m or min(others) - val[k] >= m
            if abs(d) >= (LIMB_DELTA if name == "extremities" else 1) and outlier:
                more = "more" if d > 0 else "fewer"
                why = f"{val[k]} {name} vs {val['idle']} in idle ({more} than every other key): an extra or missing limb?"
                out.append((k, flag("limbs", "info", why, d)))
    return out


def _strips(rgba: np.ndarray, H: int) -> dict[int, float]:
    m = rgba[..., 3] > 0
    edge = m & ~erode(m, 1)
    lum = rgba[..., :3].astype(float) @ [0.3, 0.59, 0.11]
    key, out = _colour_key(rgba), {}
    cols, n = np.unique(key[edge], return_counts=True)
    ink = int(cols[n.argmax()]) if len(n) else -1
    for c in np.unique(key[m]).tolist():
        sel = (key == c) & m
        if c == ink or lum[sel][0] < 40:   # the outline (the edge's commonest colour) and the near-black ink
            continue
        lab, _ = label8(sel)
        cnt = np.bincount(lab.ravel())
        best = 0.0
        for j in (np.nonzero(cnt[1:] >= 8)[0] + 1).tolist():
            L, T, _, _ = shape_of(*np.nonzero(lab == j))
            if T <= STRIP_T:
                best = max(best, L / H)
        out[c] = best
    return out


def check_strip(s: Sheet) -> list[tuple[str, dict]]:
    base = _strips(s.frames["idle"], s.H)
    idle_specks = pieces(s.masks["idle"], 1) - pieces(s.masks["idle"], SPECK_MAX + 1)
    out = []
    for k in s.frames:
        if k == "idle" or k.startswith("idle_"):
            continue
        cur = _strips(s.frames[k], s.H)
        d, c = max(((v - base.get(c, 0.0), c) for c, v in cur.items()), default=(0.0, 0))
        if d >= STRIP_WARN:
            sev = "error" if d >= STRIP_ERR else "warn"
            out.append((k, flag("strip", sev, f"a thin band of #{c:06x} {cur[c]:.2f} H long that the idle lacks", d)))
        specks = pieces(s.masks[k], 1) - pieces(s.masks[k], SPECK_MAX + 1)
        if specks > idle_specks:
            why = f"{specks} detached speck(s) of <= {SPECK_MAX} px (idle {idle_specks})"
            out.append((k, flag("strip", "info", why, specks)))
    return out


def check_grip(s: Sheet) -> list[tuple[str, dict]]:
    """Pass HW (plan 2.4): a held grip sits on its fist (opaque body within GRIP_R px), so the overlaid weapon never
    floats off the hand; and a one-hand grip stays in the same hand (`n`) through the sheet."""
    out = []
    hands = {g.get("hand", "n") for g in s.grips.values() if "at" in g and not g.get("two_hand")}
    for f, g in s.grips.items():
        if f not in s.frames or "at" not in g or g.get("float"):     # (pass RA: a floating rod is on no fist, hero_grip_float.py)
            continue
        x, y = g["at"]
        m = s.masks[f]
        y0, y1, x0, x1 = max(0, int(y - GRIP_R)), int(y + GRIP_R) + 1, max(0, int(x - GRIP_R)), int(x + GRIP_R) + 1
        if not m[y0:y1, x0:x1].any():
            out.append((f, flag("grip", "error", f"the grip at ({x:.0f}, {y:.0f}) has no fist within {GRIP_R} px", 1.0)))
    if len(hands) > 1:
        out.append(("idle", flag("grip", "error", f"one-hand grips change hands across the sheet ({sorted(hands)})", 1.0)))
    return out


GRIP_R = 2.5
CHECKS = (check_motion, check_side, check_limbs, check_strip, check_grip)


def lint(s: Sheet) -> dict[str, list[dict]]:
    """{frame: [flag, ...]} for one sheet, frames and flags in a fixed order."""
    res: dict[str, list[dict]] = {}
    for fn in CHECKS:
        for frame, fl in fn(s):
            res.setdefault(frame, []).append(fl)
    return {f: res[f] for f in s.frames if f in res}
