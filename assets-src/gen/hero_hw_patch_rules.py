"""Pass HW-S (sword hold, WP8a): gate G13's rules on one native patch (gen/hero_hw_patch.py lists the clauses).

`judge(pre, post, patch, row, digest, colours)` is pure: the key as the importer cuts it with no patch, the approved
sheet's cell, the patch image, its recipe row, the file's sha256 and the class's unpatched sheet colours in; the failed
clauses out. hero_hw_patch.check feeds it the approved sheets, hero_hw_patch_selftest one seeded failure a clause.
"""
from __future__ import annotations

import numpy as np

from gen.hero_hw_patch import CELL, FOOT, marks, paint

REGION_MAX = 24             # px a side
CHANGE_MAX = 200            # px a patch may change
MOVE_MAX = 2                # px the figure's box may grow a side, and the foot row's ends may move
SHRINK_MAX = 8              # ruling R20: px a side the figure's box may shrink (a stub is often the figure's extreme)
DARK = 60                   # R + G + B at most this: the outline / face-shadow black
EYE_MAX = 6                 # px: a larger light island inside the face shadow is not an eye


def _box(a: np.ndarray) -> list[int] | None:
    ys, xs = np.nonzero(a[..., 3] > 0)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None


def _foot(a: np.ndarray) -> list[int] | None:
    xs = np.nonzero(a[FOOT, :, 3] > 0)[0]
    return [int(xs.min()), int(xs.max())] if len(xs) else None


def eye_px(cell: np.ndarray) -> int:
    """The explorer's B6 measure: opaque px that are not near-black, in islands of at most EYE_MAX px, each fully
    enclosed (8-neighbours) by the face shadow = the largest near-black piece of the figure's upper half."""
    from gen.monster_sheet_cut import label8
    box = _box(cell)
    if box is None:
        return 0
    on = cell[..., 3] > 0
    dark = on & (cell[..., :3].astype(int).sum(-1) <= DARK)
    upper = np.zeros_like(on)
    upper[box[1]:box[1] + (box[3] - box[1] + 2) // 2] = True
    lab, n = label8(dark & upper)
    if not n:
        return 0
    face = lab == int(np.bincount(lab.ravel())[1:].argmax()) + 1
    isl, k = label8(on & ~dark)
    count = 0
    for i in range(1, k + 1):
        m = isl == i
        if m.sum() > EYE_MAX:
            continue
        ring = np.zeros_like(m)
        ys, xs = np.nonzero(m)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ring[np.clip(ys + dy, 0, CELL - 1), np.clip(xs + dx, 0, CELL - 1)] = True
        if (face | m)[ring].all():           # every neighbour is face shadow
            count += int(m.sum())
    return count


def judge(pre: np.ndarray, post: np.ndarray, patch: np.ndarray, row: dict, digest: str, colours: set) -> list[tuple]:
    """G13 on one patch: [(clause, measured, limit, why)]; empty when it passes. `digest`: the file's sha256;
    `colours`: the RGB colours of the class's sheet as cut with no patch."""
    f = []
    if digest != row.get("sha256"):
        f.append(("sha", digest[:12], str(row.get("sha256"))[:12], "the patch file's sha256 is not the recipe's"))
    part = (patch[..., 3] > 0) & (patch[..., 3] < 255)
    if part.any():
        f.append(("alpha", int(part.sum()), 0, "the patch has semi-transparent px"))
    r = row.get("region")
    if not (isinstance(r, list) and len(r) == 4 and all(isinstance(v, int) for v in r)
            and 0 <= r[0] <= r[2] < CELL and 0 <= r[1] <= r[3] < CELL):
        return f + [("region", r, f"[x0, y0, x1, y1] inside the {CELL} px cell", "`region` is not a box in the cell")]
    w, h = r[2] - r[0] + 1, r[3] - r[1] + 1
    if w > REGION_MAX or h > REGION_MAX:
        f.append(("region", [w, h], [REGION_MAX, REGION_MAX], "`region` is larger than a local patch may be"))
    inside = np.zeros(pre.shape[:2], bool)
    inside[r[1]:r[3] + 1, r[0]:r[2] + 1] = True
    draw, erase = marks(patch)
    stray = int(((draw | erase) & ~inside).sum())
    if stray:
        f.append(("inside", stray, 0, "patch px outside `region`"))
    diff = (pre != post).any(-1)
    if (diff & ~inside).any():
        f.append(("outside", int((diff & ~inside).sum()), 0, "the approved cell differs from the unpatched cell outside `region`"))
    bad = int((paint(pre, patch) != post).any(-1).sum())
    if bad:
        f.append(("applied", bad, 0, "the approved cell is not the unpatched cell with the patch applied"))
    n = int(diff.sum())
    if not 1 <= n <= CHANGE_MAX:
        f.append(("size", n, [1, CHANGE_MAX], "the patch changes no px (stale)" if not n else "the patch changes too many px"))
    new = sorted({tuple(int(v) for v in c) for c in patch[draw][:, :3]} - colours)
    if new:
        f.append(("colour", [list(c) for c in new[:4]], "the class's sheet colours", f"{len(new)} patch colour(s) the sheet does not have"))
    a, b = _box(pre), _box(post)
    # ruling R20: only erased px can move a side inward (a painted px is opaque), so a side's inward move is the
    # erased stub's length (up to SHRINK_MAX); outward the figure may never grow by more than MOVE_MAX
    out = a and b and max(a[0] - b[0], a[1] - b[1], b[2] - a[2], b[3] - a[3])
    back = a and b and max(b[0] - a[0], b[1] - a[1], a[2] - b[2], a[3] - b[3])
    if (a is None) != (b is None) or (a and out > MOVE_MAX):
        f.append(("box", b, a, f"the figure's bounding box grows by more than {MOVE_MAX} px"))
    elif a and back > SHRINK_MAX:
        f.append(("box", b, a, f"the figure's bounding box shrinks by more than {SHRINK_MAX} px (ruling R20)"))
    a, b = _foot(pre), _foot(post)
    if (a is None) != (b is None) or (a and max(abs(x - y) for x, y in zip(a, b)) > MOVE_MAX):
        f.append(("foot", b, a, f"the foot row (row {FOOT}) moves by more than {MOVE_MAX} px"))
    e0, e1 = eye_px(pre), eye_px(post)
    if e1 < e0:
        f.append(("eyes", e1, e0, "the patched frame has fewer eye px than before"))
    return f
