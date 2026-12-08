"""Pass SPU (user ruling 2026-12-06): the town-theme set pieces from the user's own ChatGPT renders.

The user rendered six set-piece sheets in ChatGPT from the packs in ~/temp/ff-game/setpiece_packs/ (one prompt per
sheet; today's Bedrock pieces as the numbered layout reference, each town's concept board and an in-game crop). They
are tracked in gen/user_art/setpieces/<pack>.png and decoded by gen/user_grid.py (true pixel art on an exact grid;
piece count, uniform blocks, footprint fit, an integer shrink if drawn too big); no AI call. town_theme_cut.py writes
each placed piece's frame over its cells (<piece>_<r>_<c>) in its theme sheet, beside the theme's Bedrock house
modules and materials, and records it under the sheet's `user`; `--check` rebuilds every sheet byte for byte.
The four unplaced pieces (cor_shed, drg_pillar_slim, dwf_pillar_slim, gai_glass) and the buildings with doors keep
their Bedrock art.
"""
from __future__ import annotations

from pathlib import Path

from gen import user_grid as UG

HERE = Path(__file__).resolve().parent
ART = HERE / "user_art" / "setpieces"
APPROVED = "2026-12-06"

# pack -> (sha256 of the tracked render, rows of the layout, the pieces in reading order)
PACKS: dict[str, tuple[str, int, list[str]]] = {
    "sp_cardia": ("cbe7d0644ae65428cff3780d448caa2dca31da773b7213efc40bd563a294e64d", 2,
                 ['drg_arch', 'drg_throne', 'drg_statue_big', 'drg_nest', 'drg_hoard', 'drg_perch', 'drg_pillar', 'drg_statue']),
    "sp_cornelia_crescent": ("08a1e252a30f65cb4aedf86b5fb00ff184534577c4e60551d02db16f23eb7708", 2,
                            ['cor_board', 'cor_haycart', 'cor_well', 'cre_gondola', 'cre_gondola2', 'cre_wellhead']),
    "sp_dwarf": ("fbb85d957adcc8a75fdb446ef257368af96fc8a7aa10331ffe8e4fa3e951e9b5", 2,
                ['dwf_forge', 'dwf_cart', 'dwf_king', 'dwf_pillar', 'dwf_anvil']),
    "sp_elfheim_gaia": ("19648b92971bd92f5c6af43a8f0021946b624c816ae2df956dfa056e83206c77", 2,
                       ['elf_tree', 'elf_moongate', 'elf_lamp', 'elf_pool', 'gai_kite', 'gai_flagpole', 'gai_shrine']),
    "sp_lufenia_onrac": ("b8c91c67b8dc8a6c66bf8179b953fe81986ae83f6cdf4bc05b5628c144b95eb4", 2,
                        ['luf_aqueduct', 'luf_forum', 'luf_legionary', 'luf_pylon', 'luf_cupola', 'onr_lantern', 'onr_netrack', 'onr_shells']),
    "sp_melmond_pravoka": ("c0d9292dd905b441a69df7fe152080656c67f88eb0d1d4fe4705bbf276149c4e", 2,
                          ['mel_barricade', 'mel_brazier', 'mel_cross', 'mel_stone', 'pra_stall', 'pra_cargo']),
    # pass BDU (user ruling 2026-12-08): the buildings with doors, the re-rolled "design fresh" v2 renders through the
    # Drive exchange (jobs bldg-cornelia-lufenia-v2, bldg-pravoka-v2), drawn at native size (pitch 1)
    "bldg-cornelia-lufenia-v2": ("884394bd3a37ba8d814097d6224ef278af82906817c24a0b4d3c1b23dc53ec58", 1,
                                 ['cor_hall', 'luf_villa_m4', 'luf_villa_t4', 'luf_villa_m5', 'luf_villa_t5']),
    "bldg-pravoka-v2": ("f1de50b52d12f610931d39dcaad87e4bef300fdb9f0e8c88ac6df4dc5feb420a", 1,
                        ['pra_house_a4', 'pra_house_a5', 'pra_tavern']),
    # pass PVU (user ruling 2026-12-08): Pravoka's twelve modular houses as bespoke buildings ("design fresh", four per
    # Drive job), new cells pra_h_<house> in theme_pravoka (town_theme.py swaps them in)
    "pravoka-houses-a": ("a39590c862fd1981ce3199b744c5730db94599d28c60e35ba57c4712fda1c3a1", 1,
                        ['pra_h_chandler', 'pra_h_weapon_shop', 'pra_h_white_magic', 'pra_h_black_magic']),
    "pravoka-houses-b": ("ae8e685693e9b859acd5218e7172dc121186c0368febb6de13661ac8c3655cb2", 1,
                        ['pra_h_armor_shop', 'pra_h_netmaker', 'pra_h_item_shop', 'pra_h_lighthouse']),
    "pravoka-houses-c": ("cb0ef34f23ff5b5bcc88f6487c3919cbf83fad404fb6dbb69dd774e3aed7f7ce", 1,
                        ['pra_h_loft', 'pra_h_cottage', 'pra_h_warehouse', 'pra_h_storehouse']),
    "pravoka-inn": ("281642f1066ff766e92a965dfde71ee339564a323fd3c2be15d8c0dcfaea1bf1", 1, ['inn_pra_tar']),   # PVU: the inn, over its Bedrock prefab cells
}
NATIVE = {"bldg-cornelia-lufenia-v2", "bldg-pravoka-v2", "pravoka-houses-a", "pravoka-houses-b", "pravoka-houses-c", "pravoka-inn"}
NEW_IN = {"pravoka": [f"pra_h_{n}" for n in ("chandler", "weapon_shop", "white_magic", "black_magic", "armor_shop",
                                             "netmaker", "item_shop", "lighthouse", "loft", "cottage", "warehouse",
                                             "storehouse")]}   # pieces with no cell yet: added to their town's sheet   # BDU: pitch 1, a 1 px fleck dropped
PACK_OF = {n: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, n in enumerate(ids)}
SIZES: dict[str, tuple[int, int]] = {   # piece -> (cells w, h), its footprint in its theme sheet
    "cor_hall": (4, 4), "luf_villa_m4": (5, 4), "luf_villa_t4": (5, 4), "luf_villa_m5": (5, 5), "luf_villa_t5": (5, 5),
    "pra_house_a4": (5, 4), "pra_house_a5": (5, 5), "pra_tavern": (5, 4), "inn_pra_tar": (4, 5),
    "pra_h_chandler": (5, 5),
    "pra_h_weapon_shop": (5, 5),
    "pra_h_white_magic": (5, 5),
    "pra_h_black_magic": (5, 5),
    "pra_h_armor_shop": (5, 5),
    "pra_h_netmaker": (5, 4),
    "pra_h_item_shop": (5, 4),
    "pra_h_lighthouse": (5, 4),
    "pra_h_loft": (5, 4),
    "pra_h_cottage": (5, 4),
    "pra_h_warehouse": (5, 4),
    "pra_h_storehouse": (5, 4),
    "cor_board": (2, 1),
    "cor_haycart": (2, 2),
    "cor_well": (2, 2),
    "cre_gondola": (2, 2),
    "cre_gondola2": (1, 2),
    "cre_wellhead": (1, 2),
    "drg_arch": (4, 3),
    "drg_hoard": (2, 1),
    "drg_nest": (2, 2),
    "drg_perch": (1, 2),
    "drg_pillar": (1, 2),
    "drg_statue": (1, 2),
    "drg_statue_big": (2, 2),
    "drg_throne": (3, 3),
    "dwf_anvil": (1, 1),
    "dwf_cart": (2, 2),
    "dwf_forge": (2, 2),
    "dwf_king": (1, 2),
    "dwf_pillar": (1, 2),
    "elf_lamp": (1, 2),
    "elf_moongate": (2, 2),
    "elf_pool": (2, 1),
    "elf_tree": (3, 4),
    "gai_flagpole": (1, 3),
    "gai_kite": (2, 3),
    "gai_shrine": (1, 2),
    "luf_aqueduct": (3, 2),
    "luf_cupola": (2, 1),
    "luf_forum": (2, 3),
    "luf_legionary": (1, 2),
    "luf_pylon": (1, 2),
    "mel_barricade": (3, 2),
    "mel_brazier": (1, 1),
    "mel_cross": (1, 1),
    "mel_stone": (1, 1),
    "onr_lantern": (1, 2),
    "onr_netrack": (1, 2),
    "onr_shells": (1, 1),
    "pra_cargo": (2, 1),
    "pra_stall": (2, 2),
}
_ONCE: dict[str, dict] | None = None


def frames() -> dict[str, dict]:
    """{piece: decoded frame} of every pack, decoded once per process."""
    global _ONCE
    if _ONCE is None:
        out = {}
        for pack, (sha, rows, ids) in PACKS.items():
            native = pack in NATIVE
            out.update(UG.decode(ART / f"{pack}.png", sha, rows, [(n, SIZES[n]) for n in ids], shrink=not native,
                                 tag="setpiece_user", pitch=1 if native else None, speck=24 if native else 0))
        _ONCE = out
    return _ONCE


def record(name: str, f: dict) -> dict:
    pack, _ = PACK_OF[name]
    return {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/setpieces/{pack}.png",
            "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "shrink": f["shrink"],
            "art_px": f["art_px"], "approved": "2026-12-08" if pack in NATIVE else APPROVED}
