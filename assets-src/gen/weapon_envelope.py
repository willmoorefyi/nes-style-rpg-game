"""Pass HW, D-HW46: a weapon drawn on its own shape must fit the envelope of the shape it replaced.

A `gen/weapons.yaml` row with `envelope: <shape>` is measured on its built frame 0 (the weapon level, blade left)
against frame 0 of that reference shape, so no hold, plant or mid-grip data has to change:
  length within LENGTH px; the grip's distance from the butt end within BUTT px; height at most HEIGHT px more;
  within NEAR px of the grip the shape reaches at most NEAR_EXTRA px further above / below the grip row (the fist
  still covers the handle).
`python3 -I assets-src/gen/weapon_cut.py check` runs it; `selftest()` is part of weapon_cut's.
"""
from __future__ import annotations

import numpy as np

LENGTH, BUTT, HEIGHT, NEAR, NEAR_EXTRA = 2, 2, 3, 6, 2   # BUTT 2: a drawn pommel adds up to 2 px behind the fist (the w5 pilot)


def _near(img: np.ndarray, grip: tuple[float, float]) -> tuple[float, float]:
    """(px above the grip row, px below it) that the shape reaches within NEAR px of the grip column."""
    gx, gy = grip
    x0, x1 = max(0, int(round(gx)) - NEAR), int(round(gx)) + NEAR + 1
    ys = np.nonzero((img[:, x0:x1, 3] > 0).any(1))[0]
    return (gy - ys.min(), ys.max() + 1 - gy) if len(ys) else (0.0, 0.0)


def fit(name: str, frame: tuple, ref_name: str, ref: tuple) -> list[str]:
    (a, g), (r, rg) = frame, ref
    fails = []
    (h, w), (rh, rw) = a.shape[:2], r.shape[:2]
    if abs(w - rw) > LENGTH:
        fails.append(f"{name}: {w} px long, {ref_name} is {rw} (+-{LENGTH})")
    if abs((w - g[0]) - (rw - rg[0])) > BUTT:
        fails.append(f"{name}: grip {w - g[0]:.1f} px from the butt, {ref_name} {rw - rg[0]:.1f} (+-{BUTT})")
    if h > rh + HEIGHT:
        fails.append(f"{name}: {h} px high, {ref_name} is {rh} (+{HEIGHT} at most)")
    (up, dn), (rup, rdn) = _near(a, g), _near(r, rg)
    if up > rup + NEAR_EXTRA or dn > rdn + NEAR_EXTRA:
        fails.append(f"{name}: reaches {up:.0f} up / {dn:.0f} down at the grip, {ref_name} {rup:.0f} / {rdn:.0f} "
                     f"(+{NEAR_EXTRA} at most)")
    return fails


def check(weapons: dict, built: dict, level) -> list[str]:
    """weapons: the yaml rows; built: build_frames()'s dict; level(shape name) -> its (img, grip) at angle 0."""
    fails = []
    for wid, row in sorted(weapons.items()):
        if row.get("envelope") and wid in built:
            if built[wid]["standIn"]:
                fails.append(f"{wid}: envelope set but its shape {row['shape']} is not drawn")
                continue
            fails += fit(wid, built[wid]["frames"][0], row["envelope"], level(row["envelope"]))
    return fails


def selftest() -> list[str]:
    def sword(length=34, height=7, grip=29.0, guard=0):
        a = np.zeros((height + 2 * guard, length, 4), np.uint8)
        a[guard:guard + height, :] = (200, 200, 210, 255)
        if guard:
            a[:, int(grip) - 2] = (200, 170, 60, 255)
        return a, (grip, guard + height / 2)
    ref = sword()
    fails = []
    if fit("same", sword(), "ref", ref) or fit("guarded", sword(35, 7, 30.0, 1), "ref", ref):
        fails.append("envelope: a shape inside the envelope failed")
    for label, bad in (("too long", sword(51)), ("an axe cut at 1.5x", sword(51, 11, 43.5)),
                       ("grip moved", sword(34, 7, 24.0)), ("too high", sword(34, 13)),
                       ("guard too tall at the grip", sword(34, 7, 29.0, 3))):
        if not fit(label, bad, "ref", ref):
            fails.append(f"envelope: {label} passed")
    return fails
