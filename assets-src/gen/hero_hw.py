"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.4, 2.6): import a class's ChatGPT hero jobs (layout-box grids with marker rods)
into one empty-grip sheet with measured grips.

  python3 -I assets-src/gen/hero_hw.py record <class> <job> <render.png> <layout.json> [--marker rod] [--drawing FILE]
      # track a render + recipe row; `--marker rod`: the render is a rod copy (green rod, cyan tip: hero_grip_rod.py),
      # `--drawing` the same sheet with the real weapon, kept beside it as a reference
  python3 -I assets-src/gen/hero_hw.py cut <class> [--review DIR]     # import, print the measures, write review pages
  python3 -I assets-src/gen/hero_hw.py approve <class>                # write approved/<class>/hw/battle.{png,json}
  python3 -I assets-src/gen/hero_hw.py check <class>                  # re-import byte for byte

Recipes: gen/hero_hw.yaml (per class its renders: job, file, sha256, layout). The renders live in
gen/user_art/<class>/hw/. One scale for the class: the a1 READY's height against the current approved READY's (the
guide scale when within 10 %), every other job at the same render px per guide px. One 16-colour palette over every
job, the marker px left out. Cells 80 x 80, feet on row 76.
Pass HW-S WP8a: a class's native patches (gen/hero_hw_patch.yaml, gen/hero_hw_patch.py: small hand-authored px
repairs of a drawn key, pinned by sha256 and held to their region by gate G13) are painted into the placed keys
before the hand fit; the sheet's battle.json lists them (`patches`).

Deviation from plan 2.6 (logged): a new importer beside hero_user.py rather than an extension of it (hero_user.py
reads fixed 7 x N grids and is the style lock of the user classes; this one reads layout boxes and markers).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image, ImageDraw

from gen import hero_grip as G
from gen import hero_grip_float as GF
from gen import hero_grip_rod as GR
from gen import monster_sheet_cut as C
from gen import monster_sheet_place as P

HERE = Path(__file__).resolve().parent
RECIPES = HERE / "hero_hw.yaml"
CELL, FOOT = (80, 80), 76
COLORS, SEED = 16, 0
ORDER = ["ready", "cast", "hurt", "down", "victory", "kneel", "ready_gauge", "victory_b", "defend",
         "walk_a", "walk_b", "walk_c", "walk_d", "offhand", "chant_b", "item", "evade", "run_a", "run_b", "run_c", "run_d",
         "slash_wind", "slash_strike", "slash_follow", "heavy_raise", "heavy_strike", "heavy_follow",
         "thrust_draw", "thrust_lunge", "thrust_recover", "flail_wind", "flail_whirl", "flail_snap",
         "punch_chamber", "punch_jab", "punch_recover"]
COLS = 8
MARK_GROW = 6          # render px: antialias px round a marker that still lean to its colour leave the figure too
MARK_FRINGE = 200.0    # ... within this RGB distance of a marker colour (P1 review: blue-grey / yellow-green blends)
ROD_EDGE, ROD_EDGE_D = 3, 70.0   # render px / RGB distance: a rod's blended edge against the background (D-HW42)
HUE_R = 14             # render px (about 4 native)
PIECE_KEEP = 0.04      # a native piece under this share of the figure, apart from the body, is a leftover: dropped
TOOL = "ChatGPT (user Drive pipeline)"
# D-HW9: the blade direction each key's brief asks for (0 left, 90 up, 180 right, 270 down; build_hero_jobs.KEYS)
PRIOR = {"ready": 315, "cast": 290, "hurt": 300, "victory": 90, "kneel": 270, "ready_gauge": 45, "victory_b": 120,
         "defend": 180, "walk_a": 315, "walk_b": 315, "walk_c": 315, "walk_d": 315, "offhand": 180, "chant_b": 290, "item": 290, "evade": 90,
         "run_a": 0, "run_b": 0, "run_c": 0, "run_d": 0, "slash_wind": 120, "slash_strike": 330, "slash_follow": 225, "heavy_raise": 110,
         "heavy_strike": 320, "heavy_follow": 280, "thrust_draw": 0, "thrust_lunge": 0, "thrust_recover": 0,
         "down": 0, "punch_chamber": 0, "punch_jab": 0, "punch_recover": 0}


def recipes() -> dict:
    return (yaml.safe_load(RECIPES.read_text()) or {}) if RECIPES.exists() else {}


def record(cls: str, job: str, render: Path, layout: Path, tool: str = TOOL, marker: str = "halves",
           drawing: Path | None = None) -> Path:
    # repair D: a hand redraw (hero_hw_redraw.py) records its own tool name. `marker: rod` (specs/chatgpt_hero_sprites.md):
    # the render is the rod copy, read by hero_grip_rod; `drawing` is the same sheet with the real weapon, a reference
    # kept beside it (never cut)
    if marker not in ("halves", "rod"):
        raise SystemExit(f"marker {marker!r}: halves | rod")
    dest = HERE / "user_art" / cls / "hw" / f"hw-{cls}-{job}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(render, dest)
    lay = json.loads(layout.read_text())
    allr = recipes()
    rec = allr.setdefault(cls, {"renders": []})
    row = {"job": job, "file": str(dest.relative_to(HERE)), "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
           "tool": tool, "layout": {k: lay[k] for k in ("keys", "boxes", "grips", "scale", "foot", "canvas", "k_from", "heights", "k_groups", "key_scale", "ignore")
                                    if k in lay}}
    if marker == "rod":
        row["marker"] = "rod"
    if drawing is not None:
        ref = dest.with_name(f"hw-{cls}-{job}-drawing.png")
        shutil.copyfile(drawing, ref)
        row["drawing"] = {"file": str(ref.relative_to(HERE)), "sha256": hashlib.sha256(ref.read_bytes()).hexdigest()}
    rec["renders"] = [r for r in rec["renders"] if r["job"] != job] + [row]
    rec["renders"].sort(key=lambda r: r["job"])
    RECIPES.write_text("# Pass HW hero jobs (hero_hw.py). Generated by `hero_hw.py record`; edit only `grips` overrides.\n"
                       + yaml.safe_dump(allr, sort_keys=True, width=120))
    return dest


def source(r: dict) -> np.ndarray:
    data = (HERE / r["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != r["sha256"]:
        raise SystemExit(f"{r['file']}: sha256 does not match the recipe")
    rgb = C.render_rgb(Image.open(HERE / r["file"]))
    if r.get("marker_tol"):     # pass RA: a render whose rod colours drifted is read with its own, recorded tolerance
        from gen import hero_hw_newcopy as NCP
        rgb = NCP.snap(rgb, float(r["marker_tol"]))
    for key, o in (r.get("key_files") or {}).items():
        # D-HW44: one key's rod copy comes from another render of the same sheet (same canvas): its `rect` (render px,
        # clear of every other key's box) is taken from that file, pinned by sha256; every other key keeps this render
        data = (HERE / o["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != o["sha256"]:
            raise SystemExit(f"{o['file']}: sha256 does not match the recipe")
        alt_im = Image.open(HERE / o["file"])
        if alt_im.size != (rgb.shape[1], rgb.shape[0]):
            if max(abs(alt_im.size[0] - rgb.shape[1]), abs(alt_im.size[1] - rgb.shape[0])) > 2:
                raise SystemExit(f"{o['file']}: not the size of {r['file']}")
            alt_im = alt_im.resize((rgb.shape[1], rgb.shape[0]), Image.NEAREST)   # a canvas 1-2 px off
        alt = C.render_rgb(alt_im)
        boxes = C.scaled_boxes({**r["layout"], "boxes": {**r["layout"]["boxes"], **({key: o["box"]} if o.get("box") else {})}},
                               (rgb.shape[1], rgb.shape[0]))
        rgb = rgb.copy()
        if o.get("rect"):
            x0, y0, x1, y1 = o["rect"]
            for other, bx in boxes.items():
                if other != key and not (bx[2] <= x0 or bx[0] >= x1 or bx[3] <= y0 or bx[1] >= y1):
                    raise SystemExit(f"{o['file']}: the `key_files` rect of {key} crosses {other}'s box")
            rgb[y0:y1, x0:x1] = alt[y0:y1, x0:x1]
            continue
        # no rect: the key's own pieces (the figure and the rod through its fist, wherever the rod reaches) are
        # swapped: this render's pieces that lie mostly in the key's box are cleared to the background, the other
        # file's are drawn in. A piece of either that reaches into another key's box is an error.
        bx0, by0, bx1, by1 = boxes[key]
        bg = rgb[0, 0].copy()
        for img, put in ((rgb, False), (alt, True)):
            fgm = C.figure_mask(img)
            lab, n = C.label8(fgm)
            inbox = np.bincount(lab[by0:by1, bx0:bx1].ravel(), minlength=n + 1)
            tot = np.bincount(lab.ravel(), minlength=n + 1)
            ids = [i for i in range(1, n + 1) if inbox[i] and (inbox[i] >= 0.5 * tot[i] or tot[i] > 400)]
            m = np.isin(lab, ids)
            for other, bx in boxes.items():
                if other != key and m[bx[1]:bx[3], bx[0]:bx[2]].sum() > 40:
                    raise SystemExit(f"{o['file']}: {key}'s pieces reach into {other}'s box ({'new' if put else 'old'} copy)")
            m = GR._grow(m, 3)      # with the antialias fringe round the pieces
            rgb[m] = alt[m] if put else bg
    for x0, y0, x1, y1, col in r.get("recolour") or []:
        # D-HW42b: a thing drawn in the rod's own green or cyan that is no rod (a green potion): its rod-coloured px
        # inside the rect (render px) take the row's colour before anything is read
        rgb = rgb.copy()
        g, c = GR.masks(rgb[y0:y1, x0:x1])
        m = GR._grow(g | c, 2)
        rgb[y0:y1, x0:x1][m & (np.abs(rgb[y0:y1, x0:x1].astype(int) - GR.KEY.astype(int)).sum(-1) > 120)] = col
    if (r.get("layout") or {}).get("ignore"):
        # D-HW42b: figures of the sheet this job does not import (a sheet whose walk and run cells were redrawn on
        # their own sheets): their rects (render px) read as background
        rgb = rgb.copy()
        for x0, y0, x1, y1 in r["layout"]["ignore"]:
            rgb[y0:y1, x0:x1] = GR.KEY
    return rgb


def old_ready(cls: str) -> np.ndarray:
    im = np.asarray(Image.open(HERE / "approved" / cls / "battle.png").convert("RGBA"))
    return im[:CELL[1], :CELL[0]]


def _marker_all(rgb: np.ndarray, fg: np.ndarray, scheme: str = "halves") -> np.ndarray:
    rod = scheme == "rod"
    cy, ye = GR.masks(rgb) if rod else G.marker_masks(rgb)
    m = cy | ye
    c = rgb.astype(np.float32)
    ca, cb = (GR.GREEN, GR.CYAN) if rod else (G.CYAN, G.YELLOW)
    near = np.minimum(np.sqrt(((c - ca) ** 2).sum(-1)), np.sqrt(((c - cb) ** 2).sum(-1))) <= MARK_FRINGE
    grow = m.copy()
    for _ in range(MARK_GROW):
        g = grow.copy()
        g[1:] |= grow[:-1]
        g[:-1] |= grow[1:]
        g[:, 1:] |= grow[:, :-1]
        g[:, :-1] |= grow[:, 1:]
        grow = g
    out = m | (grow & near & fg)
    if rod:
        # D-HW42: a rod over the background is edged by blends of its colour and the magenta (greys: 1-2 render px a
        # side). They are neither marker nor near it in RGB, and joined to the fist they would make the figure the
        # rod's length wider: figure px within ROD_EDGE of the rod and of the background, on the rod-to-magenta line
        def near_px(a: np.ndarray, r: int) -> np.ndarray:
            o = a.copy()
            for _ in range(r):
                g = o.copy()
                g[1:] |= o[:-1]
                g[:-1] |= o[1:]
                g[:, 1:] |= o[:, :-1]
                g[:, :-1] |= o[:, 1:]
                o = g
            return o
        mag = np.array([255.0, 0.0, 255.0], np.float32)

        def seg(col) -> np.ndarray:
            a0 = np.asarray(col, np.float32)
            d = mag - a0
            t = np.clip(((c - a0) * d).sum(-1) / float((d * d).sum()), 0.0, 1.0)
            return np.sqrt(((c - (a0 + t[..., None] * d)) ** 2).sum(-1))
        out |= fg & near_px(m, ROD_EDGE) & near_px(~fg, ROD_EDGE) & ((seg(ca) <= ROD_EDGE_D) | (seg(cb) <= ROD_EDGE_D))
    # P1 review: blends of a marker with the glove survive as teal / lime px a few px off the rod; within
    # HUE_R render px of a marker, a saturated px of a marker hue (cyan 150-210 deg, yellow-lime 50-140 deg) leaves too
    if m.any():
        zone = m.copy()
        for _ in range(HUE_R):
            z = zone.copy()
            z[1:] |= zone[:-1]
            z[:-1] |= zone[1:]
            z[:, 1:] |= zone[:, :-1]
            z[:, :-1] |= zone[:, 1:]
            zone = z
        mx, mn = c.max(-1), c.min(-1)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
        (a0, a1), (b0, b1) = GR.HUES if rod else ((150, 210), (50, 140))
        out |= zone & fg & (sat > 0.25) & (((hue >= a0) & (hue <= a1)) | ((hue >= b0) & (hue <= b1)))
    return out


def _main_piece(a: np.ndarray) -> np.ndarray:
    """The figure's main piece and every piece of at least PIECE_KEEP of it (a floating weapon tip is dropped)."""
    lab, n = C.label8(a[..., 3] > 0)
    if n <= 1:
        return a
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    sizes[0] = 0
    keep = sizes >= max(1, PIECE_KEEP * sizes.max())
    out = a.copy()
    out[~keep[lab]] = 0
    return out


def _crop_origin(m: np.ndarray, k: float) -> tuple[float, float]:
    """The render px that native() maps to crop px (1, 1): its bbox left and its scaled top (C.native's rule)."""
    x0, _, x1, y1 = C.bbox(m)
    nh = max(1, int(np.ceil((C.bbox(m)[3] - C.bbox(m)[1] + 1) / k - 1e-6)))
    return float(x0), float(y1 + 1 - nh * k)


FIX_SCALE_TOL = 0.06   # D-HW32: a fix job is re-sized from its keys' earlier heights past this

def cut(cls: str, patch: bool = True, rec: dict | None = None) -> tuple[dict[str, np.ndarray], dict]:
    """`rec`: a recipe to cut instead of the file's (hero_hw_newclass.lock's trial cut)."""
    from gen import hero_hw_newclass as NC
    rec = rec or recipes().get(cls)
    new = NC.is_new(rec)      # pass RA E14: the new-class form (gen/hero_hw_newclass.py)
    if new:                   # ... whose one-figure fix renders are read as jobs of their own (gen/hero_hw_newfix.py)
        from gen import hero_hw_newfix as NX
        rec = NX.expand(cls, rec)
    fixed = {(r["fix_of"], x) for r in (rec or {}).get("renders", []) if r.get("fix_of") for x in r["layout"]["keys"]}
    modelled = False          # ... whose sheet A was sized against the model's heights
    if not rec:
        raise SystemExit(f"{cls}: no recipe in {RECIPES.name}")
    by_job = {r["job"]: r for r in rec["renders"]}
    if "a1" not in by_job:
        raise SystemExit(f"{cls}: the a1 job (with READY) sets the scale; record it first")
    h_old = P.opaque_height(old_ready(cls))
    jobs = ["a1"] + sorted(j for j in by_job if j != "a1")
    split, pix, det, log, k_used, k_raw = [], [], [], [], {}, {}
    nat_h: dict[str, float] = {}
    kk: dict[tuple[str, str], float] = {}   # D-HW42: a key's own render px per native px, where its job gives one
    gpx = None
    errors: list[str] = []
    hand_m: dict[str, np.ndarray] = {}      # pass RA: per job, the hand-coloured figure px (a rod hidden behind a prop)
    bare_src: dict[str, tuple] = {}
    bare_rep: dict[str, dict] = {}
    from gen import hero_hw_dual as DU
    off_raw: dict[str, np.ndarray] = {}     # pass RA3: per job, the second rod's render; per key, its grip as read
    off_rel: dict[str, dict] = {}
    for job in jobs:
        r = by_job[job]
        lay = r["layout"]
        for key, o in (r.get("key_files") or {}).items():
            if o.get("box"):     # D-HW44: a key redrawn in another file sits in its own box (guide px)
                lay = {**lay, "boxes": {**lay["boxes"], key: o["box"]}}
                log.append(f"{cls}/{key.lower()}: read from {Path(o['file']).name} in the box {o['box']} (recipe `key_files`)")
            else:
                log.append(f"{cls}/{key.lower()}: read from {Path(o['file']).name} (recipe `key_files`)")
        raw = source(r)
        scheme = r.get("marker", "halves")
        rs = raw.shape[1] / lay["canvas"][0]
        if r.get("second_rod"):     # pass RA3: a dual class's two rods are read apart (gen/hero_hw_dual.py)
            raw, off_raw[job] = DU.split(raw, r["second_rod"], float(lay["scale"]) * rs)
        fg = C.figure_mask(raw)
        mark = _marker_all(raw, fg, scheme)
        rgb, fgc = raw, fg & ~mark
        if scheme == "rod":
            # the full rod lies over the body where the weapon is held in front: its px with figure on both sides are
            # filled from the sides before the cut (k from the guide's scale: the fill span only)
            rgb, filled = GR.erase(raw, fg, mark, float(lay["scale"]) * rs)
            fgc = fg & ~(mark & ~filled)
            log.append(f"{cls}/{job}: rod copy; {int(filled.sum())} render px of rod over the figure filled")
        boxes = C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0]))
        masks, rep = C.assign(fgc, boxes, list(lay["keys"]))
        if r.get("bare"):   # D-HW44: these keys' bodies come from the sheet's bare copy (gen/hero_hw_bare.py)
            from gen import hero_hw_bare as HB
            rows = r["bare"] if isinstance(r["bare"], list) else [r["bare"]]     # one copy, or one per group of keys
            bare_src[job] = [(o, *HB.load(HERE, r, o, lay, (rgb.shape[1], rgb.shape[0]), rec)) for o in rows]
        # pass RA: a new class's keys are measured on their bodies (the bare copy's figures)
        body_m = {**masks, **{x: m for _o, _rgb, mb in bare_src.get(job, []) for x, m in mb.items()}} if new else {}
        if job == "a1":
            k, why = P.scale(C.height(masks["READY"]), float(lay["scale"]) * rs, h_old)
            if new:     # one scale for the class: sheet A's keys against the model's (the guide's) heights
                k, why = NC.class_scale(float(lay["scale"]) * rs, body_m, lay, k, why, FOOT)
                modelled = bool(lay.get("model_heights"))
            gpx = k / rs
        elif lay.get("k_from"):
            # repair D: a hand redraw copies its keys' px out of one recorded job, so it keeps that job's scale (its
            # keys' heights may change: an erased stub above a fist is no reason to re-size the figure)
            k, why = k_raw[lay["k_from"]], f"its source job {lay['k_from']}'s render px per native px"
        elif lay.get("heights"):
            # D-HW42: a sheet drawn on its own canvas at its own size (specs/chatgpt_hero_sprites.md) is sized from
            # the native heights its layout names per key (the earlier approved sheet's), the median over each of
            # its `k_groups` (rows of one sheet drawn at different sizes); default one group
            k, why = None, "the layout's native heights (D-HW42)"
            for grp in lay.get("k_groups") or [list(lay["keys"])]:
                kg = float(np.median([C.height(masks[x]) / float(lay["heights"][x]) for x in grp]))
                for x in grp:
                    kk[(job, x)] = kg
            k = float(np.median([kk[(job, x)] for x in lay["keys"]]))
            if r.get("k_lock"):
                # D-HW44: a job one of whose keys is re-read from another rod copy keeps the scale it was approved
                # at (the redrawn key's height would move the median and re-size every key of the job)
                k, why = float(r["k_lock"]), "the job's approved scale (recipe `k_lock`)"
                for x in lay["keys"]:
                    kk[(job, x)] = k
        else:
            k, why = gpx * rs, "a1's render px per guide px"
            if new and modelled:     # ... unless the sheet was drawn at another size than sheet A (both against
                k, why = NC.sheet_scale(k, body_m, lay, why)       # the model: a class sized to its cell has no measure)
            seen = [C.height(masks[x]) / nat_h[x] for x in lay["keys"] if x in nat_h and nat_h[x] > 0]
            if seen and not r.get("fix_of"):     # (a new class's fix render is sized as a sheet is: the pose may differ)
                # D-HW32: a fix job redraws keys an earlier job drew; ChatGPT draws them at its own size (P2: 11-13 %
                # smaller), so the job is sized from those keys' earlier native heights when that differs by > 6 %
                kf = float(np.median(seen))
                if abs(kf / k - 1.0) > FIX_SCALE_TOL:
                    k, why = kf, f"the job's own size: its keys' earlier heights ({len(seen)} keys, {kf / (gpx * rs):.3f}x a1's)"
        for x in lay["keys"] if new else []:
            # pass RA: a key too tall or too wide for the cell is sized down to fit (logged; past FIT_MAX an error)
            f = NC.fit_key(body_m[x], kk.get((job, x), k), CELL, FOOT)
            if f > 1.0:
                kk[(job, x)] = kk.get((job, x), k) * f
                log.append(f"{cls}/{x.lower()}: sized down x{1 / f:.3f} to fit the {CELL[0]}x{CELL[1]} cell")
                if f > NC.FIT_MAX and x in (r.get("oversize") or ()):
                    # the recipe row's `oversize` keys: a logged drawing fault, sized down as far as it takes (the
                    # user's rule: never reject a pose only for size) until a fix render replaces the key
                    log.append(f"{cls}/{x.lower()}: OVERSIZE: {f:.2f}x too big for the cell, past the {NC.FIT_MAX} limit (recipe `oversize`)")
                elif f > NC.FIT_MAX and (job, x) not in fixed:     # (a key a fix render replaces is not judged)
                    errors.append(f"{cls}/{x.lower()}: {f:.2f}x too big for the cell (max {NC.FIT_MAX}: redraw the key)")
        for x, f in (lay.get("key_scale") or {}).items():
            # D-HW42b: a key drawn a few % too big for the 80 px cell (a raised arm, a figure lying down) is sized
            # down by its layout's factor (render px per native px times f), logged
            kk[(job, x)] = kk.get((job, x), k) * float(f)
            log.append(f"{cls}/{x.lower()}: sized by the layout's key_scale {f}")
        for x in lay["keys"]:
            nat_h[x] = C.height(masks[x]) / kk.get((job, x), k)
        k_raw[job] = k
        k_used[job] = {"k": round(k, 4), "why": why, "pieces": rep["pieces"], "specks": rep["specks"]}
        split.append((job, rgb, fg, mark, masks, boxes, k, lay, raw, scheme))
        if new and rec.get("hand_colours") and rec.get("palette"):
            hand_m[job] = NC.hand_mask(raw, fg & ~mark, rec)
        for x in lay["keys"]:
            pix.append(rgb[masks[x]])
        if not rec.get("palette"):   # only an unlocked sheet's palette reads the small features (half a check's time)
            det.append(C.detail_px(rgb, [masks[x] for x in lay["keys"]], k))
    from gen import pixelize as PX
    if rec.get("palette"):          # plan 11 (D-HW24): locked at the first approval; a fix job maps onto it
        pal = np.array(rec["palette"], np.uint8)
    else:
        pal = PX.sheet_palette(pix, COLORS, SEED, detail_px=np.concatenate(det))
    figs, grips, fills, heights, kinds = {}, {}, {}, {}, {}
    fists: list[str] = []
    tctx: dict[str, dict] = {}      # D-HW42: what a type copy's grip is read against (hero_hw_types.type_grips)
    last = {x: sp[0] for sp in split for x in sp[7]["keys"]}   # jobs run a1 first, then in order: a fix job's key wins
    for job, rgb, fg, mark, masks, boxes, k_job, lay, raw, scheme in split:
        for x in lay["keys"]:
            k = kk.get((job, x), k_job)
            if last[x] != job:   # D-HW32: a key a later job redrew is read from that job only (its grip, errors, figure)
                continue
            name = x.lower()
            kind = (rec.get("grips") or {}).get(name, {}).get("kind") or lay["grips"][x]
            kinds[name] = kind
            f = _main_piece(C.native(rgb, masks[x], k, pal))
            figs[name] = f
            heights[name] = P.opaque_height(f)
            if kind == "fist":      # D-HW42: no weapon, no marker: the grip is the drawn fist's, after the hand colours
                fists.append(name)
                continue
            try:
                if kind == GF.KIND:     # pass RA: a rod no hand holds, the key's by its layout box (hero_grip_float.py)
                    g = GF.find(raw, fg, boxes[x], k, f"{cls}/{name}", tip=(by_job[job].get("rod_angles") or {}).get(x))
                elif scheme == "rod":
                    # D-HW42b: a recipe row's `known: [x, y]` (the job sheet's render px) names the fist where the
                    # rod's own gaps cannot (a guard left on the rod, cyan at both ends)
                    kn = ((rec.get("grips") or {}).get(name) or {}).get("known")
                    g = GR.find(raw, fg, boxes[x], kind, k, f"{cls}/{name}", PRIOR.get(name), own=masks[x],
                                **({"known": tuple(kn)} if kn else {}),
                                **({"hand": hand_m[job] & masks[x]} if job in hand_m else {}), hidden=new,
                                tip=(by_job[job].get("rod_angles") or {}).get(x))
                else:
                    g = G.find(rgb, fg, boxes[x], kind, k, f"{cls}/{name}", PRIOR.get(name))
            except G.GripError as e:
                o = (rec.get("grips") or {}).get(name) or {}
                if o.get("stow"):
                    # D-HW32 (9): a stowed key holds no weapon, so a redraw with an empty fist has nothing to read
                    log.append(f"{cls}/{name}: no marker ({e}); stowed, no grip needed")
                    continue
                if o.get("lock") and "at" in o and "angle" in o and kind in ("front", "back", "two_hand"):
                    # D-HW32: the drawing is good but its marker stick cannot be read; a person placed and locked
                    # the grip (final cell px), so the marker is only erased (its px are already out of the mask)
                    log.append(f"{cls}/{name}: marker unread ({e}); the recipe's locked hand-marked grip stands")
                    grips[name] = {"at": [0.0, 0.0], "angle": float(o["angle"]), "hand": "n",
                                   "z": "back" if kind == "back" else "front", "residual": 0.0, "marker_unread": True}
                    if kind == "two_hand":
                        grips[name].update({"two_hand": True, "second": [0.0, 0.0]})
                    continue
                errors.append(str(e))
                continue
            log += g["log"]
            body = fg & ~mark
            fills[name] = G.fill_count(g["marker"], body, k)
            if scheme == "rod":
                # the rod copy's erase fills the figure behind the rod itself (GR.erase); its length is logged as a
                # check against the weapon sprite's
                log.append(f"{cls}/{name}: rod {g['length']} px, {g['over_body']:.0%} over the figure")
            elif fills[name] > G.FILL_MAX:
                errors.append(f"{cls}/{name}: the marker erase needs {fills[name]} fills (max {G.FILL_MAX})")
            ox, oy = _crop_origin(masks[x], k)
            tc = lambda px, py: [round((px - ox) / k + 1, 2), round((py - oy) / k + 1, 2)]   # noqa: E731
            if scheme == "rod" and (g["drop"] or g["grips"]):
                q = g["drop"] or g["grips"][0]
                tctx[name] = {"job": job, "key": x, "mask": masks[x], "k": k, "kind": kind, "raw": (q["x"], q["y"]),
                              "cell": tc(q["x"], q["y"]), "angle": q["angle"], "frac": g.get("frac")}
            if job in off_raw and x in by_job[job]["second_rod"]["keys"] and (g["drop"] or g["grips"]):
                by = ((rec.get("grips") or {}).get(name) or {}).get("off_known")     # hand-set: the off fist is by this point
                q, o = g["drop"] or g["grips"][0], DU.read(off_raw[job], boxes[x], masks[x], kind, k, f"{cls}/{name}", log, known=by)
                if o:   # kept as its offset from the main grip: the two are on one body and are placed together
                    a, b = tc(o["x"], o["y"]), tc(q["x"], q["y"])
                    off_rel[name] = {"d": (a[0] - b[0], a[1] - b[1]), "angle": o["angle"],
                                     "z": "back" if o["drop"] else NC.layer(o["over_len"], o["behind"])}
                else:
                    errors.append(f"{cls}/{name}: the second rod is not read (redraw the key)")
            if g["drop"]:
                grips[name] = {"drop": {"at": tc(g["drop"]["x"], g["drop"]["y"]), "angle": g["drop"]["angle"],
                                        "length": g["drop"]["length"]}, "z": "back", "residual": g["residual"]}
            elif g["grips"]:
                z = {"front": "front", "back": "back", "two_hand": "front", "guided": "front", GF.KIND: "front"}[kind]
                gs = [{"at": tc(q["x"], q["y"]), "angle": q["angle"], "hand": q["hand"]} for q in g["grips"]]
                grips[name] = {**gs[0], "z": z, "residual": g["residual"]}
                if ((rec.get("grips") or {}).get(name) or {}).get("flip"):
                    # D-HW42b: a rod drawn with cyan at both ends, its tip read at the wrong one: turned end for end
                    grips[name]["angle"] = round((grips[name]["angle"] + 180.0) % 360.0, 2)
                    log.append(f"{cls}/{name}: the rod's tip turned to the other end (recipe `flip`)")
                if scheme == "rod":
                    grips[name].update({"rod": True, "rod_length": g["length"]})
                    if kind == GF.KIND:     # no hand, no layer rule: the engine's float place draws it in front
                        grips[name]["float"] = True
                    elif new:   # pass RA: the layer is the drawing's (a rod over the figure: in front; else behind)
                        grips[name]["z"] = NC.layer(g.get("over_len"), g.get("behind"))
                        log.append(f"{cls}/{name}: {g.get('over_len')} px of rod over the figure, "
                                   f"{g.get('behind', 0.0)} px hidden behind it: held {grips[name]['z']}")
                        grp = (by_job[job].get("key_groups") or {}).get(x)
                        if grp:  # the key's rod is drawn as another group's (a move of that group): its own row
                            grips[name]["types"] = {grp: NC.own_group(grips[name], g)}
                            log.append(f"{cls}/{name}: the rod drawing holds a `{grp}` rod: the {grp} group's row")
                            zo = ((rec.get("types_z") or {}).get(grp) or {}).get(name)   # hand-set, as a copy's row
                            if zo in ("front", "back") and zo != grips[name]["types"][grp]["z"]:
                                log.append(f"{cls}/{name}: {grp}: read as held {grips[name]['types'][grp]['z']}; "
                                           f"the recipe's `types_z` says {zo}")
                                grips[name]["types"][grp]["z"] = zo
                    if rec.get("base", "sword") != "sword" and g.get("frac") is not None:
                        grips[name]["frac"] = g["frac"]     # D-HW42b: the base rod is the class's pole (its `mid`)
                if kind == "two_hand":
                    grips[name]["two_hand"] = True
                    grips[name]["second"] = gs[1]["at"]
                if kind == "guided":
                    grips[name]["guided"] = True
    bare_rows = [(job, *row) for job, rows in bare_src.items() for row in rows]
    ready_rod = figs["ready"] if any("READY" in mb for _j, _o, _rgb, mb in bare_rows) else None
    for job, o_b, rgb_b, masks_b in bare_rows:
        # D-HW44: the body from the bare copy at the job's own scale, the rod copy's grip moved onto it
        from gen import hero_hw_bare as HB
        for x, m in masks_b.items():
            if last[x] == job and x.lower() in figs:
                # `bare.key_scale`: a bare figure drawn a little taller than the rod copy's (a fist raised higher) is sized down
                kb = kk.get((job, x), k_raw[job]) * float((o_b.get("key_scale") or {}).get(x, 1.0))
                # `bare.palette_skip`: palette colours this copy must not take (a render whose shadows spill the
                # background's magenta would land on the palette's purples); its px take the nearest other colour
                skip = {tuple(c) for c in o_b.get("palette_skip") or []}
                pal_b = np.array([c for c in pal if tuple(int(v) for v in c) not in skip], np.uint8) if skip else pal
                fb = _main_piece(C.native(rgb_b, m, kb, pal_b))
                bare_rep[x.lower()] = HB.swap(cls, x.lower(), figs, fb, grips, HB.check_colours(rec), log,
                                              wide=HB.wide_key(rec, o_b, x))
                heights[x.lower()] = P.opaque_height(fb)
    for n in rec.get("mirror") or []:
        # D-HW19: a key drawn facing the wrong way is mirrored (the facing_fix `mirror: figure` precedent), its grip too
        figs[n] = figs[n][:, ::-1].copy()
        w = figs[n].shape[1]
        g = grips.get(n)
        if g:
            gg = g["drop"] if "drop" in g else g
            gg["at"] = [round(w - gg["at"][0], 2), gg["at"][1]]
            gg["angle"] = round((180.0 - gg["angle"]) % 360.0, 2)
            if "second" in g:
                g["second"] = [round(w - g["second"][0], 2), g["second"][1]]
        log.append(f"{cls}/{n}: mirrored (recipe `mirror`, D-HW19)")
    if new and rec.get("unplayed"):     # RA-I-116: a move the class no longer plays is not imported (its renders stay)
        from gen import hero_hw_newmoves as NMV
        gone = NMV.drop_unplayed(rec, figs, grips, fills, heights, kinds, tctx, off_rel, bare_rep)
        fists = [n for n in fists if n not in gone]
        log.append(f"{cls}: unplayed moves {rec['unplayed']}: {len(gone)} keys not imported ({', '.join(gone)})")
    names = NC.order(ORDER, figs, rec)
    placed, info = place(figs, names, errors, cls, ready_rod)
    frames = dict(zip(names, placed))
    for n, (tx, ty) in zip(names, info["offsets"]):
        g = grips.get(n)
        if not g:
            continue
        sh = lambda p: [round(p[0] + tx, 2), round(p[1] + ty, 2)]   # noqa: E731
        if "drop" in g:
            g["drop"]["at"] = sh(g["drop"]["at"])
        else:
            g["at"] = sh(g["at"])
            if "second" in g:
                g["second"] = sh(g["second"])
            o = (rec.get("grips") or {}).get(n) or {}
            if "at" in o:    # plan 2.4's logged last resort: a hand-marked grip (final cell px)
                g.update({kk: o[kk] for kk in ("at", "second", "angle") if kk in o})
                if "placed" in o:   # D-HW32: the key's placement offset the grip was marked on; a new READY re-places
                    ddx, ddy = tx - o["placed"][0], ty - o["placed"][1]   # every key, and the mark moves with its key
                    if ddx or ddy:
                        g["at"] = [round(g["at"][0] + ddx, 2), round(g["at"][1] + ddy, 2)]
                        if "second" in o:
                            g["second"] = [round(o["second"][0] + ddx, 2), round(o["second"][1] + ddy, 2)]
                        log.append(f"{cls}/{n}: the key moved {ddx:+g}, {ddy:+g} since its grip was marked: the grip follows")
                g["hand_marked"] = True
                log.append(f"{cls}/{n}: hand-marked grip {o}")
            if "z" in o:
                g["z"] = o["z"]
            if o.get("lock"):  # plan 11: a person placed this grip (the hand's colours fail here): point and angle stand
                g["lock"] = True
            if "prior" in o:  # plan 11: the recipe's own brief angle for this key (the hand still sets the axis)
                g["prior"] = float(o["prior"])
    DU.settle(grips, off_rel, log, cls, {n: o["off_z"] for n, o in (rec.get("grips") or {}).items() if "off_z" in o})
    from gen import hero_holes as HO
    for n, g in grips.items():   # the marker stick's cut through the fist leaves a hole: filled (plan 11)
        if "drop" not in g and n in frames and not GF.is_float(g):
            frames[n] = HO.fill_near(frames[n], [g.get("at"), g.get("second")], log, f"{cls}/{n}")
    # HW-S WP8a: the native patch layer (gen/hero_hw_patch.yaml), after `place` and the hole fill, before the hand fit;
    # `patch=False` is the unpatched cut gate G13 compares the approved sheet with
    from gen import hero_hw_patch as HPA
    bad, info["patches"] = HPA.apply(cls, frames, log, HERE) if patch else ([], {})
    errors += bad
    # D-HW42: before the hand fit, so a sword grip the type copies moved is then slid onto its drawn fist
    if any(r.get("rods") for r in rec["renders"]):
        from gen import hero_hw_types as HT
        from gen import wip
        if rec.get("mirror"):
            raise SystemExit(f"{cls}: `mirror` with type rod copies is not supported (D-HW42)")
        info["types_table"] = HT.type_grips(cls, rec, by_job, tctx, grips, log, errors,
                                            wip.wip_dir("review", "hw", f"{cls}-types"))
    hand_cols = fit_hands(cls, frames, grips, rec, log)
    if fists:
        from gen import hero_hw_types as HT
        HT.fist_grips(cls, frames, grips, [n for n in fists if n in frames], hand_cols, PRIOR, log, errors)
    # D-HW44: weapon remnants a rod copy kept (a guard's ears at the fist, a staff or streak across the body) are
    # erased / repainted by the recipe's `clean` rows (gen/hero_hw_clean.py), on the placed key at its fitted grip, logged per key
    if rec.get("clean"):
        from gen import hero_hw_clean as HCL
        for n, row in rec["clean"].items():
            g = grips.get(n)
            if n not in frames or not g or "drop" in g:
                errors.append(f"{cls}/{n}: a `clean` row for a key with no cut frame or no held grip")
                continue
            frames[n], cnt = HCL.apply(frames[n], g, row, hand_cols)
            if not cnt:
                errors.append(f"{cls}/{n}: the `clean` row {row} changes nothing")
            log.append(f"{cls}/{n}: {cnt} px of weapon remnant cleaned (recipe `clean` {row}, D-HW44)")
    for n, g in grips.items():
        if "drop" not in g and not GF.is_float(g):
            g["fist"] = fist_patch(frames[n], g)
    from gen import hero_bridge_rows as BR
    from gen import hero_drawn as HD
    # repair E1: bridge / drop rows; any other row that is not a drawn key's (a typo, an alias, a row that changes
    # nothing) is an error, so `approve` refuses the sheet
    info["bridge_grips"], bad = BR.collect(cls, rec.get("grips"), HD.table(names), names, grips)
    errors += bad
    if rec.get("scheme") == "rod":
        info["rod_scheme"] = {"base": rec.get("base", "sword")}
    if new:
        info["rod_scheme"].update({"form": "newclass", "groups": list(rec.get("groups") or []),
                                   **({"fallback_group": rec["fallback_group"]} if rec.get("fallback_group") else {}),
                                   **({"chain": True} if rec.get("fallback_group") and NC.chain_class(cls) else {}),
                                   **({"regroup": rec["regroup"]} if rec.get("regroup") else {}),
                                   **NC.shared_scheme(rec)})
        info["newclass"] = {"moves": NC.move_ids(names), **({"partial": NC.partial(rec)} if NC.partial(rec) else {})}
    if bare_rep:
        info["bare"] = bare_rep
    info.update({"hand_colours": hand_cols, "class": cls, "k": k_used, "old_ready_height": h_old, "native_heights": heights, "grips": grips,
                 "kinds": kinds, "fills": fills, "palette": [[int(v) for v in c] for c in pal], "log": log,
                 "errors": errors, "poses": names})
    return frames, info


def fit_hands(cls: str, frames: dict, grips: dict, rec: dict, log: list[str]) -> list[list[int]]:
    """Plan 11: each grip moved to its drawn fist and angled by its hand (hero_hand), the busy-hand keys stowed."""
    from gen import hero_hand as HH
    cols = rec.get("hand_colours") or ([] if GF.no_hands(rec) else HH.colours(frames, grips))
    loop_keys = ("walk_a", "walk_b", "walk_c", "walk_d")          # a looping cycle with READY: they lean toward READY's blade (no flips)
    for n in sorted(grips, key=lambda k: (k in loop_keys, ORDER.index(k) if k in ORDER else 99)):
        g = grips[n]
        if (n in HH.STOW and not g.get("rod")) or ((rec.get("grips") or {}).get(n) or {}).get("stow"):   # D-HW42: a rod copy draws what the hand holds
            del grips[n]
            log.append(f"{cls}/{n}: stowed (the gripping hand is busy)")
            continue
        if "drop" in g:
            continue
        if g.get("lock") or GF.is_float(g):     # (a floating rod has no hand to fit: its point and angle stand)
            g["fit"] = {"ok": True, "forearm": None, "prox": list(g["at"]), "offset": 0.0, "align": "locked", "n": 0}
            log.append(f"{cls}/{n}: floating grip {[float(v) for v in g['at']]} at {g['angle']} deg" if GF.is_float(g)
                       else f"{cls}/{n}: locked grip {g['at']} at {g['angle']} deg")
            continue
        h = HH.settle(frames[n], g["at"], cols)
        if not h["ok"]:
            seed = axis_fist(frames[n], g["at"], g["angle"], cols)
            if seed is not None:
                h2 = HH.settle(frames[n], seed, cols)
                if h2["ok"]:
                    log.append(f"{cls}/{n}: the marker grip {g['at']} missed the hand; its fist found along the rod at {seed}")
                    h = h2
        if not h["ok"]:
            log.append(f"{cls}/{n}: hand not found ({h['why']}): the marker grip kept")
            g["fit"] = {"ok": False, "why": h["why"]}
            if not g.get("rod") and not n.startswith(("kneel", "down", "punch_")):     # never through the floor, hand or no hand
                g["angle"], _ = HH.solve(h, g.get("prior", PRIOR.get(n, g["angle"])), floor=(g["at"][1], FOOT - 1))
            continue
        if g.get("rod") and not g.get("hand_marked"):
            # a full rod's line is the drawn weapon's: its angle stands; the grip slides along it to the fist found
            r = np.radians(g["angle"])
            u = np.array([-np.cos(r), -np.sin(r)])
            s_ = float(np.dot(np.array(h["fist"]) - np.array(g["at"]), u))
            s_ = max(-ROD_SLIDE, min(ROD_SLIDE, s_))
            if rec.get("form") == "newclass":
                # pass RA: bare arms and legs are the hand's colours, so the hand fit's fist may be an elbow or a
                # knee: the grip slides to the middle of the hand-coloured run it sits in on the rod's own line
                from gen import hero_hw_newclass as NC
                s_ = NC.line_slide(frames[n], g["at"], u, cols)
            at = [round(float(g["at"][0] + u[0] * s_), 2), round(float(g["at"][1] + u[1] * s_), 2)]
            if "second" in g:
                g["second"] = [round(float(g["second"][0] + at[0] - g["at"][0]), 2), round(float(g["second"][1] + at[1] - g["at"][1]), 2)]
            g["at"] = at
            hand_ang, _o = HH.solve(h, g["angle"], HH.ALIGN.get(n, "perp"))
            dev = abs(((hand_ang - g["angle"] + 180) % 360) - 180)
            if dev > ROD_HAND_DEV:
                log.append(f"{cls}/{n}: the rod's {g['angle']:.0f} deg is {dev:.0f} deg off the hand solver's {hand_ang:.0f}"
                           " (rod kept; review the hold)")
            g["fit"] = {"ok": True, "forearm": h["forearm"], "prox": h["prox"], "offset": 0.0, "align": "rod",
                        "n": h["n"], "slide": round(s_, 2)}
            continue
        if g.get("hand_marked"):
            h = {**h, "fist": list(g["at"])}            # the marked point stands; only the angle is the hand's
        dx, dy = h["fist"][0] - g["at"][0], h["fist"][1] - g["at"][1]
        g["at"] = list(h["fist"])
        if "second" in g:
            g["second"] = [round(g["second"][0] + dx, 2), round(g["second"][1] + dy, 2)]
        align = HH.ALIGN.get(n, "perp")
        line = HH.two_hand_line(g["at"], g.get("second")) if g.get("two_hand") else None
        if line is not None:
            # two fists on one grip: the blade runs along the line through both, the brief picks the end
            h = {**h, "forearm": line}
            align = "along_line"
        prior = grips["ready"]["angle"] if n in loop_keys and "ready" in grips else g.get("prior", PRIOR.get(n, g["angle"]))
        floor = (g["at"][1], FOOT - 1) if not n.startswith(("kneel", "down", "punch_")) else None
        ang, off = HH.solve(h, prior, align, floor=floor)    # the brief picks the side and the lean; never the floor
        g["angle"] = ang
        g["fit"] = {"ok": True, "forearm": h["forearm"], "prox": h["prox"], "offset": off,
                     "align": align, "n": h["n"]}
    return cols


ROD_SLIDE = 4.0    # native px a rod grip may slide along its rod to the fist the hand fit finds
ROD_HAND_DEV = 45.0   # deg: a rod this far off the hand solver's angle is logged for review
AXIS_PERP = 3.0    # native px off the marker's line a fist pixel may sit (P2: a rod drawn below its fist)
AXIS_ON_HAND = 1.5  # native px: a grip this near a hand px is on it (the lint's HAND_R)
AXIS_REACH = 22.0  # native px along the line the fist is looked for, either way


def axis_fist(cell: np.ndarray, at, angle: float, cols) -> list[float] | None:
    """P2 (D-HW31): the marker grip landed off the hand (the rod's far end on the robe). The hand-coloured piece the
    rod's line runs through, nearest the grip along it; its centroid seeds the hand fit. None when no piece is there."""
    import math
    from gen import hero_hand as HH
    from gen.monster_sheet_cut import label8
    m = HH._mask(cell, cols)
    lab, k = label8(m)
    if not k:
        return None
    ys0, xs0 = np.nonzero(m)
    if float(((xs0 + 0.5 - at[0]) ** 2 + (ys0 + 0.5 - at[1]) ** 2).min()) ** 0.5 <= AXIS_ON_HAND:
        return None                 # the grip is on the hand (only its fit failed): it stands
    ux, uy = -math.cos(math.radians(angle)), -math.sin(math.radians(angle))
    ys, xs = np.nonzero(m)
    px, py = xs + 0.5 - at[0], ys + 0.5 - at[1]
    t = px * ux + py * uy
    perp = np.abs(px * uy - py * ux)
    ok = (perp <= AXIS_PERP) & (np.abs(t) <= AXIS_REACH)
    if not ok.any():
        return None
    best = {}
    for i in np.nonzero(ok)[0]:
        c = lab[ys[i], xs[i]]
        best[c] = min(best.get(c, 1e9), abs(float(t[i])))
    c = min(best, key=best.get)
    cy, cx = np.nonzero(lab == c)
    return [round(float(cx.mean()) + 0.5, 2), round(float(cy.mean()) + 0.5, 2)]


SLIDE_MAX = 16   # native px a wide key (a lunge) may slide in off its foot anchor to stay inside the cell


CYCLE_KEYS = ("walk_", "run_")   # D-HW44: the keys placed by the body anchor
BODY_TOP = 0.4                   # ... the top share of the figure's height that is its head and shoulders


def body_anchor(f: np.ndarray) -> float:
    """D-HW44: the x centroid of the opaque px in the top BODY_TOP of the figure's height (head and shoulders: the
    legs and arms swing, the bounding box and the foot anchor with them)."""
    a = f[..., 3] > 0
    ys = np.nonzero(a.any(1))[0]
    top = a[ys[0]:ys[0] + max(1, int(round((ys[-1] - ys[0] + 1) * BODY_TOP)))]
    return float(np.nonzero(top)[1].mean())


def place(figs: dict, names: list[str], errors: list[str], cls: str, ref: np.ndarray | None = None) -> tuple[list[np.ndarray], dict]:
    """Every key in the 80 x 80 cell: the ready centred, each key's foot anchor on the ready's, its lowest row on FOOT;
    a key overhanging a side slides in by at most SLIDE_MAX (logged); one that still does not fit is an error."""
    r = figs["ready"] if ref is None else ref    # D-HW44: the rod copy's READY still anchors the sheet when READY's body is a bare copy's
    x0, _, x1, _ = P._box(r)
    ax = P.foot_anchor(r) + (CELL[0] // 2 - (x0 + x1 + 1) // 2)
    out, offs, slid = [], [], {}
    # D-HW44: a walk / run key is placed by its body, not its feet (the stride moves the foot anchor by up to 27 px
    # from frame to frame): its body anchor sits on the READY's, so the figure holds still through the cycle
    body_x = body_anchor(r) + (ax - P.foot_anchor(r))
    for n in names:
        f = figs[n]
        bx0, by0, bx1, by1 = P._box(f)
        tx, ty = int(round(ax - P.foot_anchor(f))), FOOT - by1
        if n.startswith(CYCLE_KEYS) or (n == "ready" and ref is not None):   # a bare READY sits body on body with the rod copy's
            tx = int(round(body_x - body_anchor(f)))
        over = max(0, 1 - (bx0 + tx)) - max(0, bx1 + tx - (CELL[0] - 2))
        if over and abs(over) <= SLIDE_MAX:
            tx += over
            slid[n] = over
        if bx0 + tx < 1 or bx1 + tx > CELL[0] - 2 or by0 + ty < 1:
            errors.append(f"{cls}/{n}: does not fit the {CELL[0]}x{CELL[1]} cell (x {bx0 + tx}..{bx1 + tx}, top {by0 + ty})")
            tx = max(1 - bx0, min(tx, CELL[0] - 2 - bx1))
            ty = max(ty, 1 - by0)
        a = np.zeros((CELL[1], CELL[0], 4), np.uint8)
        h, w = min(by1 + 1, CELL[1] - ty) - by0, min(bx1 + 1, CELL[0] - tx) - bx0
        a[ty + by0:ty + by0 + h, tx + bx0:tx + bx0 + w] = f[by0:by0 + h, bx0:bx0 + w]
        out.append(a)
        offs.append((tx, ty))
    return out, {"offsets": offs, "anchor_x": round(ax, 2), "slid": slid}


def fist_patch(cell: np.ndarray, g: dict, r: float = 3.0) -> list[list[int]]:
    """The gripping fist's px (front and two-hand grips): opaque px within r of a grip point and 3 px of its line."""
    if g["z"] != "front":
        return []
    import math
    a = math.radians(g["angle"])
    d = np.array([-math.cos(a), -math.sin(a)])
    ys, xs = np.nonzero(cell[..., 3] > 0)
    out = set()
    for pt in [g["at"]] + ([g["second"]] if "second" in g else []):
        q = np.stack([xs - pt[0], ys - pt[1]], 1)
        along = q[:, 0] * d[0] + q[:, 1] * d[1]
        perp = q[:, 0] * -d[1] + q[:, 1] * d[0]
        sel = (np.abs(along) <= r) & (np.abs(perp) <= 3.0)
        out |= {(int(x), int(y)) for x, y in zip(xs[sel], ys[sel])}
    return sorted([list(p) for p in out])


def sheet(frames: dict[str, np.ndarray], names: list[str]) -> Image.Image:
    rows = (len(names) + COLS - 1) // COLS
    out = np.zeros((rows * CELL[1], COLS * CELL[0], 4), np.uint8)
    for i, n in enumerate(names):
        c, r = i % COLS, i // COLS
        out[r * CELL[1]:(r + 1) * CELL[1], c * CELL[0]:(c + 1) * CELL[0]] = frames[n]
    return Image.fromarray(out, "RGBA")


def meta(info: dict) -> dict:
    return {"backend": "user", "tool": TOOL, "pass": "HW", "faces": "left", "cell": list(CELL), "foot_row": FOOT,
            "grid": list(CELL), "layout": [COLS, (len(info["poses"]) + COLS - 1) // COLS],
            "poses": info["poses"], "grips": info["grips"], "palette": info["palette"], "hand_colours": info["hand_colours"], "k": info["k"],
            "old_ready_height": info["old_ready_height"], "native_heights": info["native_heights"],
            # repair E1: written only when the recipe has a bridge row, so a sheet without one stays byte-identical
            **({"bridgeGrips": info["bridge_grips"]} if info.get("bridge_grips") else {}),
            # HW-S WP8a: the keys a native patch changed (hero_hw_patch.yaml); written only for a patched class
            **({"patches": info["patches"]} if info.get("patches") else {}),
            # D-HW44: the keys whose body is the bare copy's, each with its check row (gen/hero_hw_bare.py)
            **({"bare": info["bare"]} if info.get("bare") else {}),
            # D-HW42b: a class imported from rod copies whose type copies are not all drawn yet (recipe `scheme: rod`,
            # `base`: the weapon type its sheets carry); written only for such a class
            **({"rod_scheme": info["rod_scheme"]} if info.get("rod_scheme") else {}),
            # pass RA E14: a new class's sheet (gen/hero_hw_newclass.py): the moves it draws, and what is not imported yet
            **(info.get("newclass") or {})}


def review(cls: str, frames: dict, info: dict, out: Path, s: int = 4) -> Path:
    import math
    out.mkdir(parents=True, exist_ok=True)
    names = info["poses"]
    old = old_ready(cls)
    tiles = [("OLD ready", old)] + [(n, frames[n]) for n in names]
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    W, H = CELL[0] * s + 12, CELL[1] * s + 28
    im = Image.new("RGB", (cols * W, rows * H), (40, 40, 48))
    dr = ImageDraw.Draw(im)
    for i, (n, a) in enumerate(tiles):
        x, y = (i % cols) * W + 6, (i // cols) * H + 22
        big = Image.fromarray(a, "RGBA").resize((CELL[0] * s, CELL[1] * s), Image.Resampling.NEAREST)
        dr.rectangle([x, y, x + CELL[0] * s - 1, y + CELL[1] * s - 1], fill=(255, 0, 255))   # magenta review bg
        im.paste(big, (x, y), big)
        dr.line([x, y + int((FOOT + 1) * s), x + CELL[0] * s, y + int((FOOT + 1) * s)], fill=(0, 230, 230))
        g = info["grips"].get(n)
        lab = n
        if g:
            p = g["drop"]["at"] if "drop" in g else g["at"]
            ang = g["drop"]["angle"] if "drop" in g else g["angle"]
            px, py = x + p[0] * s, y + p[1] * s
            ex, ey = px - math.cos(math.radians(ang)) * 14 * s, py - math.sin(math.radians(ang)) * 14 * s
            dr.line([px, py, ex, ey], fill=(255, 255, 0), width=3)
            dr.ellipse([px - 6, py - 6, px + 6, py + 6], outline=(0, 255, 255), width=3)
            lab += f"  {g['z']} {ang:.0f}"
        dr.text((x, y - 18), lab, fill=(230, 230, 230))
    p = out / f"{cls}_hw_review.png"
    im.save(p)
    (out / f"{cls}_hw_info.json").write_text(json.dumps({k: v for k, v in info.items() if k != "palette"}, indent=1))
    return p


def approve(cls: str) -> list[Path]:
    frames, info = cut(cls)
    if info["errors"]:
        raise SystemExit("hero_hw: not approved:\n  " + "\n  ".join(info["errors"]))
    d = HERE / "approved" / cls / "hw"
    d.mkdir(parents=True, exist_ok=True)
    old = {f: (d / f).read_bytes() for f in ("battle.png", "battle.json") if (d / f).exists()}
    sheet(frames, info["poses"]).save(d / "battle.png", optimize=False)
    (d / "battle.json").write_text(json.dumps(meta(info), indent=1) + "\n")
    try:
        weapon_gate(cls)
    except SystemExit:
        for f in ("battle.png", "battle.json"):         # refused: the previous approved sheet stands
            if f in old:
                (d / f).write_bytes(old[f])
            else:
                (d / f).unlink()
        raise
    return [d / "battle.png", d / "battle.json"]


def weapon_gate(cls: str) -> None:
    """Plan 11 (D-HW23): the built atlas's frames for this class through the weapon lint; an error refuses the sheet.
    The atlas is rebuilt in a scratch dir from the just-written sheet, so the gate sees the new grips."""
    import tempfile
    from gen import hero_hw_atlas as HA
    from gen import hero_weapon_lint as WL
    with tempfile.TemporaryDirectory() as t:
        hw_pages, entries, _ = HA.build(HERE / "approved")
        if not hw_pages:
            return
        a = json.loads((WL.SPR / "battle-characters-ai.json").read_text())
        first = len(a["pages"])
        for j, (page, _ids) in enumerate(hw_pages):
            p = Path(t) / f"hw{j}.png"
            page.save(p)
            a["pages"] = a["pages"] + [{"file": str(p), "w": page.width, "h": page.height}]
        for k, e in entries.items():
            a["sheets"][k] = {**{x: v for x, v in e.items() if x != "hwPage"}, "page": first + e["hwPage"]}
        w = json.loads((WL.SPR / "weapons-ai.json").read_text())
        res = WL.lint_class(cls, a, w, Image.open(WL.SPR / w["page"]["file"]).convert("RGBA"))
    errs = [f"{n}: {f['msg']}" for n, fl in res.items() for f in fl if f["sev"] == "error"]
    if errs:
        raise SystemExit(f"hero_hw: {cls}: the weapon lint refuses the sheet:\n  " + "\n  ".join(errs))


def check(cls: str) -> list[str]:
    d = HERE / "approved" / cls / "hw"
    frames, info = cut(cls)
    fails = list(info["errors"])
    want = np.asarray(sheet(frames, info["poses"]))
    have = np.asarray(Image.open(d / "battle.png").convert("RGBA"))
    if want.shape != have.shape or not np.array_equal(want, have):
        fails.append(f"{cls}: battle.png does not re-import byte for byte")
    if json.loads((d / "battle.json").read_text()) != json.loads(json.dumps(meta(info))):
        fails.append(f"{cls}: battle.json does not re-import")
    return fails


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"] and len(argv) >= 5:
        opt = {a: argv[argv.index(a) + 1] for a in ("--marker", "--drawing") if a in argv}
        print(record(argv[1], argv[2], Path(argv[3]), Path(argv[4]), marker=opt.get("--marker", "halves"),
                     drawing=Path(opt["--drawing"]) if "--drawing" in opt else None))
    elif argv[:1] == ["cut"] and len(argv) >= 2:
        frames, info = cut(argv[1])
        out = Path(argv[argv.index("--review") + 1]) if "--review" in argv else None
        print(json.dumps({k: info[k] for k in ("k", "old_ready_height", "native_heights", "fills", "errors")}, indent=1))
        print("guided:", [n for n, g in info["grips"].items() if g.get("guided")])
        if out:
            print(review(argv[1], frames, info, out))
        return 1 if info["errors"] else 0
    elif argv[:1] == ["approve"] and len(argv) == 2:
        for p in approve(argv[1]):
            print(p)
    elif argv[:1] == ["check"] and len(argv) == 2:
        f = check(argv[1])
        print("\n".join(f) or f"{argv[1]}: OK")
        return 1 if f else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
