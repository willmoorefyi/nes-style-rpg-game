"""Classic pass tranche E's prop packs, the offline cutter (docs/CLASSIC_SITES_PLAN.md "Classic pass tranche E",
CS-L300..319; the pack `$TF_WIP_DIR/archive/job-packs/classic_pass/e/pack`; the user's ChatGPT renders through the Drive
exchange, 2026-12-11). A copy of gen/ice_art_cut.py with two packs: `sky` (the Sky Castle, place type `sky_tech`, cells
`clsky_<piece>_<r>_<c>`, sheet approved/town/clsky_props) and `fiend` (the Temples of Fiends, `fiend_ruin` and
`fiend_past`, cells `clfiend_<piece>_<r>_<c>`, sheet approved/town/clfiend_props).

  python3 -I assets-src/gen/cl_e_art_cut.py [--pack sky|fiend]              # build the sheet(s) (default: both)
  python3 -I assets-src/gen/cl_e_art_cut.py --check                         # rebuild in memory; exit 1 unless both match
  python3 -I assets-src/gen/cl_e_art_cut.py --add PACK                      # record every job's render under PACK/renders
  python3 -I assets-src/gen/cl_e_art_cut.py --selftest

The CS-3 cutter's rule (CS-L51): per render, every 8-connected non-magenta blob goes to the layout box it overlaps
most; each piece is sampled at its box's scale with the majority 15-bit colour per native px, binary alpha; the edge
fringe is cleared; every ON frame (the lit crystal, the lifted ward) is realigned to its OFF. No piece is made in code.
The sheets live in `approved/town/`, so every kit list holding `town` loads them.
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
from gen import cs2_art_sheets as SH  # noqa: E402
from gen.cs3_art_cut import defringe  # noqa: E402

SRC = HERE / "user_art" / "cl_e"
# pack -> (cell prefix, the Drive job, the sheet)
PACKS = {"sky": ("clsky", "cl-e-sky-props", "clsky_props"), "fiend": ("clfiend", "cl-e-fiend-props", "clfiend_props")}
PACK = "sky"


def _paths(pack: str) -> tuple[Path, Path, str]:
    pre, _job, sheet = PACKS[pack]
    return SRC / f"{pack}.yaml", HERE / "approved" / "town" / sheet, pre
T = 48
COLS = 12
METHOD = ("8-connected blobs (magenta within 60 keyed) to the layout box they overlap most, over all the render's "
          "boxes; majority 15-bit colour per native px at the box's scale; binary alpha; edge fringe cleared; "
          "pairs realigned to their OFF")
DISC: dict[str, float] = {}                  # per-piece disc cuts (none needed)


def disc(arr: np.ndarray, r: float) -> int:
    """Clear every px outside the disc of radius r round the piece's centre; returns the px cleared."""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    out = (np.hypot(xx + .5 - w / 2, yy + .5 - h / 2) > r) & (arr[..., 3] > 0)
    arr[out] = 0
    return int(out.sum())


def recipe(pack: str = "sky") -> dict:
    rp = _paths(pack)[0]
    return yaml.safe_load(rp.read_text()) if rp.is_file() else {"sheets": {}}


def grow(m: np.ndarray, r: int) -> np.ndarray:
    """The mask grown by r px (8-wise)."""
    out = m.copy()
    for _ in range(r):
        g = np.pad(out, 1)
        out = g[1:-1, 1:-1] | g[:-2, 1:-1] | g[2:, 1:-1] | g[1:-1, :-2] | g[1:-1, 2:] | g[:-2, :-2] | g[:-2, 2:] \
            | g[2:, :-2] | g[2:, 2:]
    return out


def localise(off: np.ndarray, on: np.ndarray, grow_px: int = 2, keep: float = 0.05) -> tuple[np.ndarray, int]:
    """An ON frame changed only where it means to (rule: ON equals OFF outside the changed part): the px that differ,
    grown by `grow_px` and grouped 8-wise; a group under `keep` of the changed px is the render's drift, and every px
    outside the kept groups (grown again) is set back to the OFF's. Returns the ON and the drift px reset."""
    diff = (off != on).any(-1)
    if not diff.any():
        return on, 0
    lab, n = SH.label8(grow(diff, grow_px))
    sizes = np.bincount(lab[diff], minlength=n + 1)
    core = np.isin(lab, [i for i in range(1, n + 1) if sizes[i] >= keep * diff.sum()])
    reset = diff & ~grow(core, grow_px)
    out = on.copy()
    out[reset] = off[reset]
    return out, int(reset.sum())


def cut(pack: str = "sky") -> dict[str, tuple[np.ndarray, dict]]:
    """Every piece: name -> (RGBA at native size, its record). Sheets are read in name order, so a `-fix<n>` sheet
    (sorted after its job) replaces the pieces it takes."""
    out: dict[str, tuple[np.ndarray, dict]] = {}
    pairs: dict[str, str] = {}
    for sid, rec in sorted((recipe(pack).get("sheets") or {}).items()):
        data = (SRC / rec["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != rec["sha256"]:
            raise SystemExit(f"cl_e_art_cut: {rec['file']} does not match its recipe sha256")
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        masks = SH.assign(rgb, rec["boxes"])
        for b in rec["boxes"]:
            if b["piece"] not in rec["take"]:
                continue
            if not masks[b["n"]].any():
                raise SystemExit(f"cl_e_art_cut: {sid} box {b['n']} ({b['piece']}): no blob")
            arr, method = SH.native(rgb, masks[b["n"]], b["box"], *b["cells"])
            fr = defringe(arr)
            dc = disc(arr, DISC[b["piece"]]) if b["piece"] in DISC else 0
            out[b["piece"]] = (arr, {"source": "render", "cells": list(b["cells"]), "sheet": sid, "box": b["n"],
                                     "sha256": rec["sha256"], "kind": b.get("kind"),
                                     "method": method + (f"; {fr} fringe px cleared" if fr else "")
                                     + (f"; the baked floor cleared outside a disc of r {DISC[b['piece']]} "
                                        f"({dc} px, CS-L142)" if dc else "")})
            if b.get("pair_of"):
                pairs[b["piece"]] = b["pair_of"]
    for on, off in sorted(pairs.items()):
        if off in out and on in out:
            arr, share, shift = SH.realign(out[off][0], out[on][0])
            arr, drift = localise(out[off][0], arr)
            changed = float((arr != out[off][0]).any(-1).sum()) / max(1, int((arr[..., 3] > 0).sum()))
            out[on] = (arr, {**out[on][1], "pair": off, "changed": round(changed, 4), "shift": list(shift),
                             "drift_reset": drift, "method": out[on][1]["method"] + "; realigned to its OFF, the "
                             "render's drift outside the changed part set back to the OFF's (localise)"})
    return out


def build(pack: str = "sky") -> tuple[bytes, str]:
    r = recipe(pack)
    pieces = cut(pack)
    _rp, out, pre = _paths(pack)
    names = sorted(pieces)
    x, y, shelf_h, place = 0, 0, 0, {}
    for n in names:
        cw, ch = pieces[n][1]["cells"]
        if x + cw > COLS:
            y, x, shelf_h = y + shelf_h, 0, 0
        place[n] = (x, y)
        x, shelf_h = x + cw, max(shelf_h, ch)
    rows = max(1, y + shelf_h)
    sheet = np.zeros((rows * T, COLS * T, 4), np.uint8)
    cells = [["" for _ in range(COLS)] for _ in range(rows)]
    for n in names:
        im = pieces[n][0]
        px, py = place[n]
        sheet[py * T:py * T + im.shape[0], px * T:px * T + im.shape[1]] = im
        for rr in range(im.shape[0] // T):
            for cc in range(im.shape[1] // T):
                cells[py + rr][px + cc] = f"{pre}_{n}_{rr}_{cc}"
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, "PNG", optimize=True)
    meta = {"kit": "town", "sheet": out.name, "pack": pack, "backend": "user", "tool": "assets-src/gen/cl_e_art_cut.py",
            "approved": r.get("date", "2026-12-11"), "source": f"gen/user_art/cl_e/{pack}.yaml", "tile": T,
            "cells": cells, "pieces": {n: {"at": list(place[n]), **pieces[n][1]} for n in names},
            "note": f"Classic pass E prop pack `{pack}`: {len(names)} pieces, every one from the user's ChatGPT "
                    "renders (self-approved, CS-L310)"}
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n"


def check(meta: dict | None = None) -> str | None:
    """None when the pack's committed sheet rebuilds byte for byte (`meta`: one sheet's json, else both packs)."""
    for pack in ([meta["pack"]] if meta and meta.get("pack") in PACKS else sorted(PACKS)):
        out = _paths(pack)[1]
        try:
            png, js = build(pack)
        except SystemExit as e:
            return str(e)
        if not out.with_suffix(".png").is_file() or out.with_suffix(".png").read_bytes() != png \
                or not out.with_suffix(".json").is_file() or out.with_suffix(".json").read_text() != js:
            return f"cl_e_art_cut: {out.name} differs from the rebuild (re-run gen/cl_e_art_cut.py)"
    return None


def add(pack_dir: Path, date: str) -> list[str]:
    """Record each pack's render under `pack_dir/renders/<job>/` (a job folder must hold one render; a `-fix<n>` job's
    layout lists only the pieces it redraws, and its folder sorts after its job's)."""
    SRC.mkdir(parents=True, exist_ok=True)
    done = []
    for pack, (_pre, job, _sheet) in sorted(PACKS.items()):
        r = {"tool": "ChatGPT (the user's renders, via ~/temp/ff-game/tools/gdrive_jobs.py)", "date": date,
             "key": [255, 0, 255], "key_tol": SH.KEY_TOL, "pack": "~/temp/ff-game/classic_pass/e/pack", "sheets": {}}
        for folder in sorted(p.name for p in (pack_dir / "renders").iterdir() if p.is_dir() and p.name.startswith(job)):
            got = sorted(f for f in (pack_dir / "renders" / folder).glob("*.png")
                         if re.search(r"-[0-9a-f]{12}\.png$", f.name))
            if not got:
                print(f"cl_e_art_cut: {folder} has no render yet")
                continue
            if len(got) != 1:
                raise SystemExit(f"cl_e_art_cut: {folder} holds {len(got)} renders, wanted 1")
            L = json.loads((pack_dir / "jobs" / folder / "layout.json").read_text())
            shutil.copyfile(got[0], SRC / got[0].name)
            data = (SRC / got[0].name).read_bytes()
            w, h = Image.open(io.BytesIO(data)).size
            if [w, h] != list(L["render_size"]):
                raise SystemExit(f"cl_e_art_cut: {got[0].name} is {w}x{h}, its layout {L['render_size']}")
            boxes = [{k: b[k] for k in ("n", "piece", "box", "cells", "kind", "pair_of") if b.get(k) is not None}
                     for b in L["pieces"]]
            r["sheets"][folder] = {"file": got[0].name, "sha256": hashlib.sha256(data).hexdigest(),
                                   "source_size": [w, h], "job": folder,
                                   "guide_px_per_native_px": L.get("guide_px_per_native_px"),
                                   "boxes": boxes, "take": sorted(b["piece"] for b in boxes), "method": METHOD}
            done.append(folder)
        _paths(pack)[0].write_text(f"# Classic pass E prop pack `{pack}`: the user's ChatGPT renders; gen/cl_e_art_cut.py\n"
                                   + yaml.safe_dump(r, sort_keys=True, width=140))
    return done


def selftest() -> list[str]:
    """The cutter on a synthetic render: two boxes, an OFF / ON pair; the ON realigned, the pair's change local."""
    rgb = np.full((96, 192, 3), (255, 0, 255), np.uint8)
    rgb[8:88, 8:88] = (90, 60, 40)
    rgb[10:90, 106:186] = (90, 60, 40)
    rgb[40:50, 140:150] = (200, 40, 30)
    boxes = [{"n": 1, "piece": "a", "box": [0, 0, 96, 96], "cells": [1, 1]},
             {"n": 2, "piece": "b", "box": [96, 0, 96, 96], "cells": [1, 1], "pair_of": "a"}]
    masks = SH.assign(rgb, boxes)
    a, _ = SH.native(rgb, masks[1], boxes[0]["box"], 1, 1)
    b, _ = SH.native(rgb, masks[2], boxes[1]["box"], 1, 1)
    bad = []
    if a.shape != (48, 48, 4) or set(np.unique(a[..., 3])) - {0, 255}:
        bad.append("native: not a 48 px binary-alpha cell")
    _, share, _ = SH.realign(a, b)
    if not 0 < share < 0.1:
        bad.append(f"realign: the pair's change share {share:.3f} is not local")
    c = a.copy()
    c[20:26, 20:26] = (200, 40, 30, 255)
    c[2, 40] = (1, 2, 3, 255)
    d, n = localise(a, c)
    if n != 1 or (d[20:26, 20:26] != c[20:26, 20:26]).any() or (d[2, 40] != a[2, 40]).any():
        bad.append("localise: a lone drift px kept, or the changed part touched")
    return bad


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        bad = selftest()
        print("cl_e_art_cut selftest: " + ("OK" if not bad else "; ".join(bad)))
        return 1 if bad else 0
    if "--check" in argv:
        why = check()
        print(f"cl_e_art_cut: {why or 'OK'}")
        return 1 if why else 0
    if "--add" in argv:
        i = argv.index("--add")
        got = add(Path(argv[i + 1]).expanduser(), argv[i + 2] if len(argv) > i + 2 else "2026-12-11")
        print(f"cl_e_art_cut: recorded {len(got)} renders: {', '.join(got)}")
    packs = [argv[argv.index("--pack") + 1]] if "--pack" in argv else sorted(PACKS)
    for pack in packs:
        png, js = build(pack)
        out = _paths(pack)[1]
        out.with_suffix(".png").write_bytes(png)
        out.with_suffix(".json").write_text(js)
        print(out.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
