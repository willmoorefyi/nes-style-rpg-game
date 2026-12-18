"""Pass HW P2, repair batch D: the acceptance of the hand-redrawn keys (hero_hw_redraw.yaml `accept:`), on the
approved sheets. Run through `python3 -I assets-src/gen/hero_hw_redraw.py [verify]`; the rules are listed in that
module's docstring.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from gen import hero_hw as H
from gen import hero_hw_redraw as RD
from gen import hero_hw_redraw_bounds as SB
from gen import monster_sheet_cut as C

HERE = Path(__file__).resolve().parent
HAND_R = 1.5     # native px: a grip this near a hand-coloured px is on the fist (hero_weapon_lint's W1 radius)
STUB_RULES = ("clear", "empty", "absent")     # a redrawn key names where its stub was (or `two_fists`: a new pose)
RULES = STUB_RULES + ("two_fists", "angle", "arc")


def _cell(cls: str, key: str, root: Path = HERE) -> tuple[np.ndarray, dict]:
    d = root / "approved" / cls / "hw"
    if not (d / "battle.json").exists():
        raise SB.RedrawError(f"hero_hw_redraw verify: {cls}: no approved sheet at {d}")
    m = json.loads((d / "battle.json").read_text())
    missing = [f for f in ("poses", "layout", "palette", "hand_colours", "grips") if f not in m]
    if missing:
        raise SB.RedrawError(f"hero_hw_redraw verify: {cls}: the approved battle.json has no {missing}")
    if key not in m["poses"]:
        raise SB.RedrawError(f"hero_hw_redraw verify: {cls}/{key}: the redrawn key is not a pose of the approved sheet")
    im = np.asarray(Image.open(d / "battle.png").convert("RGBA"))
    j, cc = m["poses"].index(key), m["layout"][0]
    return im[(j // cc) * H.CELL[1]:(j // cc + 1) * H.CELL[1], (j % cc) * H.CELL[0]:(j % cc + 1) * H.CELL[0]], m


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _rect_ok(r) -> bool:
    return (isinstance(r, list) and len(r) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in r)
            and 0 <= r[0] < r[2] <= H.CELL[0] and 0 <= r[1] < r[3] <= H.CELL[1])


def _rgb_ok(c) -> bool:
    return isinstance(c, list) and len(c) == 3 and all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 255
                                                       for v in c)


def stub_fails(tag: str, job: str, acc: dict, cell: np.ndarray, dark, shift=(0, 0)) -> list[str]:
    """The stub rules (`clear`, `empty`, `absent`) of one key on one cell; a malformed rule is listed, never skipped
    over (the other rules still run). `dark` is the class's outline colour (the palette's darkest)."""
    fails = []
    sx, sy = shift
    mv = lambda r: [r[0] + sx, r[1] + sy, r[2] + sx, r[3] + sy]   # noqa: E731
    dark = np.array(dark, np.uint8)
    op = cell[..., 3] > 0
    for rule in ("clear", "empty"):
        if rule not in acc:
            continue
        rects = acc[rule]
        if not isinstance(rects, list) or not rects:      # `clear:` left empty would silently guard nothing
            fails.append(f"{tag} ({job}): accept.{rule} is not a non-empty list of rects ({rects!r})")
            continue
        for r0 in rects:
            if not _rect_ok(r0):
                fails.append(f"{tag} ({job}): accept.{rule} rect {r0} is not [x0, y0, x1, y1] inside the"
                             f" {H.CELL[0]} x {H.CELL[1]} cell")
                continue
            r = mv(r0)
            if not _rect_ok(r):
                fails.append(f"{tag} ({job}): accept.{rule} rect {r0} shifted by {[sx, sy]} leaves the cell")
                continue
            sub = op[r[1]:r[3], r[0]:r[2]].copy()
            if rule == "clear":
                sub &= ~(cell[r[1]:r[3], r[0]:r[2], :3] == dark).all(-1)
            if sub.any():
                what = "drawn px" if rule == "clear" else "opaque px (outline included)"
                fails.append(f"{tag}: {int(sub.sum())} {what} back in the stub's place {r} ({rule})")
    if "absent" in acc:
        ab = acc["absent"]
        if not (isinstance(ab, dict) and _rect_ok(ab.get("rect")) and _rgb_ok(ab.get("rgb"))):
            fails.append(f"{tag} ({job}): accept.absent needs rect [x0, y0, x1, y1] inside the cell and rgb [r, g, b]"
                         f" (0-255); got {ab!r}")
        else:
            r, c = mv(ab["rect"]), np.array(ab["rgb"], np.uint8)
            if not _rect_ok(r):
                fails.append(f"{tag} ({job}): accept.absent rect {ab['rect']} shifted by {[sx, sy]} leaves the cell")
            else:
                sub = op[r[1]:r[3], r[0]:r[2]] & (cell[r[1]:r[3], r[0]:r[2], :3] == c).all(-1)
                if sub.any():
                    fails.append(f"{tag}: the stub's colour {ab['rgb']} is drawn again inside {r}")
    return fails


def grip_fails(tag: str, job: str, acc: dict, cell: np.ndarray, m: dict, n: str) -> list[str]:
    """The grip rules of one redrawn key: its grip point(s) on the drawn fist (always, whatever else is malformed),
    then `two_fists`, `angle` and `arc`; a malformed rule is listed and the next one still runs."""
    fails = []
    g = m["grips"].get(n)
    if not g:
        return [f"{tag}: a redrawn gripping key has no grip"]
    op = cell[..., 3] > 0
    hand = np.zeros(op.shape, bool)
    for c in m["hand_colours"]:
        hand |= op & (cell[..., :3] == np.array(c, np.uint8)).all(-1)
    ys, xs = np.nonzero(hand)
    pts = [g["at"]] + ([g["second"]] if "second" in g else [])
    for p in pts:
        d = float(np.sqrt((xs + 0.5 - p[0]) ** 2 + (ys + 0.5 - p[1]) ** 2).min()) if len(xs) else 1e9
        if d > HAND_R:
            fails.append(f"{tag}: the grip {p} is {d:.1f} px off the drawn fist")
    if acc.get("two_fists"):
        lab, _k = C.label8(hand)
        ids = []
        for p in pts:
            near = (xs + 0.5 - p[0]) ** 2 + (ys + 0.5 - p[1]) ** 2
            ids.append(int(lab[ys[near.argmin()], xs[near.argmin()]]) if len(xs) else 0)
        if len(pts) != 2 or ids[0] == ids[1]:
            fails.append(f"{tag}: the two-hand grip does not sit on two separate fists ({ids})")
    if acc.get("angle"):
        rng = acc["angle"]
        if not (isinstance(rng, list) and len(rng) == 2 and all(_num(v) for v in rng) and rng[0] <= rng[1]):
            fails.append(f"{tag} ({job}): accept.angle needs [lo, hi] degrees with lo <= hi; got {rng!r}")
        elif not rng[0] <= g["angle"] <= rng[1]:
            fails.append(f"{tag}: angle {g['angle']} outside {rng}")
    if acc.get("arc"):
        arc = acc["arc"]
        if (not isinstance(arc, dict) or not isinstance(arc.get("to"), str) or arc["to"] not in m["grips"]
                or not _num(arc.get("min"))):
            fails.append(f"{tag} ({job}): accept.arc needs `to` (a gripping frame of the sheet) and `min`; got {arc!r}")
        else:
            to = m["grips"][arc["to"]]["angle"]
            turn = (g["angle"] - to) % 360.0     # clockwise on screen: the blade comes down and forward
            if turn < arc["min"]:
                fails.append(f"{tag}: the turn to {arc['to']} is {turn:.1f} deg (min {arc['min']})")
    return fails


def rule_name_fails(tag: str, job: str, acc) -> list[str]:
    if not isinstance(acc, dict):
        return [f"{tag} ({job}): accept is not a mapping of rules ({acc!r})"]
    fails = []
    unknown = sorted(set(acc) - set(RULES))
    if unknown:
        fails.append(f"{tag} ({job}): unknown accept rule(s) {unknown}; known: {list(RULES)}")
    if not any(acc.get(k) for k in STUB_RULES + ("two_fists",)):
        fails.append(f"{tag} ({job}): a redrawn key with no clearance rule (accept: {'/'.join(STUB_RULES)}"
                     " or two_fists): nothing would catch its stub coming back")
    return fails


def verify(root: Path = HERE, shift: dict | None = None) -> list[str]:
    """Each redrawn key's `accept` rules and its grip on the drawn fist, on the approved sheets under `root`
    (default: gen/). `shift` ({"<cls>/<key>": [dx, dy]}) moves a key's rects onto an older sheet whose key sat
    elsewhere in the cell (the evidence run of the rules on the pre-repair sheets); the committed run has none.
    Every rule of every key is evaluated: a malformed rule is a listed failure and never skips the grip / fist
    checks or another rule."""
    fails = []
    for cls, jobs in RD.live_recipe().items():
        for job, spec in jobs.items():
            if not isinstance(spec, dict) or not isinstance(spec.get("keys"), dict):
                fails.append(f"{cls}/{job}: no `keys` mapping in {RD.RECIPE.name}")
                continue
            for key, row in spec["keys"].items():
                n, acc = key.lower(), (row or {}).get("accept") or {}
                tag = f"{cls}/{n}"
                fails += rule_name_fails(tag, job, acc)
                if not isinstance(acc, dict):
                    acc = {}
                try:
                    cell, m = _cell(cls, n, root)
                except SB.RedrawError as e:      # a missing sheet or key is a listed failure, not a traceback
                    fails.append(f"{tag} ({job}): {e}")
                    continue
                fails += stub_fails(tag, job, acc, cell, min(m["palette"], key=sum), tuple((shift or {}).get(tag, (0, 0))))
                fails += grip_fails(tag, job, acc, cell, m, n)
    return fails


def selftest() -> None:
    """Malformed rules are listed with their class / key / job and never raise or skip the other checks: the grip /
    fist check, every other rule and every other key still run (a synthetic 80 x 80 cell; verify on a missing root)."""
    hand = (200, 150, 100)
    cell = np.zeros((H.CELL[1], H.CELL[0], 4), np.uint8)
    cell[40, 40] = (*hand, 255)
    cell[10, 10] = (9, 9, 9, 255)                                          # a drawn stub px
    m = {"grips": {"k": {"at": [5.5, 5.5], "angle": 10.0}, "t": {"angle": 300.0}}, "hand_colours": [list(hand)]}
    dark = (6, 4, 10)
    for acc, want in (({"absent": [0, 0, 5, 5]}, "accept.absent needs rect"),
                      ({"absent": {"rect": [0, 0, 5, 5]}}, "accept.absent needs rect"),
                      ({"absent": {"rect": [0, 0, 5, 5], "rgb": 5}}, "accept.absent needs rect"),
                      ({"absent": {"rect": [0, 0, 5, 5], "rgb": [1, 2]}}, "accept.absent needs rect"),
                      ({"absent": {"rect": [0, 0, 5, 5], "rgb": ["a", 1, 2]}}, "accept.absent needs rect"),
                      ({"absent": {"rect": ["0", 0, 5, 5], "rgb": [1, 2, 3]}}, "accept.absent needs rect"),
                      ({"absent": None}, "accept.absent needs rect"),
                      ({"clear": {"rect": 1}}, "accept.clear is not a non-empty list"),
                      ({"empty": []}, "accept.empty is not a non-empty list"),
                      ({"clear": [["a", 0, 5, 5]]}, "accept.clear rect ['a', 0, 5, 5] is not"),
                      ({"clear": [[70, 70, 90, 90]]}, "inside the 80 x 80 cell")):
        got = stub_fails("t/k", "fixJ", dict(acc, empty=[[8, 8, 12, 12]]) if "empty" not in acc else acc, cell, dark)
        assert any(want in g and g.startswith("t/k (fixJ): ") for g in got), (acc, got)
        if "empty" not in acc:                                             # the next rule still ran
            assert any("opaque px (outline included) back in the stub's place [8, 8, 12, 12]" in g for g in got), got
    for acc, want in (({"angle": [5]}, "accept.angle needs [lo, hi]"), ({"angle": ["a", 9]}, "accept.angle needs"),
                      ({"arc": {"to": ["t"], "min": 1}}, "accept.arc needs"), ({"arc": {"to": "t", "min": "9"}}, "accept.arc"),
                      ({"arc": {"to": "zz", "min": 9}}, "accept.arc needs"), ({"arc": [1]}, "accept.arc needs")):
        got = grip_fails("t/k", "fixJ", dict(acc, two_fists=True), cell, m, "k")
        assert any(want in g for g in got), (acc, got)
        assert any("the grip [5.5, 5.5] is" in g and "off the drawn fist" in g for g in got), got    # always checked
        assert any("two separate fists" in g for g in got), got
    assert grip_fails("t/k", "fixJ", {"angle": [0, 20], "arc": {"to": "t", "min": 60}}, cell, dict(
        m, grips={"k": {"at": [40.5, 40.5], "angle": 10.0}, "t": {"angle": 300.0}}), "k") == []
    assert rule_name_fails("t/k", "fixJ", [1]) == ["t/k (fixJ): accept is not a mapping of rules ([1])"]
    assert any("unknown accept rule(s) ['clearr']" in g for g in rule_name_fails("t/k", "fixJ", {"clearr": [], "empty": [1]}))
    import tempfile
    with tempfile.TemporaryDirectory() as t:                               # no approved sheets: listed per key
        got = verify(Path(t))
        # D-HW42b: no live redraw job is left once every redrawn class is on rod copies; then there is nothing to list
        assert (got or not RD.live_recipe()) and all("no approved sheet at" in g for g in got), got[:3]
    print("hero_hw_redraw_accept selftest: OK")
