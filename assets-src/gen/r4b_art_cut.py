"""Playtest fix 4's art pack, the single-file boss approaches (docs/CLASSIC_SITES_PLAN.md "Playtest fix 4 (cs-r4-boss)",
CS-L160..169; pack `$TF_WIP_DIR/archive/job-packs/r4/cs-r4-boss/pack`, the user's ChatGPT renders through the Drive
exchange).

  python3 -I assets-src/gen/r4b_art_cut.py             # build gen/approved/town/r4b_sites.{png,json}
  python3 -I assets-src/gen/r4b_art_cut.py --check     # rebuild in memory; exit 1 unless the committed outputs match
  python3 -I assets-src/gen/r4b_art_cut.py --add PACK  # record every job's render under PACK/renders (one per job; a
                                                       # `<job>-fix<n>` render replaces the columns it redraws)
  python3 -I assets-src/gen/r4b_art_cut.py --selftest

Each crossing (a rope bridge, a gangway, a fallen column ...) is drawn as one column of four boxes, its north end, two
middles that repeat in turn and its south end, one continuous picture. So a column is cut whole, not blob by blob:
every non-magenta px inside the column's boxes is the crossing, sampled on the column's own grid (the box scale, never
shifted) with the majority 15-bit colour per native px, binary alpha, the magenta-leaning fringe cleared, then split
into its four cells. The seam the middles make when they repeat (B's last row over A's first) is measured and recorded
(`seam`: the mean 15-bit channel step across it against the column's own row-to-row mean). No piece is made in code.
Cells `r4b_<piece>_0_0`; the sheet lives in `approved/town/`, so every kit list holding `town` loads it.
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

SRC = HERE / "user_art" / "r4b"
RECIPE = SRC / "recipe.yaml"
OUT = HERE / "approved" / "town" / "r4b_sites"
T = 48
COLS = 12
METHOD = ("each column (four boxes) cut whole: every px off magenta (within 60) inside it; majority 15-bit colour per "
          "native px on the column's grid; binary alpha; edge fringe cleared; split into its four cells")


def recipe() -> dict:
    return yaml.safe_load(RECIPE.read_text()) if RECIPE.is_file() else {"sheets": {}}


def columns(boxes: list[dict]) -> dict[int, list[dict]]:
    """The layout's boxes by column, top to bottom."""
    out: dict[int, list[dict]] = {}
    for b in boxes:
        out.setdefault(b["column"], []).append(b)
    return {c: sorted(bs, key=lambda b: b["box"][1]) for c, bs in sorted(out.items())}


def cut_column(rgb: np.ndarray, col: list[dict]) -> np.ndarray:
    """One column as RGBA, 48 x (48 x boxes), on its own grid."""
    x0, y0 = col[0]["box"][0], col[0]["box"][1]
    w, h = col[0]["box"][2], sum(b["box"][3] for b in col)
    key = (np.abs(rgb.astype(int) - (255, 0, 255)) <= SH.KEY_TOL).all(-1)
    mask = np.zeros(key.shape, bool)
    mask[y0:y0 + h, x0:x0 + w] = ~key[y0:y0 + h, x0:x0 + w]
    if not mask.any():
        raise SystemExit(f"r4b_art_cut: column at ({x0}, {y0}) is empty")
    sn = SH.snap15(rgb.astype(np.float32))
    s = w / T
    out = np.zeros((len(col) * T, T, 4), np.uint8)
    for ny in range(len(col) * T):
        sy0, sy1 = int(y0 + ny * s), max(int(y0 + (ny + 1) * s), int(y0 + ny * s) + 1)
        for nx in range(T):
            sx0, sx1 = int(x0 + nx * s), max(int(x0 + (nx + 1) * s), int(x0 + nx * s) + 1)
            m = mask[sy0:sy1, sx0:sx1].reshape(-1)
            if not m.size or m.sum() * 2 <= m.size:
                continue
            cols, cnt = np.unique(sn[sy0:sy1, sx0:sx1].reshape(-1, 3)[m], axis=0, return_counts=True)
            out[ny, nx, :3] = cols[int(np.argmax(cnt))]
            out[ny, nx, 3] = 255
    return out


def seam(a: np.ndarray, b: np.ndarray, whole: np.ndarray) -> dict:
    """The repeat seam B -> A (B's last row over A's first) against the column's mean row-to-row step."""
    def step(top: np.ndarray, bot: np.ndarray) -> float:
        both = (top[..., 3] > 0) & (bot[..., 3] > 0)
        return float(np.abs(top[..., :3].astype(int) - bot[..., :3].astype(int))[both].mean()) if both.any() else 0.0
    rows = [step(whole[y], whole[y + 1]) for y in range(whole.shape[0] - 1)]
    alpha = float(((b[-1, :, 3] > 0) != (a[0, :, 3] > 0)).mean())
    return {"step": round(step(b[-1], a[0]), 2), "column_mean": round(float(np.mean(rows)), 2), "alpha_mismatch": round(alpha, 3)}


def cut() -> dict[str, tuple[np.ndarray, dict]]:
    """Every piece: name -> (RGBA 48 x 48, its record). Sheets in name order: a `-fix<n>` replaces what it takes."""
    out: dict[str, tuple[np.ndarray, dict]] = {}
    for sid, rec in sorted((recipe().get("sheets") or {}).items()):
        data = (SRC / rec["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != rec["sha256"]:
            raise SystemExit(f"r4b_art_cut: {rec['file']} does not match its recipe sha256")
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        for c, col in columns(rec["boxes"]).items():
            if not any(b["piece"] in rec["take"] for b in col):
                continue
            arr = cut_column(rgb, col)
            fr = defringe(arr)
            cells = [arr[k * T:(k + 1) * T] for k in range(len(col))]
            sm = seam(cells[1], cells[2], arr) if len(cells) == 4 else None
            for k, b in enumerate(col):
                out[b["piece"]] = (cells[k], {"source": "render", "cells": [1, 1], "sheet": sid, "box": b["n"],
                                              "column": c, "sha256": rec["sha256"], "kind": b.get("kind"),
                                              "method": METHOD + (f"; {fr} fringe px cleared" if fr else ""),
                                              **({"seam": sm} if sm else {})})
    return out


def build() -> tuple[bytes, str]:
    r = recipe()
    pieces = cut()
    names = sorted(pieces)
    rows = max(1, -(-len(names) // COLS))
    sheet = np.zeros((rows * T, COLS * T, 4), np.uint8)
    cells = [["" for _ in range(COLS)] for _ in range(rows)]
    place = {}
    for i, n in enumerate(names):
        px, py = i % COLS, i // COLS
        place[n] = (px, py)
        sheet[py * T:(py + 1) * T, px * T:(px + 1) * T] = pieces[n][0]
        cells[py][px] = f"r4b_{n}_0_0"
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, "PNG", optimize=True)
    meta = {"kit": "town", "sheet": "r4b_sites", "backend": "user", "tool": "assets-src/gen/r4b_art_cut.py",
            "approved": r.get("date", "2026-12-11"), "source": "gen/user_art/r4b/recipe.yaml", "tile": T, "cells": cells,
            "pieces": {n: {"at": list(place[n]), **pieces[n][1]} for n in names},
            "note": f"playtest fix 4 (the single-file boss approaches): {len(names)} pieces, every one from the user's "
                    "ChatGPT renders (self-approved under the user's 2026-12-09 ruling)"}
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n"


def check(_meta: dict | None = None) -> str | None:
    try:
        png, js = build()
    except SystemExit as e:
        return str(e)
    if not OUT.with_suffix(".png").is_file() or OUT.with_suffix(".png").read_bytes() != png \
            or not OUT.with_suffix(".json").is_file() or OUT.with_suffix(".json").read_text() != js:
        return "r4b_art_cut: r4b_sites differs from the rebuild (re-run gen/r4b_art_cut.py)"
    return None


def add(pack: Path, date: str) -> list[str]:
    """Record every job's render under `pack/renders/<job>/` (one each); a fix job's layout lists only its columns."""
    SRC.mkdir(parents=True, exist_ok=True)
    r = {"tool": "ChatGPT (the user's renders, via ~/temp/ff-game/tools/gdrive_jobs.py)", "date": date,
         "key": [255, 0, 255], "key_tol": SH.KEY_TOL, "pack": "~/temp/ff-game/r4/cs-r4-boss/pack", "sheets": {}}
    for folder in sorted(p.name for p in (pack / "renders").iterdir() if p.is_dir()):
        got = sorted(f for f in (pack / "renders" / folder).glob("*.png") if re.search(r"-[0-9a-f]{12}\.png$", f.name))
        if len(got) != 1:
            raise SystemExit(f"r4b_art_cut: {folder} holds {len(got)} renders, wanted 1")
        L = json.loads((pack / "jobs" / folder / "layout.json").read_text())
        shutil.copyfile(got[0], SRC / got[0].name)
        data = (SRC / got[0].name).read_bytes()
        w, h = Image.open(io.BytesIO(data)).size
        if [w, h] != list(L["render_size"]):
            raise SystemExit(f"r4b_art_cut: {got[0].name} is {w}x{h}, its layout {L['render_size']}")
        boxes = [{k: b[k] for k in ("n", "piece", "box", "cells", "kind", "column", "site") if b.get(k) is not None}
                 for b in L["pieces"]]
        r["sheets"][folder] = {"file": got[0].name, "sha256": hashlib.sha256(data).hexdigest(), "source_size": [w, h],
                               "job": folder, "guide_px_per_native_px": L.get("guide_px_per_native_px"),
                               "boxes": boxes, "take": sorted(b["piece"] for b in boxes), "method": METHOD}
    RECIPE.write_text("# Playtest fix 4 art pack (docs/CLASSIC_SITES_PLAN.md CS-L160..169): the user's ChatGPT renders; "
                      "gen/r4b_art_cut.py\n" + yaml.safe_dump(r, sort_keys=True, width=140))
    return sorted(r["sheets"])


def selftest() -> list[str]:
    """The column cut on a synthetic render: one column of four 96-px boxes, a 2-px-scale crossing narrower than it."""
    rgb = np.full((400, 200, 3), (255, 0, 255), np.uint8)
    rgb[8:392, 40:72] = (90, 60, 40)
    rgb[200:204, 40:72] = (200, 40, 30)
    boxes = [{"n": k + 1, "piece": f"p_{e}", "box": [24, 8 + 96 * k, 96, 96], "cells": [1, 1], "column": 1}
             for k, e in enumerate("nabs")]
    arr = cut_column(rgb, columns(boxes)[1])
    bad = []
    if arr.shape != (192, 48, 4) or set(np.unique(arr[..., 3])) - {0, 255}:
        bad.append("column: not a 48 x 192 binary-alpha strip")
    elif not (arr[:, 8:24, 3] == 255).all() or arr[:, :8, 3].any() or arr[:, 24:, 3].any():
        bad.append("column: the crossing is not on the column's own grid (x 8-23)")
    elif tuple(arr[96, 10, :3]) != tuple(SH.snap15(np.array([200, 40, 30], np.float32))):
        bad.append("column: a 2-native-row band lost its colour")
    return bad


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        bad = selftest()
        print("r4b_art_cut selftest: " + ("OK" if not bad else "; ".join(bad)))
        return 1 if bad else 0
    if "--check" in argv:
        why = check()
        print(f"r4b_art_cut: {why or 'OK'}")
        return 1 if why else 0
    if "--add" in argv:
        i = argv.index("--add")
        got = add(Path(argv[i + 1]).expanduser(), argv[i + 2] if len(argv) > i + 2 else "2026-12-11")
        print(f"r4b_art_cut: recorded {len(got)} renders: {', '.join(got)}")
    png, js = build()
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_text(js)
    for n, (_, rec) in sorted(cut().items()):
        if rec.get("seam") and n.endswith("_a"):
            print(f"  {n[:-2]}: repeat seam {rec['seam']}")
    print(OUT.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
