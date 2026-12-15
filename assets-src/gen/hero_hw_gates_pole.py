"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" sections 2.2 and 3): the rules of the handling
model `pole`: a staff (hold group `staff`). One definition for the solver and the gates, called through
hero_hw_gates_rules by `ctx.model`; every threshold is the group's intent table's (hero_hw_intent_staff.yaml `limits`).

A pole has two holds. PLANTED (`fr.plant`: a rule or a row that says `plant`): upright, its foot on the ground line,
the pole through the fist wherever the fist is. MID (every other frame): the fist at the group's `grip.mid` of the
pole (0.5), the head staying the head; the pole turns about the fist. The placement's point (x, y) is the fist's
point on the pole either way; the shapes' frames carry the moved grip point (hero_hw_solve_today.shaped), a planted
pole is measured where it stands (hero_hw_gates_rules.plant_top).

  G2 on_shaft   hero_hw_gates_rules.in_fist: the pole's point inside the fist box, at most `limits.fist.reach` px from
                the fist centre, on hand px. Planted: the same point test (so the fist centre is within `reach` of
                the axis), and the pole stands with at least `plant.minHead` px of it above the point (G7 `plant`)
  G2 second     (F4) on a two-fist frame (`fr.two_fist`: one of the group's `twoFist.frames`, the wind-up, whose
                other recorded fist is within `limits.twoFist.apart` px of the weapon fist; D-HW37 S4) the pole runs
                through BOTH fists: the second fist's centre is at most `limits.twoFist.offAxis` px off the pole's
                axis, on either side of the weapon fist
  G3 cross      a pole crosses the palm: its line is at least `limits.pole.cross` degrees off the forearm's line
                (mod 180: either end may lie along the arm; F4: `limits.pole.crossFrames` names a frame's own
                number). Not on a planted placement (the ground carries the pole, a resting hand reads as holding),
                on a two-fist frame (the two fists give the line) or where the record has no forearm direction
  G4            the intent window only (hero_hw_solve_intent); no arm clause
  G7 ground     mid: hero_hw_gates_rules.ground (2 px under the line). Planted: the foot is on the line by
                construction; `plant`: the pole cannot stand through the point (a level axis, or under `minHead`)
  G6 both_sides the pole shows on BOTH sides of the fist: per side (toward the head, toward the foot) the px past
                `limits.visible.hilt` px from the point; `side`: each side shows at least `limits.pole.sideMin` px
                and (F4) `limits.pole.sideShare` of its own px (a side that shows a stub and goes behind the body
                reads as a pole that ends at the hand)
                (on `limits.pole.one` frames, defend and offhand, one side is enough: D-HW40, and `pole` is then
                read on the side that shows more); `pole`: together at
                least max(`minPx`, `share`) of the pole's px show; `head`: at least `limits.pole.head.show` of the far
                `len` px at the head end show (a rod's ornament); `handle`: the fist covers at least `hiltCovered`
                px of pole (not on a hidden hand)
  G15 depth     hero_hw_gates_blade.depth on each side of the fist (the foot side with `along` mirrored): the pole
                shows from the fist outward within `start` px and is not hidden for over `gap` px and out again; on
                a `one` frame the side that shows better is enough. Clause names carry the side: `start (foot)`.
                On a two-fist frame the walk of the second fist's side starts past that fist (hero_hw_gates_haft.outer)
`wrist_excess` (the solver's wrist cost; F4): the degrees the pole's line is nearer the forearm's than
`limits.pole.square` (a pole held square across the palm reads as gripped; one near the `cross` limit as laid on the
arm); 0 on a planted placement and without a forearm direction.
"""
from __future__ import annotations

import math
from typing import Iterator

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_gates_haft as GH
from gen import hero_hw_gates_rules as GR
from gen import hero_hw_solve as SV
from gen.hero_hw_gates_blade import fault

SIDES = ("head", "foot")


def wrist_excess(ctx: dict, fr: dict, a: int) -> float:
    off = None if fr.get("plant") else cross_off(fr, a)
    return 0.0 if off is None else max(0.0, ctx["limits"]["pole"].get("square", 0.0) - off)


def second(lim: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    """G2 `second`: on a two-fist frame the second fist's centre is on the pole's axis (either side of the grip)."""
    o = GH.second(fr)
    if not o or fr.get("plant"):
        return
    th = math.radians(a * SV.STEP)
    off = abs((o[1] - y) * -math.cos(th) - (o[0] - x) * -math.sin(th))
    if off > lim["offAxis"] + SV.EPS:
        yield fault("G2", "second", round(off, 1), lim["offAxis"], f"the second fist is {off:.1f} px off the pole's axis "
                                                                   f"(the pole runs through both fists: at most {lim['offAxis']:g})")


def cross_off(fr: dict, a: int) -> float | None:
    """The angle between the pole's line and the forearm's line, 0..90 (mod 180); None without a forearm direction."""
    fore = (fr.get("rec") or {}).get("fore")
    if fore is None:
        return None
    d = SV.dist(a * SV.STEP, fore)
    return min(d, 180.0 - d)


def cross(lim: dict, fr: dict, a: int) -> Iterator[dict]:
    """G3 `cross`."""
    off, need = cross_off(fr, a), lim.get("crossFrames", {}).get(fr["name"], lim["cross"])
    if off is not None and off < need - SV.EPS:
        yield fault("G3", "cross", off, need, f"the pole ({a * SV.STEP:g}) lies {off:g} degrees off the line of "
                                              f"its own forearm ({fr['rec']['fore']:g}): it must cross the palm "
                                              f"by at least {need:g}")


def side_of(g: dict, side: str) -> dict:
    """The geometry read toward one end of the pole: as it is toward the head, `along` mirrored toward the foot."""
    return g if side == "head" else {**g, "along": -g["along"]}


def measure_sides(lim: dict, pole: dict, fr: dict, g: dict) -> dict:
    """{head, foot: {shown, total} of the px past `hilt` px from the point on that side; held: pole px within `hilt`
    px under the fist; tip, tip_shown: the far `len` px at the head end}."""
    far = g["d2"] > lim["hilt"] ** 2
    out = {"held": int(((g["d2"] <= lim["hilt"] ** 2) & g["over"]).sum())}
    for side in SIDES:
        m = far & (side_of(g, side)["along"] > 0)
        out[side] = {"shown": int((m & ~g["cover"]).sum()), "total": int(m.sum())}
    tip = g["along"] > float(g["along"].max()) - pole["head"]["len"]
    out.update(tip=int(tip.sum()), tip_shown=int((tip & ~g["cover"]).sum()))
    return out


def both_sides(lim: dict, pole: dict, shape: dict, fr: dict, g: dict) -> Iterator[dict]:
    """G6 of one shape (the module docstring: side, pole, head, handle)."""
    m, sid, z = measure_sides(lim, pole, fr, g), shape["id"], fr["z"]
    need = {s: max(pole["sideMin"], pole.get("sideShare", 0.0) * m[s]["total"]) for s in SIDES}
    short = [s for s in SIDES if m[s]["shown"] < need[s]]
    if len(short) > (1 if fr["name"] in pole["one"] else 0):
        yield fault("G6", "side", {s: m[s]["shown"] for s in SIDES}, {s: round(need[s], 1) for s in SIDES},
                    f"{sid}: the pole shows {m['head']['shown']} of {m['head']['total']} px toward the head and "
                    f"{m['foot']['shown']} of {m['foot']['total']} px toward the foot on `{z}` (each side needs "
                    f"{pole['sideMin']} px and {pole.get('sideShare', 0.0):g} of its own)", sid)
    else:
        shown, total = (sum(m[s][k] for s in SIDES) for k in ("shown", "total"))
        if fr["name"] in pole["one"]:                   # (F4) one side may hide: the share is of the side that shows
            shown, total = max((m[s]["shown"], m[s]["total"]) for s in SIDES)
        floor = max(lim["minPx"], lim["share"] * total)
        if shown < floor:
            yield fault("G6", "pole", shown, round(floor, 1), f"{sid}: {shown} of {total} pole px show on `{z}`", sid)
    if m["tip_shown"] < pole["head"]["show"] * m["tip"]:
        yield fault("G6", "head", m["tip_shown"], round(pole["head"]["show"] * m["tip"], 1),
                    f"{sid}: {m['tip_shown']} of {m['tip']} px of the head end show on `{z}`", sid)
    if not fr["hidden"] and m["held"] < lim["hiltCovered"]:
        yield fault("G6", "handle", m["held"], lim["hiltCovered"],
                    f"{sid}: {m['held']} pole px under the fist (needs {lim['hiltCovered']})", sid)


def depth_sides(lim: dict, pole: dict, shape: dict, fr: dict, g: dict) -> Iterator[dict]:
    """G15 of one shape: hero_hw_gates_blade.depth toward each end; a `one` frame passes on its better side."""
    x, y, a = fr["_at"]
    turn = {"head": a, "foot": (a + SV.ANGLES // 2) % SV.ANGLES}     # the walk starts past a second fist on its side
    found = {s: [{**f, "clause": f"{f['clause']} ({s})", "why": f"{f['why']} [toward the {s}]"}
                 for f in GB.depth(lim, shape, fr, {**side_of(g, s), "from": GH.outer(fr, x, y, turn[s])})] for s in SIDES}
    if fr["name"] in pole["one"] and not all(found.values()):
        return
    for s in SIDES:
        yield from found[s]


def frame_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    lim = ctx["limits"]
    yield from GR.in_fist(lim["fist"], fr, x, y)
    yield from second(lim.get("twoFist") or {"offAxis": 0.0}, fr, x, y, a)
    if not fr.get("plant") and not fr.get("two_fist"):
        yield from cross(lim["pole"], fr, a)


def intent_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    return iter(())


def shape_faults(ctx: dict, fr: dict, x: float, y: float, a: int, shapes: list) -> Iterator[dict]:
    lim = ctx["limits"]
    if not fr.get("plant"):
        yield from GR.ground(ctx, fr, y, a, shapes)
    for s in shapes:
        top = GR.plant_top(ctx, s, x, y, a) if fr.get("plant") else None
        if fr.get("plant") and top is None:
            yield fault("G7", "plant", None, "a foot on the ground line", f"{s['id']} cannot stand on the ground through "
                        f"the fist at {a * SV.STEP:g} with {(ctx.get('plant') or {}).get('minHead', 0)} px above it", s["id"])
            continue
        g = GB.geometry(s, fr, x, y, a, top)
        yield from both_sides(lim["visible"], lim["pole"], s, fr, g)
        yield from depth_sides(lim["depth"], lim["pole"], s, {**fr, "_at": (x, y, a)}, g)
