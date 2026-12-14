"""Pass OWA (user ruling 2026-12-06): the world-map landmark icons from the user's own ChatGPT renders.

The user rendered seven icon sheets in ChatGPT from the packs in $TF_WIP_DIR/archive/job-packs/ow_packs/ (one prompt per
sheet; the Bedrock icons of passes LM / LM2 / LM4 / LM5 as the numbered layout reference, with each icon's tile grid and
its door tiles marked). They are tracked in gen/user_art/landmarks/<pack>.png and decoded by gen/user_grid.py (true
pixel art on an exact grid; piece count, uniform blocks, footprint fit, an integer shrink if a sheet was drawn too big);
no AI call. landmark_cut.py builds the landmark sheets from these frames into the same cells (<name>_icon_<r>_<c>);
`check` re-imports every render and rebuilds the committed sheets byte for byte.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from gen import user_grid as UG

HERE = Path(__file__).resolve().parent
ART = HERE / "user_art" / "landmarks"
APPROVED = "2026-12-06"

# pack -> (sha256 of the tracked render, rows of the layout, the icons in reading order)
PACKS: dict[str, tuple[str, int, list[str]]] = {
    "ow_tall_a": ("6960a4a6705a0d2eafb8e792dffb6382a790f9dc9f8987468884b317a1449e96", 1,
               ['windmill', 'western_keep', 'tower', 'lighthouse']),
    "ow_tall_b": ("2b906425a7db25cf91f910adca8c406fe8b0edcae2c8d13e4b5ab28c0f86fd93", 1,
               ['bell_tower', 'mirage_tower', 'waterfall']),
    "ow_square": ("54e07831ff1ffe70a2e03a22d76b38f8e3f88ee5d9135d247fe11f3ea4519305", 2,
               ['cave_mouth', 'shrine', 'sky_ring', 'ice_floe', 'tent', 'dome', 'standing_stones', 'hermit_hut']),
    "ow_wide": ("df208b87fac7a0ff389c3416ead9391ca7912f526897d32928344d66ebef07ac", 2,
               ['volcano', 'buried_hull', 'dock_post', 'tuft']),
    "ow_boats": ("a7a15ac5e95638bc0c9a06ef31b0a6c1d628a0d9e4fa1228ee042bf98ba8d533", 3,
               ['brig', 'submarine', 'fishing_boat']),
    "ow_towns_a": ("6addaa949d6a275541e6a67383a3d3e747a5fa23e186f650aad0a35bf01378c0", 2,
               ['town_pravoka', 'town_elfheim', 'town_crescent', 'citadel']),
    "ow_towns_b": ("cfc4b9882981a85cbcc3909d560fe0368d5c3f6799910c9414e5fa882854710a", 2,
               ['town_melmond', 'town_onrac', 'town_gaia', 'lufenia']),
}
PACK_OF = {n: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, n in enumerate(ids)}
NOTES = {   # pass OWA: what the game still does around a user icon
    "volcano": "OWA: the user's render has no smoke; the engine draws it (ambient smoke, re-anchored on its crater)",
    "brig": "OWA: drawn with its whole hull; the map draws the lower hull into the water (deco waterline)",
    "submarine": "OWA: drawn with its whole hull; the map draws the lower hull into the water (deco waterline)",
    "fishing_boat": "OWA: drawn with its whole hull; the map draws the lower hull into the water (deco waterline)",
    "cave_mouth": "OWA: the opening centred at the bottom (13 caves place it, some with a -24 px offset)",
}


_ONCE: dict[str, dict] | None = None


def frames_once(sizes: dict[str, tuple[int, int]]) -> dict[str, dict]:
    """frames(), decoded once per process (landmark_cut builds three sheets from them)."""
    global _ONCE
    if _ONCE is None:
        _ONCE = frames(sizes)
    return _ONCE



def frames(sizes: dict[str, tuple[int, int]]) -> dict[str, dict]:
    """{icon: decoded frame} for every icon of every pack; `sizes`: icon -> (cells w, h) from landmark_cut's SPECs."""
    out = {}
    for pack, (sha, rows, ids) in PACKS.items():
        out.update(UG.decode(ART / f"{pack}.png", sha, rows, [(n, sizes[n]) for n in ids], shrink=True,
                             tag="landmark_user"))
    return out


def record(name: str, f: dict) -> dict:
    pack, _ = PACK_OF[name]
    return {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/landmarks/{pack}.png",
            "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "shrink": f["shrink"],
            "art_px": f["art_px"]}


def check(meta: dict) -> str | None:
    """The style lock of a user landmark sheet (selftest dispatch, field_user.user_check): its renders match their
    sha256 and re-import cleanly, and the committed sheet rebuilds byte for byte. None when it holds, else why."""
    from gen import landmark_cut as LC
    name = meta.get("sheet")
    if name not in LC.SHEETS:
        return f"unknown landmark sheet {name!r}"
    out, spec, approved, note = LC.SHEETS[name]
    try:
        sheet, built = LC.build(spec, name, approved, note)
    except SystemExit as err:
        return str(err)
    if built["landmarks"] != meta.get("landmarks"):
        return f"{name}.json differs from a rebuild"
    if not np.array_equal(np.asarray(Image.open(out.with_suffix(".png")).convert("RGBA")), np.asarray(sheet)):
        return f"{name}.png differs from a rebuild"
    return None
