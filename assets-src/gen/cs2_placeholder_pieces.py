"""The CS-2 pack's pieces (`cs2_art_pack/README.md` of the old scratch folder, sections A to C): each name, its size in
cells and its code-drawn placeholder (gen/cs2_placeholder.py's primitives). A state pair's two frames share every pixel
outside the part that changes, as the brief asks of the renders.
"""
from __future__ import annotations

from gen.cs2_placeholder import (ASH, BLUE, BONE, DARK, GLOW, LAMP, LEAF, MOON, ROCK, SILV, VERD, WEB, WOOD, Canvas,
                                 _moon, _stone, _tree, _web)


def barrow_mound(c: Canvas) -> None:
    c.ellipse(72, 70, 70, 44, LEAF[1], LEAF[2])
    c.rect(4, 84, 140, 96, MOON[1])
    for x in range(6, 140, 14):
        c.rect(x, 85, x + 11, 94, MOON[2])
    c.ellipse(72, 70, 16, 22, MOON[2])
    c.rect(58, 70, 86, 96, MOON[2])
    c.ellipse(72, 72, 11, 16, DARK[0])
    c.rect(61, 72, 83, 96, DARK[0])
    for i, y in enumerate((80, 86, 92)):
        c.rect(63 + i, y, 81 - i, y + 2, DARK[2])
    c.rect(71, 46, 73, 52, SILV[2])


def moonwell_grove(c: Canvas) -> None:
    c.ellipse(72, 92, 66, 44, LEAF[1])
    for x in (44, 66, 86, 104):
        _stone(c, x, 52, 14, 30)
    c.ellipse(76, 94, 14, 6, GLOW[1])
    for x, y in ((14, 30), (40, 4), (76, 0), (108, 6), (120, 40), (16, 70), (118, 78)):
        _tree(c, x, y, 28, 70, MOON, LEAF)
        for k in range(3):
            c.rect(x + 12, y + 40 + k * 9, x + 16, y + 42 + k * 9, DARK[0])
    c.clear(60, 112, 84, 144)
    c.rect(62, 118, 82, 144, LEAF[0])


def webwood_thicket(c: Canvas) -> None:
    for x, y in ((0, 0), (36, -4), (54, 20), (6, 30)):
        _tree(c, x, y, 44, 76, WOOD, [ROCK[0], ROCK[1], ROCK[2]])
    for k in range(6):
        c.line(4 + k * 15, 6, 30 + k * 11, 40, WEB[2])
    c.rect(54, 60, 92, 96, DARK[0])
    c.ellipse(73, 62, 19, 12, DARK[0])
    for x in range(56, 92, 6):
        c.line(x, 52, x + 3, 66, WEB[1])


def gloam_mouth(c: Canvas) -> None:
    c.rect(0, 0, 96, 96, ROCK[1])
    for x, y in ((8, 10), (50, 6), (24, 40), (66, 44), (80, 18)):
        c.rect(x, y, x + 12, y + 3, ROCK[3])
        c.rect(x + 2, y + 3, x + 14, y + 5, ROCK[0])
    c.rect(14, 36, 34, 96, DARK[0])
    c.ellipse(24, 38, 10, 12, DARK[0])
    c.rect(32, 30, 35, 70, BONE[1])
    for x, y in ((50, 30), (60, 26)):
        c.rect(x, y, x + 5, y + 3, DARK[1])


def lamp_stand(taken: bool):
    def f(c: Canvas) -> None:
        c.rect(22, 20, 26, 92, SILV[1])
        c.rect(12, 88, 36, 94, SILV[0])
        c.line(24, 28, 10, 24, SILV[2])
        c.line(24, 28, 38, 24, SILV[2])
        c.line(24, 20, 24, 12, SILV[2])
        for i, (x, y) in enumerate(((10, 26), (38, 26), (24, 14))):
            if taken and i == 2:
                c.rect(x - 1, y, x + 1, y + 5, SILV[2])
                continue
            c.rect(x - 4, y + 2, x + 4, y + 12, LAMP[2] if i == 2 else VERD[0])
            c.rect(x - 4, y + 2, x + 4, y + 3, SILV[2])
    return f


def seam(open_: bool):
    def f(c: Canvas) -> None:
        if open_:
            c.ellipse(24, 18, 14, 14, DARK[0])
            c.rect(10, 18, 38, 48, DARK[0])
            c.rect(10, 18, 13, 48, MOON[0])
            return
        c.line(12, 46, 12, 18, VERD[0])
        c.line(36, 46, 36, 18, VERD[0])
        c.line(12, 18, 24, 6, VERD[0])
        c.line(36, 18, 24, 6, VERD[0])
        c.rect(22, 24, 26, 30, VERD[1])
    return f


def king_door(open_: bool):
    def f(c: Canvas) -> None:
        c.rect(14, 8, 82, 96, MOON[1])
        if open_:
            c.rect(22, 16, 74, 96, DARK[1])
            c.rect(24, 60, 72, 96, BLUE[0])
            c.rect(14, 8, 24, 96, MOON[2])
            c.rect(72, 8, 82, 96, MOON[0])
            return
        c.rect(47, 8, 49, 96, MOON[0])
        c.rect(46, 40, 50, 88, VERD[1])
        for dx in (-14, -7, 7, 14):
            c.line(48, 70, 48 + dx, 88, VERD[1], 2)
        for x in (36, 44, 52, 60):
            c.rect(x, 28, x + 4, 38, SILV[2])
    return f


def moonstones(lit: bool):
    def f(c: Canvas) -> None:
        for k in range(5):
            _stone(c, k * 48 + 10, 18, 28, 74)
            _moon(c, k * 48 + 24, 38, k, lit)
    return f


def moonstep(lit: bool):
    def f(c: Canvas) -> None:
        c.ellipse(24, 26, 18, 13, MOON[1], MOON[2])
        c.ellipse(24, 26, 14, 9, GLOW[1] if lit else MOON[0])
        c.ellipse(24, 26, 12, 7, MOON[1])
    return f


def moonwell(open_: bool):
    def f(c: Canvas) -> None:
        c.ellipse(48, 52, 42, 34, MOON[1], MOON[2])
        c.ellipse(48, 52, 32, 25, DARK[1] if open_ else BLUE[0])
        if open_:
            for k in range(4):
                c.rect(28 + k * 8, 40 + k * 7, 44 + k * 8, 45 + k * 7, MOON[2])
        else:
            c.ellipse(56, 46, 7, 7, GLOW[2])
    return f


def torch_rack(taken: bool):
    def f(c: Canvas) -> None:
        c.rect(6, 30, 10, 94, WOOD[2])
        c.rect(38, 30, 42, 94, WOOD[2])
        c.rect(6, 36, 42, 40, WOOD[1])
        c.rect(6, 70, 42, 74, WOOD[1])
        for i, x in enumerate((13, 20, 27, 34)):
            if taken and i == 3:
                continue
            c.rect(x, 22, x + 4, 76, WOOD[1])
            c.rect(x - 1, 18, x + 5, 30, WOOD[3] if i == 3 else DARK[2])
        c.line(6, 30, 42, 60, WEB[1])
    return f


def great_web(burned: bool):
    def f(c: Canvas) -> None:
        if burned:
            c.rect(16, 14, 80, 96, DARK[0])
            for k in range(4):
                c.rect(30 + k * 6, 58 + k * 9, 66 - k * 6, 62 + k * 9, WOOD[2])
            _web(c, 16, 10, 64, 86, True)
            return
        c.rect(16, 14, 80, 96, DARK[1])
        _web(c, 16, 10, 64, 86, False)
        c.ellipse(52, 34, 7, 13, WEB[0])
    return f


def brood_web(burned: bool):
    def f(c: Canvas) -> None:
        _web(c, 2, 4, 44, 90, burned)
        sacs = ((14, 30), (30, 22), (22, 50), (34, 62), (12, 72), (28, 80))
        for x, y in sacs:
            if burned:
                c.rect(x - 3, 88, x + 3, 92, ASH[0])
            else:
                c.ellipse(x, y, 5, 6, BONE[1])
    return f


from gen.cs2_placeholder_props import (_bier, _birch, _block, _board, _campfire, _chute, _cocoon, _desk,  # noqa: E402
    _fallen, _goods, _guano, _king_bier, _landing, _marker, _nest, _niches, _oak, _pool, _rope, _rope_top, _roost,
    _roots, _sarcophagus, _sconce, _shaft, _shaft_great, _sunstone, _tablet, _tent, _warden, _webwort)

PIECES = {
    "barrow_mound": (3, 2, barrow_mound), "moonwell_grove": (3, 3, moonwell_grove),
    "webwood_thicket": (2, 2, webwood_thicket), "gloam_mouth": (2, 2, gloam_mouth),
    "lamp_stand_full": (1, 2, lamp_stand(False)), "lamp_stand_taken": (1, 2, lamp_stand(True)),
    "lamp_seam_closed": (1, 1, seam(False)), "lamp_seam_open": (1, 1, seam(True)),
    "king_door_closed": (2, 2, king_door(False)), "king_door_open": (2, 2, king_door(True)),
    "moonstones_dormant": (5, 2, moonstones(False)), "moonstones_awake": (5, 2, moonstones(True)),
    "moonstep_plain": (1, 1, moonstep(False)), "moonstep_lit": (1, 1, moonstep(True)),
    "moonwell_sealed": (2, 2, moonwell(False)), "moonwell_open": (2, 2, moonwell(True)),
    "torch_rack_full": (1, 2, torch_rack(False)), "torch_rack_taken": (1, 2, torch_rack(True)),
    "web_whole": (1, 1, lambda c: _web(c, 0, 0, 48, 48, False)), "web_burned": (1, 1, lambda c: _web(c, 0, 0, 48, 48, True)),
    "great_web_whole": (2, 2, great_web(False)), "great_web_burned": (2, 2, great_web(True)),
    "brood_web_whole": (1, 2, brood_web(False)), "brood_web_burned": (1, 2, brood_web(True)),
    "elven_bier": (1, 2, _bier), "king_bier": (2, 2, _king_bier), "elven_sarcophagus": (1, 2, _sarcophagus),
    "grave_niches": (1, 2, _niches), "elven_sconce_cold": (1, 1, _sconce(False)), "elven_sconce_lit": (1, 1, _sconce(True)),
    "grave_goods": (1, 1, _goods), "barrow_warden_statue": (1, 2, _warden), "sunstone": (1, 2, _sunstone),
    "moon_tablet": (2, 2, _tablet), "birch_tree": (1, 2, _birch), "moon_pool": (2, 2, _pool),
    "fallen_watchstone": (2, 1, _fallen), "woodcutter_tent": (2, 2, _tent), "chopping_block": (1, 1, _block),
    "cold_campfire": (1, 1, _campfire), "cocoon": (1, 2, _cocoon), "woodcutters_board": (1, 2, _board),
    "great_oak": (4, 4, _oak), "webwort": (1, 1, _webwort), "root_steps_down": (1, 1, _roots(False)),
    "root_steps_up": (1, 1, _roots(True)), "brood_nest": (2, 2, _nest), "shaft_small": (1, 1, _shaft),
    "shaft_great": (2, 2, _shaft_great), "shaft_landing": (1, 1, _landing), "rope_ladder": (1, 2, _rope),
    "rope_top": (1, 1, _rope_top), "bat_roost": (1, 1, _roost), "guano_heap": (1, 1, _guano),
    "shaft_marker": (1, 1, _marker), "gaoler_desk": (1, 1, _desk), "prison_chute": (1, 2, _chute),
}
# the A1 leftover (piece 25): imported when its render arrives; Rotting Row keeps its code-made placeholder till then.
# CS art (2026-12-08, $TF_WIP_DIR/archive/job-packs/cs_art_fix): the pieces new in its jobs, render-only (no
# placeholder): Howling Hollow's den pit, the Gloam's six chute tiles, the beacon tower OFF / ON (it replaces CS-1's 3x4
# pair; 1x2 in round 2, 2x3 since the user's ruling of 2026-12-08, the lighthouse's footprint), the crypt stair (it
# replaces CS-1's) and the beacon grotto's windlass OFF / ON and the keepers' raft (beacon-2x3, job cs-art-grotto-raft)
RENDER_ONLY = {"false_wall_stone_pressed": (1, 1), "den_pit": (1, 1), "chute_h": (1, 1), "chute_v": (1, 1),
               "chute_corner_ws": (1, 1), "chute_head": (1, 1), "chute_corner_nw": (1, 1), "chute_lip": (1, 1),
               "beacon_tower": (2, 3), "beacon_tower_lit": (2, 3), "crypt_stair": (1, 1),
               "grotto_chain": (1, 1), "grotto_chain_taut": (1, 1), "grotto_raft": (2, 2)}


def draw(name: str):
    """The placeholder of one piece: an RGBA array of its brief size, outlined."""
    w, h, fn = PIECES[name]
    c = Canvas(w, h)
    fn(c)
    return c.outline()
