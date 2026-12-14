"""Pass DPU (user ruling 2026-12-07): the 51 dungeon props (props_ar) from the user's own ChatGPT renders.

The user rendered seven prop sheets in ChatGPT from the packs in $TF_WIP_DIR/archive/job-packs/dungeon_packs/ (one
prompt per sheet; today's Bedrock props as the numbered layout reference, two in-game dungeon crops). They are tracked
in gen/user_art/dungeon/<pack>.png and decoded by gen/user_grid.py (true pixel art on an exact grid; piece count,
uniform blocks, footprint fit); no AI call. prop_cut.py takes the frames into the same cells (ar_<id>_<r>_<c>);
a lit prop's flame mask is re-derived from the new art by prop_cut.flame (its hue inside the prop's flame rect), and
the room doors (rooms_bake.py) are re-cut from the new doorways by the compiler. `CLEAN` lists the per-prop fixes of
a render's defects (each logged in the prop's record).
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

from gen import user_grid as UG

HERE = Path(__file__).resolve().parent
ART = HERE / "user_art" / "dungeon"
APPROVED = "2026-12-07"

# pack -> (sha256 of the tracked render, rows of the layout, the props in reading order)
PACKS: dict[str, tuple[str, int, list[str]]] = {
    "ar_doors": ("5f4b709facd7fb260aac664d22ca6dc02c3e86bcb96183bfd89e07c0b94baa07", 2,
                ['portcullis_closed', 'portcullis_open', 'iron_door', 'bar_gate', 'bookshelf_ruined', 'clam_altar']),
    "ar_lit_small": ("4b6ae4e43f6a411d44ac2ef564ab2d17b27b4036c904c8f9aa8c09ddaaac2e21", 2,
                    ['wall_torch', 'cauldron_brew', 'cauldron_fire', 'fiend_brazier', 'sun_brazier', 'bog_lantern', 'lava_vent', 'mushrooms_glow', 'console', 'magma_mound']),
    "ar_lit_tall": ("b3151ce12035cf5bc63b3e52f1b080a0334aaccbff8f2a9f41d2126a727b1d6a", 1,
                   ['standing_torch', 'brazier_tall', 'candelabra', 'fire_idol', 'light_pylon', 'drake_brazier']),
    "ar_small_a": ("8bbe9e09a2888f845929da7434e2166bcdf2fec99de1484b01a05ac3271ed1b9", 2,
                  ['cage_floor', 'cobweb', 'bone_pile', 'skull', 'skeleton_slumped', 'barrels', 'barrel_tipped', 'crystal_cluster', 'mine_cart_gold', 'mine_cart_ore']),
    "ar_small_b": ("45572d1523d8e46975ca39a8e2e506879d69a77dd04655f97f90fe464ca0615c", 1,
                  ['ice_shards', 'ice_block', 'coral_pink', 'robot_husk', 'sand_urn']),
    "ar_tall_a": ("0e8555aeb16639b38dddc1ca1c8dc71afe9336607077d932ad4a3a66354b6992", 2,
                 ['cage_hanging', 'wall_chains', 'crystal_tall', 'stalagmite', 'obsidian_spire', 'ice_pillar', 'ice_spire', 'frozen_knight']),
    "ar_tall_b": ("58f55d4724988262f0f7e629b03e76952533e069c6aa8fb499d3acdb99548c84", 1,
                 ['kelp', 'pipes', 'obelisk', 'ruin_column_rune', 'sealed_coffin', 'stone_coffin']),
}
PACK_OF = {n: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, n in enumerate(ids)}
# prop -> the render's background colour drawn behind it (a solid fill the cutter keeps as art): cleared where it
# touches the transparent surround, flooding through that exact colour only (the art's own pixels of it stay)
CLEAN = {"crystal_cluster": {"bg_flood": [148, 82, 206]}}
_ONCE: dict[str, dict] | None = None


def _flood(frame: Image.Image, rgb: list[int]) -> tuple[Image.Image, int]:
    a = np.array(frame)
    H, W = a.shape[:2]
    bg = (a[..., 3] > 0) & np.all(a[..., :3] == rgb, axis=2)
    tr = a[..., 3] == 0
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1))
    q = deque((y, x) for y, x in zip(*np.nonzero(bg))
              if any(0 <= y + dy < H and 0 <= x + dx < W and tr[y + dy, x + dx] for dy, dx in steps))
    seen = np.zeros_like(bg)
    while q:
        y, x = q.popleft()
        if seen[y, x]:
            continue
        seen[y, x] = True
        q.extend((y + dy, x + dx) for dy, dx in steps
                 if 0 <= y + dy < H and 0 <= x + dx < W and bg[y + dy, x + dx] and not seen[y + dy, x + dx])
    a[seen] = 0
    return Image.fromarray(a, "RGBA"), int(seen.sum())


def frames(sizes: dict[str, tuple[int, int]]) -> dict[str, dict]:
    """{prop: decoded frame} of every pack, decoded once per process (`sizes`: prop -> cells w, h)."""
    global _ONCE
    if _ONCE is None:
        out = {}
        for pack, (sha, rows, ids) in PACKS.items():
            out.update(UG.decode(ART / f"{pack}.png", sha, rows, [(n, sizes[n]) for n in ids], tag="dungeon_user"))
        for pid, fix in CLEAN.items():
            out[pid]["frame"], out[pid]["cleared"] = _flood(out[pid]["frame"], fix["bg_flood"])
        _ONCE = out
    return _ONCE


def record(name: str, f: dict) -> dict:
    pack, _ = PACK_OF[name]
    rec = {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/dungeon/{pack}.png",
           "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "art_px": f["art_px"],
           "approved": APPROVED}
    if name in CLEAN:
        rec["clean"] = {**CLEAN[name], "cleared_px": f["cleared"]}
    return rec


def check(meta: dict) -> str | None:
    """The style lock of the user prop sheet (selftest dispatch, field_user.user_check): the renders match their sha256
    and re-import cleanly, and the committed sheet rebuilds byte for byte. None when it holds, else why."""
    from gen import prop_cut as PC
    try:
        sheet, built = PC.build()
    except SystemExit as err:
        return str(err)
    if built["props"] != meta.get("props"):
        return "props_ar.json differs from a rebuild"
    if not np.array_equal(np.asarray(Image.open(PC.OUT.with_suffix(".png")).convert("RGBA")), np.asarray(sheet)):
        return "props_ar.png differs from a rebuild"
    return None
