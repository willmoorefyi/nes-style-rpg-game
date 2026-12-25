"""Pass HW, D-HW42 (docs/HERO_WEAPON_PLAN.md): the parts of the rod-copy import that are not one rod per key.

  fist_grips   layout grip kind `fist`: a key with no weapon and no marker (the punch sheet) takes its grip from the
               drawn punching fist, so a claw sits on it. The fist is the hand-colour patch above the waist that
               reaches farthest toward the facing side (heroes face left); one patch is taken as it is, none refuses.
  type_grips   body once, grips many: a job row's `rods: {<type>: {file, sha256}}` are copies of the same sheet with
               another weapon type's rod (knife, fencing, heavy, pole). Only the grip is read from a copy: its figures
               are matched to the job's keys, the rod read by hero_grip_rod (the fist gap nearest the sword copy's
               grip), and the reading stored as `grips[key].types[<type>] = {at, angle, rod_length, frac}` in the body
               frame's cell px. Gates per key: the copy's figure is the body's (silhouette IoU), the grip is the
               sword's hand (distance) at about its angle. A failing key refuses the import unless the recipe says
               `types: {<type>: {<key>: sword}}` (the sword copy's grip stands for that type on that key).
  python3 -I assets-src/gen/hero_hw_types.py selftest
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from gen import hero_hand as HH

TYPES = ("knife", "fencing", "heavy", "pole")
IOU_MIN = 0.80    # the copy's figure against the sword copy's, bbox to bbox
NEAR_PX = 7.0     # native px: a type's grip this far from the sword's is another hand (or another pose). Moved once,
                  # 6 -> 7, on the knight's calibration (2026-12-17): OFFHAND's heavy copy redrew the arm 6.0 px off;
                  # the grip point is the body's own fist either way, and the knight's two hands are 15+ px apart
FLIP_DEG = 150.0  # a type rod this far off the sword's angle is the same hold with its tip read at the other end
SWORD_FIX_MIN = 3.0     # native px: the type copies' fist this far from a gapless sword reading moves the sword's
SWORD_FIX_SPREAD = 2.5  # ... when they agree within this
NEAR_DEG = {"pole": 20.0}
NEAR_DEG_DEFAULT = 12.0
WAIST = 0.42      # share of the figure's height, from its feet, below which a hand-colour patch is a boot, not a hand
FIST_MIN = HH.MIN_PX


def fist_at(cell: np.ndarray, cols) -> tuple[list[float] | None, str]:
    """(the punching fist's point in cell px, why): the left end of the leftmost hand patch above the waist."""
    op = cell[..., 3] > 0
    if not op.any():
        return None, "an empty cell"
    rows = np.nonzero(op.any(1))[0]
    top, bot = int(rows.min()), int(rows.max())
    waist = bot - WAIST * (bot - top + 1)
    lab = HH._label8(HH._mask(cell, cols))
    best = None
    for i in range(1, int(lab.max()) + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < FIST_MIN or ys.mean() > waist:
            continue
        if best is None or xs.min() < best[0]:
            sel = xs <= xs.min() + 3
            best = (int(xs.min()), [float(xs[sel].mean()), float(ys[sel].mean())], len(xs))
    if best is None:
        return None, "no hand-colour patch above the waist"
    return best[1], f"a {best[2]} px hand patch"


def fist_grips(cls: str, frames: dict, grips: dict, names: list[str], cols, prior: dict, log: list[str],
               errors: list[str]) -> None:
    for n in names:
        seed, why = fist_at(frames[n], cols)
        if seed is None:
            errors.append(f"{cls}/{n}: kind `fist`: {why} (mark it: kind front + a locked recipe grip)")
            continue
        h = HH.settle(frames[n], seed, cols)
        at = [round(float(v), 2) for v in (h["fist"] if h.get("ok") else seed)]
        grips[n] = {"at": at, "angle": float(prior.get(n, 0.0)), "hand": "n", "z": "front", "residual": 0.0,
                    "lock": True, "fist_kind": True,
                    "fit": {"ok": True, "forearm": h.get("forearm"), "prox": h.get("prox", at), "offset": 0.0,
                            "align": "locked", "n": h.get("n", 0)}}
        log.append(f"{cls}/{n}: kind `fist`: the punching fist at {at} ({why})")


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    """IoU of two masks, each cropped to its bbox, `b` resized (nearest) to `a`'s box."""
    def crop(m):
        ys, xs = np.nonzero(m)
        return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    a, b = crop(a), crop(b)
    yi = np.minimum((np.arange(a.shape[0]) * b.shape[0] / a.shape[0]).astype(int), b.shape[0] - 1)
    xi = np.minimum((np.arange(a.shape[1]) * b.shape[1] / a.shape[1]).astype(int), b.shape[1] - 1)
    b = b[yi][:, xi]
    return float((a & b).sum()) / max(1, int((a | b).sum()))


REG_REACH = 48    # native px: how far a kept copy's figure is searched round the base figure's place (RA-I-115)


def register(a: np.ndarray, b: np.ndarray, k: float) -> tuple[float, tuple[int, int]]:
    """(IoU, (dx, dy)): the best IoU of mask `b` laid on mask `a` at one scale by a shift alone, and that shift in
    render px (`a`'s px (x, y) is `b`'s (x + dx, y + dy)), searched REG_REACH native px either way (`k`: render px a
    native px). `_iou` fits bbox to bbox, so a leftover of an erased rod far out one side (a level pole through the
    fist) stretches one figure over the other; here the leftover costs its own px only."""
    step = max(1, int(round(k / 2)))
    ax0, ay0, ax1, ay1 = _bbox(a)
    bx0, by0, bx1, by1 = _bbox(b)
    x0, y0, x1, y1 = min(ax0, bx0), min(ay0, by0), max(ax1, bx1), max(ay1, by1)
    sa, sb = a[y0:y1 + 1:step, x0:x1 + 1:step], b[y0:y1 + 1:step, x0:x1 + 1:step]
    r = int(np.ceil(REG_REACH * k / step))
    h, w = sa.shape[0] + r, sa.shape[1] + r
    fa, fb = np.fft.rfft2(sa.astype(np.float32), (h, w)), np.fft.rfft2(sb.astype(np.float32), (h, w))
    inter = np.rint(np.fft.irfft2(np.conj(fa) * fb, (h, w)))           # inter[dy, dx] = sum a(y, x) b(y + dy, x + dx)
    na, nb = float(sa.sum()), float(sb.sum())
    best = (-1.0, 0, (0, 0))
    for dy in range(-r, r + 1):
        row = inter[dy % h]
        for dx in range(-r, r + 1):
            i = float(row[dx % w])
            v = (round(i / max(1.0, na + nb - i), 4), -(dx * dx + dy * dy), (dx * step, dy * step))
            if v > best:
                best = v
    return best[0], best[2]


def _bbox(m: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.nonzero(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def _tidy(m: np.ndarray, k: float) -> np.ndarray:
    """A figure mask without its loose specks: a piece under 2 x 2 native px that does not touch the largest piece,
    or one under 6 x 6 that lies more than 6 native px from it (an erased rod's leftover edge px, a tip drawn in a
    colour off the marker's)."""
    from gen.pixelize import components
    lab, n = components(m)
    if n < 2:
        return m
    sizes = np.bincount(lab.ravel())[1:]
    big = lab == int(sizes.argmax()) + 1
    keep = big.copy()
    r = int(round(6 * k))
    for i, s in enumerate(sizes):
        if s < 4 * k * k or (lab == i + 1)[big].any():
            continue
        ys, xs = np.nonzero(lab == i + 1)
        near = big[max(0, ys.min() - r):ys.max() + r + 1, max(0, xs.min() - r):xs.max() + r + 1].any()
        if s >= 36 * k * k or near:
            keep |= lab == i + 1
    return keep


def prep_copy(copy: np.ndarray, lay: dict, tidy: bool = False):
    """(fg, boxes, masks | None, error): a type copy's figures matched to the job's keys. `tidy` (a new class's
    copies, pass RA): loose specks of an erased rod are dropped from each figure."""
    from gen import hero_grip_rod as GR
    from gen import hero_hw as HW
    from gen import monster_sheet_cut as C
    fg = C.figure_mask(copy)
    mark = HW._marker_all(copy, fg, "rod")
    rs = copy.shape[1] / lay["canvas"][0]
    _rgb, filled = GR.erase(copy, fg, mark, float(lay["scale"]) * rs)
    boxes = C.scaled_boxes(lay, (copy.shape[1], copy.shape[0]))
    try:
        masks, _rep = C.assign(fg & ~(mark & ~filled), boxes, list(lay["keys"]))
    except SystemExit as e:
        return fg, boxes, None, str(e)
    if tidy:
        masks = {x: _tidy(m, float(lay["scale"]) * rs) for x, m in masks.items()}
    return fg, boxes, masks, None


def read_copy(copy: np.ndarray, prep, keys: dict, name: str, prior: dict, hidden: bool = False, arms: bool = False,
              tips: dict | None = None, wide: bool = False) \
        -> tuple[dict, list[str], list[str]]:
    """Read one type copy of a job. `keys`: {KEY: {mask (the sword copy's figure), k, raw (its grip, render px),
    kind}}. Returns ({KEY: {x, y (native px in hero_hw's crop frame), angle, length, frac, gaps, iou, drop}}, log,
    errors). `wide` (a new class's copies, RA-I-115): a figure that fails the bbox comparison is laid on the base
    figure by the wide search (`register`); where that passes, the copy is read in the base figure's frame moved by
    the shift found (its own bbox holds an erased rod's leftover, so it gives neither the scale nor the place)."""
    from gen import hero_grip as G
    from gen import hero_grip_rod as GR
    from gen import hero_hw as HW
    from gen import monster_sheet_cut as C
    out, log, errors = {}, [], []
    fg, boxes, masks, err = prep
    if masks is None:
        return out, log, [f"{name}: the copy's figures do not match the job's keys ({err})"]
    for x, c in keys.items():
        m = masks[x]
        k = c["k"] * C.height(m) / C.height(c["mask"])       # the copy's own render px per native px
        sx0, _sy0, _sx1, sy1 = C.bbox(c["mask"])
        x0, _y0, _x1, y1 = C.bbox(m)
        by = (x0 + (c["raw"][0] - sx0) / c["k"] * k, y1 - (sy1 - c["raw"][1]) / c["k"] * k)
        iou, origin = round(_iou(c["mask"], m), 3), None
        if wide and not arms and iou < IOU_MIN:      # (a long gun's copy moves the arms: never judged by its figure)
            w_iou, (dx, dy) = register(c["mask"], m, c["k"])
            if w_iou >= IOU_MIN:
                bx, bo = HW._crop_origin(c["mask"], c["k"])
                k, by, origin = c["k"], (c["raw"][0] + dx, c["raw"][1] + dy), (bx + dx, bo + dy)
                log.append(f"{name}/{x.lower()}: the figure fits the base's bbox to bbox at IoU {iou} only (a rod's "
                           f"leftover far out one side); laid on it by the wide search at {dx:+d}, {dy:+d} render px: "
                           f"IoU {round(w_iou, 3)}")
                iou = round(w_iou, 3)
        try:
            g = GR.find(copy, fg, boxes[x], c["kind"], k, f"{name}/{x.lower()}", prior.get(x.lower()), own=m,
                        known=None if c["kind"] == "drop" or arms else by, hidden=hidden, tip=(tips or {}).get(x))
        except G.GripError as e:
            errors.append(str(e))
            continue
        log += g["log"]
        ox, oy = origin or HW._crop_origin(m, k)
        q = g["drop"] or (g["grips"][0] if g["grips"] else None)
        if q is None:
            errors.append(f"{name}/{x.lower()}: no grip read")
            continue
        out[x] = {"x": (q["x"] - ox) / k + 1, "y": (q["y"] - oy) / k + 1, "angle": float(q["angle"]),
                  "length": float(g["length"]), "frac": g.get("frac"), "gaps": g.get("gaps", 0),
                  "over_len": g.get("over_len"), "behind": g.get("behind", 0.0),
                  "iou": iou, "drop": bool(g["drop"])}
    return out, log, errors


def sword_fix(keys: dict, reads: dict, grips: dict, log: list[str], cls: str) -> bool:
    """The sword copy's own reading where its rod shows no fist gap (the fist put at the rod's end): when two or more
    type copies show the fist as one clear gap and agree, the sword's grip moves to their fist. True when any moved."""
    moved = False
    for x, c in keys.items():
        if c["kind"] == "drop" or c.get("frac") not in (0.0, 1.0) or c.get("fixed"):
            continue
        ds = [(v[x]["x"] - c["cell"][0], v[x]["y"] - c["cell"][1]) for v in reads.values()
              if x in v and v[x]["gaps"] == 1 and not v[x]["drop"]]
        if len(ds) < 2:
            continue
        d = np.array(ds)
        med = np.median(d, 0)
        if float(np.hypot(*med)) <= SWORD_FIX_MIN or float(np.abs(d - med).max()) > SWORD_FIX_SPREAD:
            continue
        n = x.lower()
        c["cell"] = [c["cell"][0] + float(med[0]), c["cell"][1] + float(med[1])]
        c["raw"] = (c["raw"][0] + float(med[0]) * c["k"], c["raw"][1] + float(med[1]) * c["k"])
        c["fixed"] = True
        g = grips[n]
        g["at"] = [round(g["at"][0] + float(med[0]), 2), round(g["at"][1] + float(med[1]), 2)]
        g["fist_from_types"] = [round(float(v), 2) for v in med]
        log.append(f"{cls}/{n}: the sword rod shows no fist gap (the fist was put at its end); {len(ds)} type copies "
                   f"show the fist {np.hypot(*med):.1f} px along: the sword's grip moved {g['fist_from_types']}")
        moved = True
    return moved


def type_grips(cls: str, rec: dict, by_job: dict, ctx: dict, grips: dict, log: list[str], errors: list[str],
               out_dir: Path | None = None) -> list[dict]:
    """`ctx[name] = {job, key, mask, k, kind, raw, cell: the sword copy's grip in hero_hw's crop px, angle, frac}`.
    Writes `grips[name]["types"]` and returns the calibration table (one row per type and key). A type's grip point
    is the body frame's own (the sword copy's fist: one body, one hand); the copy gives the angle, the rod's length
    and where along the rod the fist sits (`frac`)."""
    from gen import hero_grip_rod as GR
    from gen import hero_hw as HW
    table: list[dict] = []
    over = rec.get("types") or {}
    for job, r in sorted(by_job.items()):
        # D-HW42b: a `scheme: rod` class is imported before all its type copies are drawn (a missing type is logged,
        # its group keeps the frame's own rod angle) and may carry a `sword` / `nunchaku` copy (a staff-base class)
        loose = rec.get("scheme") == "rod"
        from gen import hero_hw_newclass as NC
        from gen import hero_hw_newcopy as NCP
        new = NC.is_new(rec)       # pass RA: a new class's group copies (its own groups only; the layer from the copy)
        TYPES_C = TYPES + (("sword", "nunchaku") if loose else ()) + (tuple(rec.get("groups") or ()) if new else ())
        rods = {t: v for t, v in (r.get("rods") or {}).items() if t in TYPES_C}
        if not rods:
            continue
        keys = {c["key"]: c for n, c in ctx.items() if c["job"] == job and n in grips}
        for t in (r.get("copies") or []) if new else TYPES:
            if t not in rods and t != rec.get("base", "sword"):
                (log if loose else errors).append(f"{cls}/{job}: no `{t}` rod copy (rods: one per type, D-HW42)")
        copies = {t: HW.source(rods[t]) for t in TYPES_C if t in rods}
        preps = {t: prep_copy(c, r["layout"], tidy=new) for t, c in copies.items()}
        reads, logs = {}, {}
        for _pass in (0, 1):
            for t, c in copies.items():
                # pass RA: a move's row is copied for its own groups only (`key_copies`)
                kc = r.get("key_copies") if new else None
                mine = {x: c2 for x, c2 in keys.items() if t in kc.get(x, ())} if kc else keys
                arms = new and t in NCP.ARM_GROUPS
                tips = ({x: (NCP.FORWARD if arms else c2["angle"]) for x, c2 in mine.items() if c2["kind"] != "drop"}
                        if new and (arms or rec.get("base", "sword") != "sword") else None)
                reads[t], logs[t], bad = read_copy(c, preps[t], mine, f"{cls}/{job}/{t}", HW.PRIOR, hidden=new,
                                                   arms=arms, tips=tips, wide=new)
                logs[t] += [f"type copy: {e}" for e in bad]
            if not sword_fix(keys, reads, grips, log, cls):
                break
        for t in copies:
            log += logs[t]
            for x, c in keys.items():
                if new and r.get("key_copies") and t not in r["key_copies"].get(x, ()):
                    continue
                n = x.lower()
                g = grips[n]
                gg = g.get("drop") or g
                row = {"class": cls, "job": job, "type": t, "key": n}
                same = (over.get(t) or {}).get(n) == "sword"
                v = reads[t].get(x)
                fail = []
                if v is None and new and "drop" in g and rec.get("base", "sword") != "sword":
                    log.append(f"{cls}/{n}: {t}: the dropped weapon's copy is unread: it lies as the base rod does")
                    continue
                if v is None:
                    fail.append("unread")
                else:
                    dpx = float(np.hypot(v["x"] - c["cell"][0], v["y"] - c["cell"][1]))
                    ang, frac = v["angle"], v["frac"]
                    ddeg = GR._diff(ang, c["angle"])
                    judged = new and (rec.get("base", "sword") != "sword" or t in NCP.ARM_GROUPS)
                    if judged:
                        # pass RA: a class whose groups differ by design (hero_hw_newcopy.judge)
                        ang, frac, fail, note = NCP.judge(t, v, c, [s_ for s_ in logs[t] if f"/{t}/{n}:" in s_],
                                                          NEAR_PX, IOU_MIN)
                        ddeg = GR._diff(ang, c["angle"])
                        if note:
                            log.append(f"{cls}/{n}: {t}: {note}")
                    elif ddeg > FLIP_DEG and not v["drop"]:
                        # the copy holds the weapon as the sword copy does; a tip read at the other end (cyan at both
                        # ends, no cyan) is the reader's, not the drawing's
                        ang, frac, ddeg = (ang + 180.0) % 360.0, round(1.0 - frac, 3), 180.0 - ddeg
                        log.append(f"{cls}/{n}: {t}: the rod's tip read at the other end; turned to the sword's")
                    row.update({"iou": v["iou"], "dpx": round(dpx, 2), "ddeg": round(ddeg, 1), "gaps": v["gaps"],
                                "frac": frac, "length": v["length"]})
                    if not judged and v["iou"] < IOU_MIN:
                        fail.append(f"IoU {v['iou']} < {IOU_MIN}")
                    if not judged and not v["drop"]:
                        if dpx > NEAR_PX:
                            fail.append(f"{dpx:.1f} px from the sword's grip (max {NEAR_PX})")
                        if ddeg > NEAR_DEG.get(t, NEAR_DEG_DEFAULT):
                            fail.append(f"{ddeg:.0f} deg off the sword's angle (max {NEAR_DEG.get(t, NEAR_DEG_DEFAULT)})")
                row["fail"] = "; ".join(fail)
                row["as_sword"] = same
                table.append(row)
                if same:
                    log.append(f"{cls}/{n}: {t}: the sword copy's grip stands (recipe `types`)"
                               + (f"; the copy read: {row['fail']}" if fail else ""))
                    ent = {"angle": gg["angle"], "rel": 0.0, "rod_length": None, "frac": None,
                           "as": "sword"}
                elif fail:
                    errors.append(f"{cls}/{n}: {t} rod copy: {row['fail']} (redraw, or recipe "
                                  f"`types: {{{t}: {{{n}: sword}}}}`)")
                    continue
                else:
                    ent = {"angle": round(ang, 2), "rod_length": v["length"], "frac": frac,
                           "rel": round(((ang - c["angle"] + 180.0) % 360.0) - 180.0, 2)}
                    if new:
                        if frac in (0.0, 1.0) and not v["gaps"] and not v["drop"]:
                            # the visible rod ends in the fist: what is past the fist is hidden (a painted shield),
                            # so the fist's place along the weapon is not known from this key: the group's own `mid`
                            ent["frac"] = None
                            log.append(f"{cls}/{n}: {t}: the rod ends in the fist (its other part hidden): the "
                                       f"fist's place along it is the group's")
                        ent["z"] = NC.layer(v.get("over_len"), v.get("behind"))
                        zo = ((rec.get("types_z") or {}).get(t) or {}).get(n)   # hand-set: the group's layer on a key
                        if zo in ("front", "back") and zo != ent["z"]:
                            log.append(f"{cls}/{n}: {t}: read as held {ent['z']}; the recipe's `types_z` says {zo}")
                            ent["z"] = zo
                        log.append(f"{cls}/{n}: {t}: {v.get('over_len')} px of rod over the figure, {v.get('behind')} px "
                                   f"hidden behind it: held {ent['z']}")
                g.setdefault("types", {})[t] = ent
    if out_dir is not None and table:
        import json
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "table.json").write_text(json.dumps(table, indent=1))
        head = f"{'job':5} {'type':8} {'key':12} {'IoU':>5} {'dpx':>5} {'ddeg':>5} {'gaps':>4} {'frac':>5} {'len':>5}  fail"
        lines = [head] + [f"{r['job']:5} {r['type']:8} {r['key']:12} {r.get('iou', '-'):>5} {r.get('dpx', '-'):>5} "
                          f"{r.get('ddeg', '-'):>5} {r.get('gaps', '-'):>4} {str(r.get('frac', '-')):>5} "
                          f"{r.get('length', '-'):>5}  {'(as sword) ' if r['as_sword'] else ''}{r['fail']}" for r in table]
        (out_dir / "table.txt").write_text("\n".join(lines) + "\n")
    return table


# the atlas side: the hold groups of a class whose grips carry `types` (group, its weapon families, its rod type)
GROUPS = (("sword", ("sword", "katana"), None), ("knife", ("knife",), "knife"), ("fencing", ("rapier",), "fencing"),
          ("heavy", ("great_sword", "axe", "hammer"), "heavy"), ("pole", ("staff",), "pole"),
          # the claw has no rod copy (it plays the punch keys, whose grip is the drawn fist): on every frame it sits
          # on the frame's own grip, on that grip's layer (without a row the weapon-hand rules would send it behind)
          ("fist", ("claw",), None))
MID_STEP = 0.05   # a pole row's `mid` (the fist's place along the staff) is kept on this grid


def has_types(grips: dict) -> bool:
    return any("types" in g for g in grips.values())


def _over(cell: np.ndarray, g: dict, hand_cols) -> np.ndarray:
    """The frame's fist mask from the importer's fist patch (hero_hw.fist_patch): hero_hw_blade.over_mask on a record
    made of the patch's box (the weapon hand) and, for a two-hand grip, the second fist's as an extra region."""
    from gen import hero_hw_blade as HB
    px = np.array(g.get("fist") or [], int).reshape(-1, 2)
    if not len(px) or not hand_cols:
        return np.zeros(cell.shape[:2], bool)
    pts = [g["at"]] + ([g["second"]] if "second" in g else [])
    m = np.zeros(cell.shape[:2], bool)
    for pt in pts:
        near = px[np.hypot(px[:, 0] - pt[0], px[:, 1] - pt[1]) <= 6.0]
        if not len(near):
            continue
        box = [int(near[:, 0].min()), int(near[:, 1].min()), int(near[:, 0].max()), int(near[:, 1].max())]
        rec = {"hands": {"lead": {"vis": "full", "fist": [float(pt[0]), float(pt[1])], "box": box}},
               "weapon": {"hand": "lead"}}
        m |= HB.over_mask(cell, rec, hand_cols)
    return m


# D-HW42b: a class with flail keys has the nunchaku's own group (the frame's own rod angle everywhere: the flail
# sheet's rod on the flail keys); a class whose sheets carry another base type reads the sword group from a `sword`
# type copy when one is drawn
NUNCHAKU = ("nunchaku", ("nunchaku",), "nunchaku")


def groups_for(names: list[str], base: str = "sword", scheme: dict | None = None) -> tuple:
    if (scheme or {}).get("form") == "newclass":      # pass RA: the class's own groups (gen/hero_hw_newclass.py)
        from gen import hero_hw_newclass as NC
        return NC.groups_for(scheme)
    gs = [(n, f, ("sword" if n == "sword" and base != "sword" else None if t == base else t)) for n, f, t in GROUPS]
    if any(n.startswith("flail_") for n in names):
        gs.insert(-1, NUNCHAKU)
    return tuple(gs)


POLE_FRONT = ("slash_", "heavy_", "thrust_", "flail_", "punch_", "atk_", "attack")   # D-HW44: the attack frames
POLE_FRONT_KEYS = ("defend", "ready_gauge")
HEAVY_MID = 0.15


MID_KEYS_MIN = 3    # a shared-rod class's kept copy: fewer keys showing the fist's place give the rule's `mid`

def HW_fist(cell, g):
    from gen import hero_hw as HW
    return HW.fist_patch(cell, g)


def sheet_types(cls: str, names: list[str], frames: dict, grips: dict, hand_cols, log: list[str],
                base: str = "sword", scheme: dict | None = None) -> tuple[dict, dict[str, np.ndarray]]:
    """The atlas side of the hold of a class imported with type rod copies: (the sheet's `bladeHold` without
    `overRow`, {frame: fist mask}), from the grips alone (no hold table, no grip record). One group per rod type; a
    frame's row is its own grip point (the body's fist), at the type's angle where the frame carries the type (a
    drawn key and what is derived from it), else the frame's own rod angle (an attack key: the profile sheet's rod).
    A `front` row draws the fist over the weapon. A pole row carries the fist's place along the staff (`mid`)."""
    from gen.hero_hw_atlas import angle_index
    masks: dict[str, np.ndarray] = {}
    GROUPS_C = groups_for(names, base, scheme)
    new = (scheme or {}).get("form") == "newclass"
    rows: dict[str, dict[str, dict]] = {name: {} for name, _f, _t in GROUPS_C}
    mids = []
    from gen import hero_hw_newcopy as NCP
    gmids: dict[str, list[float]] = {}      # pass RA: a new class's groups that carry the fist's place along the rod
    from gen import hero_hw_newgroups as NG
    is_shared = bool(new and (scheme or {}).get("shared"))
    rules = NG.shared_rules() if is_shared else {}
    ends: list[str] = []
    # RA-I-223 (the user's choice, 2026-12-23): the base group's `turn` holds this class's one rod at a set angle
    turn = NG.turn_frames(rules.get(base) or {}, cls, names) if is_shared else {}
    shared = {name: {**(rules.get(name) or {}), "frames": NG.rule_frames(rules.get(name) or {}, base)} for name in NG.derived(scheme or {})}
    own: set[tuple[str, str]] = set()     # RA-I-102: a derived group's rows drawn with its own rod (no layer rule)
    for n in names:
        g = grips.get(n)
        if not g or "drop" in g:
            continue
        over = False
        if g["z"] == "front":
            m = _over(frames[n], g, hand_cols)
            if m.any():
                masks[n], over = m, True
            else:
                log.append(f"{cls}/{n}: no fist px to draw over the weapon (the hand is hidden)")
        for name, _fams, t in GROUPS_C:
            ty = (g.get("types") or {}).get(t) if t else None
            rule = shared.get(name)
            if rule is not None and ty is None:
                ty = (g.get("types") or {}).get(name)      # a key whose rod drawing holds this group's rod: its own row
            if name == "pole" and base == "pole" and g.get("frac") is not None:
                ty = {"rel": 0.0, "frac": g["frac"]}
            ang = g["angle"] + (ty["rel"] if ty else 0.0)
            row = {"x": g["at"][0], "y": g["at"][1], "a": angle_index(ang), "z": g["z"]}
            if new:
                # pass RA: the layer is the drawing's, per group (a shaft behind a painted shield is behind the body)
                row["z"] = (ty or {}).get("z", g["z"])
                if row["z"] == "front" and n not in masks:
                    m = _over(frames[n], g, hand_cols)
                    if m.any():
                        masks[n] = m
                if row["z"] == "front" and n in masks:
                    row["over"] = True
            elif name == "pole":
                # D-HW44 (item 3): a staff is carried behind the body and swung in front of it: every attack frame's
                # row is `front` (the fist over the staff where the hand shows), every other frame's is `back`
                # (the user's rulings, 2026-12-18: DEFEND and READY_GAUGE are the carry frames in front, the fist over)
                row["z"] = "front" if n.startswith(POLE_FRONT) or n in POLE_FRONT_KEYS else "back"
                if row["z"] == "front" and not over and n not in masks:
                    m = _over(frames[n], g, hand_cols)
                    if m.any():
                        masks[n] = m
                if row["z"] == "front" and n in masks:
                    row["over"] = True
            elif over:
                row["over"] = True
            if n in turn and ty is None and not g.get("float"):
                row["a"] = turn[n]
            if rule is not None and ty is not None:
                own.add((name, n))
            if rule is not None and ty is None:
                # the shared rod (ruling 2026-12-21): the base rod's grip, turned on the rule's frames; the group's
                # `mid` is the rule's (below)
                if n in rule["frames"] and not g.get("float"):
                    row["a"] = rule["frames"][n]
            elif new and name in NCP.MID_GROUPS and name in ((scheme or {}).get("groups") or ()):
                if name == "bow":
                    row["mid"] = NCP.BOW_MID          # a bow is held at its middle: the weapon centred on the fist
                else:
                    fr = (ty or {}).get("frac") if t else g.get("frac")
                    if is_shared and not t and fr in (0.0, 1.0):
                        # a shared-rod class: the base rod read as ending in the fist has its other part hidden
                        # behind the figure, so this key does not say where along it the fist sits: the group's mid
                        fr = None
                        ends.append(n)
                    if fr is not None:
                        row["mid"] = round(round(fr / MID_STEP) * MID_STEP, 2)
                        if not g.get("bridged"):
                            gmids.setdefault(name, []).append(row["mid"])
            elif new:
                pass
            elif name == "pole" and ty and ty.get("frac") is not None:
                row["mid"] = round(round(ty["frac"] / MID_STEP) * MID_STEP, 2)
                if not g.get("bridged"):
                    mids.append(row["mid"])
            elif name == "pole" and n.startswith("heavy_"):
                row["mid"] = HEAVY_MID      # a two-handed swing: the staff held near its butt, as the mages' drawn heavy keys
            rows[name][n] = row
    layers = {name: r["layer"] for name, r in shared.items() if r.get("layer")} if base != "mount" else {}
    if is_shared and base not in ("mount", "fist") and (rules.get("fist") or {}).get("layer"):
        layers["fist"] = rules["fist"]["layer"]     # tf-vcd9: a claw sits on the base grip (no derived rule), on its own layer
    if layers:
        # RA-I-102: a short derived group goes in front where the base rod is behind and the weapon would be hidden
        from gen import hero_hw as HW
        from gen import hero_hw_newlayer as NL
        # tf-vcd9: a claw is drawn on a move's frames only when it plays the move
        skip = {"fist": NL.unplayed(cls, names, [f for g, fs, _t in GROUPS_C if g == "fist" for f in fs])} if "fist" in layers else {}
        for n in sorted(NL.apply(cls, rows, frames, grips, layers, own, NL.walk_frames(), log, skip)):
            if n not in masks:
                # the base grip is behind, so the importer cut no fist for it: the fist is cut here as a front grip's
                # (hero_hw_over.frame_mask does the same for a named fist), else the short weapon lies over the hand
                gf = {**grips[n], "z": "front"}
                m = _over(frames[n], {**gf, "fist": HW.fist_patch(frames[n], gf)}, hand_cols)
                if m.any():
                    masks[n] = m
            for name in layers:
                if rows[name][n]["z"] == "front" and n in masks:
                    rows[name][n]["over"] = True
    # factory task tf-dhbq: the recipe's `types_z` on a derived group (no copy to read a layer from): its row's layer
    # on a key, the base rod's left as drawn (the landsknecht's VICTORY_B: the pole behind the head, the heavy
    # group, which also holds every weapon outside its move's families, in front)
    for name, keys in sorted(((scheme or {}).get("group_z") or {}).items()):
        for n, z in sorted(keys.items()):
            if (name, n) in own and z in ("front", "back"):
                continue      # tf-k5ii: the key's rod drawing is this group's own (`key_groups`): hero_hw.py set its row
            if name not in shared or n not in rows[name] or (name, n) in own or z not in ("front", "back"):
                raise SystemExit(f"hero_hw_types: {cls}: `types_z` {name}.{n}: {z}: not a derived group's row (or not front / back)")
            row = rows[name][n]
            row["z"] = z
            row.pop("over", None)
            if z == "front" and n not in masks:
                gf = {**grips[n], "z": "front"}      # the fist cut as a front grip's (as the layer rule's, above)
                m = _over(frames[n], {**gf, "fist": HW_fist(frames[n], gf)}, hand_cols)
                if m.any():
                    masks[n] = m
            if z == "front" and n in masks:
                row["over"] = True
            log.append(f"{cls}/{n}: {name}: held {z} (the recipe's `types_z`; the base rod's layer is {grips[n]['z']})")
    # factory task tf-mjaj: the recipe's `types_grip` on a derived group: its row's angle (degrees), and its point
    # where the fist is off the base grip, on a key whose base rod lies where a weapon in front must not (the
    # lance pair's VICTORY_B: the pole over the shoulder behind the head; in front along it a weapon crossed the face)
    for name, keys in sorted(((scheme or {}).get("group_grip") or {}).items()):
        for n, o in sorted(keys.items()):
            if name not in shared or n not in rows[name] or (name, n) in own or not set(o) <= {"angle", "at"} or "angle" not in o:
                raise SystemExit(f"hero_hw_types: {cls}: `types_grip` {name}.{n}: {o}: not a derived group's row (or not {{angle, at}})")
            row = rows[name][n]
            row["a"] = angle_index(float(o["angle"]))
            if "at" in o:
                row["x"], row["y"] = (round(float(v), 2) for v in o["at"])
            if row["z"] == "front":
                # the fist is cut again on the row's own point and line (the mask of the frame was cut on the base
                # grip's): added to the frame's mask, which the other groups' rows keep
                gf = {**grips[n], "z": "front", "at": [row["x"], row["y"]], "angle": float(o["angle"])}
                gf.pop("second", None)
                m = _over(frames[n], {**gf, "fist": HW_fist(frames[n], gf)}, hand_cols)
                if m.any():
                    masks[n] = m | masks[n] if n in masks else m
                    row["over"] = True
            log.append(f"{cls}/{n}: {name}: held at {o} (the recipe's `types_grip`; the base grip is {grips[n]['at']} at {grips[n]['angle']} deg)")
    missing = [n for n in names if n in grips and "drop" not in grips[n] and any(n not in r for r in rows.values())]
    if missing:
        raise SystemExit(f"hero_hw_types: {cls}: frames without a row for every group: {missing}")
    entry = {"families": [], "frames": {}, "groups": []}
    for name, fams, _t in GROUPS_C:
        grp = {"name": name, "families": list(fams), "frames": rows[name]}
        rmid = (rules.get(name) or {}).get("mid") if name != base else None
        if name in gmids and name not in shared and rmid is not None and len(gmids[name]) < MID_KEYS_MIN:
            # a kept copy that ends in the fist on nearly every key (the rest hidden) does not say where the fist sits
            grp["mid"] = float(rmid)
            log.append(f"{cls}: {name} mid {grp['mid']} (only {len(gmids[name])} drawn keys show the fist's place: "
                       f"weapon-motion.yaml sharedRod)")
        elif name in gmids and name not in shared:
            grp["mid"] = float(np.median(gmids[name]))
            log.append(f"{cls}: {name} mid {grp['mid']} (the median of {len(gmids[name])} drawn keys, "
                       f"{min(gmids[name])}-{max(gmids[name])})")
            hand = ((scheme or {}).get("group_mid") or {}).get(name)
            if hand is not None:
                # factory task tf-5wyq: the recipe's `types_mid`: the rows with no `mid` of their own keep this place
                log.append(f"{cls}: {name} mid {float(hand)} (the recipe's `types_mid`; the median is {grp['mid']})")
                grp["mid"] = float(hand)
        elif name in shared:
            if shared[name].get("mid") is not None:
                grp["mid"] = float(shared[name]["mid"])
            log.append(f"{cls}: {name}: no drawn copy: the base rod's grips"
                       + (f", mid {grp['mid']}" if "mid" in grp else "")
                       + "".join(f", {k} on {shared[name][k]}" for k in ("upright", "level") if shared[name].get(k))
                       + " (weapon-motion.yaml sharedRod)")
        elif name == "bow" and new and name in ((scheme or {}).get("groups") or ()):
            grp["mid"] = NCP.BOW_MID
        if is_shared and name == base and "mid" not in grp and (rules.get(name) or {}).get("mid") is not None:
            grp["mid"] = float(rules[name]["mid"])       # no drawn key says where the fist sits: the rule's
            log.append(f"{cls}: {name} mid {grp['mid']} (no key shows the fist's place: weapon-motion.yaml sharedRod)")
        if is_shared and name == base and ends:
            log.append(f"{cls}: {name}: the rod ends in the fist on {len(ends)} frames (its other part hidden): the group's mid there")
        if name == "pole" and mids:
            grp["mid"] = float(np.median(mids))     # a pole row with no `mid` of its own (an attack key)
            log.append(f"{cls}: pole mid {grp['mid']} (the median of {len(mids)} drawn keys, {min(mids)}-{max(mids)})")
        entry["groups"].append(grp)
    return entry, masks


def selftest() -> list[str]:
    out = []
    glove, boot, body = (170, 110, 60), (170, 110, 60), (90, 90, 200)
    c = np.zeros((80, 80, 4), np.uint8)
    c[20:70, 30:50] = (*body, 255)
    c[70:76, 28:52] = (*boot, 255)             # boots in the glove's colour: below the waist, never the fist
    c[34:39, 12:30] = (*glove, 255)            # the forward arm's glove, reaching left
    c[40:45, 48:58] = (*glove, 255)            # the rear hand
    at, why = fist_at(c, [glove])
    if at is None or not (11 <= at[0] <= 16 and 33 <= at[1] <= 39):
        out.append(f"fist: the forward fist was not chosen ({at}, {why})")
    one = c.copy()
    one[40:45, 48:58] = (*body, 255)
    if fist_at(one, [glove])[0] is None:
        out.append("fist: a single hand patch must be taken")
    none = c.copy()
    none[34:39, 12:30] = 0
    none[40:45, 48:58] = (*body, 255)
    if fist_at(none, [glove])[0] is not None:
        out.append("fist: boots alone must refuse")
    # D-HW42 type copies: a rod with two fist-sized gaps (a staff passing a second hand): the butt's gap without a
    # known grip, the gap by the known grip with one; a gapless rod drawn over the known fist; IoU across a scaled copy
    from gen import hero_grip_rod as GR
    k = 4.0
    rgb = np.full((400, 400, 3), 255, np.uint8)
    rgb[..., 1] = 0
    fg = np.zeros((400, 400), bool)
    fg[100:340, 150:250] = True
    rgb[fg] = body

    def rod(xs0, xs1, gaps):
        im, m = rgb.copy(), fg.copy()
        for x in range(xs0, xs1):
            if any(a <= x < b for a, b in gaps):
                continue
            im[196:208, x] = (0, 255, 255) if x < xs0 + 24 else (0, 255, 0)
            m[196:208, x] = True
        return im, m
    im, m = rod(40, 330, [(120, 150), (250, 280)])       # tip left; gaps at x 135 (off the body: a hand) and 265
    for g0, g1 in ((120, 150), (250, 280)):
        m[190:214, g0:g1] = True
        im[190:214, g0:g1] = glove
    own = m & ~GR.masks(im)[0] & ~GR.masks(im)[1]
    try:
        a = GR.find(im, m, (0, 0, 400, 400), "front", k, "t", own=own)["grips"][0]
        b = GR.find(im, m, (0, 0, 400, 400), "front", k, "t", own=own, known=(137, 204))
        if abs(a["x"] - 265) > 4:
            out.append(f"types: without a known grip the gap nearest the butt is the fist (x {a['x']:.0f}, want 265)")
        if abs(b["grips"][0]["x"] - 135) > 4 or b["gaps"] != 2 or not 0.6 < b["frac"] < 0.75:
            out.append(f"types: the gap by the known grip was not taken ({b['grips'][0]['x']:.0f}, gaps {b['gaps']}, "
                       f"frac {b['frac']})")
        im2, m2 = rod(40, 330, [])
        c = GR.find(im2, m2, (0, 0, 400, 400), "front", k, "t", own=fg, known=(200, 206))
        if abs(c["grips"][0]["x"] - 200) > 2:
            out.append(f"types: a gapless rod over the known fist must take it ({c['grips'][0]['x']:.0f})")
    except Exception as e:      # noqa: BLE001 - a selftest reports, never raises
        out.append(f"types: find raised {e!r}")
    yi = (np.arange(int(400 * 0.63)) / 0.63).astype(int)
    small = fg[yi][:, yi]
    if _iou(fg, small) < 0.95:
        out.append(f"types: IoU across a 63 % copy {_iou(fg, small):.2f} < 0.95")
    other = np.tril(np.ones((240, 100), bool))        # another silhouette in the same box
    if _iou(fg, np.pad(other, 80)) > IOU_MIN:
        out.append("types: another silhouette must fail the IoU gate")
    keys = {"A": {"kind": "front", "frac": 0.0, "cell": [10.0, 10.0], "raw": (40.0, 40.0), "k": 4.0}}
    reads = {t: {"A": {"x": 18.0 + i * 0.5, "y": 10.0, "gaps": 1, "drop": False}} for i, t in enumerate(TYPES[:3])}
    gr = {"a": {"at": [20.0, 20.0]}}
    if not sword_fix(keys, reads, gr, [], "t") or gr["a"]["at"] != [28.5, 20.0]:
        out.append(f"types: a gapless sword reading must move to the type copies' fist ({gr['a']})")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        bad = selftest()
        print("\n".join(bad) if bad else "hero_hw_types selftest OK")
        sys.exit(1 if bad else 0)
    sys.exit(__doc__)
