"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): a redrawn hero sheet's bridge frames, from its drawn keys, no joints.

The hero port of monster_drawn.py: a bridge `toward(A, B, u)` (A's own pixels re-timed toward B's box,
kneel_bridge.toward) or a drop `breath(A)` (the upper body 1 px lower). A bridge that fails its frame checks falls
back to the whole key A (an alias).

Grips ride the same transform: the bridge is run a second time on a coordinate image (each px holding its source x,
y; the same alpha, so the same seams, shifts and shear), and the grip point lands where its nearest source px went.
A bridge's angle is A's turned u of the way to B's (the shorter way round); its z is A's. The runtime never
interpolates a grip.

Table (plan 2.8): per drawn profile <p>_b1 = ready -> k1, <p>_b2 = k2 -> k3, <p>_b3 = k3 -> ready; idle_b = ready, 1 px
drop; cast_gather / cast_rise = ready -> cast at u 0.35 / cast -> ready at 0.35 (0.65 of the way), cast_release = cast -> ready at 0.35;
kneel_in1 = ready -> kneel 0.35, kneel_in2 = kneel -> ready 0.35, kneel_b = kneel, 1 px drop. The core frames old
readers name are aliases: attack = the first drawn profile's contact key (slash_strike, else punch_jab), atk_wind1 /
atk_wind2 / atk_mid / atk_follow = slash_b1 / slash_wind / slash_b2 / slash_follow (punch's when there is no slash).

Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1): a new class's sheet draws moves, not profiles: per move <id> with its n
keys mv_<id>_k1..k<n> (3 to 6, hero_hw_newmoves.py) the bridges mv_<id>_b1 = ready -> k1 and, from the second key on,
mv_<id>_b<i> = k<i> -> the next key (the last key's: -> ready); with three keys b2 = k2 -> k3, b3 = k3 -> ready, as a
profile's. With no drawn profile the core aliases are the first move's first three keys (so any reader plays an attack).
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

U = 0.35
BREATH_AT = 0.45
PROFILES = {"slash": ("wind", "strike", "follow"), "heavy": ("raise", "strike", "follow"),
            "thrust": ("draw", "lunge", "recover"), "flail": ("wind", "whirl", "snap"),
            "punch": ("chamber", "jab", "recover")}


def table(keys) -> dict[str, tuple]:
    """Frame -> ("bridge", A, B, u) | ("drop", A) | ("alias", A) for a sheet with these drawn keys."""
    k = set(keys)
    t: dict[str, tuple] = {"idle_b": ("drop", "ready")}
    if "cast" in k:
        t["cast_gather"] = ("bridge", "ready", "cast", 0.35)
        t["cast_rise"] = ("bridge", "cast", "ready", U)          # 0.65 of the way, drawn from the nearer key
        t["cast_release"] = ("bridge", "cast", "ready", U)
    if "kneel" in k:
        t["kneel_in1"] = ("bridge", "ready", "kneel", U)
        t["kneel_in2"] = ("bridge", "kneel", "ready", U)
        t["kneel_b"] = ("drop", "kneel")
    drawn = [p for p, ks in PROFILES.items() if all(f"{p}_{x}" in k for x in ks)]
    for p in drawn:
        k1, k2, k3 = (f"{p}_{x}" for x in PROFILES[p])
        t[f"{p}_b1"] = ("bridge", "ready", k1, U)
        t[f"{p}_b2"] = ("bridge", k2, k3, U)
        t[f"{p}_b3"] = ("bridge", k3, "ready", U)
    from gen import hero_hw_newmoves as NM
    moves = []
    for i, n in NM.move_keys(list(dict.fromkeys(keys))).items():     # a move of n keys, 3 to 6 (hero_hw_newmoves.bridges)
        moves.append(f"mv_{i}")
        for name, (src, dst) in NM.bridges(i, n).items():
            t[name] = ("bridge", src, dst, U)
    first = "slash" if "slash" in drawn else ("punch" if "punch" in drawn else (drawn[0] if drawn else None))
    if first is None and moves:
        first = moves[0]
        k1, k2, k3 = (f"{first}_k{j}" for j in (1, 2, 3))
    elif first:
        k1, k2, k3 = (f"{first}_{x}" for x in PROFILES[first])
    if first:
        t["attack"] = ("alias", k2)
        t["atk_wind1"], t["atk_wind2"] = ("alias", f"{first}_b1"), ("alias", k1)
        t["atk_mid"], t["atk_follow"] = ("alias", f"{first}_b2"), ("alias", k3)
    return t


def _coords(a: np.ndarray) -> np.ndarray:
    h, w = a.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    c = np.zeros_like(a)
    c[..., 0], c[..., 1], c[..., 2] = xx, yy, 1
    c[..., 3] = a[..., 3]
    return c


def carry(pt, src_coords: np.ndarray, out_coords: np.ndarray) -> list[float] | None:
    """Where the source point `pt` lands in a transformed frame: at its nearest source px's new place."""
    m = out_coords[..., 3] > 0
    if not m.any():
        return None
    ys, xs = np.nonzero(m)
    sx, sy = out_coords[ys, xs, 0].astype(np.float64), out_coords[ys, xs, 1].astype(np.float64)
    d = (sx - pt[0]) ** 2 + (sy - pt[1]) ** 2
    i = int(d.argmin())
    return [round(float(xs[i] + pt[0] - sx[i]), 2), round(float(ys[i] + pt[1] - sy[i]), 2)]


def _turn(a: float, b: float, u: float) -> float:
    d = ((b - a + 180.0) % 360.0) - 180.0
    return round((a + d * u) % 360.0, 2)


def _grip_through(g: dict | None, gb: dict | None, src: np.ndarray, coords_out: np.ndarray, u: float) -> dict | None:
    if not g:
        return None
    out = {kk: (dict(v) if isinstance(v, dict) else v) for kk, v in g.items()}
    sc = _coords(src)
    if "drop" in g:
        out["drop"] = dict(g["drop"])
        p = carry(g["drop"]["at"], sc, coords_out)
        if p is None:
            return None
        out["drop"]["at"] = p
        if "off" in g:
            from gen import hero_hw_dual as DU
            DU.through(out, g, None, lambda pt: carry(pt, sc, coords_out), u)
        return out
    p = carry(g["at"], sc, coords_out)
    if p is None:
        return None
    out["at"] = p
    if "second" in g:
        out["second"] = carry(g["second"], sc, coords_out) or g["second"]
    if gb and "angle" in gb and "drop" not in gb:
        out["angle"] = _turn(g["angle"], gb["angle"], u)
    if "off" in g:     # pass RA3: a dual class's off-hand grip is carried as the main one (gen/hero_hw_dual.py)
        from gen import hero_hw_dual as DU
        DU.through(out, g, gb, lambda pt: carry(pt, sc, coords_out), u)
    out.pop("fist", None)          # re-cut on the bridge frame by the caller
    out["bridged"] = True
    return out


LOCK_SNAP = 3.5   # native px a bridge of a locked key may move its carried grip onto the drawn fist (3.0 until white mage P2 fix1)


def _rehand(g: dict, ga: dict, img: np.ndarray, cols, name: str, log: list[str]) -> dict:
    """Plan 11: the bridge's grip on its own drawn fist, the weapon turned rigidly with the hand from key A's (the
    bridge is A's pixels re-timed, so A's hold is the one drawn), not toward B's angle."""
    from gen import hero_hand as HH
    fit_a = ga.get("fit") or {}
    if fit_a.get("align") == "rod":
        # D-HW42: A's hold is a drawn rod, and so is B's: the bridge's weapon turns from A's rod toward B's by the
        # bridge's share (the angle `_grip_through` set; A's alone when B has no rod), about the bridge's own fist
        h = HH.settle(img, g["at"], cols, max_move=HH.BRIDGE_MOVE)
        if h["ok"]:
            dx, dy = h["fist"][0] - g["at"][0], h["fist"][1] - g["at"][1]
            g["at"] = list(h["fist"])
            if "second" in g:
                g["second"] = [round(g["second"][0] + dx, 2), round(g["second"][1] + dy, 2)]
        else:
            log.append(f"{name}: hand not refit on the bridge ({h['why']}): the carried grip kept")
        g["fit"] = {"ok": True, "forearm": h.get("forearm"), "prox": h.get("prox", list(g["at"])), "offset": 0.0,
                    "align": "rod", "n": h.get("n", 0)}
        return g
    g["angle"] = ga["angle"]
    if fit_a.get("align") == "locked":
        # A's grip was placed by hand (its hand's colours fail): A's angle stands, and the carried point too unless
        # the bridge's re-timing slid it off the fist (P2, D-HW31): then it moves to the nearest hand px within
        # LOCK_SNAP, the angle unchanged
        hm = HH._mask(img, cols) if cols else None
        if hm is not None and hm.any():
            ys, xs = np.nonzero(hm)
            d2 = (xs + 0.5 - g["at"][0]) ** 2 + (ys + 0.5 - g["at"][1]) ** 2
            j = int(d2.argmin())
            if 1.0 < d2[j] ** 0.5 <= LOCK_SNAP:
                dx, dy = float(xs[j] + 0.5 - g["at"][0]), float(ys[j] + 0.5 - g["at"][1])
                log.append(f"{name}: locked grip carried to {g['at']}, off the fist: moved {dx:+.1f}, {dy:+.1f}")
                g["at"] = [round(g["at"][0] + dx, 2), round(g["at"][1] + dy, 2)]
                if "second" in g:
                    g["second"] = [round(g["second"][0] + dx, 2), round(g["second"][1] + dy, 2)]
        flen = HH.FLOOR_L_HEAVY
        if name.startswith("heavy_") and HH._tip_y(g["at"][1], g["angle"], flen) > img.shape[0] - 5:
            # P2 (D-HW32): A's locked angle would put this sequence's longer weapon through the floor (a low READY
            # into the hammer's bridge): lift it toward the nearer horizontal, 1 deg at a time, just clear
            a0 = g["angle"] % 360.0
            to = 0.0 if a0 >= 270.0 else 180.0
            step = 1.0 if to == 0.0 else -1.0
            a = a0
            while HH._tip_y(g["at"][1], a, flen) > img.shape[0] - 5 and abs((a % 360.0) - to) > 0.5:
                a = (a + step) % 360.0
            log.append(f"{name}: locked angle {a0:.0f} lifted to {a:.0f} off the floor")
            g["angle"] = round(a, 2)
        g["fit"] = {"ok": True, "forearm": None, "prox": list(g["at"]), "offset": 0.0, "align": "locked", "n": 0}
        return g
    h = HH.settle(img, g["at"], cols, max_move=HH.BRIDGE_MOVE)
    if not h["ok"]:
        log.append(f"{name}: hand not refit on the bridge ({h['why']}): the carried grip and A's angle kept")
        return g
    dx, dy = h["fist"][0] - g["at"][0], h["fist"][1] - g["at"][1]
    g["at"] = list(h["fist"])
    if "second" in g:
        g["second"] = [round(g["second"][0] + dx, 2), round(g["second"][1] + dy, 2)]
    align = fit_a.get("align", "perp")
    fa_b = h["forearm"]
    fa_a = fit_a.get("forearm")
    if align == "along_line":
        fa_b = HH.two_hand_line(g["at"], g.get("second"))
        fa_a = HH.two_hand_line(ga["at"], ga.get("second"))
    if fa_a is None and fa_b is not None and align != "along_line":
        # A's hand gave no axis (a round fist): nothing to turn from, so the bridge's own hand is solved as a key is,
        # A's angle the prior
        g["angle"], _ = HH.solve(h, ga["angle"], align)
    else:
        g["angle"] = HH.rotate(ga["angle"], fa_a, fa_b)
    flen = HH.FLOOR_L_HEAVY if name.startswith("heavy_") else HH.FLOOR_L
    planted = name.startswith(("kneel", "punch_")) and name != "kneel_in1"   # kneel_in1 still stands (P2 review)
    if not planted and HH._tip_y(g["at"][1], g["angle"], flen) > img.shape[0] - 5:
        # the turn would put the blade through the floor: lean it off as the keys do (hero_hand.solve's floor rule)
        hb = {**h, "forearm": fa_b} if fa_b is not None else h
        g["angle"], _ = HH.solve(hb, g["angle"], align if align != "along_line" else "along_line",
                                 floor=(g["at"][1], img.shape[0] - 5), length=flen)
    g["fit"] = {"ok": True, "forearm": fa_b, "prox": h["prox"], "offset": fit_a.get("offset", 0.0), "align": align,
                "n": h["n"]}
    return g


def frames(keys: dict[str, np.ndarray], grips: dict[str, dict], bottom: int, fx=None, check: bool = True,
           hand_cols=None, overrides=None) -> tuple[dict[str, np.ndarray], dict[str, dict], list[str]]:
    """(every frame: the keys plus the table's, grips per frame, log) for a sheet's drawn keys (RGBA cells).
    `overrides`: the approved sheet's `bridgeGrips` (repair E1, hero_bridge_rows), applied to a bridge's or drop's grip
    once it is computed, on the key-A fallback too; aliases then copy the overridden grip."""
    from gen import hero_bridge_rows as BR
    from gen import kneel_bridge as KB
    from gen import kneel_checks as KC
    from gen import monster_check as MC
    from PIL import Image
    allowed = MC.palette({n: Image.fromarray(a, "RGBA") for n, a in keys.items()})
    o = KB.options(None, "hero_drawn")
    out = dict(keys)
    og = {n: g for n, g in grips.items() if n in keys}
    ov = overrides or {}
    log = []
    for name, spec in table(keys).items():
        kind = spec[0]
        if kind == "alias":
            if spec[1] in out:
                out[name] = out[spec[1]].copy()
                if spec[1] in og:
                    og[name] = dict(og[spec[1]])
            continue
        src = out[spec[1]]
        lim = bottom
        if kind == "bridge":
            dst, u = out[spec[2]], spec[3]
            img = KB.reink(KB.clear_border(KB.toward(src, dst, u, o), lim), src, fx)
            co = KB.clear_border(KB.toward(_coords(src), dst, u, o), lim)
        else:
            dst, u = src, 0.0
            img = KB.clear_border(KB.breath(src, BREATH_AT), lim)
            co = KB.clear_border(KB.breath(_coords(src), BREATH_AT), lim)
        fails = KC.bridge_frame(name if not name.endswith("_b") else "kneel_b", img, src, dst, u, img.shape[0], allowed) \
            if check and kind == "bridge" else []
        if fails:
            log.append(f"{name}: bridge fails ({'; '.join(fails[:2])}): the whole key {spec[1]}")
            out[name] = src.copy()
            # a bridge may need its own hold (its A turns with the hand, HW2-03): the row is applied here as well,
            # since this branch skips _rehand, so a failing bridge cannot drop its override
            gf = BR.apply(name, dict(og[spec[1]]) if spec[1] in og else None, ov.get(name), log, fallback=True,
                          key=spec[1])
            if gf:
                og[name] = gf
            continue
        out[name] = img
        g = _grip_through(og.get(spec[1]), og.get(spec[2]) if kind == "bridge" else None, src, co, u)
        if g and kind == "drop":
            # a breathing frame is its key's pixels 1 px lower: the hold is the key's, never re-solved (the knight's
            # kneel_b swung the sword 50 deg off KNEEL's every breath, 2026-12-10 review)
            g["angle"] = og[spec[1]]["angle"]
        elif g and hand_cols and "drop" not in g:
            g = _rehand(g, og[spec[1]], img, hand_cols, name, log)
        g = BR.apply(name, g, ov.get(name), log, key=spec[1])     # the bridge row, checked by the gates like any lock
        if g:
            og[name] = g
    return out, og, log


def selftest() -> list[str]:
    fails = []
    a = np.zeros((80, 80, 4), np.uint8)
    a[30:77, 30:46] = (90, 60, 40, 255)
    a[30:77, 30] = a[30:77, 45] = a[30, 30:46] = a[76, 30:46] = (16, 16, 16, 255)
    co = _coords(a)
    p = carry([44.0, 50.0], co, co)
    if p != [44.0, 50.0]:
        fails.append(f"carry identity: {p}")
    from gen import kneel_bridge as KB
    b = KB.breath(a, BREATH_AT)
    cb = KB.breath(_coords(a), BREATH_AT)
    q = carry([40.0, 35.0], co, cb)
    if q is None or abs(q[1] - 36.0) > 0.01:
        fails.append(f"carry through a drop: {q}")
    if not np.array_equal(b[..., 3], cb[..., 3]):
        fails.append("the coordinate image's alpha diverged")
    if _turn(350, 10, 0.5) != 0.0 or _turn(10, 350, 0.5) != 0.0 or _turn(90, 180, 0.35) != 121.5:
        fails.append("angle turn")
    t = table(["ready", "cast", "kneel", "slash_wind", "slash_strike", "slash_follow", "punch_chamber", "punch_jab",
               "punch_recover"])
    if t["attack"] != ("alias", "slash_strike") or "punch_b2" not in t or t["cast_rise"][1] != "cast":
        fails.append(f"table: {t.get('attack')}")
    mv = ["ready", "cast", "mv_stab_k1", "mv_stab_k2", "mv_stab_k3", "mv_over_k1", "mv_over_k2", "mv_over_k3"]
    t = table(mv)      # pass RA: a sheet of moves
    if (t.get("mv_stab_b2") != ("bridge", "mv_stab_k2", "mv_stab_k3", U) or "mv_over_b3" not in t
            or t.get("attack") != ("alias", "mv_stab_k2") or t.get("atk_wind1") != ("alias", "mv_stab_b1")
            or t.get("atk_follow") != ("alias", "mv_stab_k3") or any(n.startswith(("slash_", "punch_")) for n in t)):
        fails.append(f"table: a sheet of moves: {t}")
    if table(mv + ["slash_wind", "slash_strike", "slash_follow"])["attack"] != ("alias", "slash_strike"):
        fails.append("table: a drawn profile keeps the core aliases")
    from gen import hero_bridge_rows as BR
    fails += BR.selftest()     # E1: an override moves only its bridge and aliases, on the normal and fallback path
    return fails


if __name__ == "__main__":
    f = selftest()
    for line in f:
        print("FAIL", line)
    print("hero_drawn selftest:", "OK" if not f else f"{len(f)} failures")
    sys.exit(1 if f else 0)
