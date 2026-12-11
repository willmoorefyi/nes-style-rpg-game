"""The CS-2 texture sets' offline importer (CS-2 fix, the user's ruling 2026-12-07: one matched set per place type;
~/temp/ff-game/cs2_texture_pack/README.md 6, the user's ChatGPT renders).

  python3 -I assets-src/gen/cs2_tex_cut.py                      # build gen/approved/town/cs2_textures.{png,json}
  python3 -I assets-src/gen/cs2_tex_cut.py --check              # rebuild in memory; exit 1 unless the sheet matches
  python3 -I assets-src/gen/cs2_tex_cut.py --add PACK_DIR RENDER  # copy a render into gen/user_art/cs2tex/ and record
                                                                # it with its pack's layout.json in recipe.yaml
    python3 -I assets-src/gen/cs2_tex_cut.py --pack cs3|cs4|cs5|cs6 [--check | --add PACK_DIR RENDER]   # CS-3 .. CS-6 sets

CS-3 (pass CS wave 3): the EARTH place types' sets (mine, millrace, undercroft, fen, sunken_temple) are a second
pack with its own recipe (`gen/user_art/cs3tex/`) and sheet (`gen/approved/town/cs3_textures`, materials
`cs3t_<place>_<piece>`, one band per set, 6 textures wide: the fen adds its boardwalk `bridge`), so the CS-2 sheet's
bytes never change; `--check` with no `--pack` checks both.

Per set (a pack of the brief): the render is scaled by its width over 1536; each piece's drawn extent (the
non-magenta bbox inside its guide rect grown by 6 %) is cut to native px by majority colour (ChatGPT drew on a 2 px
grid). The ceiling and the face are one drawn block, cut as 192 x 288 and split, so the face's cap stays registered
to the ceiling. Textures: a magenta px is a defect, filled by its neighbours. Overlays (the rubble): opaque where at
least half the render px are not magenta, despilled. Then 15-bit colour, the whole set quantised to 32 colours and each
piece to 16, single px despeckled (wrapping on the tiling axes), each tiling axis's wrap seam measured and repaired
when over 1.25 (a face is never repaired on y), and the join checks of 6.4 recorded. A set's recipe
`smooth_x: [piece]` repairs a piece's x seam even under 1.25 (kept only when it improves). `value: {piece: f}` multiplies a piece's colours by f before the 15-bit snap (logged in the sheet's json): the grove's
near-black pool read as a hole beside the code shore (the coordinator's rule 2026-12-07). Textures go in as sheet
`materials` (`cs2t_<place>_<piece>`), the rubble decals as cells (`cs2t_<place>_rubble_a_0_0` ...); a set is one band
of the sheet (a cell row, then its textures side by side), so a later set adds a band.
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
from gen import cs2_tex_ops as O  # noqa: E402

T = 48
BAND_H = 5 * T                       # a cell row + the 192 px textures
SEAM_MAX = 1.25
# pack -> (user art folder, sheet name, material prefix, sheet width, note)
PACKS = {"cs2": ("cs2tex", "cs2_textures", "cs2t", 5 * 192,
                 "CS-2 fix: the user's matched texture sets (ChatGPT), one band per place type; the edges are made "
                 "in code from them (tools/site_edges.py)"),
         "cs3": ("cs3tex", "cs3_textures", "cs3t", 6 * 192 + 96,     # + the fen's boardwalk turned (`_bridge_v`)
                 "CS-3: the EARTH sites' matched texture sets (the user's ChatGPT renders, 2026-12-08), one band per "
                 "place type; the edges are made in code from them (tools/site_edges.py)"),
         "cs4": ("cs4tex", "cs4_textures", "cs4t", 5 * 192,
                 "CS-4: the FIRE sites' matched texture sets (the user's ChatGPT renders, 2026-12-09), one band per "
                 "place type; the edges are made in code from them (tools/site_edges.py)"),
         "cs5": ("cs5tex", "cs5_textures", "cs5t", 5 * 192,
                 "CS-5: the ORDEAL sites' matched texture sets (the user's ChatGPT renders, 2026-12-09), one band per "
                 "place type; the edges are made in code from them (tools/site_edges.py)"),
         "cs6": ("cs6tex", "cs6_textures", "cs6t", 5 * 192,
                 "CS-6: the WATER sites' matched texture sets (the user's ChatGPT renders, 2026-12-09), one band per "
                 "place type; the edges are made in code from them (tools/site_edges.py)"),
         "cs7": ("cs7tex", "cs7_textures", "cs7t", 5 * 192,
                 "CS-7: the WIND sites' matched texture sets (the user's ChatGPT renders, 2026-12-10), one band per "
                 "place type; the edges are made in code from them (tools/site_edges.py)"),
         "ice": ("icetex", "ice_textures", "icet", 5 * 192,
                 "Playtest fix 4: the Ice Cavern's matched texture set (the user's ChatGPT render, 2026-12-11), "
                 "place type ice_cave; the edges are made in code from it (tools/site_edges.py)")}
PACK = "cs2"


def use(pack: str) -> None:
    """Select the pack the module's paths and names refer to."""
    global PACK, SRC, RECIPE, OUT, PREFIX, SHEET_W, NOTE
    folder, sheet, PREFIX, SHEET_W, NOTE = PACKS[pack]
    PACK, SRC, OUT = pack, HERE / "user_art" / folder, HERE / "approved" / "town" / sheet
    RECIPE = SRC / "recipe.yaml"


use("cs2")


def recipe() -> dict:
    return yaml.safe_load(RECIPE.read_text()) if RECIPE.exists() else {"sets": {}}


def cut_set(rec: dict) -> tuple[dict[str, np.ndarray], dict]:
    """One render to its pieces (name -> RGBA native) and its record (methods, repairs, checks)."""
    raw = (SRC / rec["file"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != rec["sha256"]:
        raise SystemExit(f"cs2_tex_cut: {rec['file']} differs from its recipe sha256")
    rgb = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")).astype(np.int32)
    L = rec["layout"]
    s = rgb.shape[1] / L["render_size"][0]
    if abs(rgb.shape[0] / L["render_size"][1] - s) > 0.02 * s:
        raise SystemExit(f"cs2_tex_cut: {rec['file']} is not the pack's proportions")
    by = {p["piece"]: p for p in L["pieces"]}
    scale = lambda r: [v * s for v in r]                                # noqa: E731
    out: dict[str, np.ndarray] = {}
    info: dict = {"scale": round(s, 4), "pieces": {}}
    if "ceiling" in by and "face" in by:                               # one drawn block: cut together, then split
        g0, g1 = scale(by["ceiling"]["guide"]), scale(by["face"]["guide"])
        block = [g0[0], g0[1], max(g0[2], g1[2]), g1[1] + g1[3] - g0[1]]
        ext = O.extent(rgb, block)
        a = O.majority(rgb, ext, (192, 288))
        out["ceiling"], out["face"] = a[:192].copy(), a[192:].copy()
        for n in ("ceiling", "face"):
            info["pieces"][n] = {"extent": [round(v, 1) for v in ext], "method": "majority (ceiling + face block)"}
    for p in L["pieces"]:
        n = p["piece"]
        if n in out:
            continue
        g = scale(p["guide"])
        if p["role"] == "overlay":
            a = O.majority(rgb, g, p["size"], alpha=True)
            O.despill(a)
            info["pieces"][n] = {"extent": [round(v, 1) for v in g], "method": "majority, alpha >= 1/2, despill 60"}
        else:
            ext = O.extent(rgb, g)
            a = O.majority(rgb, ext, p["size"])
            info["pieces"][n] = {"extent": [round(v, 1) for v in ext], "method": "majority"}
        out[n] = a
    for n, f in (rec.get("value") or {}).items():           # a logged lift (a piece too dark for its role)
        out[n][..., :3] = np.clip(out[n][..., :3].astype(np.float64) * f, 0, 255).astype(np.uint8)
        info["pieces"][n]["value"] = f
    for n, a in out.items():
        a[..., :3] = O.snap15(a[..., :3])
        if by[n]["role"] == "texture":
            info["pieces"][n]["magenta_filled"] = O.fill_holes(a)
    info["palette"] = int(len(O.quantise(out)))
    for n, a in out.items():
        p, rep = by[n], info["pieces"][n]
        rep["despeckled"] = O.despeckle(a, "x" in p["tiling"], "y" in p["tiling"])
        if p["role"] != "texture":
            continue
        rx = O.seam_ratio(a, 1)
        if rx > SEAM_MAX or n in (rec.get("smooth_x") or []):     # `smooth_x`: a seam the coordinator saw by eye
            a[:], strip = O.repair_x(a)
            rep["repair_x"] = {"before": round(rx, 3), "overlap": strip}
        rep["seam_x"] = round(O.seam_ratio(a, 1), 3)
        rep["band_x"] = round(O.band(a, 1), 2)
        if "y" in p["tiling"] and n != "face" and O.seam_ratio(a, 0) > SEAM_MAX:   # never a face on y
            ry = O.seam_ratio(a, 0)
            t, strip = O.repair_x(np.ascontiguousarray(a.transpose(1, 0, 2)))
            a[:] = t.transpose(1, 0, 2)
            rep["repair_y"] = {"before": round(ry, 3), "overlap": strip}
        if "y" in p["tiling"]:
            rep["seam_y"] = round(O.seam_ratio(a, 0), 3)
            rep["band_y"] = round(O.band(a, 0), 2)
        rep["colours"] = int(len(np.unique(a[..., :3].reshape(-1, 3), axis=0)))
    info["checks"] = checks(out)
    return out, info


def checks(p: dict[str, np.ndarray]) -> dict:
    """The join checks (README 6.4), recorded for the review (not gates: the user judges the joins)."""
    c: dict = {}
    if "ceiling" in p and "face" in p:
        f, ce = p["face"], p["ceiling"]
        c["ceiling191_face0"] = round(O.join_ratio(ce[-1], f[0], f), 3)
        c["ceiling0_face0"] = round(O.join_ratio(ce[0], f[0], f), 3)
        c["face7_face56"] = round(O.join_ratio(f[7], f[56], f), 3)
        c["courses_corr"] = round(O.edge_profile_corr(f, 8, 40, 56), 3)
        pal = lambda a: {tuple(v) for v in a[..., :3].reshape(-1, 3)}          # noqa: E731
        c["face_ceiling_shared"] = len(pal(f) & pal(ce))
    if "floor" in p and "ground2" in p:
        lum = lambda a: float((a[..., :3].astype(np.float64) * O.LUMA).sum(-1).mean())  # noqa: E731
        c["floor_ground2_dluma"] = round(abs(lum(p["floor"]) - lum(p["ground2"])), 2)
    return c


def build() -> tuple[bytes, str]:
    r = recipe()
    sets = sorted(r["sets"].items())
    sheet = np.zeros((max(1, len(sets)) * BAND_H, SHEET_W, 4), np.uint8)
    cells: list[list[str]] = []
    materials, meta_sets = {}, {}
    for i, (sid, rec) in enumerate(sets):
        pieces, info = cut_set(rec)
        place, y0 = rec["layout"]["place"], i * BAND_H
        row: list[str] = []
        x = 0
        for p in rec["layout"]["pieces"]:
            a, n = pieces[p["piece"]], f"{PREFIX}_{place}_{p['piece']}"
            if p["role"] == "overlay":
                h, w = a.shape[:2]
                sheet[y0:y0 + h, len(row) * T:len(row) * T + w] = a
                row += [f"{n}_0_{c}" for c in range(w // T)]
            else:
                h, w = a.shape[:2]
                sheet[y0 + T:y0 + T + h, x:x + w] = a
                materials[n] = [x, y0 + T, w, h]
                x += w
                if p["piece"] == "bridge":   # the kit draws a north-south run from `bridge_v`, the deck turned a quarter
                    sheet[y0 + T:y0 + T + w, x:x + h] = np.transpose(a, (1, 0, 2))
                    materials[f"{n}_v"] = [x, y0 + T, h, w]
                    x += h
        cells += [row] + [[] for _ in range(BAND_H // T - 1)]
        meta_sets[sid] = {"place": place, "file": rec["file"], "sha256": rec["sha256"], "date": rec["date"],
                          "source_size": rec["source_size"], **info}
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, format="PNG", optimize=True)
    meta = {"kit": "town", "sheet": OUT.name, "backend": "user", "tool": "assets-src/gen/cs2_tex_cut.py",
            "source": f"gen/user_art/{SRC.name}/recipe.yaml", "tile": T, "cells": cells, "materials": materials,
            "sets": meta_sets, "note": NOTE}
    return buf.getvalue(), json.dumps(meta, indent=1, sort_keys=True) + "\n"


def check(meta: dict | None = None) -> str | None:
    """The style-lock dispatch (field_user.user_check): None when a rebuild matches the committed sheet (the sheet
    `meta` names, else every pack's)."""
    keep = PACK
    try:
        for pack, rec in PACKS.items():
            if meta and meta.get("sheet") not in (None, rec[1]):
                continue
            use(pack)
            png, js = build()
            ok = OUT.with_suffix(".png").is_file() and OUT.with_suffix(".png").read_bytes() == png \
                and OUT.with_suffix(".json").read_text() == js
            if not ok:
                return f"cs2_tex_cut --check: the committed {OUT.name} differs from a rebuild"
    finally:
        use(keep)
    return None


def add(pack_dir: Path, render: Path, date: str) -> str:
    L = json.loads((pack_dir / "layout.json").read_text())
    SRC.mkdir(parents=True, exist_ok=True)
    sid = L.get("pack") or L["job"]
    name = f"{sid}.png"
    shutil.copyfile(render, SRC / name)
    raw = (SRC / name).read_bytes()
    w, h = Image.open(SRC / name).size
    r = recipe()
    r.setdefault("sets", {})[sid] = {"file": name, "sha256": hashlib.sha256(raw).hexdigest(), "date": date,
                                          "source_size": [w, h], "tool": "ChatGPT (the user's render)",
                                          "layout": L}
    r["note"] = ("CS-2 fix: the user's matched texture sets; gen/cs2_tex_cut.py cuts them (README 6 of the pack brief)"
                 if PACK == "cs2" else f"{PACKS[PACK][4].split(' (')[0]}; gen/cs2_tex_cut.py --pack {PACK} cuts them")
    RECIPE.write_text(yaml.safe_dump(r, sort_keys=True, width=120))
    return sid


def main(argv: list[str]) -> int:
    if "--pack" in argv:
        i = argv.index("--pack")
        use(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
        if argv[:1] == ["--check"]:
            why = check({"sheet": OUT.name})
            print(why or f"cs2_tex_cut --check ({PACK}): OK")
            return 1 if why else 0
    if argv[:1] == ["--add"]:
        print("cs2_tex_cut: added", add(Path(argv[1]).expanduser(), Path(argv[2]).expanduser(),
                                      argv[3] if len(argv) > 3 else "2026-12-07"))
        return 0
    if argv[:1] == ["--check"]:
        why = check()
        print(why or "cs2_tex_cut --check: OK")
        return 1 if why else 0
    png, js = build()
    OUT.with_suffix(".png").write_bytes(png)
    OUT.with_suffix(".json").write_text(js)
    for sid, s in json.loads(js)["sets"].items():
        print(f"cs2_tex_cut: {sid} ({s['place']}): palette {s['palette']}, checks {s['checks']}")
        for n, p in s["pieces"].items():
            print("   ", n, {k: v for k, v in p.items() if k not in ("extent", "method")})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
