"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" sections 2.1 and 3): the rules of the handling
model `haft`: a hammer or an axe (hold group `haft`). One definition for the solver and the gates, called through
hero_hw_gates_rules by `ctx.model`; every threshold is the group's intent table's (hero_hw_intent_haft.yaml `limits`).

A hafted weapon is held at the art's own grip point, on the LOWER haft, in the weapon fist on every frame, never slid
toward the head (the carry grip of D-HW39, the hand under the head, is retired for a hold row: user, 2026-12-13,
"holding the hammer head"). The head is the far end; it leaves the thumb side of the fist. What differs from a sword:

  G2 lower   `lower`: the fist is on the lower haft: the grip point is at least `limits.head.fromHead` of the
             weapon's length from its head end, read on the shape's level frame. The art's own grip passes (hammer
             0.80, axe 0.80, great axe 0.79, thor's hammer 0.70, light axe 0.68); a frame list moved toward the head
             (hero_hw_mid.mid_frames at the carry's 0.8: 0.20 from the head) fails, whoever placed it
  G2 second  on a two-fist frame (`fr.two_fist`: one of the group's `twoFist.frames`, the heavy keys, whose other
             recorded fist is within `limits.twoFist.apart` px of the weapon fist) the haft runs through both fists:
             the second fist's centre is at most `offAxis` px off the weapon's axis and lies between `out` px from the
             grip and the start of the head
             F3 (the group turned on, measured on the labelled heavy keys): or BEHIND the grip, on the butt: between
             `out` px and the butt's length plus `butt` px behind the grip point (the butt's end under that fist).
             The record's weapon fist of a heavy key is the fist today's grip sits in, the one NEARER the head (the
             upper fist of the raise, the forward fist of the strike); the other hand closes on the butt behind it,
             which is also what keeps the whole haft between the forward hand and the head in view
  G2 hand    F3 (viewed: the ninja's `cast_gather`, the hammer in the fist at the chest and its head lying on the
             other fist at the hip, read as a hand closed on the head): off a two-fist frame the OTHER recorded fist,
             when it shows, is not at the head: its centre is over `limits.head.clear` px off the weapon's axis, or
             outside the head's stretch of it (the far `len` px, grown `clear` / 2 at each end)
  G3 wrist   hero_hw_gates_rules.wrist with the group's `limits.wrist` (112.5, no strike cap: no "continues the arm")
  G4 fists   on a two-fist frame the two fists' line gives the angle within `limits.twoFist.line` degrees (F3: the
             line either way round: a second fist on the butt lies opposite the head)
  G4 strike  on `limits.head.strike.frames` (the impact) the head is on the enemy's side of the hands: its far end
             at least `reach` of the haft (the px ahead of the grip) screen-left of the weapon fist, screen-left of
             the second fist, and not above hand height (the higher fist's centre less `above` px)
  G7 ground  hero_hw_gates_rules.ground: 2 px under the line; a `tip` frame (the follow-through and the kneel: the
             head rests on the ground) has the weapon's low edge at most `limits.ground.kneelAbove` px above it
  G6 visible hero_hw_gates_blade.visible (the sword's clauses: the haft past `hilt` px shows, in one stretch; the
             fist covers `hiltCovered` px of haft) plus `head`: at least `limits.head.show` of the px of the far
             `limits.head.len` px along the weapon are not covered
  G15 depth  hero_hw_gates_blade.depth: 7 / 3, on a two-fist frame from the outer fist: the walk starts past the far
             edge of the second fist's box (`outer`), on either layer (on `back` both fists are body px over the
             haft; on `front` the row is a `two_hand` row, ruling R17, and its second fist an `over_extra` rect)
A planted placement (`fr.plant`: the knight's kneeling haft, D-HW36, kept as a `plant` lock row) is measured where it
stands (hero_hw_gates_rules.plant_top); one that cannot stand fails G7 `plant`.
"""
from __future__ import annotations

import math
from typing import Iterator

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_gates_rules as GR
from gen import hero_hw_solve as SV
from gen import hero_hw_solve_today as ST
from gen.hero_hw_gates_blade import fault


def _axis(a: int) -> tuple[float, float]:
    """The weapon's direction on screen (y down), from the grip toward the head."""
    th = math.radians(a * SV.STEP)
    return -math.cos(th), -math.sin(th)


def second(fr: dict) -> list | None:
    """The second fist's centre on a two-fist frame, else None."""
    return (fr.get("other") or {}).get("fist") if fr.get("two_fist") else None


def outer(fr: dict, x: float, y: float, a: int) -> int:
    """The slice past the second fist of a two-fist frame (the far edge of its box along the haft), else 0."""
    box = (fr.get("other") or {}).get("box") if second(fr) else None
    if not box:
        return 0
    ux, uy = _axis(a)
    corners = [(cx, cy) for cx in (box[0], box[2] + 1) for cy in (box[1], box[3] + 1)]
    return max(0, math.floor(max((cx - x) * ux + (cy - y) * uy for cx, cy in corners)) + 1)


def lower(lim: dict, shape: dict) -> Iterator[dict]:
    """G2 `lower`: the grip point on the lower haft (the module docstring)."""
    f0 = shape["frames"][0]                             # level, the head at the left edge: gx = px from the head end
    share = f0[4] / f0[2]
    if share < lim["fromHead"] - SV.EPS:
        yield fault("G2", "lower", round(share, 2), lim["fromHead"],
                    f"{shape['id']}: the fist is {share:.2f} of the weapon's length from its head (the lower haft "
                    f"starts at {lim['fromHead']:g}): held at the head", shape["id"])


def second_fist(lim: dict, head: dict, fr: dict, x: float, y: float, a: int, shape: dict) -> Iterator[dict]:
    """G2 `second`: the second fist on the haft, between the grip and the head."""
    o = second(fr)
    if not o:
        return
    ux, uy = _axis(a)
    along, off = (o[0] - x) * ux + (o[1] - y) * uy, abs((o[1] - y) * ux - (o[0] - x) * uy)
    f0 = shape["frames"][0]
    far = f0[4] - head["len"]                           # where the head starts, px ahead of the grip
    back = f0[2] - f0[4] + lim.get("butt", 0)           # F3: how far behind the grip a fist is still on the butt
    if off > lim["offAxis"] + SV.EPS:
        yield fault("G2", "second", round(off, 1), lim["offAxis"], f"the second fist is {off:.1f} px off the haft's axis")
    elif not (lim["out"] - SV.EPS <= along <= far + SV.EPS or ("butt" in lim and lim["out"] - SV.EPS <= -along <= back + SV.EPS)):
        yield fault("G2", "second", round(along, 1), [lim["out"], far],
                    f"the second fist is {along:.1f} px along the haft from the grip (between {lim['out']:g} and the head at {far:g}"
                    + (f", or {lim['out']:g} to {back:g} behind it on the butt)" if "butt" in lim else ")"))


def hand_at_head(lim: dict, fr: dict, x: float, y: float, a: int, shape: dict) -> Iterator[dict]:
    """G2 `hand`: the other fist is not at the head (the module docstring)."""
    o = fr.get("other") or {}
    if "clear" not in lim or second(fr) or not o.get("fist") or o.get("vis") == "hidden":
        return
    ux, uy = _axis(a)
    along, off = (o["fist"][0] - x) * ux + (o["fist"][1] - y) * uy, abs((o["fist"][1] - y) * ux - (o["fist"][0] - x) * uy)
    haft = shape["frames"][0][4]
    if off <= lim["clear"] + SV.EPS and haft - lim["len"] - lim["clear"] / 2 - SV.EPS <= along <= haft + lim["clear"] / 2 + SV.EPS:
        yield fault("G2", "hand", round(off, 1), lim["clear"], f"{shape['id']}: the head lies on the other fist ({off:.1f} px "
                    f"off the axis, {haft - along:.1f} px from the far end): a hand at the head", shape["id"])


def line(lim: dict, fr: dict, a: int) -> Iterator[dict]:
    """G4 `fists`: the two fists' line gives the angle."""
    want = ST.fists_line(fr)                            # the line from the weapon fist to the second fist
    if want is not None and "butt" in lim and SV.dist(a * SV.STEP, want) > 90.0:
        want = (want + 180.0) % 360.0                   # F3: the second fist is behind the grip, on the butt
    if want is not None and SV.dist(a * SV.STEP, want) > lim["line"] + SV.EPS:
        off = SV.dist(a * SV.STEP, want)
        yield fault("G4", "fists", off, lim["line"], f"the haft ({a * SV.STEP:g}) is {off:.1f} degrees off the line "
                                                     f"through the two fists ({want:.1f}), over {lim['line']:g}")


def strike(lim: dict, fr: dict, x: float, y: float, a: int, shape: dict) -> Iterator[dict]:
    """G4 `strike`: at the impact the head is on the enemy's side of the hands, at or below hand height."""
    if fr["name"] not in lim["frames"]:
        return
    ux, uy = _axis(a)
    haft = shape["frames"][0][4]
    ex, ey = x + ux * haft, y + uy * haft                # the weapon's far end
    o = second(fr)
    fists = [p for p in ((fr.get("rec") or {}).get("fist"), o) if p]
    if x - ex < lim["reach"] * haft - SV.EPS or (o and ex > o[0]):
        yield fault("G4", "strike", round(x - ex, 1), round(lim["reach"] * haft, 1),
                    f"the head is {x - ex:.1f} px screen-left of the fist at the impact (at least {lim['reach']:g} of "
                    f"the {haft:g} px haft, and left of both fists)")
    elif fists and ey < min(p[1] for p in fists) - lim["above"] - SV.EPS:
        yield fault("G4", "strike", round(ey, 1), round(min(p[1] for p in fists) - lim["above"], 1),
                    "the head is above hand height at the impact (the blow has not come down)")


def head_shows(lim: dict, shape: dict, fr: dict, g: dict) -> Iterator[dict]:
    """G6 `head`: the far `len` px of the weapon show."""
    head = g["along"] > float(g["along"].max()) - lim["len"]
    shown, total = int((head & ~g["cover"]).sum()), int(head.sum())
    if shown < lim["show"] * total:
        yield fault("G6", "head", shown, round(lim["show"] * total, 1),
                    f"{shape['id']}: {shown} of {total} head px show on `{fr['z']}`", shape["id"])


def frame_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    lim = ctx["limits"]
    yield from GR.in_fist(lim["fist"], fr, x, y)
    yield from second_fist(lim["twoFist"], lim["head"], fr, x, y, a, ctx["shapes"][0])
    yield from GR.wrist(lim["wrist"], fr, a)


def intent_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    lim = ctx["limits"]
    yield from GR.arm(lim["arm"], fr, a)                # none by the group's data; a great sword may name frames
    yield from line(lim["twoFist"], fr, a)
    yield from strike(lim["head"]["strike"], fr, x, y, a, ctx["shapes"][0])


def shape_faults(ctx: dict, fr: dict, x: float, y: float, a: int, shapes: list) -> Iterator[dict]:
    lim = ctx["limits"]
    if not fr.get("plant"):
        yield from GR.ground(ctx, fr, y, a, shapes)
    for s in shapes:
        yield from lower(lim["head"], s)
        yield from hand_at_head(lim["head"], fr, x, y, a, s)
        top = GR.plant_top(ctx, s, x, y, a) if fr.get("plant") else None
        if fr.get("plant") and top is None:
            yield fault("G7", "plant", None, "a foot on the ground line", f"{s['id']} cannot stand on the ground "
                                                                         f"through the fist at {a * SV.STEP:g}", s["id"])
            continue
        g = GB.geometry(s, fr, x, y, a, top)
        yield from GB.visible(lim["visible"], s, fr, g)
        yield from head_shows(lim["head"], s, fr, g)
        yield from GB.depth(lim["depth"], s, fr, {**g, "from": outer(fr, x, y, a)})
