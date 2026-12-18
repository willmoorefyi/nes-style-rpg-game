"""Pass HW P2, repair batch D (docs/HERO_WEAPON_PLAN.md D-HW33): hand redraws of hero keys as new fix jobs.

  python3 -I assets-src/gen/hero_hw_redraw.py build <class> <job>   # write the job's render, record it (hero_hw.yaml)
  python3 -I assets-src/gen/hero_hw_redraw.py check                 # every recipe job rebuilds px for px
  python3 -I assets-src/gen/hero_hw_redraw.py verify                # the redrawn keys' acceptance on the approved sheets
  python3 -I assets-src/gen/hero_hw_redraw.py                       # selftest, check, then verify

The plan's D batch redraws keys whose painted weapon stubs (or, for the red mage's heavy raise, whose arms) cannot be
fixed by a grip row. Its redraw route was the ChatGPT Drive pipeline; this cycle has no model, so each key is redrawn
by hand here, as a deterministic recipe: gen/hero_hw_redraw.yaml, per class, per job (named to sort after the class's
existing jobs, so `hero_hw.cut` lets it win) the one recorded job its keys are redrawn from (`from`) and per key a
list of pixel ops in that job's render px. The build copies the key's figure px out of the source render (its marker
px left out, exactly as `hero_hw.cut` reads it), moves it into a slot box of a 3 x 3 guide grid, applies the ops
(shifted with it) and writes one render per job with its layout, `k_from` naming the source job; `hero_hw.record`
then tracks it like any other render, and the cut keeps the source job's scale (`k_from`) and the class's locked
palette, so an untouched px cuts as before.

A key row may name `copy_of: <KEY>` (start from another key's figure of the same source job) and `kind: <grip kind>`.

Acceptance (`accept:` on a key row; checked by `verify` on the approved sheet, so a later rebuild that brings a stub
back, or moves a grip off its fist, fails the fast tier):
  clear: [<rect>, ...]   cell px of the approved key (x1 / y1 exclusive) that hold no opaque px but the outline colour:
                         where the painted stub was (the round-2 anatomy labels of HW2-07 / 08 / 09, shifted with the key)
  absent: {rect: <rect>, rgb: [r, g, b]}   a stub's own colour no longer drawn inside the cell rect
  empty: [<rect>, ...]   cell px that hold no opaque px at all, outline included (a stub or nub drawn in the outline's
                         own dark, the monk's: `clear` would pass it)
  two_fists: true        a two-hand grip whose `at` and `second` lie on two different hand-coloured 8-connected pieces
  angle: [lo, hi]        the grip angle in this range (degrees)
  arc: {to: <frame>, min: <deg>}   the clockwise turn from this key's angle to <frame>'s (a raise -> strike) at least min
Every redrawn key's grip point(s) must also lie within 1.5 px of a hand-coloured px (the lint's W1 radius), and every
redrawn key must carry a clearance rule (`clear`, `empty`, `absent` or, for a new pose, `two_fists`); an unknown rule
name or a malformed rect fails with its class / key / job.

Ops (render px of the `from` job; polygons are [[x, y], ...], rects [x0, y0, x1, y1] with x1 / y1 exclusive). Every
op's footprint (shifted with its key) must lie inside the key's guide slot: an op px outside it is an error before any
px is written, never clipped (gen/hero_hw_redraw_bounds.py). `check` also fails on an orphan: a recorded hand-redraw
render with no recipe job, or a recipe job with no recorded render; a rebuild failure names the Pillow / numpy versions.
  erase: <polygon>                    the area becomes background (#FF00FF)
  erase_rect: <rect>
  paint: <polygon>, rgb: [r, g, b]    a flat fill (a source colour: the cut maps it onto the locked palette)
  paint_rect: <rect>, rgb: [r, g, b]
  recolor: <rect>, src: [[r, g, b], ...], rgb: [r, g, b], tol: <rgb distance, default 24>
  copy: <rect>, to: [x, y]            source px (before any op) of the same render, figure px only
  marker_src: <rect>                  the source render's own marker px inside the rect, as drawn (its grip read unchanged)
  marker: {at: [x, y], angle: <deg>, len: <px>, width: <px>}
      a marker rod through the fist at `at` (0 = blade left, 90 = up): cyan behind, yellow ahead, drawn over background
      only (hero_grip's rule), so a key with no lock gets its grip read at the drawn fist.
"""
from __future__ import annotations

import io
import json
import math
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import PIL
import yaml
from PIL import Image, ImageDraw

from gen import hero_hw as H
from gen import hero_hw_redraw_bounds as SB
from gen import monster_sheet_cut as C

HERE = Path(__file__).resolve().parent
RECIPE = HERE / "hero_hw_redraw.yaml"
TOOL = "hand redraw (hero_hw_redraw.py, repair batch D)"
BG = (255, 0, 255)
CYAN, YELLOW = (0, 255, 255), (255, 255, 0)


def recipe() -> dict:
    return (yaml.safe_load(RECIPE.read_text()) or {}) if RECIPE.exists() else {}


def live_recipe() -> dict:
    """D-HW42b: the hand redraws of a class since imported anew from rod copies (hero_hw.yaml `scheme: rod`) are
    history: their renders and rows went with the class's old sheet (approved/_retired/<class>_hw_v1)."""
    rec = H.recipes()
    return {c: j for c, j in recipe().items() if (rec.get(c) or {}).get("scheme") != "rod"}


def _recorded(cls: str, job: str, why: str) -> dict:
    """The recorded render row of cls / job in hero_hw.yaml, or an error naming what needed it."""
    r = next((x for x in H.recipes().get(cls, {}).get("renders", []) if x["job"] == job), None)
    if r is None:
        raise SB.RedrawError(f"hero_hw_redraw: {cls}: job {job!r} ({why}) is not recorded in hero_hw.yaml")
    return r


def versions() -> str:
    """The rasteriser and array library versions: a polygon's px can move with a Pillow upgrade, so every rebuild
    failure names them."""
    return f"Pillow {PIL.__version__}, numpy {np.__version__}, Python {sys.version.split()[0]}"


def _source(cls: str, job: str) -> tuple[np.ndarray, dict, dict, np.ndarray]:
    """A recorded job's render, its layout, each key's figure mask (markers out, hero_hw.cut's own reading) and the
    marker px."""
    r = _recorded(cls, job, "a redraw's `from` job")
    rgb = H.source(r)
    fg = C.figure_mask(rgb)
    mark = H._marker_all(rgb, fg)
    lay = r["layout"]
    masks, _ = C.assign(fg & ~mark, C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0])), list(lay["keys"]))
    return rgb, lay, masks, mark


def _poly_mask(shape, poly) -> np.ndarray:
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(float(v) for v in p) for p in poly], fill=1)
    return np.asarray(im, bool)


def _rect_mask(shape, r) -> np.ndarray:
    m = np.zeros(shape[:2], bool)
    m[max(0, r[1]):max(0, r[3]), max(0, r[0]):max(0, r[2])] = True
    return m


def apply_ops(canvas: np.ndarray, base: np.ndarray, ops: list, dx: int, dy: int,
              src: tuple[np.ndarray, np.ndarray] | None = None, slot: list | None = None, where: str = "") -> None:
    """Every op of one key, in order, on `canvas` (render px of the source shifted by dx, dy); `base` is the canvas
    before any op (the source of `copy`), `src` the source render and its marker mask (for `marker_src`). With a
    `slot` (the key's guide box), every op's footprint is first checked to lie inside it (hero_hw_redraw_bounds:
    an op px outside the slot is an error, never clipped)."""
    sh = canvas.shape
    if slot is not None:
        SB.check_slot(sh, ops, dx, dy, slot, where)
    mv = lambda pts: [[p[0] + dx, p[1] + dy] for p in pts]   # noqa: E731
    mr = lambda r: [r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy]   # noqa: E731
    for op in ops:
        if "erase" in op:
            canvas[_poly_mask(sh, mv(op["erase"]))] = BG
        elif "erase_rect" in op:
            canvas[_rect_mask(sh, mr(op["erase_rect"]))] = BG
        elif "paint" in op:
            canvas[_poly_mask(sh, mv(op["paint"]))] = op["rgb"]
        elif "paint_rect" in op:
            canvas[_rect_mask(sh, mr(op["paint_rect"]))] = op["rgb"]
        elif "recolor" in op:
            m = _rect_mask(sh, mr(op["recolor"]))
            c = canvas.astype(np.float32)
            hit = np.zeros(sh[:2], bool)
            for s in op["src"]:
                hit |= np.sqrt(((c - np.array(s, np.float32)) ** 2).sum(-1)) <= float(op.get("tol", 24))
            canvas[m & hit] = op["rgb"]
        elif "copy" in op:
            x0, y0, x1, y1 = mr(op["copy"])
            tx, ty = op["to"][0] + dx, op["to"][1] + dy
            src = base[y0:y1, x0:x1]
            fig = np.sqrt(((src.astype(np.float32) - np.array(BG, np.float32)) ** 2).sum(-1)) > C.KEY_TOL
            dst = canvas[ty:ty + src.shape[0], tx:tx + src.shape[1]]
            dst[fig] = src[fig]
        elif "marker_src" in op:
            rgb, mark = src
            r = op["marker_src"]
            m = np.zeros(mark.shape, bool)
            m[r[1]:r[3], r[0]:r[2]] = True
            ys, xs = np.nonzero(m & mark)
            canvas[ys + dy, xs + dx] = rgb[ys, xs]
        elif "marker" in op:
            _marker(canvas, op["marker"], dx, dy)
        else:
            raise SB.RedrawError(f"hero_hw_redraw: {where or 'op'}: unknown op {sorted(op)}")


def _rod(shape, mk: dict, dx: int, dy: int, t_out: list | None = None) -> tuple[np.ndarray, list]:
    """The marker rod's px (every px of it, drawn or not) and its four corners, in canvas px; `t_out` receives the
    signed distance along the rod (negative: the pommel side)."""
    ax, ay = mk["at"][0] + dx, mk["at"][1] + dy
    a = math.radians(float(mk["angle"]))
    ux, uy = -math.cos(a), -math.sin(a)          # toward the blade: 0 deg points left, 90 up (screen y down)
    half, ln = float(mk.get("width", 8)) / 2, float(mk.get("len", 40))
    h, w = shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    px, py = xs + 0.5 - ax, ys + 0.5 - ay
    t = px * ux + py * uy
    perp = np.abs(px * -uy + py * ux)
    on = (perp <= half) & (np.abs(t) <= ln)
    if t_out is not None:
        t_out.append(t)
    corners = [[ax + sl * ln * ux + sp * half * -uy, ay + sl * ln * uy + sp * half * ux] for sl in (-1, 1) for sp in (-1, 1)]
    return on, corners


def _marker(canvas: np.ndarray, mk: dict, dx: int, dy: int) -> None:
    """hero_grip's marker rod: cyan on the pommel side of `at`, yellow on the blade side, over background only."""
    tt: list = []
    on, _ = _rod(canvas.shape, mk, dx, dy, tt)
    t = tt[0]
    bg = (canvas == np.array(BG, np.uint8)).all(-1)
    canvas[on & bg & (t < 0)] = CYAN
    canvas[on & bg & (t >= 0)] = YELLOW


def build(cls: str, job: str, cache: dict | None = None) -> tuple[np.ndarray, dict]:
    """The job's render (1024 x 1024, magenta) and its layout (keys, boxes, grips, scale, foot, canvas). `cache`
    (one `check` run) keeps each source job's reading, so jobs from one source read its render once."""
    spec = recipe().get(cls, {}).get(job)
    if not isinstance(spec, dict) or not spec.get("from") or not isinstance(spec.get("keys"), dict):
        raise SB.RedrawError(f"hero_hw_redraw: {cls}/{job}: no recipe job with `from` and `keys` in {RECIPE.name}")
    a1 = _recorded(cls, "a1", "the guide grid's slots")["layout"]
    slots = [a1["boxes"][k] for k in sorted(a1["boxes"], key=lambda k: (a1["boxes"][k][1], a1["boxes"][k][0]))]
    canvas = np.zeros((a1["canvas"][1], a1["canvas"][0], 3), np.uint8)
    canvas[:] = BG
    keys, boxes, grips, todo = [], {}, {}, []
    src = spec["from"]
    if cache is None or (cls, src) not in cache:
        got = _source(cls, src)
        if cache is None:
            cache = {}
        cache[(cls, src)] = got
    rgb, lay, masks, mark = cache[(cls, src)]
    if lay["scale"] != a1["scale"] or lay["canvas"] != a1["canvas"]:
        raise SB.RedrawError(f"hero_hw_redraw: {cls}/{job}: source job {src!r} has guide scale {lay['scale']} and canvas"
                             f" {lay['canvas']}, but the guide grid (job 'a1') has scale {a1['scale']} and canvas"
                             f" {a1['canvas']}: a redraw is only built on a1's grid")
    if len(spec["keys"]) > len(slots):
        raise SB.RedrawError(f"hero_hw_redraw: {cls}/{job}: {len(spec['keys'])} keys, but a1's guide grid has only"
                             f" {len(slots)} slots")
    for i, (key, row) in enumerate(spec["keys"].items()):
        row = row or {}
        # `copy_of`: the key is redrawn starting from another key's figure of the source job (a new pose built on a
        # drawn one), with the grip kind the key itself needs (`kind`, default the source key's)
        base_key = row.get("copy_of", key)
        where = f"hero_hw_redraw: {cls}/{job}/{key}"
        for field, have in (("boxes", lay["boxes"]), ("grips", lay["grips"]), ("figure masks", masks)):
            if base_key not in have and not (field == "grips" and "kind" in row):
                raise SB.RedrawError(f"{where}: {'copy_of ' if base_key != key else ''}key {base_key!r} has no {field}"
                                     f" entry in source job {src!r} (its keys: {sorted(lay['keys'])})")
        b, s = lay["boxes"][base_key], slots[i]
        dx, dy = s[0] - b[0], s[1] - b[1]
        ys, xs = np.nonzero(masks[base_key])
        # every figure px must land inside its own destination slot before any is copied (never clipped or wrapped)
        SB.check_figure(canvas.shape, xs, ys, dx, dy, s, f"{where}: {'copy_of ' + base_key if base_key != key else 'figure'}"
                        f" -> slot {i}")
        canvas[ys + dy, xs + dx] = rgb[ys, xs]
        keys.append(key)
        boxes[key] = list(s)
        grips[key] = row["kind"] if "kind" in row else lay["grips"][base_key]
        todo.append((row.get("ops") or [], dx, dy, list(s), where))
    base = canvas.copy()
    for ops, dx, dy, s, where in todo:
        apply_ops(canvas, base, ops, dx, dy, (rgb, mark), s, where)
    lay = {"keys": keys, "boxes": boxes, "grips": grips, "scale": a1["scale"], "foot": a1["foot"],
           "canvas": a1["canvas"], "k_from": src}
    return canvas, lay


def _png(a: np.ndarray) -> bytes:
    b = io.BytesIO()
    Image.fromarray(a).save(b, format="PNG", optimize=False)
    return b.getvalue()


def write(cls: str, job: str) -> Path:
    canvas, lay = build(cls, job)
    with tempfile.TemporaryDirectory() as t:
        p, q = Path(t) / "render.png", Path(t) / "layout.json"
        p.write_bytes(_png(canvas))
        q.write_text(json.dumps(lay))
        return H.record(cls, job, p, q, tool=TOOL)


def main(argv: list[str]) -> int:
    if argv[:1] == ["build"] and len(argv) == 3:
        try:
            print(write(argv[1], argv[2]))
        except SB.RedrawError as e:
            print(e, file=sys.stderr)
            return 1
        return 0
    from gen import hero_hw_redraw_accept as AC
    from gen import hero_hw_redraw_check as CK
    check, selftest = CK.check, CK.selftest
    if argv[:1] == ["verify"]:
        f = AC.verify()
        print("\n".join(f) or "hero_hw_redraw verify: OK")
        return 1 if f else 0
    if argv[:1] == ["check"] or not argv:
        if not argv:
            selftest()
        f = check()
        print("\n".join(f) or f"hero_hw_redraw check: OK ({sum(len(j) for j in live_recipe().values())} jobs)")
        if not argv:
            v = AC.verify()
            print("\n".join(v) or "hero_hw_redraw verify: OK")
            from gen import hero_hw_redraw_pre as PR     # the stub rules still reject the pre-D monk stubs
            pre = PR.check()
            print("\n".join(pre) or f"hero_hw_redraw pre-D negatives: OK ({PR.counts()})")
            f += v + pre
        return 1 if f else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
