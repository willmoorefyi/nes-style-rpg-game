"""Pass SPU (user ruling 2026-12-06): the town-theme set pieces from the user's own ChatGPT renders.

The user rendered six set-piece sheets in ChatGPT from the packs in $TF_WIP_DIR/archive/job-packs/setpiece_packs/ (one
prompt per sheet; today's Bedrock pieces as the numbered layout reference, each town's concept board and an in-game
crop). They are tracked in gen/user_art/setpieces/<pack>.png and decoded by gen/user_grid.py (true pixel art on an exact
grid; piece count, uniform blocks, footprint fit, an integer shrink if drawn too big); no AI call. town_theme_cut.py
writes each placed piece's frame over its cells (<piece>_<r>_<c>) in its theme sheet, beside the theme's Bedrock house
modules and materials, and records it under the sheet's `user`; `--check` rebuilds every sheet byte for byte.
The four unplaced pieces (cor_shed, drg_pillar_slim, dwf_pillar_slim, gai_glass) and the buildings with doors keep
their Bedrock art.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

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
    # town-houses (2026-12-08): every Cornelia house bespoke, four per Drive job (the inn over its prefab cells)
    "cornelia-houses-a": ("f223fc909508e49e669f5555e813f3951639508b073a5389b64be3462a03965a", 1, ['cor_h_weapon_shop', 'cor_h_armor_shop', 'cor_h_white_magic', 'cor_h_black_magic']),
    "cornelia-houses-b": ("bd9c139fa4e2b5efcdb7e2752ea0e69d22b0ff4e8918a9edc4cb3d0fc33a00dc", 1, ['cor_h_scholar', 'cor_h_knight', 'cor_h_shrine', 'inn_cor_timber']),
    "cornelia-houses-c": ("35f6e74fa8d64815ba5f9cbc4d239235f7b2337c372ddf80704758db064969ab", 1, ['cor_h_item_shop', 'cor_h_tavern', 'cor_h_fisher', 'cor_h_farm']),
    "cornelia-houses-d": ("a2d487128eca0e986a3175cc18b30ee4cd3904930fd8bcfc6cf07883aa5dab45", 1, ['cor_h_weaver', 'cor_h_gardener', 'cor_h_family', 'cor_h_apprentice']),
    # town-houses (2026-12-08): every Elfheim house bespoke
    "elfheim-houses-a": ("ec95436ac899b01bc6d8eabb7219410b78353c6eedd0e641c02a3e5f66c1a1d9", 1, ['elf_h_weapon_shop', 'elf_h_armor_shop', 'elf_h_item_shop', 'elf_h_white_magic']),
    "elfheim-houses-b": ("26f122ce8644597e992cb17b2de2722010aee15e782dfb80910a69f93eb0d9f4", 1, ['elf_h_black_magic', 'elf_h_scribe', 'inn_elf_moon', 'elf_h_healer']),
    # castles (2026-12-08): Elfheim's castle front, one piece; Cornelia's west tower, west wing and keep, three pieces
    "cornelia-castle": ("91d23d4473536c249866c76af75eca01aa9afe566b674e3c59e2ef5773bcd355", 1, ['cor_castle_tower', 'cor_castle_keep', 'cor_castle_wing']),
    "elfheim-castle": ("7868a80aa5ebccddbb1b68bda8df31f819204b8efcbf63e587fa4069a556db42", 1, ['elf_castle']),
    "elfheim-houses-c": ("e0663e9d295e5b498190c109c14fb7895ae1f3c7206373273abee01a041c5543", 1, ['elf_h_herbalist', 'elf_h_bowyer', 'elf_h_bard', 'elf_h_warden']),
    # town-houses (2026-12-08): every Melmond house bespoke
    "melmond-houses-a": ("69aa238869bdc5f660b1e1bcfb0f48a8461ef9c5bf418a7421f2957d21611609", 1, ['mel_h_weapon_shop', 'mel_h_armor_shop', 'mel_h_white_magic', 'mel_h_black_magic']),
    "melmond-houses-b": ("f7610e356cf044c168117a55fb688abb5f3e89bae96e771db8acb02889136e9c", 1, ['mel_h_unne', 'mel_h_healer', 'inn_mel_siege', 'mel_h_item_shop']),
    "melmond-houses-c": ("998f7fc3fdeb2d539b101d55aa4680f2b23394bba2d7a37f440448bf681a7dcc", 1, ['mel_h_vintner', 'mel_h_miller', 'mel_h_ploughman']),
    "melmond-boarded": ("26f767c23463daf749ff817669610747ed1c1a026d3825c5e00eaae47eef806d", 1, ['mel_h_boarded']),
    # town-houses (2026-12-08): every Crescent house bespoke
    "crescent-houses-a": ("774e6e4a5888411dfbb433c5c424970d99895cf411df7451d17ead81d328ae86", 1, ['cre_h_weapon_shop', 'cre_h_armor_shop', 'cre_h_item_shop', 'cre_h_white_magic']),
    "crescent-houses-b": ("c257312851e5e39bb105a4c854fa48e91b3f2524fd7b0e2e2c9ff1a9c337775a", 1, ['cre_h_black_magic', 'cre_h_healer', 'cre_h_potter', 'cre_h_boatwright']),
    "crescent-houses-c": ("11bf25f315f3946d0bd002cfee5dca9a188482cf761dff55726c63e87f6e6536", 1, ['cre_h_tutor', 'cre_h_archivist', 'cre_h_observatory', 'inn_cre_venice']),
    "crescent-houses-d": ("25cb9b86975ee0a2ae801283ffb3075e69f2f11baaea8645270fb6a33aaced94", 1, ['cre_h_reading_room', 'cre_h_astronomer', 'cre_h_scriptorium', 'cre_h_pilgrims_hostel']),
    "crescent-houses-e": ("7c2f6af08adb84152da0df95c381764254f0039ec588fbafb9d3f75b01f56f09", 1, ['cre_h_boathouse_east', 'cre_h_boathouse_south']),
    # town-houses (2026-12-08): every Onrac house bespoke
    "onrac-houses-a": ("821a79ae157544cb7f7469750098468b7de132b6644379ee15ec2ec80e627555", 1, ['onr_h_weapon_shop', 'onr_h_armor_shop', 'onr_h_item_shop', 'onr_h_white_magic']),
    "onrac-houses-b": ("8f6381fc133514e16ccfe33ccfbd34c4e9f6f77f2cce932fed35e516972119c2", 1, ['onr_h_black_magic', 'onr_h_healer', 'onr_h_bellringer', 'onr_h_netmender']),
    "onrac-houses-c": ("4e1c6c84ccf745c4d4498eb1329d833d07c76638630f6b8d32a233106db982cd", 1, ['onr_h_smoker', 'onr_h_tanner', 'onr_h_net_store', 'onr_h_salt_store']),
    "onrac-houses-d": ("4e8348c79bd1e4e1a16a3c754e8cc2189061002d2d411362258373f132d70136", 1, ['onr_h_shipwright', 'inn_onr_coral']),
    # town-houses (2026-12-08): every Gaia house bespoke
    "gaia-houses-a": ("9bf3b48dc20b632606ccf02fca42c6e1111258ace4c8efb30c71d3de68befe16", 1, ['gai_h_weapon_shop', 'gai_h_armor_shop', 'gai_h_item_shop', 'gai_h_white_magic']),
    "gaia-houses-b": ("0793b7661e452c8222f14e68685c9099e9ac2f253bc86f7119103861ebe8c47f", 1, ['gai_h_black_magic', 'gai_h_healer', 'gai_h_windmiller', 'gai_h_ropemaker']),
    "gaia-houses-c": ("e5dbae2b2585d9bbe97fd6f1af75cca804a1184cc0ea119482a6bb462f40856f", 1, ['gai_h_spinner', 'gai_h_beekeeper', 'gai_h_shepherd', 'inn_gai_turf']),
    "gaia-shuttered": ("7b55ecdb5d37e9943f6eb39ddf552b78518387409d0a24c70ef3654a15ac4d35", 1, ['gai_h_windreader']),
    # town-houses (2026-12-08): every Lufenia house bespoke
    "lufenia-houses-a": ("ab5291430b758ecc630b440990a29afae9c83a60b6799d6e63c595fd87859a3c", 1, ['luf_h_elder', 'luf_h_archive', 'luf_h_terrace', 'inn_luf_roman']),
    "lufenia-houses-b": ("f43f9e6489e3a651a2f2c2ccb92baeb6cd5c60c394ce301981510f9c3e750ecf", 1, ['luf_h_row_middle', 'luf_h_row_lower_w', 'luf_h_row_lower_e', 'luf_h_row_west']),
}
NATIVE = {"bldg-cornelia-lufenia-v2", "bldg-pravoka-v2", "pravoka-houses-a", "pravoka-houses-b", "pravoka-houses-c", "pravoka-inn",
          "cornelia-houses-a", "cornelia-houses-b", "cornelia-houses-c", "cornelia-houses-d", "elfheim-houses-a", "elfheim-houses-b", "elfheim-houses-c", "elfheim-castle", "cornelia-castle", "melmond-houses-a", "melmond-houses-b", "melmond-houses-c", "melmond-boarded", "crescent-houses-a", "crescent-houses-b", "crescent-houses-c", "crescent-houses-d", "crescent-houses-e", "onrac-houses-a", "onrac-houses-b", "onrac-houses-c", "onrac-houses-d", "gaia-houses-a", "gaia-houses-b", "gaia-houses-c", "gaia-shuttered", "lufenia-houses-a", "lufenia-houses-b"}
NEW_IN = {"pravoka": [f"pra_h_{n}" for n in ("chandler", "weapon_shop", "white_magic", "black_magic", "armor_shop",
                                             "netmaker", "item_shop", "lighthouse", "loft", "cottage", "warehouse",
                                             "storehouse")],
          "cornelia": ['cor_h_weapon_shop', 'cor_h_armor_shop', 'cor_h_white_magic', 'cor_h_black_magic', 'cor_h_scholar', 'cor_h_knight', 'cor_h_shrine', 'cor_h_item_shop', 'cor_h_tavern', 'cor_h_fisher', 'cor_h_farm', 'cor_h_weaver', 'cor_h_gardener', 'cor_h_family', 'cor_h_apprentice', 'cor_castle_tower', 'cor_castle_wing', 'cor_castle_keep', 'cor_castle_tower_e', 'cor_castle_wing_e'],
          "elfheim": ['elf_h_weapon_shop', 'elf_h_armor_shop', 'elf_h_item_shop', 'elf_h_white_magic', 'elf_h_black_magic', 'elf_h_scribe', 'elf_h_healer', 'elf_h_herbalist', 'elf_h_bowyer', 'elf_h_bard', 'elf_h_warden', 'elf_castle'],
          "melmond": ['mel_h_weapon_shop', 'mel_h_armor_shop', 'mel_h_white_magic', 'mel_h_black_magic', 'mel_h_unne', 'mel_h_healer', 'mel_h_item_shop', 'mel_h_vintner', 'mel_h_miller', 'mel_h_ploughman', 'mel_h_boarded'],
          "crescent": ['cre_h_weapon_shop', 'cre_h_armor_shop', 'cre_h_item_shop', 'cre_h_white_magic', 'cre_h_black_magic', 'cre_h_healer', 'cre_h_potter', 'cre_h_boatwright', 'cre_h_tutor', 'cre_h_archivist', 'cre_h_observatory', 'cre_h_reading_room', 'cre_h_astronomer', 'cre_h_scriptorium', 'cre_h_pilgrims_hostel', 'cre_h_boathouse_east', 'cre_h_boathouse_south'],
          "onrac": ['onr_h_weapon_shop', 'onr_h_armor_shop', 'onr_h_item_shop', 'onr_h_white_magic', 'onr_h_black_magic', 'onr_h_healer', 'onr_h_bellringer', 'onr_h_netmender', 'onr_h_smoker', 'onr_h_tanner', 'onr_h_net_store', 'onr_h_salt_store', 'onr_h_shipwright'],
          "gaia": ['gai_h_weapon_shop', 'gai_h_armor_shop', 'gai_h_item_shop', 'gai_h_white_magic', 'gai_h_black_magic', 'gai_h_healer', 'gai_h_windmiller', 'gai_h_ropemaker', 'gai_h_spinner', 'gai_h_beekeeper', 'gai_h_shepherd', 'gai_h_windreader'],
          "lufenia": ['luf_h_elder', 'luf_h_archive', 'luf_h_terrace', 'luf_h_row_middle', 'luf_h_row_lower_w', 'luf_h_row_lower_e', 'luf_h_row_west']}   # pieces with no cell yet: added to their town's sheet   # BDU: pitch 1, a 1 px fleck dropped
# castles: the east wing and tower are the west ones mirrored
MIRROR = {"cor_castle_tower_e": "cor_castle_tower", "cor_castle_wing_e": "cor_castle_wing"}
# castles (variant C, 2026-12-08): a pack cut at fixed boxes (canvas px of each piece's art box), not by its blobs: the
# end tower and keep are drawn oversized (one overhang cell each side, transparent but for their flared towers) and
# must sit exactly on their footprints; the render is the tools repo's packs/compose_cornelia_castle.py composite
BOXED = {"cornelia-castle": {"cor_castle_tower": (24, 120), "cor_castle_keep": (312, 24), "cor_castle_wing": (1176, 264)}}
PACK_OF = {n: (pack, i) for pack, (_, _, ids) in PACKS.items() for i, n in enumerate(ids)}
PACK_OF |= {m: PACK_OF[src] for m, src in MIRROR.items()}
SIZES: dict[str, tuple[int, int]] = {   # piece -> (cells w, h), its footprint in its theme sheet
    "cor_castle_tower": (5, 12),
    "cor_castle_wing": (10, 9),
    "cor_castle_keep": (17, 14),
    "cor_castle_tower_e": (5, 12),
    "cor_castle_wing_e": (10, 9),
    "elf_castle": (15, 10),
    "gai_h_windreader": (4, 5),
    "luf_h_elder": (8, 5),
    "luf_h_archive": (7, 5),
    "luf_h_terrace": (6, 5),
    "inn_luf_roman": (4, 5),
    "luf_h_row_middle": (5, 4),
    "luf_h_row_lower_w": (5, 5),
    "luf_h_row_lower_e": (6, 4),
    "luf_h_row_west": (5, 4),
    "gai_h_weapon_shop": (5, 5),
    "gai_h_armor_shop": (5, 5),
    "gai_h_item_shop": (5, 5),
    "gai_h_white_magic": (5, 5),
    "gai_h_black_magic": (5, 5),
    "gai_h_healer": (5, 4),
    "gai_h_windmiller": (5, 4),
    "gai_h_ropemaker": (5, 5),
    "gai_h_spinner": (5, 5),
    "gai_h_beekeeper": (5, 4),
    "gai_h_shepherd": (5, 4),
    "inn_gai_turf": (4, 5),
    "onr_h_weapon_shop": (5, 5),
    "onr_h_armor_shop": (5, 5),
    "onr_h_item_shop": (5, 4),
    "onr_h_white_magic": (5, 5),
    "onr_h_black_magic": (5, 5),
    "onr_h_healer": (5, 5),
    "onr_h_bellringer": (5, 4),
    "onr_h_netmender": (5, 4),
    "onr_h_smoker": (5, 4),
    "onr_h_tanner": (5, 4),
    "onr_h_net_store": (5, 4),
    "onr_h_salt_store": (5, 4),
    "onr_h_shipwright": (5, 5),
    "inn_onr_coral": (4, 5),
    "cre_h_weapon_shop": (5, 4),
    "cre_h_armor_shop": (5, 4),
    "cre_h_item_shop": (5, 4),
    "cre_h_white_magic": (5, 4),
    "cre_h_black_magic": (5, 4),
    "cre_h_healer": (5, 4),
    "cre_h_potter": (5, 4),
    "cre_h_boatwright": (5, 4),
    "cre_h_tutor": (5, 5),
    "cre_h_archivist": (5, 5),
    "cre_h_observatory": (5, 5),
    "inn_cre_venice": (4, 5),
    "cre_h_reading_room": (5, 4),
    "cre_h_astronomer": (5, 4),
    "cre_h_scriptorium": (5, 4),
    "cre_h_pilgrims_hostel": (5, 4),
    "cre_h_boathouse_east": (5, 4),
    "cre_h_boathouse_south": (5, 4),
    "mel_h_boarded": (5, 4),
    "mel_h_weapon_shop": (5, 5),
    "mel_h_armor_shop": (5, 5),
    "mel_h_white_magic": (5, 5),
    "mel_h_black_magic": (5, 5),
    "mel_h_unne": (5, 5),
    "mel_h_healer": (5, 5),
    "inn_mel_siege": (4, 5),
    "mel_h_item_shop": (5, 4),
    "mel_h_vintner": (5, 4),
    "mel_h_miller": (5, 4),
    "mel_h_ploughman": (5, 4),
    "elf_h_weapon_shop": (5, 5),
    "elf_h_armor_shop": (5, 5),
    "elf_h_item_shop": (5, 5),
    "elf_h_white_magic": (5, 5),
    "elf_h_black_magic": (5, 5),
    "elf_h_scribe": (5, 5),
    "inn_elf_moon": (4, 5),
    "elf_h_healer": (5, 4),
    "elf_h_herbalist": (5, 4),
    "elf_h_bowyer": (5, 4),
    "elf_h_bard": (5, 4),
    "elf_h_warden": (5, 4),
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
    "cor_h_weapon_shop": (5, 5),
    "cor_h_armor_shop": (5, 5),
    "cor_h_white_magic": (5, 5),
    "cor_h_black_magic": (5, 5),
    "cor_h_scholar": (5, 5),
    "cor_h_knight": (5, 5),
    "cor_h_shrine": (5, 5),
    "cor_h_item_shop": (5, 4),
    "cor_h_tavern": (5, 4),
    "cor_h_fisher": (5, 4),
    "cor_h_farm": (5, 4),
    "cor_h_weaver": (5, 4),
    "cor_h_gardener": (5, 4),
    "cor_h_family": (5, 4),
    "cor_h_apprentice": (5, 4),
    "inn_cor_timber": (4, 5),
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
            if pack in BOXED:
                out.update(_boxed(pack, sha, ids))
                continue
            native = pack in NATIVE
            out.update(UG.decode(ART / f"{pack}.png", sha, rows, [(n, SIZES[n]) for n in ids], shrink=not native,
                                 tag="setpiece_user", pitch=1 if native else None, speck=24 if native else 0))
        for m, src in MIRROR.items():
            out[m] = {**out[src], "frame": out[src]["frame"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)}
        _ONCE = out
    return _ONCE


def _boxed(pack: str, sha: str, ids: list[str]) -> dict[str, dict]:
    """BOXED: each piece's art box cut as drawn (native px; magenta keyed, near-magenta too; 15-bit)."""
    import hashlib
    import numpy as np
    path = ART / f"{pack}.png"
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise SystemExit(f"setpiece_user: {path} does not match its recorded sha256")
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    out = {}
    for k, pid in enumerate(ids):
        (x, y), (cw, ch) = BOXED[pack][pid], SIZES[pid]
        sub = a[y:y + ch * UG.T, x:x + cw * UG.T]
        if sub.shape[:2] != (ch * UG.T, cw * UG.T):
            raise SystemExit(f"setpiece_user: {pack} {pid}: its box leaves the canvas")
        key = (sub[..., 0] > 180) & (sub[..., 2] > 180) & (sub[..., 1] < 90)
        art = np.zeros(sub.shape[:2] + (4,), np.uint8)
        art[..., :3] = UG.snap15(sub.reshape(-1, 3).astype(np.float32)).reshape(sub.shape)
        art[..., 3] = np.where(key, 0, 255)
        art[key, :3] = 0
        rr, cc = np.nonzero(~key)
        out[pid] = {"frame": Image.fromarray(art, "RGBA"), "pitch": 1, "index": k, "shrink": 1,
                    "art_px": [int(cc.max() - cc.min() + 1), int(rr.max() - rr.min() + 1)]}
    return out


def record(name: str, f: dict) -> dict:
    pack, _ = PACK_OF[name]
    return {"source": "user", "pack": pack, "file": f"assets-src/gen/user_art/setpieces/{pack}.png",
            "sha256": PACKS[pack][0], "index": f["index"], "pitch": f["pitch"], "shrink": f["shrink"],
            "art_px": f["art_px"], "approved": "2026-12-08" if pack in NATIVE else APPROVED,
            **({"mirror_of": MIRROR[name]} if name in MIRROR else {})}
