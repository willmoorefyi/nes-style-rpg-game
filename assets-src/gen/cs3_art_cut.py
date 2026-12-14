"""The CS-3 art pack's offline cutter (docs/CLASSIC_SITES_PLAN.md 9.4, pack `cs3`; brief and verdicts
`$TF_WIP_DIR/archive/job-packs/cs3_art_pack/README.md`, `RESULTS.md`; the user's ChatGPT renders, 2026-12-08).

  python3 -I assets-src/gen/cs3_art_cut.py             # build gen/approved/town/cs3_sites.{png,json} and the ride sprite
  python3 -I assets-src/gen/cs3_art_cut.py --check     # rebuild in memory; exit 1 unless the committed outputs match
  python3 -I assets-src/gen/cs3_art_cut.py --add PACK  # record the renders PACK/selection.json picks (one per piece)
                                                       # with their job's layout.json boxes in gen/user_art/cs3/
  python3 -I assets-src/gen/cs3_art_cut.py --selftest

The CS-2 sheet import (gen/cs2_art_sheets.py, CS-L51): per render, every 8-connected non-magenta blob (CS-2 fix's
fringe tolerance 60) goes to the layout box it overlaps most, over all of the render's boxes; the pieces the
selection takes from that render are sampled at their box's scale with the majority 15-bit colour per native px,
binary alpha. A magenta-leaning fringe px (red and blue each 40 over green) left on a piece's edge is cleared, two px deep.
Then every ON frame is realigned to its OFF (the layout's `pair_of`; both lock-gate pouring frames onto the shut
gate). The eight code-made pieces (four rail curves, the riding cart's layers) are gen/cs3_art_make.py's. Cells
`cs3_<piece>_<r>_<c>`; the sheet lives in `approved/town/`, so every kit list holding `town` loads it.
The ride sprite `assets/sprites/cs3_cart_ride.{png,json}` is the riding cart's four layers for the field.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from gen import cs2_art_sheets as SH
from gen import cs3_art_make as MK  # noqa: E402
from gen import cs3_art_gutters as GU  # noqa: E402

SRC = HERE / "user_art" / "cs3"
RECIPE = SRC / "recipe.yaml"
OUT = HERE / "approved" / "town" / "cs3_sites"
RIDE = HERE.parents[1] / "assets" / "sprites" / "cs3_cart_ride"
T = 48
COLS = 12
METHOD = ("8-connected blobs (magenta within 60 keyed) to the layout box they overlap most, over all the render's "
          "boxes; majority 15-bit colour per native px at the box's scale; binary alpha; edge fringe cleared; "
          "pairs realigned to their OFF")
# per-piece cut options: the glare is a checker of greens on magenta, and the render blended its edge cells toward the
# key (pinkish greys), so every px not green-dominant (G below R or B) is background there
GREEN_ONLY = {"gaze_glare"}
HATCH_OWN = {"a": "cellar_hatch_ruin", "b": "cellar_hatch_ruin_b"}   # CS-L144: each ruin's own hatch render
MADE = {"ruin_hatch_a", "ruin_hatch_b", "points_left", "points_right", "rail_curve_se", "rail_curve_sw", "rail_curve_ne", "rail_curve_nw", "cart_ride_ew_back", "cart_ride_ew_front",
        "cart_ride_ns_back", "cart_ride_ns_front", "trestle_open_ns", "trestle_open_ew", "trestle_open_curve_se",
        "trestle_open_curve_sw", "trestle_open_curve_ne", "trestle_open_curve_nw",
        "warden_e_gaze", "warden_w_gaze", "gaze_fan_e", "gaze_fan_w"}


GU_HOW = {"t": "gen/cs3_art_gutters.py: rebuilt from gutter_ew with gutter_ns over its north kerb (CS-L145)",
          "end": "gen/cs3_art_gutters.py: its grate recoloured onto the straight's kerb and water by luma, the straight's "
                 "channel over it to the grate's middle; _w is _e mirrored (CS-L145)"}


def recipe() -> dict:
    return yaml.safe_load(RECIPE.read_text()) if RECIPE.is_file() else {"sheets": {}}


def defringe(a: np.ndarray, peels: int = 2) -> int:
    """Clear the magenta-leaning px (R and B each at least 40 over G, R and B >= 64: the render's anti-aliased key,
    blended toward the art) that touch transparency, two layers deep (the CS-3 fork review: specks on the pontoons'
    and the lanterns' edges)."""
    n = 0
    for _ in range(peels):
        rgb = a[..., :3].astype(int)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        bad = (a[..., 3] > 0) & (r - g >= 40) & (b - g >= 40) & (r >= 64) & (b >= 64)
        clear = np.pad(a[..., 3] == 0, 1, constant_values=True)
        edge = clear[:-2, 1:-1] | clear[2:, 1:-1] | clear[1:-1, :-2] | clear[1:-1, 2:]
        hit = bad & edge
        a[hit] = 0
        n += int(hit.sum())
    return n


def cut() -> dict[str, tuple[np.ndarray, dict]]:
    """Every piece: name -> (RGBA at native size, its record)."""
    r = recipe()
    out: dict[str, tuple[np.ndarray, dict]] = {}
    pairs: dict[str, str] = {}
    for sid, rec in sorted((r.get("sheets") or {}).items()):
        data = (SRC / rec["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != rec["sha256"]:
            raise SystemExit(f"cs3_art_cut: {rec['file']} does not match its recipe sha256")
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        masks = SH.assign(rgb, rec["boxes"])
        for b in rec["boxes"]:
            if b["piece"] not in rec["take"]:
                continue
            if not masks[b["n"]].any():
                raise SystemExit(f"cs3_art_cut: {sid} box {b['n']} ({b['piece']}): no blob")
            arr, method = SH.native(rgb, masks[b["n"]], b["box"], *b["cells"])
            fr = defringe(arr)
            if b["piece"] in GREEN_ONLY:
                c = arr[..., :3].astype(int)
                tint = (arr[..., 3] > 0) & ((c[..., 1] < c[..., 0]) | (c[..., 1] < c[..., 2]))
                arr[tint] = 0
                method += f"; {int(tint.sum())} key-tinted px keyed (green only)"
            out[b["piece"]] = (arr, {"source": "render", "cells": list(b["cells"]), "sheet": sid, "box": b["n"],
                                     "sha256": rec["sha256"], "kind": b.get("kind"),
                                     "method": method + (f"; {fr} fringe px cleared" if fr else "")})
            if b.get("pair_of"):
                pairs[b["piece"]] = b["pair_of"]
    for on, off in sorted(pairs.items()):
        if off in out and on in out:
            arr, share, shift = SH.realign(out[off][0], out[on][0])
            out[on] = (arr, {**out[on][1], "pair": off, "changed": round(share, 4), "shift": list(shift)})
    for n in ("slipway_steps_e", "slipway_steps_w"):    # CS-L148: the side-steps renders, their own floor cut away
        if n in out:
            out[n] = (MK.side_steps(out[n][0], n[-1]), {**out[n][1], "method": out[n][1]["method"] + "; its floor "
                      f"cut away (cs3_art_make.side_steps: columns < {MK.SIDE_FLOOR['x']} on the flight's foot side "
                      f"below row {MK.SIDE_FLOOR['y0']}, rows >= {MK.SIDE_FLOOR['y']})"})
    # CS-L145: the gutter joins made from the straights (the renders' T and drains kept only for their grates)
    for n, a in GU.gutters({k: v[0] for k, v in out.items()}).items():
        out[n] = (a, {**out[n][1], "source": "render+code", "method": out[n][1]["method"] + "; " + GU_HOW[n.split("_")[1]]})
    made = {**MK.curves(out["rail_ns"][0]), **MK.rides(out["cart_parked_ew"][0], out["cart_parked_ns"][0]),
            **MK.points(out["rail_ns"][0]),     # CS-L148: slipway_steps_e / _w are the fix1210 renders, not turned
            **MK.trestles(out["rail_ns"][0], out["rail_ew"][0]),
            **MK.gaze_fans(out["gaze_glare"][0], {f: (out[f"warden_{f}_open"][0], out[f"warden_{f}_shut"][0])
                                                  for f in ("e", "w")}),
            **MK.ruin_hatches({k: out[k][0] for k in ("melmond_ruin_a", "melmond_ruin_b")}, out["cellar_hatch"][0],
                              {f"melmond_ruin_{s}": out[p][0] for s, p in HATCH_OWN.items() if p in out})}
    for n, a in made.items():
        if n.startswith("ruin_hatch"):
            own = HATCH_OWN.get(n[-1])
            out[n] = (a, {"source": "code", "cells": [1, 1], "from": n.replace("ruin_hatch", "melmond_ruin"),
                          "method": f"gen/cs3_art_make.py: the ruin's cell (2, 2) with {own or 'cellar_hatch'} over it"
                                    + (" (its rose rim as drawn, CS-L144)" if own in out else " (CS-L116)")})
            continue
        if n.startswith("gaze_fan") or n.endswith("_gaze"):
            f_ = n.split("_")[1] if n.endswith("_gaze") else n[-1]
            out[n] = (a, {"source": "code", "cells": [1, 1], "from": f"warden_{f_}_open" if n.endswith("_gaze") else "gaze_glare",
                          "kind": "standing" if n.endswith("_gaze") else "overlay",
                          "method": f"gen/cs3_art_make.py: gaze_glare inside the fan out of warden_{f_}_open's eyes "
                                    f"(half heights {MK.FAN[0]} -> {MK.FAN[1]} px over the warden's cell, then to the "
                                    "full cell over the fan cell; playtest fix 4 2026-12-10, CS-L171)"})
            continue
        if n.startswith("trestle_open"):
            how = (f"rail_{n[-2:]} with a dark oak stringer under both sleeper ends in its gaps (columns / rows "
                   f"{[list(b)[0] for b in MK.STRINGERS]}+4; playtest fix 2 2026-12-10, CS-L150)" if n in ("trestle_open_ns", "trestle_open_ew")
                   else "trestle_open_ns bent round the cell corner (radii 12, 36), as the rail curves")
            out[n] = (a, {"source": "code", "cells": [1, 1], "from": "rail_ew" if n.endswith("_ew") else "rail_ns",
                          "method": "gen/cs3_art_make.py: " + how})
            continue
        src = ("rail_ns" if n.startswith(("rail", "points")) else "slipway_steps" if n.startswith("slipway")
               else f"cart_parked_{n.split('_')[2]}")
        how = ("slipway_steps turned a quarter (np.rot90: _e +1, _w -1; playtest fix 2026-12-09)" if n.startswith("slipway") else "rail_ns bent round the cell corner (radii 12, 36)" if n.startswith("rail") else
               "the curves north-west and north-east of rail_ns, the line not set without its rails' last "
               f"{MK.POINTS_GAP} px at the stem (playtest fix 2026-12-09)" if n.startswith("points") else
               f"the parked cart's rows / columns {MK.CART[n.split('_')[2]]}")
        out[n] = (a, {"source": "code", "cells": [1, 1], "from": src, "method": "gen/cs3_art_make.py: " + how})
    return out


def build() -> tuple[bytes, str, bytes, str]:
    r = recipe()
    pieces = cut()
    names = sorted(pieces)
    x, y, shelf_h, place = 0, 0, 0, {}
    for n in names:
        cw, ch = pieces[n][1]["cells"]
        if x + cw > COLS:
            y, x, shelf_h = y + shelf_h, 0, 0
        place[n] = (x, y)
        x, shelf_h = x + cw, max(shelf_h, ch)
    rows = y + shelf_h
    clay = MK.clay_material(pieces["clay_sink"][0])
    sheet = np.zeros((rows * T + 2 * T, COLS * T, 4), np.uint8)
    sheet[rows * T:rows * T + clay.shape[0], :clay.shape[1]] = clay
    cells = [["" for _ in range(COLS)] for _ in range(rows)]
    for n in names:
        im = pieces[n][0]
        px, py = place[n]
        sheet[py * T:py * T + im.shape[0], px * T:px * T + im.shape[1]] = im
        for rr in range(im.shape[0] // T):
            for cc in range(im.shape[1] // T):
                cells[py + rr][px + cc] = f"cs3_{n}_{rr}_{cc}"
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, "PNG", optimize=True)
    renders = sum(1 for _, m in pieces.values() if m["source"] == "render")
    meta = {"kit": "town", "sheet": "cs3_sites", "backend": "user", "tool": "assets-src/gen/cs3_art_cut.py",
            "approved": r.get("date", "2026-12-08"), "source": "gen/user_art/cs3/recipe.yaml", "tile": T, "cells": cells,
            "pieces": {n: {"at": list(place[n]), **pieces[n][1]} for n in names},
            "materials": {MK.CLAY: [0, rows * T, clay.shape[1], clay.shape[0]]},
            "material_notes": {MK.CLAY: MK.CLAY_NOTE},
            "note": f"CS-3 art pack (pass CS): {renders} pieces from the user's ChatGPT renders, {len(MADE)} made in "
                    "code from them (gen/cs3_art_make.py)"}
    ride_png, ride_js = MK.ride_asset({n: a for n, (a, _) in pieces.items()})
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n", ride_png, ride_js


def check(_meta: dict | None = None) -> str | None:
    try:
        png, js, rpng, rjs = build()
    except SystemExit as e:
        return str(e)
    for path, b in ((OUT.with_suffix(".png"), png), (RIDE.with_suffix(".png"), rpng)):
        if not path.is_file() or path.read_bytes() != b:
            return f"cs3_art_cut: {path.name} differs from the rebuild (re-run gen/cs3_art_cut.py)"
    for path, t in ((OUT.with_suffix(".json"), js), (RIDE.with_suffix(".json"), rjs)):
        if not path.is_file() or path.read_text() != t:
            return f"cs3_art_cut: {path.name} differs from the rebuild (re-run gen/cs3_art_cut.py)"
    return None


def check_ok() -> bool:
    return check() is None


def add(pack: Path, date: str) -> list[str]:
    """Record every render `pack/selection.json` picks (pieces from it, its job's layout boxes) in the recipe."""
    sel = json.loads((pack / "selection.json").read_text())
    SRC.mkdir(parents=True, exist_ok=True)
    r = {"tool": "ChatGPT (the user's renders, via ~/temp/ff-game/tools/gdrive_jobs.py)", "date": date,
         "key": [255, 0, 255], "key_tol": SH.KEY_TOL, "pack": "~/temp/ff-game/cs3_art_pack", "sheets": {}}
    for job, picks in sorted(sel.items()):
        if job.startswith("cs3-tex-"):
            continue
        by: dict[str, list[str]] = {}
        for p in picks:
            if p["piece"] not in MADE:
                by.setdefault(p["render"], []).append(p["piece"])
        for render, take in sorted(by.items()):
            folder = re.sub(r"-[0-9a-f]{12}\.png$", "", render)
            L = json.loads((pack / "jobs" / folder / "layout.json").read_text())
            shutil.copyfile(pack / "renders" / folder / render, SRC / render)
            data = (SRC / render).read_bytes()
            w, h = Image.open(io.BytesIO(data)).size
            if [w, h] != list(L["render_size"]):
                raise SystemExit(f"cs3_art_cut: {render} is {w}x{h}, its layout {L['render_size']}")
            boxes = [{k: b[k] for k in ("n", "piece", "box", "cells", "kind", "pair_of") if b.get(k) is not None}
                     for b in L["pieces"]]
            r["sheets"][folder] = {"file": render, "sha256": hashlib.sha256(data).hexdigest(), "source_size": [w, h],
                                   "job": folder, "guide_px_per_native_px": L.get("guide_px_per_native_px"),
                                   "boxes": boxes, "take": sorted(take), "method": METHOD}
    RECIPE.write_text("# CS-3 art pack (docs/CLASSIC_SITES_PLAN.md 9.4): the user's ChatGPT renders; gen/cs3_art_cut.py\n"
                      + yaml.safe_dump(r, sort_keys=True, width=140))
    return sorted(r["sheets"])


def selftest() -> list[str]:
    bad = MK.selftest() + GU.selftest()
    a = np.zeros((4, 4, 4), np.uint8)
    a[1:3, 1:3] = (90, 60, 40, 255)
    a[1, 1] = (99, 0, 90, 255)
    a[2, 2] = (24, 0, 41, 255)
    if defringe(a) != 1 or a[1, 1, 3] or not a[2, 2, 3]:
        bad.append("defringe: a magenta-hue edge px kept, or a dark purple outline cleared")
    return bad


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        bad = selftest()
        print("cs3_art_cut selftest: " + ("OK" if not bad else "; ".join(bad)))
        return 1 if bad else 0
    if "--check" in argv:
        why = check()
        print(f"cs3_art_cut: {why or 'OK'}")
        return 1 if why else 0
    if "--add" in argv:
        i = argv.index("--add")
        got = add(Path(argv[i + 1]).expanduser(), argv[i + 2] if len(argv) > i + 2 else "2026-12-08")
        print(f"cs3_art_cut: recorded {len(got)} renders: {', '.join(got)}")
    png, js, rpng, rjs = build()
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_text(js)
    RIDE.with_suffix(".png").write_bytes(rpng)
    RIDE.with_suffix(".json").write_text(rjs)
    print(OUT.with_suffix(".png"), RIDE.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
