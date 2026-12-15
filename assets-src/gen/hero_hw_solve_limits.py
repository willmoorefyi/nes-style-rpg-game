"""Pass HW-S (sword hold, WP3; design 2026-12-13 sections 3, 4 and 6): the hard limits of one placement, on pixels.

A placement is a grip point (x, y: cell native px, continuous, a px centre at +0.5) and a hold index a (blade angle
a x 11.25). The limits, each with the gate of the design's section 6 whose pass condition it repeats:

  H1 = G2  the hilt in the fist: the point inside the hand's box, near its centre, on hand px
  H2 = G3  the wrist: the blade not folded back over the forearm
  H4 = G7  the ground: no shape sinks under the ground line (so the runtime ground rule is a no-op); on a kneel `tip`
           frame the longest blade's low end rests near the line
  H5 = G6  visible: enough of the blade shows (outside the body on `back`, outside the fist mask on `front`) and
           the hilt sits under the fist; and, stricter than G6, it shows in one piece (limits.visible.run). The
           guard clause of G6 is report-only (ruling R2) and is not a limit here
  H6 = G15 depth (WP4): the blade shows from the fist outward and does not pass behind a limb and out again
H3 (the intent window, G4) is hero_hw_solve_intent's; WP4 added its arm clause (the strike's blade on the line of the
sword arm), which is checked here with the others because it reads the record. H4, H5 and H6 are checked for every
sword and katana art shape the class can equip, not only the longest. Pure functions over arrays: the caller
(hero_hw_solve_inputs, the selftest) builds the context.

WP4 (amendment 6): the limits themselves are hero_hw_gates_rules' (and hero_hw_gates_blade's), the ONE definition the
gates tool hero_hw_gates.py judges a solved table with; the functions here only word a fault as the solver reports
it ("H5 ..."). The masks a frame is judged on (`hand_mask`, `fist_mask`) stay here: they are inputs, not limits.

  ctx   = {foot: the soles' row, limits: the intent table's `limits`, shapes: [{id, frames, px}], longest first};
          `frames[a]` = [_, _, w, h, gx, gy] (the weapon atlas), `px[a]` = (rows, cols) of the frame's opaque px
  frame = {name, z, hidden, rec: the weapon hand's record or None, alpha, hmask, fmask: 80 x 80 bool arrays (the
          body's opaque px, hand_mask, fist_mask), xmask?: fist_mask's `over_extra` px, tip: a kneel tip frame}
"""
from __future__ import annotations

import numpy as np

from gen import hero_hw_blade as HB
from gen import hero_hw_gates_rules as GR

CELL = 80


def js_round(v: float) -> int:
    """Math.round: half up (the runtime's and hero_hw_ground's rounding)."""
    return GR.js_round(v)


def _grow(m: np.ndarray) -> np.ndarray:
    """m and its 8 neighbours."""
    out = m.copy()
    out[1:] |= m[:-1]
    out[:-1] |= m[1:]
    side = out.copy()
    out[:, 1:] |= side[:, :-1]
    out[:, :-1] |= side[:, 1:]
    return out


def hand_mask(cell: np.ndarray, colours: list) -> np.ndarray:
    """The hand px of a body cell (RGBA): its hand-colour px grown 1 px inside the opaque body, so dither holes and
    the outline ring belong to the fist (design section 2; the colour test is hero_hand._mask's)."""
    op = cell[..., 3] > 0
    c = np.asarray(colours, np.uint8).reshape(-1, 3)
    raw = op & (cell[..., :3][..., None, :] == c[None, None]).all(-1).any(-1)
    return _grow(raw) & op


def fist_mask(cell: np.ndarray, hmask: np.ndarray, box: list | None, extra: list = (), fist=None) -> np.ndarray:
    """The px drawn over a `front` weapon (design section 4): the hand px inside the fist's box grown 1 px, plus the
    opaque body px of each `over_extra` rect. Boxes are [x0, y0, x1, y1], inclusive px. Ruling R11 (WP5b): with the
    record's fist centre `fist`, only the fist's own piece of those hand px (hero_hw_blade.fist_piece, the cutter's
    rule: the atlas's over cell is cut the same way, gate G8 `solver`)."""
    out = np.zeros(hmask.shape, bool)
    if box is not None:
        x0, y0, x1, y1 = (int(v) for v in box)
        out[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2] = hmask[max(0, y0 - 1):y1 + 2, max(0, x0 - 1):x1 + 2]
        out = HB.fist_piece(out, fist)
    for e in extra:
        x0, y0, x1, y1 = (int(v) for v in e["rect"])
        out[y0:y1 + 1, x0:x1 + 1] |= cell[y0:y1 + 1, x0:x1 + 1, 3] > 0
    return out


def _word(f: dict | None) -> str | None:
    """A fault of hero_hw_gates_rules as the solver reports it: its hard limit's name, then the reason."""
    return None if f is None else f"{GR.HARD[f['gate']]} {f['why']}"


def in_fist(lim: dict, fr: dict, x: float, y: float) -> str | None:
    """H1 (G2). None = passes; a hidden hand is skipped (its point is inferred, design H7) but must be on `back`."""
    return _word(next(GR.in_fist(lim, fr, x, y), None))


def wrist(lim: dict, fr: dict, a: int) -> tuple[str | None, float]:
    """H2 (G3): (None or the failure, the blade's angle off the forearm; 0 where the forearm is not known)."""
    return _word(next(GR.wrist(lim, fr, a), None)), GR.wrist_off(fr, a)


def wrist_excess(ctx: dict, fr: dict, a: int) -> float:
    """The degrees past limits.wrist.soft the placement's wrist costs (HW-F: the handling model's; a pole's is 0)."""
    return GR.wrist_excess(ctx, fr, a)


def sink(ctx: dict, shape: dict, y: float, a: int) -> int:
    """Native px the shape's frame sinks under the ground line with its grip at row y (hero_hw_ground.sink_of)."""
    return GR.sink(ctx, shape, y, a)


def ground(ctx: dict, fr: dict, y: float, a: int) -> str | None:
    """H4 (G7)."""
    return _word(next(GR.ground(ctx, fr, y, a), None))


def tip_angle(ctx: dict, y: float, window: list) -> float | None:
    """The angle inside `window` whose longest blade ends nearest the ground line (the kneel's preferred angle)."""
    return GR.tip_angle(ctx, y, window)


def visible(ctx: dict, fr: dict, x: float, y: float, a: int) -> str | None:
    """H5 (G6), for every shape."""
    return next((_word(f) for f in GR.hard(GR.faults(ctx, fr, x, y, a)) if f["gate"] == "G6"), None)


def failures(ctx: dict, fr: dict, x: float, y: float, a: int, first: bool = False) -> list[str]:
    """The limits H1, H2, H3 (the arm clause), H4, H5, H6 the placement breaks, cheapest first, one line a limit (its
    first fault; `first`: stop at one)."""
    out: dict[str, str] = {}
    for f in GR.hard(GR.faults(ctx, fr, x, y, a)):          # ruling R2: G6's guard clause is no limit of the solver
        out.setdefault(f["gate"], _word(f))
        if first:
            break
    return list(out.values())
