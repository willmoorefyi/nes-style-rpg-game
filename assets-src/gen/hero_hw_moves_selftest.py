"""hero_hw_moves.py's selftest and its parity fixture (tests/data/hwMoves.test.ts).

  python3 -I assets-src/gen/hero_hw_moves_selftest.py cases    # JSON: swing_from of every move frame, swing layouts

`run`: the rules on made-up moves and entries (each overlay state, the taut flail, the times, the projectile), then
one real move of each overlay state drawn from the committed atlases and weapon-motion.yaml: the whip coiled at
rest and on its named frames on the lash, the bow's drawn sprite on the shot, the thrown weapon gone from the hand,
the flail taut on its hit key and swung on the others.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gen import hero_hw_moves as M  # noqa: E402

SWING_CASES = [  # (grip, the grip before): chainSwingLayout's inputs, the art and the floor fixed below
    ({"x": 30, "y": 40, "a": 0, "angle": 0, "z": "front"}, {"a": 8, "angle": 90}),
    ({"x": 30, "y": 40, "a": 12, "angle": 135, "z": "back"}, {"a": 4, "angle": 45}),
    ({"x": 28, "y": 60, "a": 28, "angle": 315, "z": "front"}, {"a": 0, "angle": 0}),
    ({"x": 28, "y": 66, "a": 24, "angle": 270, "z": "front"}, {"a": 30, "angle": 337.5}),
    ({"x": 30, "y": 40, "a": 5, "angle": 56.25, "z": "front"}, {"a": 4, "angle": 45}),
    ({"x": 30, "y": 40, "angle": 100.0, "z": "front"}, {"angle": 20.0}),
]
STICK, FLOOR = {"reach": 12.6, "length": 20.0, "headLength": 8.0}, 77


def _rules() -> list[str]:
    bad = []
    lash = {"families": ["whip"], "sequence": [{"key": 1, "frames": 9, "overlay": "named", "frame": "wind"},
                                               {"key": 2, "frames": 5, "overlay": "named", "frame": "snap"},
                                               {"key": 3, "frames": 7}], "effects": [{"step": 2, "effect": "whip"}]}
    shoot = {"families": ["bow"], "sequence": [{"key": 1, "frames": 8}, {"key": 2, "frames": 10, "overlay": "drawn"},
                                               {"key": 3, "frames": 3}],
             "projectile": {"sprite": "arrow", "fromStep": 3}, "effects": [{"step": "arrival", "effect": "arrow"}]}
    throw = {"families": ["spear"], "sequence": [{"key": 1, "frames": 10}, {"key": 2, "frames": 6},
                                                 {"key": 3, "frames": 8}],
             "projectile": {"sprite": "weapon", "fromStep": 2, "returns": True}, "effects": [{"step": "arrival", "effect": "stab"}]}
    mo = {"attackMoves": {"c": {"rest": "shown", "moves": {"lash": lash, "shoot": shoot, "throw": throw}}}}
    t = M.timeline("shown", "lash", lash)
    if [(s["name"], s["frames"], s["style"]["overlay"], s["style"]["named"]) for s in t] != [
            ("ready", 12, "shown", None), ("mv_lash_b1", 4, "shown", None), ("mv_lash_k1", 9, "named", "wind"),
            ("mv_lash_k2", 5, "named", "snap"), ("mv_lash_k3", 7, "shown", None), ("ready", 12, "shown", None)]:
        bad.append(f"timeline: the move's own steps, times and states: {t}")
    t = [s for s in M.timeline("hidden", "shoot", shoot, shoot["projectile"], 6) if s["step"]]
    if M.timeline("hidden", "shoot", shoot)[0]["style"]["overlay"] != "hidden":
        bad.append("timeline: READY shows the class's rest state")
    if [s["frames"] for s in t] != [8, 10, 2, 2, 2] or [s["style"]["overlay"] for s in t] != ["shown", "drawn", "shown", "shown", "shown"] \
            or [s["shot"] and s["shot"]["p"] for s in t] != [None, None, 0.0, 2 / 6, 4 / 6]:
        bad.append(f"timeline: an arrow leaves on its step, which holds until it lands (6 frames, not 3): {t}")
    t = [s for s in M.timeline("shown", "throw", throw, throw["projectile"], 4) if s["step"]]
    got = [(s["step"], s["frames"], s["style"]["overlay"], bool(s["shot"]), bool(s["shot"] and s["shot"]["back"])) for s in t]
    if got != [(1, 10, "shown", False, False), (2, 2, "hidden", True, False), (2, 2, "hidden", True, False),
               (2, 2, "hidden", True, True), (3, 2, "hidden", True, True), (3, 6, "shown", False, False)]:
        bad.append(f"timeline: the weapon's own sprite is out of the hand until it is caught, then the step's state: {got}")
    one = {**throw, "projectile": {"sprite": "weapon", "fromStep": 3}}
    if [s["style"]["overlay"] for s in M.timeline("shown", "throw", one, one["projectile"], 6)][-2:] != ["hidden", "shown"] \
            or sum(s["frames"] for s in M.timeline("shown", "throw", one, one["projectile"], 12) if s["step"] == 3) != 12:
        bad.append("timeline: a weapon that does not return is gone until READY; the hit step holds for the flight")
    if M.flies(shoot, "sword") or M.flies(shoot, None) or not M.flies(shoot, "bow") or not M.flies({**shoot, "families": "any"}, "x"):
        bad.append("flies: a projectile only with a weapon of a listed family")
    fams = {"a_sword": "sword", "b_bow": "bow", "c_bow": "bow"}
    if M.default_weapon(shoot, fams, {"c_bow", "a_sword"}, "x") != "c_bow" or M.default_weapon({"families": "any"}, fams, fams, "x") != "x":
        bad.append("default_weapon: the first drawn item of a listed family, else the fallback")
    # swing_from: READY before b1, the frame before in play order, none on the hit key or off the class's moves
    sw = [M.swing_from(mo, "c", f) for f in ("mv_lash_b1", "mv_lash_k1", "mv_lash_k2", "mv_lash_b2", "mv_lash_k3", "mv_x_k1", "ready")]
    if sw != ["ready", "mv_lash_b1", None, "mv_lash_k2", "mv_lash_b2", None, None] or M.swing_from(mo, "d", "mv_lash_k1"):
        bad.append(f"swing_from: {sw}")
    # styled_entry, one entry of each kind
    bow = {"frames": ["f"], "stone": ["s"], "drawn": ["d"], "drawnStone": ["ds"]}
    whip = {"frames": ["f"], "named": {"rest": 1, "wind": 2, "whirl_a": 3, "whirl_b": 4, "snap": 5}, "namedStone": {}}
    flail = {"frames": ["f"], "drawn": ["d"], "twoStick": {"head": ["h"], "reach": 1, "length": 2}}
    nun = {"frames": ["f"], "named": dict(whip["named"]), "twoStick": {"reach": 1, "length": 2}}
    st = lambda o, n=None: {"overlay": o, "named": n}  # noqa: E731
    checks = [
        ("hidden draws nothing", M.styled_entry(bow, mo, "c", "mv_shoot_k2", st("hidden")) is None),
        ("drawn is the second sprite", M.styled_entry(bow, mo, "c", "mv_shoot_k2", st("drawn"))["frames"] == ["d"]),
        ("shown (and no state) is the entry itself", M.styled_entry(bow, mo, "c", "mv_shoot_k2", st("shown")) is bow
         and M.styled_entry(bow, mo, "c", "ready", None) is bow),
        ("drawn without a second sprite is the entry", M.styled_entry(whip, mo, "c", "ready", st("drawn")) is whip),
        ("a named step shows its frame", set(M.styled_entry(whip, mo, "c", "mv_lash_k2", st("named", "snap"))["named"].values()) == {5}
         and set(M.styled_entry(whip, mo, "c", "mv_lash_k1", st("named", "whirl"))["named"].values()) == {3}),
        ("a whip is coiled at rest and on a move's plain step", M.styled_entry(whip, mo, "c", "mv_lash_k3", st("shown")) is whip),
        ("a whip is its turned sprite on a profile's attack", "named" not in M.styled_entry(whip, mo, "c", "slash_strike", None)),
        ("a nunchaku keeps its named frames on a profile's attack", M.styled_entry(nun, mo, "c", "slash_strike", None) is nun),
        ("a named step of a chain weapon has no chain", "twoStick" not in M.styled_entry(nun, mo, "c", "mv_lash_k1", st("named", "wind"))),
        ("a flail is taut on the hit key", M.styled_entry(flail, mo, "c", "mv_lash_k2", st("shown"))["frames"] == ["d"]
         and "twoStick" not in M.styled_entry(flail, mo, "c", "mv_lash_k2", st("shown"))),
        ("a flail swings on a move's other frames and hangs at rest", M.styled_entry(flail, mo, "c", "mv_lash_k1", st("shown")) is flail
         and M.styled_entry(flail, mo, "c", "ready", None) is flail),
        ("a flail is taut on a profile's strike and, off the hand, on every move frame",
         M.styled_entry(flail, mo, "c", "heavy_strike", None)["frames"] == ["d"]
         and M.styled_entry(flail, mo, "c", "mv_lash_k1", None, "float")["frames"] == ["d"]),
    ]
    return bad + [f"styled_entry: {what}" for what, ok in checks if not ok]


def _find(mo: dict, state: str, have, fams: dict) -> tuple[str, str, dict, str] | None:
    """(class, move id, move, weapon): the first move of a sheet in the atlas with a step in `state`."""
    for cls, row in (mo.get("attackMoves") or {}).items():
        for mid, mv in row["moves"].items():
            wid = M.default_weapon(mv, fams, have.w["weapons"], "")
            ok = any(s.get("overlay") == state for s in mv["sequence"]) if state != "taut" else mv["families"] != "any" and "flail" in mv["families"]
            if ok and wid and f"{cls}@hw" in have.a["sheets"] and f"mv_{mid}_k1" in have.entry(cls)["poses"]:
                return cls, mid, mv, wid
    return None


def _real() -> list[str]:
    from gen import hero_hw_moves_draw as MD
    from gen.hero_hw_hold_atlas import HoldAtlas
    at, mo, bad = HoldAtlas(), M.motion(), []
    px = lambda cls, n, w, s=None: MD.frame(at, cls, n, w, s)[0].tobytes()  # noqa: E731
    for state in ("hidden", "drawn", "named", "taut"):
        hit = _find(mo, state, at, at.families)
        if not hit:
            bad.append(f"real: no move with a `{state}` step on a sheet of the atlas")
            continue
        cls, mid, mv, wid = hit
        tiles, durs = MD.tiles(at, cls, mid, mv, wid)
        segs = M.timeline("shown", mid, mv)
        if not M.flies(mv, at.families.get(wid)) and durs != [s["frames"] for s in segs]:
            bad.append(f"real: {cls} {mid}: the tiles' times are not the move's {durs}")
        if durs[2] != mv["sequence"][0]["frames"] or len({t.size for t in tiles}) != 1:
            bad.append(f"real: {cls} {mid}: the first step's frames, one tile size")
        for s in mv["sequence"]:
            name, style, plain = f"mv_{mid}_k{s['key']}", M.step_style(s), {"overlay": "shown", "named": None}
            o = s.get("overlay")
            if o == "hidden" and px(cls, name, wid, style) != px(cls, name, None):
                bad.append(f"real: {cls} {name}: a hidden weapon is drawn")
            if o in ("drawn", "named") and px(cls, name, wid, style) == px(cls, name, wid, plain):
                bad.append(f"real: {cls} {name}: `{o}` draws as the plain weapon ({wid})")
            if state == "taut" and s is mv["sequence"][M.hit_step(mv) - 1]:
                e = at.w["weapons"][wid]
                if M.styled_entry(e, mo, cls, name, plain).get("frames") != e["drawn"] or px(cls, name, wid) == px(cls, name, None):
                    bad.append(f"real: {cls} {name}: the flail ({wid}) is not taut on its hit key")
                other = next(f"mv_{mid}_k{q['key']}" for q in mv["sequence"] if q is not s)
                if M.styled_entry(e, mo, cls, other, plain) is not e or px(cls, other, wid) == px(cls, other, None):
                    bad.append(f"real: {cls} {other}: the flail does not swing off its hit key")
        if state == "named" and px(cls, "ready", wid) == px(cls, "ready", None):
            bad.append(f"real: {cls}: the whip ({wid}) is not drawn at rest")
    return bad


def run() -> list[str]:
    return _rules() + _real()


def cases() -> dict:
    """The parity fixture: `swing_from` of every frame of every class's moves, and SWING_CASES' layouts."""
    from gen import hero_hw_chain as CH
    from gen import hero_hw_nunchaku as N
    mo, cfg = M.motion(), N.load()
    frames = {f"{cls}/{f}": M.swing_from(mo, cls, f) for cls, row in (mo.get("attackMoves") or {}).items()
              for mid, mv in row["moves"].items() for f in M.play_frames(mid, M.key_count(mv))}
    return {"swingFrom": frames, "hitStep": {f"{c}/{i}": M.hit_step(m) for c, r in mo["attackMoves"].items() for i, m in r["moves"].items()},
            "swing": [CH.swing_layout(cfg, g, b, STICK, FLOOR) for g, b in SWING_CASES],
            "headSet": {k: CH.head_set(cfg, *k.split("/")) for k in frames},
            "swingSet": [CH.swing_layout(cfg, g, b, STICK, FLOOR, 24) for g, b in SWING_CASES]}


if __name__ == "__main__":
    if sys.argv[1:] == ["cases"]:
        print(json.dumps(cases()))
        sys.exit(0)
    fails = run()
    print("\n".join(fails) if fails else "hero_hw_moves selftest: OK")
    sys.exit(1 if fails else 0)
