"""Pass HW-S (sword hold, WP1): the grip record's selftest on synthetic fists (hero_hw_grip.py `selftest`).

Drawn blobs with a known centre, box and forearm go through the pixel rules of hero_hw_grip_snap.py (the snap, the
box and its clamp, the rejects, the "open?" flag, the fist mask, the arrows, the mechanical forearm) and through
hero_hw_grip_propose.gather and hero_hw_grip_blobs.blobs; hero_hw_grip_selftest_apply.py then runs the merge, apply
and check rules on a hand-written proposal. No file of the repo is read.
HW-F F1: hero_hw_grip_selftest_scope.py runs the profile sets (scope, the record's `ready` as context, `apply --add`).
"""
from __future__ import annotations

import numpy as np

from gen import hero_hw_grip_blobs as GB
from gen import hero_hw_grip_propose as GP
from gen import hero_hw_grip_snap as GS

HAND = [[200, 150, 100], [160, 110, 70]]
INK, CLOTH = (16, 16, 16, 255), (60, 60, 160, 255)


def disc(a: np.ndarray, cx: float, cy: float, r: float, colour) -> np.ndarray:
    """Paints the px whose centre is within r of (cx, cy); returns their mask."""
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    m = (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r
    a[m] = colour
    return m


def fist(a: np.ndarray, cx: float, cy: float, r: float = 3.6) -> np.ndarray:
    """A closed fist: an ink ring, a two-colour hand disc and one dither hole at its centre px. Returns the disc."""
    disc(a, cx, cy, r + 1.0, INK)
    m = disc(a, cx, cy, r, (*HAND[0], 255))
    a[int(cy) + 1:, :][m[int(cy) + 1:, :]] = (*HAND[1], 255)       # the lower half in the second hand colour
    a[int(cy), int(cx)] = CLOTH
    return m


def cell() -> tuple[np.ndarray, np.ndarray]:
    """(a frame, its fist's disc): a torso, a closed fist at (20.5, 40.5) on a sleeve, a far speck, a long bar and an
    open hand of three fingers."""
    a = np.zeros((80, 80, 4), np.uint8)
    a[20:60, 34:50] = CLOTH                     # the torso
    a[39:42, 24:34] = CLOTH                     # a sleeve from the torso to the fist: the forearm, pointing left
    m = fist(a, 20.5, 40.5)
    a[5:7, 5:7] = (*HAND[0], 255)               # 4 px: no hand
    a[66:69, 30:55] = (*HAND[0], 255)           # a bar 25 x 3: an arm of the hand's colour
    for x in (60, 63, 66):
        a[20:28, x] = (*HAND[0], 255)           # an open hand: 24 px in a 7 x 8 box
    return a, m


def _pixels() -> list[str]:
    fails = []
    a, m = cell()
    c = GS.candidate(a, HAND, (22.0, 39.5))
    px = int(m.sum()) - 1
    if not c["ok"] or c["fist"] != [20.5, 40.5] or c["box"] != [17, 37, 23, 43] or c["px"] != px or c["open"]:
        fails.append(f"snap and box of the fist: {c} (px {px})")
    elif not 0.45 <= c["fill"] == round(px / 49, 3):
        fails.append(f"fill: {c['fill']}")
    raw, mask = GS.hand_mask(a, HAND)
    if raw[40, 20] or not mask[40, 20] or not mask[40, 16] or mask[40, 10] or not (mask <= (a[..., 3] > 0)).all():
        fails.append("the mask: the dither hole and the ink ring belong to it, transparent px never")
    for seed, why in (((70.0, 70.0), "no hand px"), ((6.0, 6.0), "under 8"), ((27.0, 40.5), "from the seed")):
        r = GS.candidate(a, HAND, seed)
        if r["ok"] or why not in r["why"]:
            fails.append(f"reject at {seed}: {r} (wanted {why!r})")
    bar = GS.candidate(a, HAND, (42.5, 67.5))
    if not bar["ok"] or bar["raw"] != [11, 3] or [bar["box"][2] - bar["box"][0], bar["box"][3] - bar["box"][1]] != [8, 3]:
        fails.append(f"the clamp: an 11 x 3 px run becomes 9 x 4: {bar}")
    elif not bar["open"]:
        fails.append("a side over 9 px is not flagged open?")
    palm = GS.candidate(a, HAND, (63.5, 24.0))
    if not palm["ok"] or not palm["open"] or palm["fill"] >= GS.MIN_FILL or max(palm["raw"]) > GS.SIDE[1]:
        fails.append(f"an open hand (fill under 0.45) is not flagged open?: {palm}")
    over = GS.over_mask(a, HAND, c["box"])
    ys, xs = np.nonzero(over)
    if not (over[m].all() and over[40, 20] and (a[..., 3][over] > 0).all() and 8 <= over.sum() <= 81
            and xs.min() >= 16 and xs.max() <= 24 and ys.min() >= 36 and ys.max() <= 44):
        fails.append(f"over_mask: {int(over.sum())} px, x {xs.min()}..{xs.max()}, y {ys.min()}..{ys.max()}")
    extra = GS.over_mask(a, HAND, c["box"], [{"rect": [34, 20, 36, 22], "why": "test"}])
    if int(extra.sum()) != int(over.sum()) + 9 or GS.over_mask(a, HAND, None).any():
        fails.append("over_mask: an over_extra rect adds its opaque px; no box, no mask")
    return fails


def _angles() -> list[str]:
    fails = []
    if [GS.fore_of(k) for k in (1, 5, 9, 13)] != [180.0, 270.0, 0.0, 90.0]:
        fails.append("fore_of: the arrow runs fist -> elbow, fore is the opposite way")
    if any(GS.arrow_of(GS.fore_of(k)) != k for k in range(1, 17)):
        fails.append("arrow_of does not invert fore_of")
    vecs = [tuple(round(v, 6) for v in GS.arrow_vec(k)) for k in (1, 5, 9, 13)]
    if vecs != [(-1.0, 0.0), (0.0, -1.0), (1.0, 0.0), (0.0, 1.0)]:
        fails.append(f"arrow_vec: 1 left, 5 up, 9 right, 13 down: {vecs}")
    a = np.zeros((80, 80, 4), np.uint8)
    a[20:60, 40:56] = CLOTH
    fist(a, 20.5, 40.5)
    a[39:42, 22:40] = (*HAND[0], 255)           # a bare forearm of the hand's colour, from the fist to the torso
    me = GS.mech(a, HAND, [20.5, 40.5])
    if me["fore"] != 0.0 or me["forearm"] is None or min(me["forearm"], 180 - me["forearm"]) > 10:
        fails.append(f"mech: a forearm running right from the fist points screen-left (fore 0): {me}")
    return fails


def _candidates() -> list[str]:
    fails = []
    a = np.zeros((80, 80, 4), np.uint8)
    a[20:60, 32:48] = CLOTH
    fist(a, 20.5, 40.5)
    fist(a, 58.5, 44.5)
    masks = GS.hand_mask(a, HAND)
    seeds = [("placement", (21.0, 41.0)), ("labels", (19.5, 39.5)), ("labels", (70.0, 10.0))]
    cands, rej = GP.gather(a, HAND, seeds, masks)
    if len(cands) != 1 or [s["from"] for s in cands[0]["seeds"]] != ["placement", "labels"]:
        fails.append(f"gather: two seeds on one fist are one candidate: {cands}")
    if len(rej) != 1 or rej[0]["from"] != ["labels"] or "no hand px" not in rej[0]["why"]:
        fails.append(f"gather: the far seed is rejected with its reason: {rej}")
    ref = GB.reference([(a, cands[0])], HAND)
    more = GB.blobs(a, HAND, masks, cands, ref, 3, 76)
    if len(more) != 1 or more[0]["fist"] != [58.5, 44.5] or more[0]["seeds"][0]["from"] != "blob":
        fails.append(f"blobs: the second fist is found once, the first not again: {more}")
    if GB.blobs(a, HAND, masks, cands, ref, 0, 76):
        fails.append("blobs: no room, no blob")
    both = GP._number(more + cands)
    if [(c["n"], c["fist"][0]) for c in both] != [(1, 20.5), (2, 58.5)]:
        fails.append("candidates are numbered left to right")
    return fails


def _carried() -> list[str]:
    """Fix round 2: a bridge with a `derived: true` native patch painted on after the warp still carries key A's
    points through the bridge's coordinate image; without the patch given, such a frame reads `direct`."""
    from gen import kneel_bridge as KB
    a, b = np.zeros((80, 80, 4), np.uint8), np.zeros((80, 80, 4), np.uint8)
    a[20:77, 30:46], b[40:77, 30:46] = CLOTH, CLOTH                 # a standing block and a kneeling one
    img = KB.reink(KB.clear_border(KB.toward(a, b, 0.35, KB.options(None, "selftest")), 76), a, None)
    built = img.copy()
    built[50, 38] = INK                                             # the patched px
    fr = {"ready": (a,), "kneel": (b,), "kneel_in1": (built,)}
    spec, pt = ("bridge", "ready", "kneel", 0.35), [[38.0, 22.0]]

    def paint(im):
        out = im.copy()
        out[50, 38] = INK
        return out
    plain, how0 = GP.carried(spec, fr, "kneel_in1", 76, pt)
    moved, how1 = GP.carried(spec, fr, "kneel_in1", 76, pt, paint)
    if how0 == "bridge" or how1 != "bridge" or plain != pt or moved == pt:
        return [f"carried: a derived patch keeps the bridge's carry: {how0!r} {plain}, {how1!r} {moved}"]
    return []


def selftest() -> list[str]:
    from gen import hero_hw_grip_selftest_apply as SA
    from gen import hero_hw_grip_selftest_scope as SS      # HW-F F1: the other attack profiles' sets
    return _pixels() + _angles() + _candidates() + _carried() + SA.selftest() + SS.selftest()
