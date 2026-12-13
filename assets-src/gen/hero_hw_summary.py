"""Pass HW P2, repair batch E2 (HW2-19): the summary page's shared tiles and its crop, checked.

  python3 -I assets-src/gen/hero_hw_summary.py           # selftest, then every committed @hw sheet, both modes

Run by the fast test tier (tests/data/hwBridgeRows.test.ts); prints `hero_hw_summary check: OK (<n> sheets)`.

For every class with an @hw sheet in the committed atlas, keys only and with --bridges (hero_hw_review.summary_names),
the one crop window (hero_hw_review.summary_crop) must lie on the canvas, hold the body cell, hold every tile's content
box (body and weapon, Atlas.content_box) and leave ceil(LABEL_H / S) native rows above each tile's content for the
label bar, unless the canvas has not that many rows above it (then the window must start at the canvas top). Every
frame of a row is on exactly one tile, the frames sharing a tile draw px-identically, and no two tiles do.
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image  # noqa: E402


def row_tiles(at, cls: str, names: list[str], wid) -> list[tuple[list[str], Image.Image]]:
    """A summary row's tiles: [(the frames it shows, their composite)]. A frame whose composite (body, weapon, fist) is
    px-identical to an earlier one of the row shares its tile, named after both (with --bridges: cast_release is
    cast_rise by hero_drawn's table, and a bridge that failed its checks is its whole key A); a frame that draws
    differently, an overridden grip among them, keeps its own tile."""
    out: list[tuple[list[str], Image.Image]] = []
    seen: dict[bytes, int] = {}
    for n in names:
        im, _g = at.frame(cls, n, wid)
        k = im.tobytes()
        if k in seen:
            out[seen[k]][0].append(n)
        else:
            seen[k] = len(out)
            out.append(([n], im))
    return out


def crop_errors(boxes: dict[str, tuple[int, int, int, int]], crop, full: int, cell: tuple[int, int, int, int],
                need: int) -> list[str]:
    """Why a crop window fails its tiles ([] when it does not): `boxes` per frame (native px, x1 / y1 exclusive),
    `full` the canvas side, `cell` the body cell, `need` the label bar's native rows."""
    x0, y0, x1, y1 = crop
    out = []
    if not (0 <= x0 < x1 <= full and 0 <= y0 < y1 <= full):
        out.append(f"crop {crop} is not on the {full} px canvas")
    if not (x0 <= cell[0] and y0 <= cell[1] and x1 >= cell[2] and y1 >= cell[3]):
        out.append(f"crop {crop} does not hold the body cell {cell}")
    for n, b in boxes.items():
        if not (x0 <= b[0] and y0 <= b[1] and b[2] <= x1 and b[3] <= y1):
            out.append(f"{n}: content {b} outside the crop {crop}")
        if b[1] - y0 < min(need, b[1]):    # the canvas has min(need, top) rows above the content: all must be kept
            out.append(f"{n}: {b[1] - y0} rows above its content for the label bar, {min(need, b[1])} available")
    return out


def check_class(at, cls: str, bridges: bool) -> list[str]:
    from gen import hero_hw_review as R
    seqs = R.summary_names(at, cls, bridges)
    crop = R.summary_crop(at, cls, seqs)
    boxes = {}
    out = []
    for tag, names, wid in seqs:
        for n in names:
            b = at.content_box(cls, n, wid)
            if b:
                boxes[f"{tag}/{n}"] = b
        tiles = row_tiles(at, cls, names, wid)
        got = [n for group, _ in tiles for n in group]
        if got != names:
            out.append(f"{tag}: the tiles show {got}, not each of {names} once")
        for group, im in tiles:
            for n in group[1:]:
                if at.frame(cls, n, wid)[0].tobytes() != im.tobytes():
                    out.append(f"{tag}: {n} shares {group[0]}'s tile but draws differently")
        if len({im.tobytes() for _, im in tiles}) != len(tiles):
            out.append(f"{tag}: two tiles draw the same")
    need = -(-R.LABEL_H // R.S)
    cell = (R.PAD, R.PAD, R.PAD + R.CELL, R.PAD + R.CELL)
    mode = "bridges" if bridges else "keys"
    return [f"{cls} ({mode}): {e}" for e in out + crop_errors(boxes, crop, R.CELL + 2 * R.PAD, cell, need)]


class _Fake:
    """A stand-in Atlas: frame n is a 1x1 image of colour n's id (equal ids draw the same), its box given."""

    def __init__(self, boxes: dict, ids: dict):
        self.boxes, self.ids = boxes, ids

    def content_box(self, cls, n, wid):
        return self.boxes.get(n)

    def frame(self, cls, n, wid):
        return Image.new("RGBA", (1, 1), (self.ids[n], 0, 0, 255)), None


def selftest() -> list[str]:
    from gen import hero_hw_review as R
    fails = []
    need, full = -(-R.LABEL_H // R.S), R.CELL + 2 * R.PAD
    cell = (R.PAD, R.PAD, R.PAD + R.CELL, R.PAD + R.CELL)
    for top, want in ((30, 30 - R.CROP_MARGIN - need), (2, 0), (0, 0), (R.PAD, R.PAD - R.CROP_MARGIN - need)):
        fk = _Fake({"a": (50, top, 70, 110), "b": (45, 60, 150, 118)}, {"a": 1, "b": 2})
        crop = R.summary_crop(fk, "x", [("s", ["a", "b"], None)])
        if crop[1] != want or crop[2] != min(full, 150 + R.CROP_MARGIN):
            fails.append(f"summary_crop: top {top} gives {crop}, want y0 {want}")
        if crop_errors(fk.boxes, crop, full, cell, need):
            fails.append(f"summary_crop: top {top}: {crop_errors(fk.boxes, crop, full, cell, need)}")
    bad = {"inside": (60, 30, 100, 150, "outside the crop"), "label": (10, 28, 150, 150, "for the label bar"),
           "edge": (10, 1, 150, 150, "for the label bar"), "cell": (45, 10, 100, 100, "the body cell"),
           "canvas": (-1, 0, 150, 150, "not on the")}
    for why, (*crop, msg) in bad.items():
        e = crop_errors({"a": (50, 30, 110, 120), "b": (50, 2, 60, 90)} if why == "edge" else {"a": (50, 30, 110, 120)},
                        tuple(crop), full, cell, need)
        if not any(msg in x for x in e):
            fails.append(f"crop_errors missed {why}: {e}")
    fk = _Fake({}, {"k": 1, "b1": 2, "b2": 1, "b3": 3, "b4": 2})
    t = row_tiles(fk, "x", ["k", "b1", "b2", "b3", "b4"], None)
    if [g for g, _ in t] != [["k", "b2"], ["b1", "b4"], ["b3"]]:
        fails.append(f"row_tiles: {[g for g, _ in t]}")
    return fails


def main() -> int:
    from gen import hero_hw_review as R
    fails = selftest()
    at = R.Atlas()
    classes = sorted(k[:-3] for k in at.a["sheets"] if k.endswith("@hw"))
    for cls in classes:
        for bridges in (False, True):
            fails += check_class(at, cls, bridges)
    for line in fails:
        print("FAIL", line)
    print("hero_hw_summary check:", f"OK ({len(classes)} sheets)" if not fails else f"{len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
