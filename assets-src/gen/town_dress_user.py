"""Pass TDU (user ruling 2026-12-06): Onrac's and Gaia's town props from the user's own ChatGPT renders.

The user rendered six prop sheets in ChatGPT from the packs in ~/temp/ff-game/prop_packs/ (one prompt per sheet; the
Bedrock props of pass TD as the numbered layout reference). They are tracked in gen/user_art/props_td/<pack>.png and
read here; no AI call. Each render is true pixel art on an exact grid (PITCH screen px per art px, every block one
colour) on a flat #FF00FF background, drawn at the game's own scale, so a prop is decoded without resampling:

  - the figures are the 8-connected pieces of non-magenta px, in reading order over the pack's `rows`; their count
    must equal the pack's prop list;
  - the grid pitch is the commonest colour-run length of the sheet, its phase per figure the commonest edge column /
    row mod the pitch; every block must be uniform (one colour), so nothing is guessed;
  - each block's centre px is the art px, snapped to 15 bits; alpha binary (the figure's own mask);
  - the figure is placed in its footprint (cells x 48 px) centred, its bottom on the second-last row (the Bedrock
    cut's `bottom_pad` 1); a figure larger than its footprint is refused.

town_dress_cut.py builds approved/town/props_td from these frames (the Bedrock picks of gen/town_dress_spec.py SPEC keep
only the sheet's layout); `check` re-imports every render and rebuilds the committed sheet byte for byte.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

from gen.landmark_pix import components, snap15

HERE = Path(__file__).resolve().parent
ART = HERE / "user_art" / "props_td"
T = 48
KEY = (255, 0, 255)
APPROVED = "2026-12-06"

# pack -> (sha256 of the tracked render, rows of the layout, the props in reading order)
PACKS: dict[str, tuple[str, int, list[str]]] = {
    "onrac_small": ("b29924d55606f6d7e0154b97ddfa440d61f4946864c9b79a6de8f373ba3d704d", 2,
                    ["onr_crabpots", "onr_ropecoil", "onr_anchor", "onr_buoys",
                     "onr_tarpot", "onr_bollard", "onr_fishbasket", "onr_kelpbarrel"]),
    "onrac_large": ("d578ad725d99fdb7770a0442afc69aafb08ccd81a85450e7daf72bf75111fbe0", 2,
                    ["onr_netframe", "onr_whalebone", "onr_fishstall", "onr_shrine"]),
    "onrac_mixed": ("90f4c42486cf3e54753de19771cff56c0b673ce1b96460dc1b29daa32274ea39", 1,
                    ["onr_codrack", "onr_figurehead", "onr_oars", "onr_rowboat"]),
    "gaia_small": ("2eb83d35cac1abcdbc228ae3301258d183ad4a3a822f3ca5ddaba426cfb3c3ba", 2,
                   ["gai_cairn", "gai_heather", "gai_skep", "gai_wool",
                    "gai_spinwheel", "gai_ropecoil", "gai_millstone", "gai_herbs"]),
    "gaia_tall": ("fe9d7b9eecac34b85d4e8e2841477b20c448ac6f96db06891aace68c6893d213", 1,
                  ["gai_chimes", "gai_vane", "gai_windsock", "gai_barometer"]),
    "gaia_wide": ("5fb45046d82a7080020132f08c6c35d17829a4cd4730c137ea7cbd42eee9d33d", 3,
                  ["gai_drystone", "gai_trough", "gai_flagline"]),
}
PACK_OF = {pid: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, pid in enumerate(ids)}


def _pitch(a: np.ndarray) -> int:
    runs = []
    for y in range(0, a.shape[0], 3):
        idx = np.flatnonzero(np.any(np.diff(a[y], axis=0) != 0, axis=1))
        runs.append(np.diff(idx))
    h = np.bincount(np.concatenate(runs))
    return int(np.argmax(h[2:]) + 2)


def _phase(edges: np.ndarray, p: int) -> int:
    return int(np.argmax(np.bincount(edges % p, minlength=p)))


def decode(pack: str) -> dict[str, dict]:
    """pack -> {prop id: {"frame": RGBA footprint image, "pitch", "art_px": [w, h], "index"}}; raises on a defect."""
    sha, nrows, ids = PACKS[pack]
    path = ART / f"{pack}.png"
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"town_dress_user: {path} does not match its recorded sha256")
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    fg = ~np.all(a == KEY, axis=2)
    lab, n = components(fg)
    if n != len(ids):
        raise SystemExit(f"town_dress_user: {pack} has {n} pieces, its layout {len(ids)}")
    band = a.shape[0] / nrows
    figs = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        figs.append((int((ys.min() + ys.max()) / 2 // band), int(xs.min()), i, ys, xs))
    figs.sort(key=lambda f: (f[0], f[1]))
    p = _pitch(a)
    from gen.town_dress_spec import SPEC
    out = {}
    for k, (pid, (_, _, i, ys, xs)) in enumerate(zip(ids, figs)):
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = a[y0:y1, x0:x1]
        ex = np.nonzero(np.any(np.diff(sub, axis=1) != 0, axis=2))[1] + 1 + x0
        ey = np.nonzero(np.any(np.diff(sub, axis=0) != 0, axis=2))[0] + 1 + y0
        fx, fy = _phase(ex, p), _phase(ey, p)
        bx0 = x0 - ((x0 - fx) % p)                     # the block grid's first column / row at or before the figure
        by0 = y0 - ((y0 - fy) % p)
        cols = np.arange(bx0, x1, p)
        rows = np.arange(by0, y1, p)
        m = lab == i
        art = np.zeros((len(rows), len(cols), 4), np.uint8)
        for r, yy in enumerate(rows):
            for c, xx in enumerate(cols):
                blk, bm = a[yy:yy + p, xx:xx + p], m[yy:yy + p, xx:xx + p]
                if not bm.any():
                    continue
                if not bm.all() or (blk != blk[0, 0]).any():
                    raise SystemExit(f"town_dress_user: {pack} {pid}: block at ({xx}, {yy}) is not one colour")
                art[r, c, :3] = snap15(blk[0, 0].astype(np.float32)[None])[0]
                art[r, c, 3] = 255
        al = art[..., 3] > 0                           # trim to the figure
        rr, cc = np.nonzero(al)
        art = art[rr.min():rr.max() + 1, cc.min():cc.max() + 1]
        h, w = art.shape[:2]
        cw, ch = SPEC[pid][2]
        W, H = cw * T, ch * T
        if w > W or h > H - 1:
            raise SystemExit(f"town_dress_user: {pack} {pid}: {w}x{h} art px over its {W}x{H} footprint")
        frame = np.zeros((H, W, 4), np.uint8)
        ox, oy = (W - w) // 2, H - 1 - h
        frame[oy:oy + h, ox:ox + w] = art
        out[pid] = {"frame": Image.fromarray(frame, "RGBA"), "pitch": p, "art_px": [w, h], "index": k}
    return out


def frames() -> dict[str, dict]:
    return {pid: f for pack in PACKS for pid, f in decode(pack).items()}


def record(pid: str, f: dict) -> dict:
    pack, _ = PACK_OF[pid]
    return {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/props_td/{pack}.png",
            "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "art_px": f["art_px"]}


def check(meta: dict) -> str | None:
    """The style lock of the user prop sheet (selftest dispatch, field_user.user_check): every render matches its
    sha256 and re-imports cleanly, and the committed sheet rebuilds byte for byte. None when it holds, else why."""
    from gen import town_dress_cut as TDC
    try:
        sheet, built = TDC.build()
    except SystemExit as err:
        return str(err)
    if built["props"] != meta.get("props"):
        return "props_td.json differs from a rebuild"
    png = TDC.OUT.with_suffix(".png")
    if not np.array_equal(np.asarray(Image.open(png).convert("RGBA")), np.asarray(sheet)):
        return "props_td.png differs from a rebuild"
    return None
