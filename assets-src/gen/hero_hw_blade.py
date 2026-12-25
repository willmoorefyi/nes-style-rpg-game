"""Pass HW-S / HW-F (the blade hold; design 2026-12-13, section 4): the Python twin of
src/scenes/battle/weapon/bladeHold.ts and the fist mask cutter of the over band.

A `<class>@hw` sheet entry of the battle atlas may carry

    "bladeHold": {"families": [...], "overRow": N, "frames": {"<frame>": {"x", "y", "a", "z", "over"?: true}},
                  "groups": [{"name", "families", "mid"?, "minHead"?, "frames": {...}}]}

per hero frame where a weapon of a family is held: native px in the cell, the angle index on the 32-angle grid, the
layer, whether the fist is drawn over the weapon. Since D-HW42 the entry is written by hero_hw_types.sheet_types for
a class imported from rod copies: `families` and `frames` are empty and every row is in a hold group, one a rod type
(the solver that wrote hold tables under gen/hero_hw_hold/, and the atlas code that copied them here, were removed:
D-HW47). Each `over` frame's fist mask (`over_mask`) goes into a third band, the over band, at the frame's column.

The hold is keyed by frame, not by animation: every in-scope frame has one weapon hand across the animations that
show it, so the live battle (which passes no animation) and the review sheets resolve the same row. A group row may
be keyed `<frame>@<animation>` (it wins inside that animation) and may say `plant: true` (upright through the point,
its foot on the ground: its table needs `minHead`). `mid` is the fist's place along the weapon from its foot (a pole
held at its middle); a row's own `mid` wins over its group's.
Twins: `table_for` = holdTableFor, `hold_for` = bladeHoldFor, `hold_grip` = holdGrip, `hold_place` = bladeGrip's
`hold`; the placement itself (placeHold) is hero_hw_blade_place.place_hold. Read by hero_hw_poses.HoldAtlas.
"""
from __future__ import annotations

import numpy as np

FAMILIES = ("sword", "katana")      # the families a table opts in unless it names its own
ANGLES = 32
STEP = 360 / ANGLES


def table_for(hold: dict | None, family: str | None, via: dict | None = None) -> dict | None:
    """holdTableFor (HW-F): the table of the sheet that holds a weapon of `family`: the entry itself (sword, katana)
    or one of its `groups`; None when no table names the family.
    Pass RA: `via` ({group, only?}), the fallback hold group of a class with attack moves: a family with no table on
    the sheet takes the table named `group`; with `only` (the class's fallback move plays) every family does."""
    if not hold or family is None:
        return None
    named = next((g for g in hold.get("groups") or [] if g["name"] == via["group"]), None) if via else None
    if named is not None and via.get("only"):
        return named
    if family in hold["families"]:
        return hold
    return next((g for g in hold.get("groups") or [] if family in g["families"]), named)


def hold_for(hold: dict | None, family: str | None, frame: str, anim: str | None = None,
             via: dict | None = None) -> dict | None:
    """bladeHoldFor: the sheet's hold row of `frame` for a weapon of `family`, or None (no `bladeHold` on the sheet,
    a family that is not opted in, a frame without a row: the recorded grip and the weapon hand rules apply).
    HW-F: inside animation `anim` a row keyed `<frame>@<anim>` wins over the frame's own."""
    table = table_for(hold, family, via)
    if table is None:
        return None
    row = table["frames"].get(f"{frame}@{anim}") if anim is not None else None
    return row if row is not None else table["frames"].get(frame)


def hold_place(hold: dict | None, family: str | None, frame: str, anim: str | None = None,
               via: dict | None = None) -> dict | None:
    """bladeGrip's `hold` (HW-F): how the frame's row is placed, {plant?, mid?, minHead?} (the row's `plant`, its
    table's `mid` and `minHead`), or None when no row applies. An empty dict is the sword table's plain placement."""
    row = hold_for(hold, family, frame, anim, via)
    if row is None:
        return None
    table = table_for(hold, family, via)
    return {**({"plant": True} if row.get("plant") else {}), **{k: table[k] for k in ("mid", "minHead") if k in table},
            **({"mid": row["mid"]} if "mid" in row else {})}       # D-HW42: a row's own `mid` wins over its table's


def hold_grip(row: dict) -> dict:
    """holdGrip: a hold row as a grip in the atlas form (the angle is the index's, so it is on the grid)."""
    a = int(row["a"]) % ANGLES
    return {"x": row["x"], "y": row["y"], "a": a, "angle": a * STEP, "z": row["z"]}


def _grow8(m: np.ndarray) -> np.ndarray:
    """m and its 8-neighbours."""
    out = m.copy()
    out[1:] |= m[:-1]
    out[:-1] |= m[1:]
    side = out.copy()
    out[:, 1:] |= side[:, :-1]
    out[:, :-1] |= side[:, 1:]
    return out


def fist_piece(m: np.ndarray, fist) -> np.ndarray:
    """Ruling R11 (WP5b): of the hand px `m` inside a fist's box, only the 8-connected piece that contains the fist
    centre `fist` ([x, y], a px centre at +0.5), or, when the centre is on no hand px, the piece nearest to it. The
    box is a rectangle round the fist, so its edge also catches stray hand-colour px of a neighbouring part (the other
    hand, a cuff, the face); drawn over the weapon they were a second piece of mask beside the fist. Without a centre
    (or with no px) `m` is returned as it is.
    The piece is grown from the px nearest the centre (ties: the upper, then the left px; the px round a centre that
    sits on a px corner touch each other, so they are one piece whichever is taken)."""
    if fist is None or not m.any():
        return m
    ys, xs = np.nonzero(m)
    d = (xs + 0.5 - fist[0]) ** 2 + (ys + 0.5 - fist[1]) ** 2
    i = int(np.lexsort((xs, ys, d))[0])
    out = np.zeros(m.shape, bool)
    out[ys[i], xs[i]] = True
    while True:                                 # flood the piece: grow by 8-neighbours inside `m` until it stops
        grown = _grow8(out) & m
        if (grown == out).all():
            return out
        out = grown


def over_mask(cell: np.ndarray, rec: dict, hand_cols) -> np.ndarray:
    """The fist mask of one frame (design section 4): a bool array of the cell, True on the body px drawn again over
    the weapon. `cell`: the built frame (80 x 80 RGBA); `rec`: the frame's grip record
    ({"hands": {"lead" | "rear": {"vis", "fist": [x, y], "box": [x0, y0, x1, y1] inclusive}}, "weapon": {"hand"}, "over_extra":
    [{"rect": [x0, y0, x1, y1]}]}); `hand_cols`: the sheet's hand colours (approved battle.json `hand_colours`).

    The mask = the opaque px inside the weapon hand's box grown by 1 px that are hand-colour px or touch one
    (8-neighbour: the hand-colour mask of the whole cell dilated 1 px inside the opaque body, design section 2, so
    dither holes and the outline ring belong to the fist), of which only the fist's own piece is kept (ruling R11,
    `fist_piece`: the piece on the record's fist centre), plus the opaque px inside each `over_extra` rect. A hidden
    hand (or one with no box) has no fist mask. The mask does not depend on the grip point or the angle: it is the
    hand's own art."""
    from gen.hero_hand import _mask
    opaque = cell[..., 3] > 0
    out = np.zeros(opaque.shape, bool)
    hand = (rec.get("hands") or {}).get((rec.get("weapon") or {}).get("hand")) or {}
    if hand.get("vis") != "hidden" and hand.get("box"):
        x0, y0, x1, y1 = (int(v) for v in hand["box"])
        grown = np.zeros(opaque.shape, bool)
        grown[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2] = True
        out |= fist_piece(opaque & grown & _grow8(_mask(cell, hand_cols)), hand.get("fist"))
    for extra in rec.get("over_extra") or []:
        x0, y0, x1, y1 = (int(v) for v in extra["rect"])
        out[max(0, y0):y1 + 1, max(0, x0):x1 + 1] |= opaque[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
    return out
