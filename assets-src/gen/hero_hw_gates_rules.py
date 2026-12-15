"""Pass HW-S (sword hold, WP4; design 2026-12-13 section 6 with the WP4 amendments): the rules of ONE placement.

One definition for two readers. The hold solver refuses a candidate with these functions (its hard limits H1-H6,
through hero_hw_solve_limits) and the gates tool (hero_hw_gates.py) judges a solved table with the same functions, so
a table the solver wrote cannot fail its own gates by definition drift. Every threshold is read from the intent
table's `limits` (hero_hw_intent.yaml), never written here.

A placement is a grip point (x, y: cell native px, continuous, a px centre at +0.5) and a hold index a (blade angle
a x 11.25; 0 = screen-left, 90 = up, 180 = right, 270 = down). Each rule yields the faults it finds, in a fixed order,
as dicts {gate, shape (a weapon id, or None for a rule of the frame), clause, value, limit, why}; a fault that also
has `report: True` is listed by the gates and is no limit of the solver's (ruling R2: G6's guard clause):

  in_fist  G2 = H1  the hilt in the fist: the point inside the hand's box, near its centre, on hand px
  wrist    G3 = H2  the blade not folded back over the forearm
  arm      G4 = H3  (amendment 5) on the strike the blade continues the line of the sword arm
  ground   G7 = H4  (amendment 1) no shape sinks under the ground line by more than `under` px, the kneel frames
                    included, so the runtime ground rule (tolerance 4) never moves a solved hold; on a kneel `tip`
                    frame the longest blade's low end is at most `kneelAbove` px above the line
  visible  G6 = H5  (amendment 3) hero_hw_gates_blade.visible: enough of the blade shows, in one stretch; the handle
                    is under the fist; in front the guard shows (report-only since ruling R2)
  depth    G15 = H6 (amendment 2) hero_hw_gates_blade.depth: the sword starts at the hand
The intent window (the rest of G4 = H3) and the sequence (G5) are hero_hw_solve_intent's `static_ok`, `relative_ok`
and `step_fault`, likewise read by both.

  ctx   = {foot: the soles' row, limits: the intent table's `limits`, shapes: [{id, frames, px}], longest first};
          `frames[a]` = [_, _, w, h, gx, gy] (the weapon atlas), `px[a]` = (rows, cols) of the frame's opaque px
  frame = {name, z, hidden, rec: the weapon hand's record or None, alpha, hmask, fmask: 80 x 80 bool arrays (the
          body's opaque px, its hand px, the px drawn over a `front` weapon), xmask?: the part of fmask that is not
          the fist's own (the `over_extra` rects), tip: a kneel tip frame}

`fore` is the record's forearm direction, elbow to fist, in the blade convention (hero_hw_grip_snap.fore_of: the
labeller's arrow runs fist to elbow, and the record stores the arrow + 180). So the direction the sword arm points
IS `fore`, and `arm` holds the strike's blade within `limits.arm` of it. (Amendment 5 writes "record `fore` + 180";
read against the stored field that is the fist-to-elbow direction, which G3 forbids on the same frame: no angle is
within 45 degrees of it and within 67.5 of `fore`. The amendment names the labeller's arrow.)

Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" section 3): one rule module a HANDLING MODEL.
`ctx.model` (the group's intent `model`; none: `hilt`) names it in MODELS, and `frame_faults` (G2, G3), `intent_faults`
(G4 past the window) and `shape_faults` (G7, G6, G15) hand the placement to that module's functions of the same
names, so a family's rules live in its own file and the solver and the gates still call one definition. `hilt` is
this module (swords, and by parameters great sword, rapier, knife, claw). A placement may be planted (`fr.plant`: a
row or a rule that says `plant`): `plant_top` gives where the weapon then stands, for hero_hw_gates_blade.geometry.
"""
from __future__ import annotations

import importlib
import math
from typing import Iterator

import numpy as np

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_solve as SV
from gen.hero_hw_gates_blade import fault

# the solver's name of each gate's limit (hero_hw_solve_limits prefixes a fault's `why` with it)
HARD = {"G2": "H1", "G3": "H2", "G4": "H3", "G7": "H4", "G6": "H5", "G15": "H6"}
# HW-F: the rule module of each handling model (None: the rules of this module)
MODELS = {"hilt": None, "haft": "hero_hw_gates_haft", "pole": "hero_hw_gates_pole", "named": "hero_hw_gates_named"}


def model(ctx: dict):
    """The rule module of the context's handling model, or None for `hilt` (and a context that names none)."""
    name = MODELS[ctx.get("model", "hilt")]
    return importlib.import_module(f"gen.{name}") if name else None


def plant_top(ctx: dict, shape: dict, x: float, y: float, a: int) -> tuple[int, int] | None:
    """Where a planted weapon stands (HW-F): the top-left of the shape's frame `a` slid along its axis through the
    point (x, y) until its foot is on the ground line (hero_hw_blade_place.planted, the twin of the game's
    placeHold); None when it cannot stand there (a level axis, or under `ctx.plant.minHead` px of it above the
    point). `shape.own`: the art's own frames where the group moves the grip point (`grip.mid`)."""
    from gen import hero_hw_blade_place as HBP
    g = {"x": x, "y": y, "a": a, "angle": a * SV.STEP}
    r = HBP.planted(g, {"plant": True, "minHead": (ctx.get("plant") or {}).get("minHead", 0)},
                    shape.get("own", shape["frames"]), ctx["foot"])
    return (int(r[1][0]), int(r[1][1])) if r and r[2] else None


def front_hold(intent: dict, fr: dict) -> str | None:
    """HW-F F4 (ruling R24): `front` where a frame of the group may be held in front of the body though its hand's
    layer is `back`: the group's table says `frontHold` and the record draws the weapon fist on one of its `sides`
    (`free` of the torso, or in `front` of it), with px for the fist mask; never a hidden hand. Else None.
    hero_hw_solve_layer.py says when the solver uses it; gate G9 accepts such a row's layer."""
    sides = (intent.get("frontHold") or {}).get("sides", ())
    return "front" if not fr["hidden"] and fr.get("side") in sides and fr["fmask"].any() else None


def js_round(v: float) -> int:
    """Math.round: half up (the runtime's and hero_hw_ground's rounding)."""
    return math.floor(v + 0.5)


def in_fist(lim: dict, fr: dict, x: float, y: float) -> Iterator[dict]:
    """G2 (H1). A hidden hand's point is inferred (design H7): it is not measured, and its weapon is on `back`."""
    rec = fr["rec"]
    if fr["hidden"]:
        if fr["z"] != "back":
            yield fault("G2", "hidden", fr["z"], "back", "a hidden hand's weapon must be on `back`")
        return
    if rec is None or rec.get("box") is None or rec.get("fist") is None:
        yield fault("G2", "record", None, "a fist box", "no fist recorded")
        return
    x0, y0, x1, y1 = rec["box"]
    if not (x0 <= x <= x1 + 1 and y0 <= y <= y1 + 1):            # an inclusive px box covers [x0, x1 + 1)
        yield fault("G2", "box", [x, y], list(rec["box"]), f"the point {x:g},{y:g} is outside the fist box {rec['box']}")
        return
    far = math.dist((x, y), rec["fist"])
    if far > lim["reach"] + SV.EPS:
        yield fault("G2", "reach", round(far, 2), lim["reach"], f"the point is {far:.1f} px from the fist centre")
        return
    rows, cols = np.nonzero(fr["hmask"])
    near = int(((cols + 0.5 - x) ** 2 + (rows + 0.5 - y) ** 2 <= lim["near"] ** 2).sum())
    if near < lim["minPx"]:
        yield fault("G2", "hand px", near, lim["minPx"], f"{near} hand px within {lim['near']:g} px of the point")


def wrist_off(fr: dict, a: int) -> float:
    """The blade's angle off the forearm in degrees; 0 where the forearm is not known."""
    fore = (fr["rec"] or {}).get("fore")
    return 0.0 if fore is None else SV.dist(a * SV.STEP, fore)


def wrist(lim: dict, fr: dict, a: int) -> Iterator[dict]:
    """G3 (H2). Skipped where the record has no forearm direction."""
    fore = (fr["rec"] or {}).get("fore")
    cap = lim.get("frames", {}).get(fr["name"], lim["max"])
    off = wrist_off(fr, a)
    if fore is not None and off > cap + SV.EPS:
        yield fault("G3", "wrist", off, cap, f"the blade is {off:g} degrees off the forearm ({fore:g}), over {cap:g}")


def arm(lim: dict, fr: dict, a: int) -> Iterator[dict]:
    """G4 (H3), amendment 5: on the frames `lim.frames` names (the strike) the blade is within that many degrees of
    the direction the sword arm points (`fore`, elbow to fist; see the module docstring). Skipped without a `fore`."""
    fore = (fr["rec"] or {}).get("fore")
    cap = lim.get("frames", {}).get(fr["name"])
    if fore is None or cap is None:
        return
    off = SV.dist(a * SV.STEP, fore)
    if off > cap + SV.EPS:
        yield fault("G4", "arm", off, cap, f"the blade ({a * SV.STEP:g}) is {off:g} degrees off the line of the sword "
                                           f"arm ({fore:g}), over {cap:g}")


def sink(ctx: dict, shape: dict, y: float, a: int) -> int:
    """Native px the shape's frame sinks under the ground line with its grip at row y (hero_hw_ground.sink_of): its
    lowest px row less the soles' row."""
    f = shape["frames"][a]
    return js_round(y - f[5]) + int(f[3]) - (ctx["foot"] + 1)


def ground(ctx: dict, fr: dict, y: float, a: int, shapes: list | None = None) -> Iterator[dict]:
    """G7 (H4), for `shapes` (default: every shape of the class). The tip clause is the longest shape's alone."""
    lim = ctx["limits"]["ground"]
    for s in shapes if shapes is not None else ctx["shapes"]:
        d = sink(ctx, s, y, a)
        if d > lim["under"]:
            yield fault("G7", "under", d, lim["under"], f"{s['id']} sinks {d} px under the ground line", s["id"])
        elif fr.get("tip") and s is ctx["shapes"][0] and d < -lim["kneelAbove"]:
            yield fault("G7", "tip", -d, lim["kneelAbove"],
                        f"the tip of {s['id']} is {-d} px above the ground line (a kneel rests it)", s["id"])


def hard(it) -> Iterator[dict]:
    """The faults that are limits: without the report-only ones (ruling R2)."""
    return (f for f in it if not f.get("report"))


def tip_angle(ctx: dict, y: float, window: list) -> float | None:
    """The angle inside `window` whose longest blade ends nearest the ground line (the kneel's preferred angle)."""
    best = None
    for a in range(SV.ANGLES):
        if SV.inside(a * SV.STEP, *window):
            d = abs(sink(ctx, ctx["shapes"][0], y, a))
            if best is None or d < best[0]:
                best = (d, a * SV.STEP)
    return best[1] if best else None


def wrist_excess(ctx: dict, fr: dict, a: int) -> float:
    """The solver's wrist cost: the degrees the weapon is past `limits.wrist.soft` off the forearm; 0 for a model
    with no such limit (HW-F: a pole crosses the palm, its module says what the forearm forbids)."""
    m = model(ctx)
    if m is not None and hasattr(m, "wrist_excess"):
        return m.wrist_excess(ctx, fr, a)
    return max(0.0, wrist_off(fr, a) - ctx["limits"]["wrist"]["soft"])


def frame_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    """G2 and G3: the rules of the frame's hand, whatever the art shape."""
    m = model(ctx)
    if m is not None:
        yield from m.frame_faults(ctx, fr, x, y, a)
        return
    yield from in_fist(ctx["limits"]["fist"], fr, x, y)
    yield from wrist(ctx["limits"]["wrist"], fr, a)


def intent_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    """G4 past the intent window (which is hero_hw_solve_intent's): the clauses that read the record (the arm)."""
    m = model(ctx)
    if m is not None:
        yield from m.intent_faults(ctx, fr, x, y, a)
        return
    yield from arm(ctx["limits"]["arm"], fr, a)


def shape_faults(ctx: dict, fr: dict, x: float, y: float, a: int, shapes: list | None = None) -> Iterator[dict]:
    """G7, then per shape G6 and G15, for `shapes` (default: every shape of the class)."""
    m = model(ctx)
    if m is not None:
        yield from m.shape_faults(ctx, fr, x, y, a, shapes if shapes is not None else ctx["shapes"])
        return
    lim = ctx["limits"]
    yield from ground(ctx, fr, y, a, shapes)
    for s in shapes if shapes is not None else ctx["shapes"]:
        g = GB.geometry(s, fr, x, y, a)
        yield from GB.visible(lim["visible"], s, fr, g)
        yield from GB.depth(lim["depth"], s, fr, g)


def faults(ctx: dict, fr: dict, x: float, y: float, a: int, shapes: list | None = None) -> Iterator[dict]:
    """Every fault of the placement against the limits of its own frame, cheapest rule first: G2, G3, G4 (the arm),
    G7, then per shape G6 and G15. Lazy: the solver stops at the first that is a limit (`hard`).
    HW-F: the three parts are the handling model's (`frame_faults`, `intent_faults`, `shape_faults`)."""
    yield from frame_faults(ctx, fr, x, y, a)
    yield from intent_faults(ctx, fr, x, y, a)
    yield from shape_faults(ctx, fr, x, y, a, shapes)
