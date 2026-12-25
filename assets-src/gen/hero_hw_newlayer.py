"""Pass RA, RA-I-102: a derived hold group's own layer on the shared rod (`weapon-motion.yaml` `sharedRod.<group>.layer`).

A shared-rod class (hero_hw_newgroups.py) has one rod drawing; a group with no drawn copy takes the base rod's fist,
angle and layer on every frame. A long base rod read behind the figure still shows past it; a short weapon in the
same fist can lie wholly under the figure (weapon lint H9). `layer: {reach, show}` gives such a group a layer of its
own: on a frame whose base rod is behind the figure, the group's weapon is drawn in front when less than `show` of
the first `reach` px of its line from the fist (past the FIST_R px the fist covers) lie off the figure. The walk is
one decision (ruling R24: one layer through the walk): when one of its frames goes in front, every walk frame of the
group that is behind follows. Never applied to a row drawn with the group's own rod, a floating or mounted weapon,
or the base group. Baked into the sheet's `bladeHold.groups` by hero_hw_types.sheet_types; the engine reads the rows.

The fist group (a claw; factory task tf-vcd9, 2026-12-24) is not a derived group (it sits on the base grip, with no
rule of its own) but takes a `layer` row all the same. A claw is no line: it is a blade fan about 13 px long and
10 px across that sits on the fist, so its row gives a `width`, and the measure is the share of a band that wide
along the line, from the fist on (but for the FIST_R px the fist covers), that lies off the figure.
"""
from __future__ import annotations

import math

import numpy as np

FIST_R = 4.0            # native px round the grip the fist covers (hero_weapon_visible.FIST_R)
STEP = 360.0 / 32       # degrees of one index of the 32-angle grid
WALK = ("walk", "walk4")   # the animations (`weaponHands.animations`) that hold one layer


def shown(cell: np.ndarray, at, deg: float, reach: float, width: int = 1) -> float:
    """The share of a weapon's line that lies off the figure: 1 px samples from FIST_R to `reach` px from the fist
    at `at` along `deg` (0: at the enemy, screen left; 90: straight up). Off the cell counts as off the figure.
    `width` (odd, px; a claw): a band that wide about the line, sampled from the fist on, less the FIST_R px round it."""
    ux, uy = -math.cos(math.radians(deg)), -math.sin(math.radians(deg))
    h, w = cell.shape[:2]
    side = (int(width) - 1) // 2
    out = tot = 0
    t = 0.5
    while t <= reach:
        for p in range(-side, side + 1):
            if math.hypot(t, p) <= FIST_R:
                continue
            x, y = int(math.floor(at[0] + ux * t - uy * p)), int(math.floor(at[1] + uy * t + ux * p))
            tot += 1
            out += 0 if (0 <= x < w and 0 <= y < h and cell[y, x, 3] > 0) else 1
        t += 1.0
    return out / tot if tot else 1.0


def walk_frames() -> set[str]:
    import yaml
    from gen.hero_hw_rows import DATA
    anims = ((yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("weaponHands") or {}).get("animations") or {}
    return {f for a in WALK for f in anims.get(a) or []}


def unplayed(cls: str, names: list[str], fams) -> set[str]:
    """The frames (keys and bridges, `mv_<id>_k<n>` / `_b<n>`) of the class's attack moves that a weapon of the
    families `fams` never plays (`weapon-motion.yaml` `attackMoves`: a family plays the move that lists it, else the
    class's `fallback`): no weapon of the group is ever drawn on them, so its layer rule leaves their rows alone."""
    import yaml
    from gen.hero_hw_rows import DATA
    row = ((yaml.safe_load((DATA / "weapon-motion.yaml").read_text()) or {}).get("attackMoves") or {}).get(cls) or {}
    moves = row.get("moves") or {}
    played = [m for m, mv in moves.items() if set(mv.get("families") or []) & set(fams)] or [row.get("fallback")]
    return {n for n in names for m in moves if m not in played
            and n.startswith(f"mv_{m}_") and n[len(m) + 4:len(m) + 5] in ("k", "b") and n[len(m) + 5:].isdigit()}


def apply(cls: str, rows: dict[str, dict[str, dict]], frames: dict, grips: dict, layers: dict[str, dict],
          own: set[tuple[str, str]], walk: set[str], log: list[str], skip: dict[str, set[str]] | None = None) -> set[str]:
    """Set `z: front` on the rows of each group of `layers` ({group: {reach, show, width?}}) that the rule brings in front;
    `own`: the (group, frame) rows drawn with the group's own rod (left alone); `skip`: {group: frames no weapon of
    the group is drawn on} (left alone). Returns the frames it changed."""
    changed: set[str] = set()
    for name, lay in layers.items():
        free = [n for n, row in rows.get(name, {}).items()
                if row["z"] == "back" and (name, n) not in own and not grips[n].get("float")
                and n not in (skip or {}).get(name, ())]
        share = {n: shown(frames[n], (rows[name][n]["x"], rows[name][n]["y"]), rows[name][n]["a"] * STEP, float(lay["reach"]),
                          int(lay.get("width", 1))) for n in free}
        hid = [n for n in free if share[n] < float(lay["show"])]
        if any(n in walk for n in hid):
            hid += [n for n in free if n in walk and n not in hid]
        for n in hid:
            rows[name][n]["z"] = "front"
            changed.add(n)
            log.append(f"{cls}/{n}: {name}: the base rod is behind the figure and {share[n]:.0%} of a {lay['reach']} px weapon "
                       f"would show: held front (weapon-motion.yaml sharedRod layer)")
    return changed


def selftest() -> list[str]:
    bad = []
    cell = np.zeros((80, 80, 4), np.uint8)
    cell[20:70, 30:50, 3] = 255                      # a body 20 px wide
    # a fist at the body's right edge, the weapon pointing left across the body: 14 px wholly on it, 30 px half off
    for reach, want in ((14, 0.0), (34, 0.5)):
        got = shown(cell, (48.0, 40.0), 0.0, reach)
        if abs(got - want) > 0.05:
            bad.append(f"shown: a {reach} px line across the body shows {got}, not {want}")
    if shown(cell, (48.0, 40.0), 180.0, 14) != 1.0 or shown(cell, (40.0, 22.0), 90.0, 14) < 0.7:
        bad.append("shown: a line pointing away from the body, or up past its top, is in view")
    if shown(cell, (2.0, 40.0), 0.0, 14) != 1.0:
        bad.append("shown: off the cell is off the figure")
    # a band (a claw): a fist just inside the body's top edge, the claw pointing left along it: the rows above the
    # edge are off the figure (3 of 7), the line alone is wholly on it; pointing up, nearly all of the band is off
    got = shown(cell, (48.0, 20.5), 0.0, 10, 7)
    if shown(cell, (48.0, 20.5), 0.0, 10) != 0.0 or not 0.3 < got < 0.5 or shown(cell, (40.0, 20.5), 90.0, 10, 7) < 0.9:
        bad.append(f"shown: a 7 px band along the body's top edge shows {got}")
    grips = {n: {} for n in ("ready", "walk_a", "walk_b", "cast", "kneel", "mv_x_k1")}
    grips["kneel"] = {"float": True}

    def table() -> dict:
        at = {"ready": (18.0, 0), "walk_a": (48.0, 0), "walk_b": (18.0, 0), "cast": (48.0, 0), "kneel": (48.0, 0), "mv_x_k1": (48.0, 0)}
        row = lambda n: {"x": at[n][0], "y": 40.0, "a": at[n][1], "z": "front" if n == "walk_b" else "back"}   # noqa: E731
        return {g: {n: row(n) for n in grips} for g in ("knife", "sword", "pole")}
    frames = {n: cell for n in grips}
    rows, log = table(), []
    got = apply("t", rows, frames, grips, {"knife": {"reach": 14, "show": 0.15}, "sword": {"reach": 34, "show": 0.15}},
                {("knife", "mv_x_k1")}, {"walk_a", "ready", "walk_b"}, log)
    z = {n: r["z"] for n, r in rows["knife"].items()}
    if z != {"ready": "front", "walk_a": "front", "walk_b": "front", "cast": "front", "kneel": "back", "mv_x_k1": "back"}:
        bad.append(f"apply: a hidden knife goes in front, the walk with it; a floating weapon and a row of its own rod stay ({z})")
    if any(r["z"] != t["z"] for g in ("sword", "pole") for r, t in zip(rows[g].values(), table()[g].values())):
        bad.append("apply: a weapon long enough to show, and a group with no rule, keep the base rod's layer")
    if got != {"ready", "walk_a", "cast"} or len(log) != 3:
        bad.append(f"apply: the changed frames {sorted(got)}, {len(log)} log lines")
    rows = table()
    if apply("t", rows, frames, grips, {"knife": {"reach": 14, "show": 0.15}}, set(), set(), []) != {"walk_a", "cast", "mv_x_k1"}:
        bad.append("apply: without the walk's frames each frame is its own decision")
    rows = table()
    if apply("t", rows, frames, grips, {"knife": {"reach": 14, "show": 0.15}}, set(), set(), [], {"knife": {"mv_x_k1"}}) != {"walk_a", "cast"}:
        bad.append("apply: a frame the group's weapons are never drawn on is left alone")
    names = ["ready", "mv_reap_k1", "mv_reap_b2", "mv_dagger_stab_k1", "mv_invoke_k2", "mv_plunge_k1"]
    if unplayed("necromancer", names, ["claw"]) != {"mv_reap_k1", "mv_reap_b2", "mv_invoke_k2"} or unplayed("dragoon", names, ["claw"]) \
            or unplayed("necromancer", names, ["scythe"]) != {"mv_dagger_stab_k1", "mv_invoke_k2"}:
        bad.append(f"unplayed: a claw plays the necromancer's fallback (the dagger stab) and the dragoon's plunge only ({unplayed('necromancer', names, ['claw'])})")
    return bad
