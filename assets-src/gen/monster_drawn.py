"""Pass MSR drawn rigs (docs/MONSTER_REGEN_PLAN.md 2.4-2.6, 4 P3): every atlas frame from the drawn keys, no joints.

A rig `mode: drawn` (G-R) builds each frame of the 2.4 table from the sheet's keys (approved/<id>/monster_<size>.png,
poses idle, attack, hurt, wind, attack_raise, swing, follow, cast, special, charge): a whole key, `bridge(A -> B)` =
kneel_bridge.toward(A, B, 0.35) (A's own pixels re-timed toward B's box), `drop(A)` = kneel_bridge.breath(A) (the upper
body 1 px lower), or `bright(A)`: A with its `fx_colours` one palette step brighter (cast_release). A bridge or drop
that fails its frame checks falls back to the whole key A (`alias`, locked as `alias:<frame>`). The kneel frames come
from `kneel: {source: user}` (the drawn KNEEL key through the kneel bridge). A boss sheet (SWING and FOLLOW keys) takes
the boss column; RAISE adds the heavy rows.

A rig `mode: hybrid` (G-A, an EF-H sheet) keeps its joint rig for the sequences it has; the keys of
approved/<id>/msr_keys.png (monster_sheet.py, mode add) feed only cast*, spc_*, charge*, and for a boss atk_wind2,
atk_mid, atk_follow and (MSR L4) atk_wind1, atk_recover (2.6).

`check_sprite` (monster_drawn_check) runs the 2.5 set. `settle` applies 2.4's fallback to the sequence checks too: a
bridge or drop on a step that fails continuity becomes the whole key it was made from.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

U = 0.35
BREATH_AT = 0.45
MSR_KEYS = ("wind", "swing", "follow", "special", "charge")    # drawn keys beyond monster_recipes.KEYFRAMES
SPECIAL_FRAMES = ["spc_wind", "special", "spc_release", "spc_recover"]
CHARGE_FRAMES = ["charge", "charge_b"]
SEQUENCES = {"attack": ["idle", "atk_wind1", "atk_wind2", "atk_mid", "attack", "atk_follow", "atk_recover", "idle"],
             "heavy": ["idle", "atk_raise_in", "attack_raise", "atk_raise_b", "attack_raise", "atk_swing", "atk_swing2",
                       "attack", "atk_follow", "atk_recover", "idle"],
             "hurt": ["idle", "hurt_in1", "hurt_in2", "hurt"],
             "daze": ["idle", "daze", "daze_b"],
             "cast": ["idle", "cast_gather", "cast_rise", "cast", "cast_release"],
             "special": ["idle", "spc_wind", "special", "spc_release", "spc_recover", "idle"],
             "charge": ["idle", "charge", "charge_b"],
             "kneel": ["idle", "kneel_in1", "kneel_in2", "kneel", "kneel_b"]}
NEEDS = {"attack": "wind", "heavy": "attack_raise", "cast": "cast", "special": "special", "charge": "charge",
         "kneel": "kneel"}
# The swap step of a one-source bridge: from bridge(A -> B) at u 0.35 on to the key B itself the figure covers the
# remaining 0.65 of the A-B span in one step (one in-between per gap; the near-keyframe rule caps u at 0.35), so that
# step takes 1 - U plus a 0.05 rounding margin as its centroid share, as the kneel bridge's swap step takes 0.65
# (kneel_checks.BRIDGE_SWAP_SHARE, ruling KT2-A); every other step keeps 0.5.
SWAP_SHARE = 1 - U + 0.05
HYBRID = ("cast_gather", "cast_rise", "cast_release", "spc_wind", "spc_release", "spc_recover", "charge_b",
          "atk_wind1", "atk_wind2", "atk_mid", "atk_follow", "atk_recover")   # atk_wind1, atk_recover: MSR L4 (they lead into the drawn WIND and out of FOLLOW)


def mode(cfg: dict | None) -> str | None:
    m = (cfg or {}).get("mode")
    if m not in (None, "drawn", "hybrid"):
        raise ValueError(f"rig {(cfg or {}).get('sprite')}: mode {m!r} is not drawn or hybrid")
    return m


def extra_frames(frames) -> list[str]:
    """The atlas frames a sheet's drawn keys add (none for every pre-MSR sheet)."""
    return (SPECIAL_FRAMES if "special" in frames else []) + (CHARGE_FRAMES if "charge" in frames else [])


def table(keys) -> dict[str, tuple]:
    """Frame -> (kind, A[, B]) of plan 2.4 for a sheet with these keys."""
    k = set(keys)
    boss = {"swing", "follow"} <= k
    t: dict[str, tuple] = {"idle_b": ("drop", "idle")}
    if "wind" in k:
        t["atk_wind1"], t["atk_wind2"] = ("bridge", "idle", "wind"), ("key", "wind")
        t["atk_mid"] = ("key", "swing") if boss else ("bridge", "wind", "attack")
    t["atk_follow"] = ("key", "follow") if boss else ("key", "attack")
    t["atk_recover"] = ("bridge", "follow", "idle") if boss else ("bridge", "attack", "idle")
    if "attack_raise" in k:
        t["atk_raise_in"], t["atk_raise_b"] = ("bridge", "idle", "attack_raise"), ("drop", "attack_raise")
        t["atk_swing"] = ("key", "swing") if "swing" in k else ("bridge", "attack_raise", "attack")
        t["atk_swing2"] = ("bridge", "swing" if "swing" in k else "attack_raise", "attack")
    t["hurt_in1"], t["hurt_in2"] = ("bridge", "idle", "hurt"), ("key", "hurt")
    t["daze"], t["daze_b"] = ("bridge", "idle", "hurt"), ("drop", "daze")
    if "cast" in k:
        t["cast_gather"], t["cast_rise"], t["cast_release"] = ("bridge", "idle", "cast"), ("key", "cast"), \
            ("bright", "cast")
    if "special" in k:
        t["spc_wind"], t["spc_release"] = ("bridge", "idle", "special"), ("key", "special")
        t["spc_recover"] = ("bridge", "special", "idle")
    if "charge" in k:
        t["charge_b"] = ("drop", "charge")
    return t


def _low(a: np.ndarray) -> int:
    return int(np.nonzero((a[..., 3] > 0).any(1))[0].max())


def bright(a: np.ndarray, fx, palette: np.ndarray) -> np.ndarray:
    """Each fx colour's px moved to the nearest sheet colour that is brighter (luma) than it (none: unchanged)."""
    out = a.copy()
    luma = palette @ np.array([0.3, 0.59, 0.11])
    for c in fx or []:
        c = np.array(c[:3], np.float64)
        up = palette[luma > float(c @ np.array([0.3, 0.59, 0.11])) + 1e-6]
        if not len(up):
            continue
        n = up[int(((up - c) ** 2).sum(1).argmin())]
        m = (a[..., 3] > 0) & (a[..., :3] == c.astype(np.uint8)).all(-1)
        out[m, :3] = n.astype(np.uint8)
    return out


def _entry(img, src, toward, u, floating, kind, alias=None) -> dict:
    return {"img": img, "labels": None, "src": src, "toward": toward, "u": u, "joints": {}, "rots": {},
            "pinned": True, "prop_px": {}, "dy": 1 if kind == "drop" else 0, "dx": 0, "floating": floating,
            "drawn": kind, "alias": alias}


def frame_fail(name: str, a, src, toward, u, bottom: int, allowed: set, sid: str | None, floating: bool) -> list[str]:
    """The 2.5 frame checks of one drawn frame (a bridge or drop against its one source)."""
    from gen import anim_checks as C
    from gen import kneel_checks as KC
    from gen import monster_check as MC
    out = KC.bridge_frame(name if name != "daze_b" else "kneel_b", a, src, toward, u, a.shape[0], allowed)
    out += C.magenta(a, MC.MAGENTA_ART.get(sid, ()))
    want = _low(src) if floating else bottom
    return out + ([] if _low(a) == want else [f"feet: lowest row {_low(a)} != {want}"])


def drawn_frames(sid: str, cfg: dict, kfs: dict[str, Image.Image], meta: dict, only=None) -> dict[str, dict]:
    from gen import kneel_bridge as KB
    from gen import monster_check as MC
    arrs = {k: np.asarray(v.convert("RGBA")).copy() for k, v in kfs.items()}
    bottom, floating = int(meta["bottom_row"]), bool(meta.get("floating") or cfg.get("floating"))
    allowed = MC.palette(kfs)
    pal = np.array(sorted(allowed), np.float64)
    o = KB.options(None, f"rig {sid}")
    out: dict[str, dict] = {}
    get = (lambda n: out[n]["img"] if n in out else arrs[n])
    for name, spec in table(arrs).items():
        if only is not None and name not in only:
            continue
        kind, a = spec[0], spec[1]
        if a not in arrs and a not in out:
            continue
        src = get(a)
        if kind == "key":
            out[name] = _entry(src.copy(), a, a, 0.0, floating, "key")
            continue
        if kind == "bright":
            out[name] = _entry(bright(src, cfg.get("fx_colours"), pal), a, a, 0.0, floating, "bright")
            continue
        dst = get(spec[2]) if kind == "bridge" else src
        lim = max(bottom, _low(src), _low(dst))
        img = KB.reink(KB.clear_border(KB.toward(src, dst, U, o), lim), src, cfg.get("fx_colours")) \
            if kind == "bridge" else KB.clear_border(KB.breath(src, BREATH_AT), lim)
        u = U if kind == "bridge" else 0.0
        to = spec[2] if kind == "bridge" else a
        if frame_fail(name, img, src, dst, u, bottom, allowed, sid, floating):
            out[name] = _entry(src.copy(), a, a, 0.0, floating, "key", alias=a)
        else:
            out[name] = _entry(img, a, to, u, floating, kind)
    return out


def base(kfs: dict, meta: dict) -> dict:
    """The joint rig's keys of a hybrid sheet (the msr_keys taken out)."""
    return {k: v for k, v in kfs.items() if k not in (meta.get("msr_keys") or [])}


def generate(sid: str, cfg: dict, kfs: dict[str, Image.Image], meta: dict) -> dict[str, dict]:
    from gen import kneel as KN
    from gen import monster_anim as MA
    if mode(cfg) == "hybrid":
        joint = {k: v for k, v in cfg.items() if k != "mode"}
        out = MA.generate(sid, joint, base(kfs, meta), meta)
        new = set(meta.get("msr_keys") or [])
        want = {n for n, s in table(kfs).items() if n in HYBRID and set(s[1:]) & new}
        return {**out, **settle(sid, cfg, kfs, drawn_frames(sid, cfg, kfs, meta, want))}
    from gen import monster_drawn_orbit as MDO            # MSR K6: EF-D's idle orbit on a drawn rig
    floating = bool(meta.get("floating") or cfg.get("floating"))
    out = settle(sid, cfg, kfs, drawn_frames(sid, cfg, kfs, meta))
    return {**out, **MDO.frames(sid, cfg, np.asarray(kfs["idle"].convert("RGBA")), out),
            **KN.bridge_frames(sid, cfg, kfs, meta, floating)}


def check_sprite(sid: str, cfg: dict, kfs: dict, meta: dict, gen: dict | None = None,
                 with_lock: bool = True) -> dict[str, list[str]]:
    """The 2.5 checks of a drawn (or hybrid) rig (monster_drawn_check)."""
    from gen import monster_drawn_check as MDC
    return MDC.check_sprite(sid, cfg, kfs, meta, gen, with_lock)


def settle(sid: str, cfg: dict, kfs: dict, out: dict) -> dict:
    """2.4's fallback for the sequence checks: a bridge or drop on a step that fails its continuity becomes the whole
    key it was made from (an alias), until every drawn sequence passes or nothing is left to alias."""
    from gen import monster_drawn_check as MDC
    arrs = {k: np.asarray(v.convert("RGBA")) for k, v in kfs.items()}
    cell_h = arrs["idle"].shape[0]
    for _ in range(len(out) + 1):
        imgs = {**arrs, **{n: f["img"] for n, f in out.items()}}
        hit = set()
        for seq, names in SEQUENCES.items():
            if seq == "kneel" or NEEDS.get(seq, "idle") not in arrs:
                continue
            for a, b, _e, f in MDC.step_fails(seq, names, imgs, arrs, out, sid, cell_h):
                hit |= {n for n in (a, b) if n in out and out[n].get("drawn") in ("bridge", "drop")}
        if not hit:
            return out
        for n in hit:
            src = out[n]["src"]
            out[n] = _entry(imgs[src].copy(), src, src, 0.0, out[n]["floating"], "key", alias=src)
    return out


def atlas_anchors(meta: dict, frames) -> dict:
    """The atlas anchors of an MSR sheet (plan 4 P5; none for any other sheet): centre (the idle box's centre), the
    reviewer's optional mouth / hand points (approved json `points`), contact (each sequence's contact frame) and, for
    a floater, shadow (the idle box's bottom centre column on the feet row)."""
    if not meta.get("msr"):
        return {}
    from gen import monster_atlas as AT
    l, t, r, b = AT.anchors(frames["idle"])["idleBox"]
    out = {"centre": [int(round((l + r) / 2)), int(round((t + b) / 2))],
           **{k: [int(v) for v in p] for k, p in (meta.get("points") or {}).items() if k in ("mouth", "hand")},
           "contact": {k: k for k in ("attack", "cast", "special") if k in frames}}
    if meta.get("floating"):
        out["shadow"] = [int(round((l + r) / 2)), int(meta["bottom_row"])]
    return out


def aliases(gen: dict) -> list[str]:
    return sorted(n for n, f in gen.items() if f.get("alias"))
