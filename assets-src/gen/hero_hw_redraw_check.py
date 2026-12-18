"""Pass HW P2, repair batch D (docs/HERO_WEAPON_PLAN.md D-HW33): `check` and the selftest of the hand redraws
(gen/hero_hw_redraw.py, which runs both: `python3 -I assets-src/gen/hero_hw_redraw.py [check]`). Split out of that
module in the batch D hardening so it stays near its size; the code is unchanged but for the orphan, missing-file,
version and slot-bound additions.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from gen import hero_hw as H
from gen import hero_hw_redraw_bounds as SB
from gen.hero_hw_redraw import live_recipe as RDL
from gen.hero_hw_redraw import (BG, CYAN, HERE, RECIPE, TOOL, YELLOW, _marker, _recorded, apply_ops, build, recipe,
                                versions)


def check() -> list[str]:
    """Every recipe job rebuilds px for px into its recorded render, with the recorded layout and tool; no recorded
    hand-redraw render lacks its recipe job (an orphan), and no recipe job lacks its recorded render."""
    fails, rec, cache = [], H.recipes(), {}
    rcp = RDL()
    for cls, r in sorted(rec.items()):
        for x in r.get("renders", []):
            if x.get("tool") == TOOL and x["job"] not in (rcp.get(cls) or {}):
                fails.append(f"{cls}/{x['job']}: an orphan hand-redraw render ({x['file']}) with no job in {RECIPE.name}")
    for cls, jobs in rcp.items():
        for job in jobs:
            r = next((x for x in rec.get(cls, {}).get("renders", []) if x["job"] == job), None)
            if r is None:
                fails.append(f"{cls}/{job}: not recorded in hero_hw.yaml")
                continue
            if not (HERE / r["file"]).exists():
                fails.append(f"{cls}/{job}: the recorded render {r['file']} is missing")
                continue
            try:
                canvas, lay = build(cls, job, cache)
            except SB.RedrawError as e:
                fails.append(f"{cls}/{job}: {e}")
                continue
            have = np.asarray(Image.open(HERE / r["file"]).convert("RGB"))
            if hashlib.sha256((HERE / r["file"]).read_bytes()).hexdigest() != r["sha256"]:
                fails.append(f"{cls}/{job}: the render's sha256 does not match the recipe")
            if canvas.shape != have.shape:
                fails.append(f"{cls}/{job}: the rebuild is {canvas.shape}, the render {have.shape} ({versions()})")
            elif not np.array_equal(canvas, have):
                n = int((canvas != have).any(-1).sum())
                fails.append(f"{cls}/{job}: the render does not rebuild px for px ({n} px differ; {versions()}:"
                             " a Pillow upgrade can move polygon px)")
            if {k: r["layout"][k] for k in lay} != json.loads(json.dumps(lay)) or r.get("tool") != TOOL:
                fails.append(f"{cls}/{job}: the recorded layout or tool differs from the recipe's")
    return fails


def selftest() -> None:
    c = np.zeros((40, 40, 3), np.uint8)
    c[:] = BG
    c[10:30, 10:20] = (200, 100, 50)
    base = c.copy()
    apply_ops(c, base, [{"erase_rect": [10, 25, 20, 30]}, {"paint_rect": [12, 12, 14, 14], "rgb": [1, 2, 3]},
                        {"recolor": [10, 10, 20, 20], "src": [[200, 100, 50]], "rgb": [9, 9, 9]},
                        {"copy": [10, 20, 20, 25], "to": [25, 0]}], 0, 0)
    assert (c[25:30, 10:20] == BG).all() and (c[12, 12] == (1, 2, 3)).all() and (c[15, 15] == 9).all()
    assert (c[0:5, 25:35] == (200, 100, 50)).all() and (c[6, 25] == BG).all()
    m = np.zeros((40, 40, 3), np.uint8)
    m[:] = BG
    m[18:22, 18:22] = (10, 10, 10)            # a fist the rod passes behind
    _marker(m, {"at": [20, 20], "angle": 0, "len": 10, "width": 2}, 0, 0)
    assert (m[19, 12] == YELLOW).all() and (m[19, 27] == CYAN).all() and (m[19, 20] == 10).all()
    shifted = np.zeros((40, 40, 3), np.uint8)
    shifted[:] = BG
    apply_ops(shifted, shifted.copy(), [{"paint": [[0, 0], [4, 0], [4, 4], [0, 4]], "rgb": [5, 5, 5]}], 10, 20)
    assert (shifted[22, 12] == 5).all() and (shifted[2, 2] == BG).all()
    # slot bounds: an op that would write past its key's slot is refused before any px is written
    guard = np.zeros((40, 40, 3), np.uint8)
    guard[:] = BG
    try:
        apply_ops(guard, guard.copy(), [{"paint_rect": [0, 0, 25, 5], "rgb": [5, 5, 5]}], 0, 0, None, [0, 0, 20, 20], "t/j/K")
        raise AssertionError("an op past its slot was applied")
    except SB.RedrawError as e:
        assert "t/j/K op 0 (paint_rect): 25 px outside the key's slot" in str(e), str(e)
    assert (guard == BG).all()
    SB.selftest()
    from gen import hero_hw_redraw_accept as AC
    AC.selftest()
    from gen import hero_hw_redraw_pre as PR     # the pre-D fixture check bites (a rule moved off its stub fails)
    PR.selftest()
    # missing jobs, keys and slots fail with their class / job / field, never a bare StopIteration or KeyError
    for call, want in ((lambda: build("no_such_class", "fix9"), "no_such_class/fix9: no recipe job"),
                       (lambda: _recorded("no_such_class", "a1", "the guide grid's slots"),
                        "no_such_class: job 'a1' (the guide grid's slots) is not recorded")):
        try:
            call()
            raise AssertionError(f"no error for {want}")
        except SB.RedrawError as e:
            assert want in str(e), str(e)
    # a source job on another guide scale, and a source figure that would overflow (or wrap past) its destination
    # slot, fail with class / job / key context before any px is copied (a real recipe job, its source reading
    # swapped in through the build cache)
    rcp = RDL()
    if not rcp:      # D-HW42b: every redrawn class is on rod copies; the hand redraws are history, no job to swap in
        print("hero_hw_redraw selftest: OK (no live redraw job: the source-slot cases are skipped)")
        return
    cls = sorted(rcp)[0]
    job = sorted(rcp[cls])[0]
    src = rcp[cls][job]["from"]
    cache: dict = {}
    from gen.hero_hw_redraw import _source
    rgb, lay, masks, mark = cache.setdefault((cls, src), _source(cls, src))
    key = next(iter(rcp[cls][job]["keys"]))
    base_key = (rcp[cls][job]["keys"][key] or {}).get("copy_of", key)
    for bad, want in ((dict(lay, scale=lay["scale"] * 2), f"{cls}/{job}: source job {src!r} has guide scale"),
                      (lay, f"{cls}/{job}/{key}: ")):
        mk = dict(masks)
        if bad is lay:
            m2 = masks[base_key].copy()
            b = lay["boxes"][base_key]
            m2[b[1], max(0, b[0] - 40)] = True        # one stray px 40 px left of the key's box: past its slot
            mk[base_key] = m2
        try:
            build(cls, job, {(cls, src): (rgb, bad, mk, mark)})
            raise AssertionError(f"no error for {want}")
        except SB.RedrawError as e:
            assert want in str(e) and ("guide scale" in str(e) or "outside the destination slot" in str(e)
                                       or "would wrap" in str(e)), str(e)
    print("hero_hw_redraw selftest: OK")
