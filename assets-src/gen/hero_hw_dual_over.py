"""Pass RA, first feedback round (the feedback plan's 3.2): the OFF hand's fist patch of a dual class's sheet.

An off-hand weapon on the front layer is drawn over the body, so over the hand that holds it: its hilt lay on top of
the fist (the barbarian's attack keys). The main hand has had the cure since HW-S: the over band (`bladeHold.overRow`),
each frame's fist px drawn again over the weapon. This is the same patch for the second rod's fist:

- `mask`: one frame's off fist, cut as the main hand's is (hero_hw.fist_patch round the off grip's point on its
  line, then hero_hw_types._over: the hand-coloured piece there, with its outline ring), for an off grip `z: front`.
- `masks`: every such frame of a sheet (a key, a bridge, an alias: each on its own frame's px).
- hero_hw_atlas packs them into the off-over band and writes `offOverRow` on the sheet's entry and `over: true` in
  `grips.<frame>.off` of each frame that has a patch.

The band's cells follow the over band's convention exactly: frame i of `poses` sits at column i % cols of band row
`offOverRow + floor(i / cols)`, on the sheet's own page; the cell is the frame's 80 x 80 cell with only the fist's px
in it, each at the place and in the colour it has in the body cell (so the engine draws the cell at the body's
position, over the off weapon); a frame without `off.over` has an empty cell. The band is appended after the last
sheet of its page, so no sheet's `row`, `fistRow` or `overRow` moves.

  python3 -I assets-src/gen/hero_hw_dual_over.py selftest
  python3 -I assets-src/gen/hero_hw_dual_over.py review <class>     # the patches at 6x, under $TF_WIP_DIR/review/hw
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np


def mask(cell: np.ndarray, off: dict | None, hand_cols) -> np.ndarray:
    """The off fist's px on one frame (a bool array of the cell); empty unless the off grip is `front` and a hand is
    drawn at it."""
    from gen import hero_hw as HW
    from gen import hero_hw_types as HT
    if not off or off.get("z") != "front":
        return np.zeros(cell.shape[:2], bool)
    g = {"at": [float(off["at"][0]), float(off["at"][1])], "angle": float(off["angle"]), "z": "front"}
    g["fist"] = HW.fist_patch(cell, g)
    return HT._over(cell, g, hand_cols)


def masks(cls: str, names: list[str], frames: dict, grips: dict, hand_cols, log: list[str]) -> dict[str, np.ndarray]:
    """{frame: its off fist mask} for every frame of the sheet whose off grip is on the front layer."""
    out = {}
    for n in names:
        off = (grips.get(n) or {}).get("off")
        if not off or off.get("z") != "front":
            continue
        m = mask(frames[n], off, hand_cols)
        if m.any():
            out[n] = m
        else:
            log.append(f"{cls}/{n}: no off-hand fist px to draw over the off weapon (the hand is hidden)")
    return out


def band(names: list[str], frames: dict, ms: dict[str, np.ndarray], cols: int, cell: int) -> list[np.ndarray]:
    """The off-over band's rows: each frame's fist px at the frame's column, as the over band's."""
    rows = [np.zeros((cell, cell * cols, 4), np.uint8) for _ in range((len(names) + cols - 1) // cols)]
    for i, n in enumerate(names):
        if n in ms:
            rows[i // cols][:, (i % cols) * cell:(i % cols + 1) * cell][ms[n]] = frames[n][ms[n]]
    return rows


def selftest() -> list[str]:
    bad = []
    skin, cloth, ink = (240, 190, 140, 255), (90, 60, 160, 255), (16, 16, 16, 255)
    c = np.zeros((80, 80, 4), np.uint8)
    c[20:77, 30:50] = cloth                      # a body, a fist at its right edge with an outline ring
    c[39:47, 49:57] = ink
    c[40:46, 50:56] = skin
    cols = [list(skin[:3])]
    off = {"at": [53.0, 43.0], "angle": 200.0, "z": "front"}
    m = mask(c, off, cols)
    if not m[40:46, 50:56].all() or m[25, 35] or m.sum() > 90:
        bad.append(f"mask: the off fist's own px, and no body px ({int(m.sum())} px)")
    if mask(c, {**off, "z": "back"}, cols).any() or mask(c, None, cols).any():
        bad.append("mask: a back off grip, or no off grip, has no patch")
    if mask(c, {**off, "at": [35.0, 30.0]}, cols).any():
        bad.append("mask: an off grip on no hand px has no patch")
    frames = {"a": c, "b": c, "d": c}
    grips = {"a": {"off": off}, "b": {"off": {**off, "z": "back"}}, "d": {"off": {**off, "at": [35.0, 30.0]}}, "e": {}}
    log: list[str] = []
    ms = masks("x", ["a", "b", "d"], frames, grips, cols, log)
    if list(ms) != ["a"] or len(log) != 1 or "x/d" not in log[0]:
        bad.append(f"masks: front frames with a hand only; a hidden hand is logged ({list(ms)}, {log})")
    rows = band(["a", "b", "d"], frames, ms, 2, 80)
    if len(rows) != 2 or not (rows[0][:, :80][m] == c[m]).all() or (rows[0][:, :80][~m] != 0).any() \
            or rows[0][:, 80:].any() or rows[1].any():
        bad.append("band: frame i at column i % cols of row i // cols, the fist's px as in the body cell, else empty")
    return bad


def review(cls: str) -> Path:
    """The class's front off-grip frames at 6x on magenta: the body, the off grip (yellow) and the patch (cyan edge)."""
    from PIL import Image, ImageDraw
    from gen import hero_hw_atlas as HA
    from gen import wip
    import json
    d = Path(__file__).resolve().parent / "approved" / cls / "hw"
    names, frames, grips, _log = HA.sheet_frames(d)
    ms = masks(cls, names, frames, grips, json.loads((d / "battle.json").read_text()).get("hand_colours"), [])
    front = [n for n in names if ((grips.get(n) or {}).get("off") or {}).get("z") == "front"]
    s, per = 6, 6
    im = Image.new("RGB", (per * 80 * s, ((len(front) + per - 1) // per) * (80 * s + 16)), (255, 0, 255))
    dr = ImageDraw.Draw(im)
    for i, n in enumerate(front):
        x, y = (i % per) * 80 * s, (i // per) * (80 * s + 16) + 16
        a = frames[n].copy()
        if n in ms:
            edge = ms[n] & ~(np.roll(ms[n], 1, 0) & np.roll(ms[n], -1, 0) & np.roll(ms[n], 1, 1) & np.roll(ms[n], -1, 1))
            a[edge] = (0, 255, 255, 255)
        big = Image.fromarray(a, "RGBA").resize((80 * s, 80 * s), Image.Resampling.NEAREST)
        im.paste(big, (x, y), big)
        ox, oy = grips[n]["off"]["at"]
        dr.ellipse([x + ox * s - 4, y + oy * s - 4, x + ox * s + 4, y + oy * s + 4], outline=(255, 255, 0), width=2)
        dr.text((x + 2, y - 14), f"{n}  {'patch ' + str(int(ms[n].sum())) + ' px' if n in ms else 'NO PATCH'}", fill=(0, 0, 0))
    p = wip.wip_dir("review", "hw", f"{cls}-offover") / f"{cls}_off_over.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p)
    return p


if __name__ == "__main__":
    if sys.argv[1:2] == ["review"] and len(sys.argv) == 3:
        print(review(sys.argv[2]))
        sys.exit(0)
    fails = selftest()
    print("\n".join(fails) if fails else "hero_hw_dual_over selftest: OK")
    sys.exit(1 if fails else 0)
