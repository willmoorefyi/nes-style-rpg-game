"""Pass MSR K6 (docs/MONSTER_REGEN_PLAN.md): EF-D's idle orbit (monster_orbit) on a drawn rig. A drawn rig has no
joints or parts, so two things monster_orbit takes from a jointed rig come from the rig file and the drawn idle_b:

  orbit:
    ...                             # as monster_orbit (steps, centre, rx, ry, parts)
    behind_box: [x0, y0, x1, y1]    # in this box (inclusive), each row's span of the clean idle's opaque pixels is
                                    # what an orb on the far half passes behind (a jointed rig names parts:
                                    # `behind: [head]`)

The breath row is the drawn idle_b's (monster_drawn's drop: kneel_bridge.breath at BREATH_AT), its dy 1; an idle_b
left as an alias of the idle (dy 0) gets no idle_b_o frames. The checks are monster_orbit's frame and sequence checks.
"""
from __future__ import annotations

import numpy as np

from gen import monster_orbit as MO


class _Stub:
    """The one rig attribute monster_orbit.frames reads: the idle breath row."""
    breath = "breath"

    def __init__(self, cut: int):
        self.keyframes = {"idle": {"breath": (0.0, float(cut))}}


def breath_cut(idle: np.ndarray, at: float) -> int:
    """kneel_bridge.breath's row: the rows above it move 1 px down."""
    rows = np.nonzero((idle[..., 3] > 0).any(1))[0]
    t, b = int(rows[0]), int(rows[-1])
    return b - int((b - t + 1) * at)


def frames(sid: str, cfg: dict, idle: np.ndarray, out: dict) -> dict[str, dict]:
    """The orbit frames of a drawn rig with `orbit`, else {}."""
    from gen import monster_drawn as MD
    o = (cfg or {}).get("orbit")
    if not o:
        return {}
    box = o.get("behind_box")
    if not box or len(box) != 4:
        raise ValueError(f"rig {sid}: a drawn rig's orbit needs behind_box [x0, y0, x1, y1]")
    x0, y0, x1, y1 = (int(v) for v in box)

    def behind_of(base: np.ndarray) -> np.ndarray:
        # row-convex: each row's span between its first and last opaque px in the box, so an orb never shows
        # through the gaps between the flame's tongues as loose specks
        m = np.zeros(base.shape[:2], bool)
        solid = base[..., 3] > 0
        for y in range(y0, y1 + 1):
            xs = np.nonzero(solid[y, x0:x1 + 1])[0]
            if len(xs):
                m[y, x0 + xs[0]:x0 + xs[-1] + 1] = True
        return m
    b = out.get("idle_b")
    drop = b is not None and b.get("drawn") == "drop"
    return MO.frames(sid, cfg, _Stub(breath_cut(idle, MD.BREATH_AT)), idle, b["img"] if drop else None,
                     1 if drop else 0, behind_of)


def checks(gen: dict[str, dict], cfg: dict, allowed: set) -> dict[str, list[str]]:
    """monster_orbit's frame checks per orbit frame and its sequence:orbit."""
    if not (cfg or {}).get("orbit"):
        return {}
    rep = {n: MO.frame_checks(n, f, f["source"], allowed) for n, f in gen.items() if f.get("orbit")}
    rep.update(MO.sequence_checks(gen, cfg))
    return rep
