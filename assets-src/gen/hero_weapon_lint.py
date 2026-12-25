"""Pass HW (docs/HERO_WEAPON_PLAN.md 11): does the overlaid weapon sit in the drawn hand? Every frame of the built atlas.

  python3 -I assets-src/gen/hero_weapon_lint.py <class> [...] | --all [--json FILE] [--sheet DIR]

Per `<class>@hw` frame with a grip (bridges and aliases included), with the long sword's art as the probe:
  W1 hand     error  the grip is not on the drawn fist: no glove px within HAND_R
  W2 found    warn   the hand model found no hand there (the angle is the brief's, not the hand's)
  W3 axis     error  the blade fights the forearm: off its across / along line by more than AXIS_TOL
  W4 face     warn   a front blade lies over the head (FACE_SHARE of its px): turn it clear of the face. The weapon
                     follows the hand (user, 2026-12-10): behind the body only where the hand is drawn behind it
  W6 floor    error  the blade goes through the floor (below the feet row; warn on kneel / down)
  W7 jump     warn   the weapon turns over LOOP_JUMP between neighbours of a looping cycle (idle, walk, run)
  W8 flip     warn   the weapon turns over SEQ_FLIP between neighbouring frames of an attack or cast sequence (it points
                     back the other way: a flipped hold, not a swing)
  W9 hole     warn   a see-through gap of HOLE_MIN+ px the figure encloses (magenta shows through: a hole in a hand or the
                     armour, or a real gap between a limb and the body; the reviewer decides)
  W10 colour  warn   the hair band's brightness differs from the keys' median by over DRIFT_READY, or from the previous key of an
                     attack sequence by over DRIFT_STEP, or a sequence's keys on average from READY by over DRIFT_SEQ (keys
                     from different renders shaded differently)
  W5 side     warn   the weapon is in the back fist (left of it is the other hand): a weapon changing hands; keys drawn
                     with the sword arm back by design (SIDE_EXEMPT) are skipped; not run for a class with a `place: dual` move
                     (pass RA E7: it holds a weapon in each hand; its second grip is the atlas grip's `off`)
  V1 visible  error  H9 (hw-weapons-v4): a carried weapon (every art shape the class holds, every animation, every frame;
                     the review twins' placement) shows less than 25 % and fewer than 12 of its px outside the body,
                     or less than 10 % (hero_weapon_visible.py; px under the fist and, behind the body, its dark
                     outline on the body's rim do not count; planted holds, drop and stowed frames exempt)
                     a class with attack moves: held by its fallback group's rows where the game holds it so, and
                     the frames of the move the weapon plays judged too (hero_weapon_moves_visible.py)
`--sheet DIR` writes each flagged frame, composited at x4 with its hand model drawn (fist, forearm), into DIR.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image, ImageDraw

from gen import hero_hand as HH

SPR = Path(__file__).resolve().parent.parent.parent / "assets" / "sprites"
CELL = 80
HAND_R = 1.5
AXIS_TOL = HH.TILT + 6.0
HEAD_SHARE = 0.25         # the top quarter of the figure is the head
FACE_SHARE = 0.25         # of a front blade's px over the head: it hides the face
TRADE_DX = 5.0
OFF_SHARE = 0.85
FLOOR_SLACK = 2          # native px a blade may dip under the feet row
LOOP_JUMP = 90.0         # degrees between neighbours of a looping cycle
LOOPS = (("ready", "idle_b"), ("walk_a", "ready", "walk_b"), ("run_a", "run_b"),
         ("walk_a", "walk_b", "walk_c", "walk_d"), ("run_a", "run_b", "run_c", "run_d"))   # D-HW42: the 4-key cycles
HOLE_MIN = 3              # px: an enclosed see-through gap this big is shown to the reviewer
DRIFT_READY = 18.0        # hair-band luminance levels off READY (2026-12-10: the warrior's punch_jab was 23 off)
DRIFT_STEP = 15.0         # ... off the previous key of a sequence
DRIFT_SEQ = 12.0          # a sequence's drawn keys on average this far off READY (2026-12-10: the warrior's three
                          # punch keys, one render, 14-16 darker hair than READY; each step and each key passed)
DRIFT_EXEMPT = ("down",)  # lying down: the hair band is another part of the figure
SEQ_FLIP = 165.0         # degrees between neighbours of an attack / cast sequence: a flip, not a swing
PROBE = "long_sword"
CLAW = "cat_claw"        # the punch profile's probe

def probe_for(n: str) -> str:
    """The weapon a frame is measured with: its sequence's profile weapon (the heavy keys with the hammer, 1.5x since
    2026-12-10), the claw for a punch, else the long sword."""
    from gen.hero_hw_review import PROFILES
    if n.startswith("punch_"):
        return CLAW
    prof = PROFILES.get(n.split("_")[0])
    return prof[2] if prof and prof[2] else PROBE


def _load():
    a = json.loads((SPR / "battle-characters-ai.json").read_text())
    w = json.loads((SPR / "weapons-ai.json").read_text())
    return a, w, Image.open(SPR / w["page"]["file"]).convert("RGBA")


def _cells(a: dict, cls: str):
    e = a["sheets"][f"{cls}@hw"]
    page = np.asarray(Image.open(SPR / a["pages"][e["page"]]["file"]).convert("RGBA"))   # an absolute file stays
    out = {}
    for i, n in enumerate(e["poses"]):
        c, r = i % e["cols"], i // e["cols"]
        out[n] = page[(e["row"] + r) * CELL:(e["row"] + r + 1) * CELL, c * CELL:(c + 1) * CELL]
    return e, out


def blade_mask(w: dict, wpage: Image.Image, g: dict, probe: str = "long_sword", name: str = "") -> np.ndarray:
    """The probe weapon's px in cell coordinates (a 3x canvas, the cell at its centre), the hand's 4 px left out."""
    from gen.weapon_cut import atlas_frame
    x, y, ww, hh, gx, gy = atlas_frame(w["weapons"][probe], g, name)
    img = np.asarray(wpage.crop((x, y, x + ww, y + hh)))[..., 3] > 0
    m = np.zeros((CELL * 3, CELL * 3), bool)
    ox, oy = int(round(CELL + g["x"] - gx)), int(round(CELL + g["y"] - gy))
    m[oy:oy + hh, ox:ox + ww] = img
    yy, xx = np.mgrid[:CELL * 3, :CELL * 3]
    m &= (xx - CELL - g["x"]) ** 2 + (yy - CELL - g["y"]) ** 2 > 16
    return m


SIDE_EXEMPT = ("defend", "offhand", "hurt", "slash_wind", "slash_follow", "heavy_", "punch_chamber", "punch_recover",
               "run_")    # keys whose sword arm is drawn back or across by design (the shield forward, a wind-up)


def dual_classes(motion: dict | None = None) -> set[str]:
    """Pass RA E7 (docs/REMIX_ATTACK_PLAN.md): the classes with a `place: dual` move in weapon-motion.yaml
    `attackMoves`. A dual class holds a weapon in each hand, so W5 (a weapon in the back fist: changed hands?) does not
    apply to it (src/core/schemaValidationRemix.ts `dualClassesOf` is the twin)."""
    if motion is None:
        import yaml
        motion = yaml.safe_load((Path(__file__).resolve().parents[2] / "assets" / "data" / "weapon-motion.yaml").read_text())
    rows = (motion or {}).get("attackMoves") or {}
    return {c for c, row in rows.items() if any((m or {}).get("place") == "dual" for m in ((row or {}).get("moves") or {}).values())}


def grip_side(cell: np.ndarray, g: dict, cols, foot: int) -> str | None:
    """'front' when the gripping glove patch lies left of the other hand's (the hero faces left), else 'back'; None
    with one hand in view. The boots (the bottom 14 rows) are left out."""
    m = HH._mask(cell, cols)
    m[max(0, foot - 14):] = False
    lab = HH._label8(m)
    ids, cnt = np.unique(lab[lab > 0], return_counts=True)
    big = [int(i) for i, c in sorted(zip(ids.tolist(), cnt.tolist()), key=lambda t: (-t[1], t[0])) if c >= 6][:3]
    ys, xs = np.nonzero(lab > 0)
    if not len(xs):
        return None
    d = (xs + 0.5 - g["x"]) ** 2 + (ys + 0.5 - g["y"]) ** 2
    gi = int(lab[ys[d.argmin()], xs[d.argmin()]])
    others = [i for i in big if i != gi]
    if not others:
        return None
    return "front" if np.nonzero(lab == gi)[1].mean() < np.nonzero(lab == others[0])[1].mean() else "back"


def hair_lum(cell: np.ndarray) -> float | None:
    """The mean luminance of the figure's top 18 % (the hair / helmet), outline px left out."""
    op = cell[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    if not len(ys):
        return None
    y0, y1 = ys.min(), ys.min() + max(1, int((ys.max() - ys.min() + 1) * 0.18))
    px = cell[y0:y1][op[y0:y1]][:, :3].astype(np.float64)
    px = px[px.sum(1) > 60]
    return float((px @ np.array([0.3, 0.59, 0.11])).mean()) if len(px) else None


def colour_checks(e: dict, cells: dict, keys: list[str]) -> dict[str, list[dict]]:
    """W9 and W10 over the drawn keys (bridges re-time their keys' pixels)."""
    from gen import hero_holes as HO
    from gen.hero_hw_review import sequences
    res: dict[str, list[dict]] = {}
    for n in keys:
        big = [h for h in HO.holes(cells[n]) if len(h) >= HOLE_MIN]
        if big:
            at = ", ".join(f"({min(x for _, x in h)}, {min(y for y, _ in h)}) {len(h)} px" for h in big[:4])
            res.setdefault(n, []).append(_flag("hole", "warn", f"see-through gap(s) inside the figure: {at}"))
    lum = {n: hair_lum(cells[n]) for n in keys}
    vals = sorted(v for k, v in lum.items() if v is not None and k not in DRIFT_EXEMPT)
    r = vals[len(vals) // 2] if vals else None      # the median key (READY itself may be the odd one out)
    for n in keys:
        if r is not None and lum[n] is not None and n not in DRIFT_EXEMPT and abs(lum[n] - r) > DRIFT_READY:
            res.setdefault(n, []).append(_flag("colour", "warn", f"the hair band is {lum[n] - r:+.0f} levels off "
                                                                 f"the keys' median brightness (shaded unlike the others)"))
    for tag, (steps, _) in sequences(e["poses"]).items():
        ks = [k for k, _ in steps if k in lum and lum[k] is not None and k not in DRIFT_EXEMPT]
        for k1, k2 in zip(ks, ks[1:]):
            d = lum[k2] - lum[k1]
            if abs(d) > DRIFT_STEP and not any(f["check"] == "colour" for f in res.get(k2, [])):
                res.setdefault(k2, []).append(_flag("colour", "warn", f"the hair band is {d:+.0f} levels off {k1}'s "
                                                                      f"in {tag} (the colours change mid-sequence)"))
        drawn = [k for k in ks if k != "ready"]
        if "ready" in ks and len(drawn) >= 2:
            m = sum(lum[k] for k in drawn) / len(drawn) - lum["ready"]
            if abs(m) > DRIFT_SEQ:
                for k in drawn:
                    if not any(f["check"] == "colour" for f in res.get(k, [])):
                        res.setdefault(k, []).append(_flag("colour", "warn", f"{tag}'s keys average {m:+.0f} levels "
                                                           f"off READY's hair band (the sequence is shaded unlike READY)"))
    return res


def _flag(check, sev, msg):
    return {"check": check, "sev": sev, "msg": msg}


def lint_class(cls: str, a=None, w=None, wpage=None, meta_dir: Path | None = None) -> dict[str, list[dict]]:
    if a is None:
        a, w, wpage = _load()
    e, cells = _cells(a, cls)
    meta_dir = meta_dir or Path(__file__).resolve().parent / "approved" / cls / "hw"
    meta = json.loads((meta_dir / "battle.json").read_text())
    from gen import hero_grip_float as GF
    cols = meta.get("hand_colours") or []
    res: dict[str, list[dict]] = {}
    hands: dict[str, dict] = {}
    for n, g in e["grips"].items():
        if g.get("drop") or n not in cells:
            continue
        cell = cells[n]
        fl = []
        hm = HH._mask(cell, cols) if cols else cell[..., 3] > 0
        ys, xs = np.nonzero(hm)
        d = math.sqrt(float(((xs + 0.5 - g["x"]) ** 2 + (ys + 0.5 - g["y"]) ** 2).min())) if len(xs) else 99.0
        if GF.floats(meta, n):
            pass        # pass RA: a rod no hand holds (hero_grip_float.py): the grip is the rod's point, off every fist
        elif d > HAND_R:
            # D-HW42b: a rod copy's grip is the drawn rod's; where the holding hand is hidden behind the body (no hand
            # px within reach, the rod still read) the miss is a warning up to 6 px
            rodg = meta.get("rod_scheme") and d <= 6.0 and ((meta.get("grips", {}).get(n) or {}).get("rod") or n not in meta["poses"])     # ... or a bridge between two rod grips
            fl.append(_flag("hand", "warn" if rodg else "error", f"the grip ({g['x']:.0f}, {g['y']:.0f}) is {d:.1f} px off the drawn fist"))
        h = HH.settle(cell, (g["x"], g["y"]), cols, max_move=None if n in meta["poses"] else HH.BRIDGE_MOVE) if cols else {"ok": False, "why": "no hand colours"}
        hands[n] = h
        if not h["ok"]:
            if not GF.floats(meta, n):     # (a floating rod has no hand to find)
                fl.append(_flag("found", "warn", f"no hand found ({h['why']}): the angle is the brief's"))
        elif h["forearm"] is not None and g.get("align") not in ("locked", "rod"):
            # a locked grip was placed by a person; a rod grip's angle is the drawn rod's (D-HW42: the rod copy is the
            # weapon's line, never the hand solver's)
            align = g.get("align", "perp")
            line = HH.two_hand_line((g["x"], g["y"]), g.get("second")) if g.get("twoHand") else None
            if line is not None:
                # two hands on one grip: the blade runs along the line through both fists
                align, base = "along", line
            elif align == "along_line":
                align, base = "along", h["forearm"]
            else:
                base = h["forearm"] + (90.0 if align == "perp" else 0.0)
            dev = min(abs(HH._diff(g["angle"], base)), abs(HH._diff(g["angle"], base + 180.0)))
            near = min((base % 360.0, (base + 180.0) % 360.0), key=lambda c: abs(HH._diff(g["angle"], c)))
            tol = AXIS_TOL
            if HH._tip_y(g["y"], near, HH.FLOOR_L) > e["footRow"] + 2:
                tol = HH.FLOOR_TILT + 6.0          # the hand's own line goes through the floor: the floor rule leans it
            if dev > tol:
                fl.append(_flag("axis", "error", f"the blade ({g['angle']:.0f}) is {dev:.0f} deg off the hand's "
                                                 f"{align} line ({base % 180:.0f})"))
        bm = blade_mask(w, wpage, g, probe_for(n), n)
        if g["z"] == "front" and bm.sum():
            # the user's rule (2026-12-10): the weapon follows the hand. A hand in front keeps its blade in front, so
            # a blade over the body is fine (a low follow-through across the thighs); only one over the face is shown,
            # to be turned clear of it, never sent behind
            head = np.zeros_like(bm)
            ys0 = np.nonzero((cell[..., 3] > 0).any(1))[0]
            h0, h1 = ys0.min(), ys0.min() + int((ys0.max() - ys0.min()) * HEAD_SHARE)
            head[CELL + h0:CELL + h1, CELL:2 * CELL] = (cell[h0:h1, :, 3] > 0) & ~hm[h0:h1]
            share = float((bm & head).sum() / bm.sum())
            if share > FACE_SHARE:
                fl.append(_flag("face", "warn", f"{share:.0%} of the front blade lies over the head: turn it clear of "
                                                f"the face (the hand is in front, so the blade stays in front)"))
        if bm.sum() and not n.startswith("punch_"):
            ys3 = np.nonzero(bm.any(1))[0] - CELL
            below = int(ys3.max() - e["footRow"]) if len(ys3) else 0
            if below > FLOOR_SLACK:
                # D-HW42: a rod grip's line is drawn; a probe weapon longer than the drawn rod is rested on the
                # ground by the runtime (bladeHold.placeHold), so it is shown, not refused
                sev = "warn" if n.startswith(("kneel", "down")) or g.get("align") == "rod" else "error"
                fl.append(_flag("floor", sev, f"the blade goes {below} px below the feet row (through the floor)"))
        if fl:
            res[n] = fl
    dual = cls in dual_classes()      # pass RA E7: a dual class has a weapon in each fist; W5 does not apply
    for n, g in e["grips"].items():
        if dual or g.get("drop") or g.get("twoHand") or n not in meta["poses"] or n.startswith(SIDE_EXEMPT):
            continue
        side = grip_side(cells[n], g, cols, e["footRow"])
        if side == "back":
            res.setdefault(n, []).append(_flag("side", "warn", "the weapon is in the BACK fist (the front fist is the "
                                                               "sword hand in every other key): changed hands?"))
    for loop in LOOPS:
        if len(loop) == 4 and not all(k in e["grips"] for k in loop):
            continue        # a 2-key sheet has no 4-key cycle
        ks = [k for k in loop if k in e["grips"] and not e["grips"][k].get("drop")]
        for k1, k2 in zip(ks, ks[1:] + ks[:1]):
            d = abs(HH._diff(e["grips"][k1]["angle"], e["grips"][k2]["angle"]))
            if d > LOOP_JUMP:
                res.setdefault(k2, []).append(_flag("jump", "warn", f"the weapon turns {d:.0f} deg from {k1} in a "
                                                                   f"looping cycle (it flips)"))
    for n, fl in colour_checks(e, cells, [k for k in meta["poses"] if k in cells]).items():
        res.setdefault(n, []).extend(fl)
    from gen.hero_hw_review import sequences
    for tag, (steps, _) in sequences(e["poses"]).items():
        if not tag.startswith(("attack_", "cast")) or tag == "attack_punch":
            continue
        ks = [k for k, _ in steps if k in e["grips"] and not e["grips"][k].get("drop")]
        for k1, k2 in zip(ks, ks[1:]):
            d = abs(HH._diff(e["grips"][k1]["angle"], e["grips"][k2]["angle"]))
            if d > SEQ_FLIP and not any(f["check"] == "flip" for f in res.get(k2, [])):
                res.setdefault(k2, []).append(_flag("flip", "warn", f"the weapon turns {d:.0f} deg from {k1} in {tag} "
                                                                   f"(it points back the other way)"))
    return {n: res[n] for n in e["poses"] if n in res}


def sheet(cls: str, flags: dict, out: Path, s: int = 4) -> Path | None:
    if not flags:
        return None
    a, w, wpage = _load()
    from gen.hero_hw_review import Atlas, label
    at = Atlas()
    e = a["sheets"][f"{cls}@hw"]
    tiles = []
    for n, fl in flags.items():
        im, g = at.frame(cls, n, PROBE)
        d = ImageDraw.Draw(im)
        fit = (g or {}).get("fit")
        h = {} if g is None else HH.hand(_cells(a, cls)[1][n], (g["x"], g["y"]), json.loads(
            (Path(__file__).resolve().parent / "approved" / cls / "hw" / "battle.json").read_text()).get("hand_colours") or [])
        if h.get("ok"):
            pad = 40
            fx, fy = (h["fist"][0] + pad) * s, (h["fist"][1] + pad) * s
            px, py = (h["prox"][0] + pad) * s, (h["prox"][1] + pad) * s
            d.line([px, py, fx, fy], fill=(255, 255, 0), width=3)
            d.ellipse([fx - 6, fy - 6, fx + 6, fy + 6], outline=(0, 255, 0), width=3)
        del fit
        tiles.append(label(im, f"{n}: " + "; ".join(f"{f['check']} {f['msg']}" for f in fl)[:110]))
    cols = 4
    W, H = tiles[0].size
    im = Image.new("RGBA", (W * min(cols, len(tiles)), H * ((len(tiles) + cols - 1) // cols)), (20, 20, 28, 255))
    for k, t in enumerate(tiles):
        im.paste(t, (k % cols * W, k // cols * H))
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{cls}_weapon_lint.png"
    im.save(p)
    return p


def main(argv: list[str]) -> int:
    a, w, wpage = _load()
    classes = sorted(k[:-3] for k in a["sheets"] if k.endswith("@hw")) if "--all" in argv else \
        [x for i, x in enumerate(argv) if not x.startswith("--") and (i == 0 or argv[i - 1] not in ("--json", "--sheet"))]
    allres, n_err = {}, 0
    from gen import hero_hw_poses, hero_weapon_visible
    hold_atlas = hero_hw_poses.HoldAtlas()
    for cls in classes:
        res = lint_class(cls, a, w, wpage)
        for n, fl in hero_weapon_visible.check_class(cls, hold_atlas).items():   # H9: a weapon never disappears
            res.setdefault(n, []).extend(fl)
        allres[cls] = res
        for n, fl in res.items():
            for f in fl:
                n_err += f["sev"] == "error"
                if f["sev"] != "info" or "--info" in argv:
                    print(f"{f['sev']:5s} {cls:10s} {n:15s} {f['check']:7s} {f['msg']}")
        if "--sheet" in argv:
            p = sheet(cls, res, Path(argv[argv.index("--sheet") + 1]))
            if p:
                print(p)
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(allres, indent=1))
    nf = sum(len(r) for r in allres.values())
    print(f"hero_weapon_lint: {len(classes)} sheets, {nf} frames flagged, {n_err} errors")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
