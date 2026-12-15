"""Pass HW-S (sword hold, WP3; design 2026-12-13 section 3): the hold solver's pure core. No file, no pixel.

Angles are the blade convention of docs/HERO_WEAPON_PLAN.md: 0 = screen-left, 90 = up, 180 = right, 270 = down, so a
growing angle turns clockwise on screen. A hold angle is an index a in 0..31 (STEP = 11.25 degrees, the weapon
atlas's pre-rotated frames), a = round(angle / 11.25) mod 32.

  index(angle), dist(a, b), signed(a, b), inside(angle, lo, hi), turn(a, b, u), arc(a, b, widen)   angle helpers
  shortest(order, cands, terms)        the shortest path through the layered graph of one animation
  solve_sequence(order, frames, terms) the keep rule's pins, unpin-and-report on an infeasible sequence, the soft pass

`shortest` is a dynamic programme over the animation's distinct frames in playback order. A layer is a frame, a node
a candidate of it, and an edge's weight the cost terms that become complete at that frame. A term may read frames that
are not adjacent (a kneel plays kneel_in2 on both sides of kneel / kneel_b; a bridge's window reads the keys on both
sides of it), so a node carries the candidates of every earlier frame a later term still reads (the frontier).
The other modules: hero_hw_solve_intent (the intent table), hero_hw_solve_limits (H1, H2, H4, H5, H6 on pixels),
hero_hw_solve_class (one class), hero_hw_solve_inputs (the files), hero_hw_blade_hold (the tool).
"""
from __future__ import annotations

import math
from typing import Callable

ANGLES = 32
STEP = 360 / ANGLES
EPS = 1e-6
SOFT = 1000.0          # the soft pass: the cost of one broken sequence limit (larger than any real path)

Term = tuple[tuple[str, ...], Callable[..., "float | None"], str]   # (frames read, cost or None = forbidden, label)


def index(angle: float) -> int:
    """The hold index of an angle: Math.round (half up) of angle / 11.25, mod 32 (gripPlacement.ts angleIndex)."""
    return math.floor(angle / STEP + 0.5) % ANGLES


def signed(a: float, b: float) -> float:
    """The shorter turn from angle a to angle b in degrees, in (-180, 180]; positive = clockwise on screen."""
    d = (b - a) % 360.0
    return d - 360.0 if d > 180.0 + EPS else d


def dist(a: float, b: float) -> float:
    """The angular distance of two angles in degrees, 0..180."""
    return abs(signed(a, b))


def inside(angle: float, lo: float, hi: float) -> bool:
    """Is `angle` in the window read from `lo` clockwise (growing angles, through 360 = 0) to `hi`? Both ends are in.
    (303.75, 90) holds 0 and 45, not 180; (lo, lo) is the one angle (no window spans the whole circle: `arc`)."""
    return (angle - lo) % 360.0 <= (hi - lo) % 360.0 + EPS or (angle - lo) % 360.0 >= 360.0 - EPS


def turn(a: float, b: float, u: float) -> float:
    """Angle a turned the fraction u of the shorter way toward angle b."""
    return (a + u * signed(a, b)) % 360.0


def arc(a: float, b: float, widen: float = 0.0) -> tuple[float, float] | None:
    """The window (lo, hi) of the shorter arc between angles a and b, widened at both ends; None = every angle (the
    widened arc closes the circle). Opposite angles (180 apart) take the clockwise half from a."""
    d = signed(a, b)
    lo, hi = (a, b) if d >= 0 else (b, a)
    if abs(d) + 2 * widen >= 360.0 - EPS:
        return None
    return (lo - widen) % 360.0, (hi + widen) % 360.0


def shortest(order: list[str], cands: dict[str, list[dict]], terms: list[Term]) -> tuple[float, dict[str, dict]] | None:
    """(cost, {frame: candidate}) of the cheapest choice of one candidate a frame, or None when every choice breaks a
    term. Candidates carry their own static cost in `cost`. Ties keep the first found: the earlier candidate of the
    earlier frame, so the result does not depend on dict or hash order."""
    pos = {n: i for i, n in enumerate(order)}
    last = [max(pos[n] for n in t[0]) for t in terms]           # the layer where a term has all its frames
    states: dict[tuple, tuple[float, dict[str, dict]]] = {(): (0.0, {})}
    for i, n in enumerate(order):
        mine = [t for t, at in zip(terms, last) if at == i]
        # the frontier after this layer: every frame so far that a later term still reads
        live = [m for m in order[:i + 1] if any(m in t[0] and at > i for t, at in zip(terms, last))]
        nxt: dict[tuple, tuple[float, dict[str, dict]]] = {}
        for cost, chosen in states.values():
            for c in cands[n]:
                pick = {**chosen, n: c}
                total = cost + c.get("cost", 0.0)
                for names, fn, _label in mine:
                    v = fn(*(pick[m] for m in names))
                    if v is None:
                        break
                    total += v
                else:
                    key = tuple(id(pick[m]) for m in live)
                    if key not in nxt or total < nxt[key][0] - EPS:
                        nxt[key] = (total, pick)
        if not nxt:
            return None
        states = nxt
    return min(states.values(), key=lambda s: s[0])


def broken(terms: list[Term], pick: dict[str, dict]) -> list[Term]:
    """The terms a choice breaks."""
    return [t for t in terms if t[1](*(pick[m] for m in t[0])) is None]


def _soft(terms: list[Term]) -> list[Term]:
    def wrap(fn):
        def cost(*cs):
            v = fn(*cs)
            return SOFT if v is None else v
        return cost
    return [(names, wrap(fn), label) for names, fn, label in terms]


def solve_sequence(order: list[str], frames: dict[str, dict], terms: list[Term]) -> dict:
    """One animation. `frames[name]` = {pins: [candidates], free: [candidates], fixed: bool, far: float}:
    `pins` are the kept placements (empty: the frame is solved): the keep rule's (today's placement, then today's
    angle at another point of the fist), a lock row, a frame already solved in another animation, or today's
    placement of a frame with no feasible candidate; `free` every candidate that meets the frame's own hard limits;
    `fixed` pins that are never released (lock, solved elsewhere, no candidate); `far` the kept angle's distance from
    its preferred angle. Returns {pick: {frame: candidate}, unpinned: [(frame, reason)], conflicts: [(frames, label)]}.

    The pass: every pinned frame chooses among its pins; the rest are solved by `shortest`. When the pins make the
    sequence infeasible one frame is released and the pass repeats: first a frame of a term that pinned frames
    alone break (a bridge's own window: the bridge; two neighbours: the one further from its preferred angle), else
    the releasable frame furthest from its preferred angle (ties: the later frame). With no frame left to release
    the soft pass returns the choice that breaks the fewest sequence limits and names them in `conflicts`."""
    pinned = {n for n in order if frames[n].get("pins")}
    unpinned: list[tuple[str, str]] = []

    def cands() -> dict[str, list[dict]]:
        return {n: frames[n]["pins"] if n in pinned else frames[n]["free"] for n in order}

    def releasable(n: str) -> bool:
        return n in pinned and not frames[n].get("fixed") and bool(frames[n]["free"])

    def furthest(names) -> str | None:
        ok = [n for n in names if releasable(n)]
        return max(ok, key=lambda n: (frames[n].get("far", 0.0), order.index(n))) if ok else None

    while True:
        got = shortest(order, cands(), terms)
        if got is not None:
            return {"pick": got[1], "unpinned": unpinned, "conflicts": []}
        drop, why = None, ""
        for term in terms:                                   # a term no choice of its pinned frames' pins meets
            names, _fn, label = term
            if all(m in pinned for m in names) and shortest(list(names), {m: frames[m]["pins"] for m in names}, [term]) is None:
                # a frame's own (relative) window names the frame first: it is the one that left its window
                drop = names[0] if label.startswith("window") and releasable(names[0]) else furthest(names)
                why = label
                if drop:
                    break
        if drop is None:
            drop, why = furthest(order), "the sequence has no path through the kept frames"
        if drop is None:
            break
        pinned.discard(drop)
        unpinned.append((drop, why))
    got = shortest(order, cands(), _soft(terms))
    if got is None:                                          # a frame with no candidate at all: the caller's error
        raise ValueError(f"no candidate for {[n for n, c in cands().items() if not c]}")
    return {"pick": got[1], "unpinned": unpinned, "conflicts": [(t[0], t[2]) for t in broken(terms, got[1])]}
