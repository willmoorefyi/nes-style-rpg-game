"""The CS-2 art pack's offline cutter (docs/CLASSIC_SITES_PLAN.md 9.3, pack `cs2`; brief
`cs2_art_pack/README.md` of the old scratch folder, the user's ChatGPT renders).

  python3 -I assets-src/gen/cs2_art_cut.py            # build gen/approved/town/cs2_sites.{png,json}
  python3 -I assets-src/gen/cs2_art_cut.py --check    # rebuild in memory; exit 1 unless the committed sheet matches
  python3 -I assets-src/gen/cs2_art_cut.py --add-job PACK RENDER SHEET_ID  # a later-round job (cs_art_fix, round 2;
                                                      # --round 3: the beacon tower at 2x3)
  python3 -I assets-src/gen/cs2_art_cut.py --add DIR  # copy DIR's renders named as the brief into gen/user_art/cs2/,
                                                      # record each in recipe.yaml (sha256, source size, method)

Every piece of the brief has a cell box (`cs2_placeholder_pieces.PIECES`). A piece whose render is in the recipe is
imported; every other piece is its code-drawn placeholder (gen/cs2_placeholder.py), so a partial delivery imports
what is there. A render is keyed on magenta and brought to native pixels at any size (the coordinator's rule
2026-12-06; never rejected for its size): at the native size each pixel is kept (exact magenta only is keyed, as
CS-1); larger, the scale is the render's size over the cell box's, and each native pixel takes the majority colour
(15-bit snapped) of the render pixels it covers, magenta (within `key_tol`) counted as background (the method the
CD-K pass used for the death knight's ATTACK). A render whose proportions differ is fitted inside the box, centred,
its foot on the box's bottom. Then 15-bit colour, binary alpha. Cells are `cs2_<piece>_<r>_<c>`; the sheet lives in
`approved/town/`, so every kit list holding `town` loads it (kit.load_kit).
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from gen.cs2_placeholder_pieces import PIECES, RENDER_ONLY, draw  # noqa: E402
from gen import cs2_art_sheets as SH  # noqa: E402

SRC = HERE / "user_art" / "cs2"
RECIPE = SRC / "recipe.yaml"
OUT = HERE / "approved" / "town" / "cs2_sites"
T = 48
COLS = 12
KEY = (255, 0, 255)


def snap15(c: np.ndarray) -> np.ndarray:
    v = np.clip(np.round(c / 255.0 * 31.0), 0, 31).astype(np.int32)
    return ((v << 3) | (v >> 2)).astype(np.uint8)


def keyed(rgb: np.ndarray, tol: int) -> np.ndarray:
    """The background mask: exact magenta at tol 0, else every pixel within tol of it on each channel."""
    return np.all(np.abs(rgb.astype(np.int32) - np.array(KEY)) <= tol, axis=2)


def to_native(rgb: np.ndarray, cw: int, ch: int, tol: int) -> tuple[np.ndarray, str]:
    """A render as an RGBA piece of cw x ch cells, and the method used (native, majority xS, majority fit xS)."""
    h, w = rgb.shape[:2]
    W, H = cw * T, ch * T
    out = np.zeros((H, W, 4), np.uint8)
    if (w, h) == (W, H):
        fig = ~keyed(rgb, tol)
        out[..., :3] = snap15(rgb.astype(np.float32))
        out[..., 3] = np.where(fig, 255, 0)
        out[out[..., 3] == 0] = 0
        return out, "native"
    s = max(w / W, h / H)                                   # render px per native px (fit inside the box)
    nw, nh = min(W, int(round(w / s))), min(H, int(round(h / s)))
    ox, oy = (W - nw) // 2, H - nh
    snapped = snap15(rgb.astype(np.float32))
    bg = keyed(rgb, tol)
    for y in range(nh):
        y0, y1 = int(y * s), max(int(y * s) + 1, int((y + 1) * s))
        for x in range(nw):
            x0, x1 = int(x * s), max(int(x * s) + 1, int((x + 1) * s))
            blk = snapped[y0:y1, x0:x1].reshape(-1, 3)
            fg = ~bg[y0:y1, x0:x1].reshape(-1)
            if fg.sum() * 2 <= fg.size:                     # mostly background: transparent
                continue
            cols, counts = np.unique(blk[fg], axis=0, return_counts=True)
            out[oy + y, ox + x, :3] = cols[int(np.argmax(counts))]
            out[oy + y, ox + x, 3] = 255
    fit = abs(w / W - h / H) / max(w / W, h / H) > 0.02
    return out, f"majority {'fit ' if fit else ''}x{s:.3f}"


def recipe() -> dict:
    return yaml.safe_load(RECIPE.read_text()) if RECIPE.is_file() else {"pieces": {}}


def piece(name: str, rec: dict | None, tol: int) -> tuple[np.ndarray, dict]:
    cw, ch = (PIECES.get(name) or (*RENDER_ONLY[name], None))[:2]
    if rec is None:
        return draw(name), {"source": "placeholder", "cells": [cw, ch]}
    data = (SRC / rec["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != rec["sha256"]:
        raise SystemExit(f"{name}: {rec['file']} does not match its recipe sha256")
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    arr, method = to_native(rgb, cw, ch, rec.get("key_tol", tol))
    return arr, {"source": "render", "cells": [cw, ch], "sha256": rec["sha256"], "size": [rgb.shape[1], rgb.shape[0]],
                 "method": method}


def cells_of(name: str) -> tuple[int, int]:
    return (PIECES.get(name) or (*RENDER_ONLY[name], None))[:2]


def build() -> tuple[bytes, str]:
    r = recipe()
    recs = r.get("pieces") or {}
    tol = int(r.get("key_tol", 48))
    walls = {n: im for n, (im, _) in SH.textures(r, SRC).items()}
    from_sheets = SH.sheet_pieces(r, SRC, cells_of, HERE / "approved", walls)
    names = sorted(set(PIECES) | {n for n in RENDER_ONLY if n in recs or n in from_sheets})
    pieces = {n: from_sheets[n] if n in from_sheets else piece(n, recs.get(n), tol) for n in names}
    x, y, shelf_h, place = 0, 0, 0, {}
    for n, (im, _) in pieces.items():
        cw, ch = im.shape[1] // T, im.shape[0] // T
        if x + cw > COLS:
            y, x, shelf_h = y + shelf_h, 0, 0
        place[n] = (x, y)
        x, shelf_h = x + cw, max(shelf_h, ch)
    rows = y + shelf_h
    tex = SH.textures(r, SRC)                               # the place-type textures, 3 a row below the pieces
    tex_at, tx, ty, th = {}, 0, rows * T, 0
    for n, (im, _) in tex.items():
        if tx + im.shape[1] > COLS * T:
            tx, ty, th = 0, ty + th, 0
        tex_at[n] = [tx, ty, im.shape[1], im.shape[0]]
        tx, th = tx + im.shape[1], max(th, im.shape[0])
    height = max(rows * T, ty + th)
    sheet = np.zeros((height, COLS * T, 4), np.uint8)
    cells = [["" for _ in range(COLS)] for _ in range(rows)]
    for n, (im, _) in pieces.items():
        px, py = place[n]
        sheet[py * T:py * T + im.shape[0], px * T:px * T + im.shape[1]] = im
        for rr in range(im.shape[0] // T):
            for cc in range(im.shape[1] // T):
                cells[py + rr][px + cc] = f"cs2_{n}_{rr}_{cc}"
    for n, (im, _) in tex.items():
        x0, y0, w, h = tex_at[n]
        sheet[y0:y0 + h, x0:x0 + w, :3] = im
        sheet[y0:y0 + h, x0:x0 + w, 3] = 255
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, "PNG", optimize=True)
    renders = sum(1 for _, m in pieces.values() if m["source"] == "render") + len(tex)
    meta = {"kit": "town", "sheet": "cs2_sites", "backend": "user" if renders else "offline",
            "tool": "assets-src/gen/cs2_art_cut.py", "approved": r.get("date", "2026-12-06"),
            "source": "gen/user_art/cs2/recipe.yaml", "tile": T, "cells": cells,
            "pieces": {n: {"at": list(place[n]), **m} for n, (_, m) in pieces.items()},
            "materials": {f"cs2_{n}": tex_at[n] for n in tex},
            "textures": {f"cs2_{n}": m for n, (_, m) in tex.items()},
            "note": f"CS-2 art pack (pass CS): {renders} of {len(pieces)} pieces are the user's renders, the rest "
                    "code-drawn placeholders (gen/cs2_placeholder_pieces.py) until their renders arrive"}
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n"


def check(_meta: dict | None = None) -> str | None:
    try:
        png, meta = build()
    except SystemExit as e:
        return str(e)
    if not OUT.with_suffix(".png").is_file() or OUT.with_suffix(".png").read_bytes() != png \
            or OUT.with_suffix(".json").read_text() != meta:
        return "cs2_sites: the committed sheet differs from the rebuild (re-run gen/cs2_art_cut.py)"
    return None


def check_ok() -> bool:
    return check() is None


def add(folder: Path, date: str) -> list[str]:
    """Record the brief's renders found in `folder` (`<piece>.png`) in the recipe, copied into gen/user_art/cs2/."""
    SRC.mkdir(parents=True, exist_ok=True)
    r = recipe()
    r.setdefault("pieces", {})
    r.update({"tool": "ChatGPT", "date": date, "key": list(KEY), "key_tol": int(r.get("key_tol", 48))})
    got = []
    for p in sorted(folder.glob("*.png")):
        if p.stem not in PIECES and p.stem not in RENDER_ONLY:
            continue
        shutil.copyfile(p, SRC / p.name)
        data = (SRC / p.name).read_bytes()
        cw, ch = (PIECES.get(p.stem) or (*RENDER_ONLY[p.stem], None))[:2]
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        _, method = to_native(rgb, cw, ch, r["key_tol"])
        r["pieces"][p.stem] = {"file": p.name, "sha256": hashlib.sha256(data).hexdigest(), "cells": [cw, ch],
                               "source_size": [rgb.shape[1], rgb.shape[0]], "method": method}
        got.append(p.stem)
    RECIPE.write_text("# CS-2 art pack (docs/CLASSIC_SITES_PLAN.md 9.3): the user's ChatGPT renders; gen/cs2_art_cut.py\n"
                      + yaml.safe_dump(r, sort_keys=True, width=140))
    return got


def selftest() -> list[str]:
    """The import's size rule on synthetic renders (no files): a placeholder upscaled x2, x4 and x3.7 (blurred
    magenta edges included) comes back pixel for pixel at native size; a wider render is fitted, foot down."""
    bad = []
    ref = draw("lamp_stand_full")
    rgb = np.where(ref[..., 3:] > 0, ref[..., :3], np.array(KEY, np.uint8)).astype(np.uint8)
    for k in (1, 2, 4, 3.7):
        big = np.asarray(Image.fromarray(rgb).resize((int(48 * k), int(96 * k)), Image.NEAREST))
        if k == 4:                                            # a JPEG-like near-magenta fringe
            big = big.copy()
            m = np.all(big == KEY, axis=2)
            big[m] = (250, 6, 247)
        got, method = to_native(big, 1, 2, 0 if k == 1 else 48)
        if not np.array_equal(got[..., 3] > 0, ref[..., 3] > 0):
            bad.append(f"x{k} ({method}): the alpha differs")
        elif not np.array_equal(got[ref[..., 3] > 0][:, :3], ref[ref[..., 3] > 0][:, :3]):
            bad.append(f"x{k} ({method}): a colour differs")
    wide = np.asarray(Image.fromarray(rgb).resize((192, 192), Image.NEAREST))
    got, method = to_native(wide, 1, 2, 48)
    if "fit" not in method or got[:48, :, 3].max() > 0 or got[48:, :, 3].max() == 0:
        bad.append(f"a square render of a 1x2 piece is not fitted foot down ({method})")
    return bad


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        bad = selftest()
        print("cs2_art_cut selftest: " + ("OK" if not bad else "; ".join(bad)))
        return 1 if bad else 0
    if "--check" in argv:
        why = check()
        print(f"cs2_art_cut: {why or 'OK'}")
        return 1 if why else 0
    from gen import cs2_art_add as ADD                      # the recorders (they import this module)
    if "--add-sheets" in argv:
        i = argv.index("--add-sheets")
        got = ADD.add_sheets(Path(argv[i + 1]), Path(argv[i + 2]), argv[i + 3] if len(argv) > i + 3 else "2026-12-07")
        print(f"cs2_art_cut: recorded {len(got)} sheets: {', '.join(got)}")
    if "--add-job" in argv:                                 # CS art: one cs_art_fix job (PACK RENDER SHEET_ID [DATE])
        i = argv.index("--add-job")
        rnd = int(argv[argv.index("--round") + 1]) if "--round" in argv else 2
        got = ADD.add_job(Path(argv[i + 1]).expanduser(), Path(argv[i + 2]).expanduser(), argv[i + 3],
                          argv[i + 4] if len(argv) > i + 4 and not argv[i + 4].startswith("--") else "2026-12-08", rnd)
        print(f"cs2_art_cut: recorded job sheet {got}")
    if "--add-textures" in argv:
        i = argv.index("--add-textures")
        side = Path(argv[i + 2]) if len(argv) > i + 2 and not argv[i + 2].startswith("--") else None
        got = ADD.add_textures(Path(argv[i + 1]), side, "bedrock (Stability on Bedrock; user-approved 2026-12-06/07)")
        print(f"cs2_art_cut: recorded {len(got)} textures: {', '.join(got)}")
    if "--add" in argv:
        i = argv.index("--add")
        got = add(Path(argv[i + 1]), argv[i + 2] if len(argv) > i + 2 else "2026-12-06")
        print(f"cs2_art_cut: recorded {len(got)} renders: {', '.join(got) or 'none'}")
    png, meta = build()
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_text(meta)
    print(OUT.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
