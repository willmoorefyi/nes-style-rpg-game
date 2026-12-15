"""Pass HW-S (sword hold, WP4): the pixel rules of one placement, G6 (visible) and G15 (depth). Shared by the hold
solver (H5, H6) and the gates through hero_hw_gates_rules, which lists every rule and describes `fr` and a shape.

`geometry(shape, fr, x, y, a)` puts the shape's frame `a` on the cell as the game draws it (top-left = Math.round of
the grip point less the frame's own grip) and gives, per weapon px: its cell px, `along` (px from the grip point along
the blade's direction, positive toward the tip), `perp` (px across it), its distance from the grip, and
  over   the px lies under `fr.fmask` (the fist's hand px; on a `front` hold the px drawn over the weapon)
  cover  the px is hidden: under the body's opaque px on `back`, under `fmask` on `front`
A SLICE is the weapon px whose `along` has the same whole part (a 1 px step along the blade); a slice SHOWS when at
least half of its px are not covered.

G6 visible (amendment 3), `measure_visible`, limits `visible`:
  blade   blade px = weapon px over `hilt` px from the grip on the blade side. At least max(`minPx`, `share` of them)
          are not covered.
  run     (WP3) over the blade's slices, the longest unbroken stretch of slices that show is at least `run` of the
          slices: the blade shows in one piece, not as px between the legs.
  handle  at least `hiltCovered` handle px (weapon px within `hilt` px of the grip) lie under the fist's hand px.
          Not checked on a hidden hand (no fist is drawn).
  guard   REPORT-ONLY (ruling R2, 2026-12-13): the fault carries `report: True`; the gates list it without failing
          and the solver does not refuse a candidate for it. It failed correct holds of shapes whose guard lies under
          the fist (sabre 27 of 81, short sword 37 of 52) and made 81 provisional rows infeasible.
          On `front` only: at least `guardShow` of the guard's px are not covered. The guard (the cross-piece) is
          derived from the weapon: on the shape's level frame (index 0), over the slices 0 .. `guardAhead` - 1 (the
          first `guardAhead` px ahead of the grip), take each slice's cross extent (its lowest less its highest px
          row); the guard's slices are those of the largest extent (`guard_slices`), and on a placed frame the guard
          is every px of those slices. This replaces the design's "at most 70 % of the hilt covered", which real
          fist boxes cannot meet (WP3). A shape with no cross-piece still has a widest section (the sabre's is its
          knuckle bow, on the handle itself, slices 0-2).

G15 depth (amendment 2), `measure_depth`, limits `depth`: "the sword starts at the hand". Walk the slices 0, 1, 2 ...
(every weapon px ahead of the grip point: handle, guard and blade), skipping a whole number with no px:
  start   `first` = the number of the first slice that shows. It is at most `start`: the blade comes out of the fist,
          not out from behind the body further on. Not checked on a hidden hand (its hilt is behind the body by
          design, H7). A weapon with no slice that shows fails.
  gap     after `first`, a stretch of more than `gap` slices in a row that do not show, followed by a slice that
          shows, fails (`value` = the longest such stretch): a blade that goes behind a leg, the torso or the other
          arm and comes out the other side. A blade whose far end stays hidden is G6's to judge, not this rule's.
  extra   on `front` the cover is `fmask` (so an `over_extra` region across the blade fails `gap` as a leg does on
          `back`), and ahead of the grip only the fist's own mask may cover the weapon: no weapon px with
          `along` > 0 under `fr.xmask` (the `over_extra` px that are not the fist's).
Ruling R17 (fix round 1b), a `two_hand` row (`fr.two_hand`: two fists stacked on the hilt, the second fist an
`over_extra` rect; `two_hand` states what such a row needs): the second fist may cover the weapon, so `extra` is not
judged, and the walk starts past it: `start` and `gap` count from the slice after the last one with a px under
`xmask` (`from`): the blade must be visible from the outer fist outward.
HW-F: a handling model may set the walk's first slice itself (`g.from`: hero_hw_gates_haft puts it past the second
fist of a two-fist frame on either layer; on `back` both fists are body px over the haft).
"""
from __future__ import annotations

import math
from typing import Iterator

import numpy as np

from gen import hero_hw_solve as SV

CELL = 80


def fault(gate: str, clause: str, value, limit, why: str, shape: str | None = None) -> dict:
    """One fault of a placement (hero_hw_gates_rules describes the fields). A fault with `report: True` is a
    measurement to list, not a limit (G6's guard clause, ruling R2)."""
    return {"gate": gate, "shape": shape, "clause": clause, "value": value, "limit": limit, "why": why}


def _under(mask: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """mask at the cell px (px, py); False outside the cell."""
    ok = (px >= 0) & (px < CELL) & (py >= 0) & (py < CELL)
    out = np.zeros(px.shape, bool)
    out[ok] = mask[py[ok], px[ok]]
    return out


def geometry(shape: dict, fr: dict, x: float, y: float, a: int, top: tuple[int, int] | None = None) -> dict:
    """HW-F: `top`: the frame's top-left where the weapon is not drawn with its own grip point on (x, y) (a planted
    hold, hero_hw_gates_rules.plant_top: slid along its axis through the point); `along` is still from (x, y)."""
    th = math.radians(a * SV.STEP)
    ux, uy = -math.cos(th), -math.sin(th)                       # the blade's direction on screen (y down)
    f = shape["frames"][a]
    rows, cols = shape["px"][a]
    px, py = math.floor(x - f[4] + 0.5) + cols, math.floor(y - f[5] + 0.5) + rows     # Math.round: half up
    if top is not None:
        px, py = top[0] + cols, top[1] + rows
    dx, dy = px + 0.5 - x, py + 0.5 - y
    over = _under(fr["fmask"], px, py)
    g = {"px": px, "py": py, "along": dx * ux + dy * uy, "perp": dy * ux - dx * uy, "d2": dx * dx + dy * dy,
         "over": over, "cover": over if fr["z"] == "front" else _under(fr["alpha"], px, py)}
    if fr["z"] == "front" and fr.get("xmask") is not None:
        g["extra"] = _under(fr["xmask"], px, py)
    return g


def _shows(k: np.ndarray, cover: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(the slice numbers present, ascending; whether each shows) of weapon px with slice numbers k >= 0."""
    count = np.bincount(k)
    seen = np.bincount(k[~cover], minlength=len(count)) * 2 >= count
    idx = np.nonzero(count)[0]
    return idx, seen[idx]


def guard_slices(lim: dict, shape: dict) -> list[int]:
    """The slices of the shape's guard, read once on its level frame (index 0, the art as drawn: a rotated frame's
    extents wobble by a px): of the slices 0 .. `guardAhead` - 1 from the frame's own grip, those whose cross extent
    is the largest."""
    if "_guard" not in shape:
        f = shape["frames"][0]
        rows, cols = shape["px"][0]
        k = np.floor(f[4] - (cols + 0.5)).astype(int)           # frame 0 points screen-left: along = gx - x
        ext = {s: int(rows[k == s].max() - rows[k == s].min()) for s in range(int(lim["guardAhead"])) if (k == s).any()}
        shape["_guard"] = [s for s, e in ext.items() if e == max(ext.values())]
    return shape["_guard"]


def guard_of(lim: dict, shape: dict, g: dict) -> np.ndarray:
    """The guard's px (a bool per weapon px of the placed frame): the px of the guard's slices."""
    return np.isin(np.floor(g["along"]).astype(int), guard_slices(lim, shape))


def measure_visible(lim: dict, shape: dict, fr: dict, g: dict) -> dict:
    """{shown, total: blade px; run, slices: the longest stretch that shows and the blade's slices; held: handle px
    under the fist; guard, guard_shown: on `front`}."""
    blade = (g["d2"] > lim["hilt"] ** 2) & (g["along"] > 0)
    out = {"shown": int((blade & ~g["cover"]).sum()), "total": int(blade.sum()), "run": 0, "slices": 0,
           "held": int(((g["d2"] <= lim["hilt"] ** 2) & g["over"]).sum())}
    if out["total"]:
        # `run` (stricter than the design's G6): the blade must show in one piece, not as px between the legs or past
        # a scarf. Per 1 px slice across the blade (it shows when half its px do), the longest unbroken stretch that
        # shows.
        idx, seen = _shows(g["along"][blade].astype(int), g["cover"][blade])
        cur = 0
        for s in seen:
            cur = cur + 1 if s else 0
            out["run"] = max(out["run"], cur)
        out["slices"] = len(idx)
    if fr["z"] == "front":
        guard = guard_of(lim, shape, g)
        out.update(guard=int(guard.sum()), guard_shown=int((guard & ~g["cover"]).sum()))
    return out


def visible(lim: dict, shape: dict, fr: dict, g: dict) -> Iterator[dict]:
    """G6 (H5) of one shape."""
    m, sid, z = measure_visible(lim, shape, fr, g), shape["id"], fr["z"]
    need = max(lim["minPx"], lim["share"] * m["total"])
    if m["shown"] < need:
        yield fault("G6", "blade", m["shown"], round(need, 1), f"{sid}: {m['shown']} of {m['total']} blade px show on `{z}`", sid)
    elif m["run"] < lim["run"] * m["slices"]:
        yield fault("G6", "run", m["run"], round(lim["run"] * m["slices"], 1),
                    f"{sid}: the longest stretch of blade that shows on `{z}` is {m['run']} of {m['slices']} px", sid)
    if fr["hidden"]:
        return                                                  # no fist is drawn: nothing to cover the handle with
    if m["held"] < lim["hiltCovered"]:
        yield fault("G6", "handle", m["held"], lim["hiltCovered"],
                    f"{sid}: {m['held']} handle px under the fist (needs {lim['hiltCovered']})", sid)
    if z == "front" and m["guard_shown"] < lim["guardShow"] * m["guard"]:
        # ruling R2: measured and listed, never a failure (`report`): the handle and blade clauses above stay hard
        yield {**fault("G6", "guard", m["guard_shown"], round(lim["guardShow"] * m["guard"], 1),
                       f"{sid}: {m['guard_shown']} of {m['guard']} guard px show in front of the fist", sid),
               "report": True}


def measure_depth(fr: dict, g: dict) -> dict:
    """{first: the first slice ahead of the grip that shows (None: none does), gap: the longest stretch of slices
    that do not show between two that do, slices: the slices ahead of the grip, extra: weapon px ahead of the grip
    under `xmask`, from: the slice the walk starts at (0; R17: the slice past the second fist of a two-hand row)}."""
    ahead = g["along"] >= 0
    k = np.floor(g["along"][ahead]).astype(int)
    idx, seen = _shows(k, g["cover"][ahead])
    two = bool(fr.get("two_hand")) and "extra" in g
    base = int(g.get("from", 0))                                # HW-F: a model's own start (a haft's outer fist)
    if two:                                                     # R17: the far edge of the second fist
        under = k[g["extra"][ahead]]
        base = max(base, int(under.max()) + 1) if len(under) else base
    first, gap, cur = None, 0, 0
    for i, s in zip(idx, seen):
        if i < base:
            continue                                            # under the two fists: the second fist's to cover
        if s:
            first = int(i) if first is None else first
            gap, cur = max(gap, cur), 0
        elif first is not None:
            cur += 1                                            # counted only once a slice shows after it
    extra = int((g["extra"] & (g["along"] > 0)).sum()) if "extra" in g and not two else 0
    return {"first": first, "gap": gap, "slices": len(idx), "extra": extra, "from": base}


def depth(lim: dict, shape: dict, fr: dict, g: dict) -> Iterator[dict]:
    """G15 (H6) of one shape."""
    m, sid, z = measure_depth(fr, g), shape["id"], fr["z"]
    if m["first"] is None:
        yield fault("G15", "start", None, lim["start"], f"{sid}: no part of the weapon ahead of the grip shows on `{z}`", sid)
        return
    out = m["first"] - m["from"]
    if not fr["hidden"] and out > lim["start"]:
        where = f"the second fist's far edge ({m['from']} px out)" if m["from"] else "the grip"
        yield fault("G15", "start", out, lim["start"],
                    f"{sid}: the blade first shows {out} px from {where} on `{z}` (at most {lim['start']})", sid)
    if m["gap"] > lim["gap"]:
        yield fault("G15", "gap", m["gap"], lim["gap"],
                    f"{sid}: the blade is hidden for {m['gap']} px on `{z}` and shows again past it (at most {lim['gap']})", sid)
    if m["extra"]:
        yield fault("G15", "extra", m["extra"], 0, f"{sid}: {m['extra']} px ahead of the grip are under an `over_extra` region", sid)


def two_hand(fr: dict, row: dict) -> Iterator[tuple]:
    """Ruling R17: what a row that says `two_hand` needs, as (clause, value, limit, why) of gate G8. It is a hand-set
    `lock` row with a `why`; the record's two fists (`fr.rec`, `fr.other`: their boxes, inclusive px) touch or
    overlap; and an `over_extra` rect lies on the second fist (inside its box grown 1 px).
    HW-F: on a frame of the group's `twoFist` frames whose second fist is on the weapon (`fr.two_fist`) the solver
    writes the row itself (a haft runs through both fists on every heavy key): no hand-set lock, no touching boxes."""
    solver = bool(fr.get("two_fist"))                   # HW-F: its fists need not touch either (hero_hw_gates_haft
    if not solver and (not (row.get("lock") and row.get("why")) or row.get("by")):     # holds the second to the haft)
        yield "two_hand", None, "a hand-set `lock` row with a `why`", "a `two_hand` row that is not a hand-set lock with a `why`"
    a, b = (fr.get("rec") or {}).get("box"), (fr.get("other") or {}).get("box")
    if not (a and b and (solver or (a[0] <= b[2] + 1 and b[0] <= a[2] + 1 and a[1] <= b[3] + 1 and b[1] <= a[3] + 1))):
        yield "two_hand", [a, b], "boxes that touch or overlap", "a `two_hand` row whose two recorded fists do not touch"
        return
    rects = [e["rect"] for e in fr.get("extra") or []]
    if not any(r[0] >= b[0] - 1 and r[1] >= b[1] - 1 and r[2] <= b[2] + 1 and r[3] <= b[3] + 1 for r in rects):
        yield "two_hand", rects, b, f"a `two_hand` row with no `over_extra` rect on the second fist (its box {b} grown 1 px)"
