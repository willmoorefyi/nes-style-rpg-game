"""RA-I-229 (the hand and gun audit, 2026-12-24): fists the over band misses, named by data (gen/hero_hw_over.yaml).

The over band (hero_hw_types.sheet_types, `bladeHold.overRow`) holds the px of the ONE recorded fist of a frame whose
base rod is in front of the figure. Two holds of a long gun fall outside it, and the gun, drawn over the figure, then
hides a hand that is drawn holding it:
- the second hand of a two-hand hold (the rifleman's kneeling shot: the recorded fist is the forward hand, and the
  rear hand on the stock was under the gun);
- the recorded fist itself where the class's base rod is behind the figure but a group copy is in front (the
  aeronaut's long gun on a sword base: the importer cuts no fist patch for a `back` grip).

The data, per class and frame: `fist: true` (cut the recorded fist though the base grip is `back`) and
`also: [[x, y], ...]` (cell px: other fists on the weapon), with an optional `r` (px, default R: the half side of the
box a fist's own piece is taken from, hero_hw_blade.over_mask). A frame that is px-identical to a listed one (an
alias: `attack`, `atk_*`) takes its row. `apply` adds the masks to the frame's over cell and marks every `front` row
of the frame `over`; the body and fist bands and the grips are untouched (so is every approved sheet). The mask is
the hand's own px, so it shows only where a weapon covers it.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "hero_hw_over.yaml"
R = 4


def load() -> dict:
    import yaml
    return yaml.safe_load(DATA.read_text()) or {}


def point_mask(cell: np.ndarray, pt, r: int, hand_cols) -> np.ndarray:
    """The hand piece at `pt` (cell px): hero_hw_blade.over_mask on a box of half side `r` round it."""
    from gen import hero_hw_blade as HB
    x, y = float(pt[0]), float(pt[1])
    rec = {"hands": {"lead": {"vis": "full", "fist": [x, y], "box": [int(x) - r, int(y) - r, int(x) + r, int(y) + r]}},
           "weapon": {"hand": "lead"}}
    return HB.over_mask(cell, rec, hand_cols)


def row_of(rows: dict, n: str, frames: dict) -> dict | None:
    """Frame `n`'s row: its own, else that of a listed frame with the same px (an alias)."""
    if n in rows:
        return rows[n]
    return next((rows[k] for k in rows if k in frames and np.array_equal(frames[k], frames[n])), None)


def frame_mask(cls: str, n: str, cell: np.ndarray, g: dict, row: dict, hand_cols) -> np.ndarray:
    from gen import hero_hw as HW
    from gen import hero_hw_types as HT
    m = np.zeros(cell.shape[:2], bool)
    if row.get("fist"):
        if g["z"] == "front":
            raise SystemExit(f"hero_hw_over: {cls}/{n}: `fist` on a front grip (the importer cuts that fist already)")
        gf = {**g, "z": "front"}
        one = HT._over(cell, {**gf, "fist": HW.fist_patch(cell, gf)}, hand_cols)
        if not one.any():
            raise SystemExit(f"hero_hw_over: {cls}/{n}: no hand px at the recorded fist {g['at']}")
        m |= one
    for pt in row.get("also") or []:
        one = point_mask(cell, pt, int(row.get("r", R)), hand_cols)
        if not one.any():
            raise SystemExit(f"hero_hw_over: {cls}/{n}: no hand px at {pt}")
        m |= one
    return m


def apply(cls: str, names: list[str], frames: dict, grips: dict, hold: tuple, hand_cols, log: list[str],
          data: dict | None = None) -> None:
    """Add the class's named fists to `hold` ((bladeHold entry, {frame: mask}), changed in place)."""
    rows = (load() if data is None else data).get(cls) or {}
    if not rows:
        return
    bad = sorted(set(rows) - set(names))
    if bad:
        raise SystemExit(f"hero_hw_over: {cls}: rows for frames the sheet does not have: {bad}")
    entry, masks = hold
    for n in names:
        row, g = row_of(rows, n, frames), grips.get(n)
        if not row or not g or "drop" in g:
            continue
        m = frame_mask(cls, n, frames[n], g, row, hand_cols)
        add = int((m & ~masks[n]).sum()) if n in masks else int(m.sum())
        masks[n] = masks[n] | m if n in masks else m
        front = [grp["name"] for grp in entry["groups"] if (grp["frames"].get(n) or {}).get("z") == "front"]
        for grp in entry["groups"]:
            if (grp["frames"].get(n) or {}).get("z") == "front":
                grp["frames"][n]["over"] = True
        log.append(f"{cls}/{n}: {add} px of named fist added to the over band (hero_hw_over.yaml; front rows: {', '.join(front) or 'none'})")


def selftest() -> list[str]:
    out = []
    skin, body = (240, 200, 130), (90, 90, 200)
    c = np.zeros((80, 80, 4), np.uint8)
    c[20:70, 30:50] = (*body, 255)
    c[34:39, 12:18] = (*skin, 255)             # the forward fist
    c[34:39, 26:31] = (*skin, 255)             # the rear fist, 8 px behind it
    c[24:33, 33:42] = (*skin, 255)             # the face, above the rear fist and not touching it
    g = {"at": [15.0, 36.5], "angle": 0.0, "z": "back"}
    hold = ({"groups": [{"name": "longgun", "frames": {"k1": {"z": "front"}}}, {"name": "knife", "frames": {"k1": {"z": "back"}}}]}, {})
    log: list[str] = []
    apply("x", ["k1", "alias"], {"k1": c, "alias": c.copy()}, {"k1": g, "alias": dict(g)}, hold, [skin], log,
          {"x": {"k1": {"fist": True, "also": [[28, 36]]}}})
    m = hold[1].get("k1")
    if m is None or not m[36, 14] or not m[36, 28]:
        out.append("over: both named fists must be in the mask")
    elif m[28, 37]:
        out.append("over: the face is not a fist")
    if "alias" not in hold[1]:
        out.append("over: a px-identical frame takes the listed frame's row")
    rows = hold[0]["groups"]
    if rows[0]["frames"]["k1"].get("over") is not True or "over" in rows[1]["frames"]["k1"]:
        out.append("over: only a front row is marked")
    for bad, why in (({"x": {"nope": {"also": [[1, 1]]}}}, "an unknown frame"), ({"x": {"k1": {"also": [[70, 5]]}}}, "a point on no hand"),
                     ({"x": {"k1": {"fist": True}}}, "`fist` on a front grip")):
        try:
            gg = {**g, "z": "front"} if "front grip" in why else g
            apply("x", ["k1"], {"k1": c}, {"k1": gg}, ({"groups": []}, {}), [skin], [], bad)
            out.append(f"over: {why} must be refused")
        except SystemExit:
            pass
    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    fails = selftest()
    print("\n".join(fails) or "hero_hw_over: selftest OK")
    sys.exit(1 if fails else 0)
