"""Pass HW, D-HW45: the two-stick nunchaku, the Python twin of src/scenes/battle/weapon/twoStick.ts.

  python3 -I assets-src/gen/hero_hw_nunchaku.py review [--out DIR]   # today / new page (default $TF_WIP_DIR/review/hw/nunchaku)
  python3 -I assets-src/gen/hero_hw_nunchaku.py layouts    # JSON: every class with a nunchaku group, every frame's layout
  python3 -I assets-src/gen/hero_hw_nunchaku.py selftest

On every frame but the flail keys a nunchaku is two sticks and a chain (weapon-motion.yaml `twoStick`): the held
stick through the fist at the hold row's angle, the second hanging from the chain, or on READY tucked under the
weapon arm behind the body. `layout` is the placement (cell native px); `compose` draws it the runtime's way.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))

from gen.hero_hw_rows import class_row  # noqa: E402

ANGLES = 32
UP = 8                      # the 32-angle index of a stick whose chain end points up (it hangs from it)
UP_SIN = 0.38               # sin(22.5 deg): a held stick pointing higher than this is "raised"
LEVEL = 0                   # ... points screen-left (the stick lies level, its butt trailing screen-right)


def load() -> dict | None:
    import yaml
    return yaml.safe_load((ROOT / "assets" / "data" / "weapon-motion.yaml").read_text()).get("twoStick")


def direction(a: int) -> tuple[float, float]:
    """The unit vector a stick at angle index `a` points (0 = screen-left, 8 = up; y grows down)."""
    r = math.radians(a * 360.0 / ANGLES)
    return -math.cos(r), -math.sin(r)


def top_left(frames: list, a: int, end: tuple[float, float], reach: float) -> tuple[float, float]:
    """Where the stick frame of angle `a` goes so that its chain end is at `end`."""
    dx, dy = direction(a)
    return end[0] - (frames[a][4] + dx * reach), end[1] - (frames[a][5] + dy * reach)


def hang_angle(top_y: float, length: float, floor: float | None) -> int:
    """The hanging stick's angle index: upright (8), or leaned forward by whole steps until its butt is on the floor."""
    if floor is None or top_y + length <= floor:
        return UP
    for a in range(UP, LEVEL, -1):            # 8 = hanging; 7, 6 ... lean the butt forward (screen-left), 1 = nearly level
        if top_y + length * -direction(a)[1] <= floor:
            return a
    return LEVEL + 1


def layout(cfg: dict | None, cls: str, frame: str, row: dict, stick: dict, floor: float | None) -> dict | None:
    """The two-stick placement of hold row `row` on `frame`, or None (not this family's rule: the caller checks the
    family and that the frame is no flail key). `stick`: the weapon's atlas `twoStick` (reach, length).
    -> {held: {a, x, y, z}, links: [(x, y)], linkZ, second: {a, end: (x, y), z}}: the held stick's grip, each link's
    centre, the second stick's chain end."""
    if not cfg:
        return None
    reach, length = stick["reach"], stick["length"]
    t = cfg.get("tuck") or {}
    tuck = class_row(t.get("classes"), cls) if frame in (t.get("frames") or []) else None    # D-HW48: own, else copyOf's
    a = (tuck["hold"] if tuck else row["a"]) % ANGLES
    dx, dy = direction(a)
    tip = (row["x"] + dx * reach, row["y"] + dy * reach)
    if tuck:
        pit = (float(tuck["pit"][0]), float(tuck["pit"][1]))
        end, sa, sz = (float(tuck["stick"][0]), float(tuck["stick"][1])), tuck["a"] % ANGLES, "back"
    else:
        h = cfg["hang"]
        # a raised stick (pointing more than UP_SIN above level): the second hangs clear of the fist, not beside it
        # pointing back (screen-right): past the tip on that side; else forward of the tip
        # a chain at the butt (a negative reach: the kusarigama) always hangs clear of the fist, forward of it
        x = (min(tip[0] - h["forward"], row["x"] - h["clear"]) if reach < 0 or dy < -UP_SIN
             else tip[0] + h["forward"] if dx > UP_SIN else tip[0] - h["forward"])
        pit = end = (x, tip[1] + h["drop"])
        sa, sz = hang_angle(end[1], length, floor), row["z"]
    dist = math.hypot(pit[0] - tip[0], pit[1] - tip[1])
    n = max(1, round(dist / cfg["step"]))
    links = [(tip[0] + (pit[0] - tip[0]) * i / n, tip[1] + (pit[1] - tip[1]) * i / n) for i in range(1, n + (1 if tuck else 0))]
    return {"held": {"a": a, "x": row["x"], "y": row["y"], "z": "front" if tuck else row["z"]}, "links": links,
            "linkZ": "front" if tuck else row["z"], "second": {"a": sa, "end": end, "z": sz}, "tuck": bool(tuck)}


def applies(cfg: dict | None, family: str | None, frame: str) -> bool:
    from gen.weapon_cut import named_frame
    return bool(cfg) and family in cfg["families"] and named_frame(frame) == "rest"


def compose(at, cls: str, frame: str, weapon: str, cfg: dict | None = None, pad: int = 40):
    """Frame `frame` of `cls` holding nunchaku `weapon`, the runtime's layers on a transparent canvas (native px, the
    cell at (pad, pad)): back sticks, the body, the held stick, the chain, a front second stick, the fist over all.
    None when the two-stick rule does not draw this frame (a flail key, no hold row)."""
    from PIL import Image
    from gen import hero_hw_blade as HB
    from gen import hero_hw_hold as HD
    cfg = cfg if cfg is not None else load()
    e = at.entry(cls)
    w = at.w["weapons"][weapon]
    row = HB.hold_for(e.get("bladeHold"), "nunchaku", frame, None)
    if not row or "twoStick" not in w or not applies(cfg, "nunchaku", frame):
        return None
    lay = layout(cfg, cls, frame, row, w["twoStick"], HD.foot_row(at.a, e) + 1)
    body = at._layers(cls, frame, None)[0]

    def piece(f):
        return at.wpage.crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))

    def put(im, f, x, y):
        im.alpha_composite(piece(f), (round(pad + x), round(pad + y)))

    def held(im):
        f = w["frames"][lay["held"]["a"]]
        put(im, f, lay["held"]["x"] - f[4], lay["held"]["y"] - f[5])

    def second(im):
        s = lay["second"]
        put(im, w["frames"][s["a"]], *top_left(w["frames"], s["a"], s["end"], w["twoStick"]["reach"]))

    def chain(im):
        f = w["twoStick"]["link"]
        for x, y in lay["links"]:
            put(im, f, x - f[4], y - f[5])

    im = Image.new("RGBA", (80 + 2 * pad, 80 + 2 * pad), (0, 0, 0, 0))
    for z in ("back", "front"):
        if z == "front":
            im.alpha_composite(body, (pad, pad))
        if lay["second"]["z"] == z and lay["tuck"]:
            second(im)
        if lay["held"]["z"] == z:
            held(im)
        if lay["linkZ"] == z:
            chain(im)
        if lay["second"]["z"] == z and not lay["tuck"]:
            second(im)
    if lay["held"]["z"] == "front" and row.get("over") and "overRow" in e["bladeHold"]:
        i = e["poses"].index(frame)
        c, r = i % e["cols"], e["bladeHold"]["overRow"] + i // e["cols"]
        im.alpha_composite(at._page(e["page"]).crop((c * 80, r * 80, (c + 1) * 80, (r + 1) * 80)), (pad, pad))
    return im


def selftest() -> list[str]:
    fails = []
    cfg = {"families": ["nunchaku"], "step": 2, "hang": {"forward": 6, "drop": 3, "clear": 8},
           "tuck": {"frames": ["ready"], "classes": {"monk": {"hold": 8, "pit": [33, 37], "stick": [40, 39], "a": 31}}}}
    stick = {"reach": 11.5, "length": 16.0}
    lay = layout(cfg, "monk", "walk_a", {"x": 30, "y": 40, "a": 0, "z": "front"}, stick, 77)
    if lay["second"] != {"a": 8, "end": (12.5, 43.0), "z": "front"} or lay["tuck"] or len(lay["links"]) != 2:
        fails.append(f"hang: the second stick hangs 6 px forward, 3 px below the held tip: {lay}")
    lay = layout(cfg, "monk", "kneel", {"x": 30, "y": 50, "a": 24, "z": "front"}, stick, 77)
    s = lay["second"]
    if s["a"] >= 8 or s["end"][1] + 16.0 * -direction(s["a"])[1] > 77:
        fails.append(f"hang: a stick that would pass the floor leans forward onto it: {s}")
    lay = layout(cfg, "monk", "ready", {"x": 22, "y": 45, "a": 5, "z": "front"}, stick, 77)
    if not lay["tuck"] or lay["held"]["a"] != 8 or lay["second"] != {"a": 31, "end": (40.0, 39.0), "z": "back"}:
        fails.append(f"tuck: held upright in front, the second behind the body at the pit: {lay}")
    if layout(cfg, "ninja", "ready", {"x": 22, "y": 45, "a": 5, "z": "front"}, stick, 77)["tuck"]:
        fails.append("tuck: a class without a tuck row hangs the stick")
    if applies(cfg, "nunchaku", "flail_whirl") or not applies(cfg, "nunchaku", "flail_b1") or applies(cfg, "sword", "ready"):
        fails.append("applies: every frame of the family but the flail keys")
    return fails


def main(argv: list[str]) -> int:
    if argv[:1] == ["selftest"]:
        f = selftest()
        print("\n".join(f) or "hero_hw_nunchaku selftest: OK")
        return 1 if f else 0
    if argv[:1] == ["layouts"]:      # the parity fixture of tests/data/hwNunchaku.test.ts (the runtime computes the same)
        import json
        from gen import hero_hw_blade as HB
        from gen import hero_hw_hold as HD
        spr = ROOT / "assets" / "sprites"
        atlas = json.loads((spr / "battle-characters-ai.json").read_text())
        stick = json.loads((spr / "weapons-ai.json").read_text())["weapons"]["wooden_nunchaku"]["twoStick"]
        cfg, out = load(), {}
        for sid, e in sorted(atlas["sheets"].items()):
            if not sid.endswith("@hw") or HB.table_for(e.get("bladeHold"), "nunchaku") is None:
                continue
            for frame in e["poses"]:
                row = HB.hold_for(e["bladeHold"], "nunchaku", frame, None)
                if row and applies(cfg, "nunchaku", frame):
                    out[f"{sid[:-3]}/{frame}"] = layout(cfg, sid[:-3], frame, row, stick, HD.foot_row(atlas, e) + 1)
        print(json.dumps(out))
        return 0
    if argv[:1] == ["review"]:
        from gen import hero_hw_nunchaku_review as R
        from gen.wip import wip_dir
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else wip_dir("review", "hw", "nunchaku")
        print(R.write(out))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
