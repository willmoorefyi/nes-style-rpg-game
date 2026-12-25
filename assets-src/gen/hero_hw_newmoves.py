"""Pass RA, first feedback round (docs/REMIX_ATTACK_PLAN.md 5.1; the feedback plan's 3.1): a move's keys and bridges.

A move draws n keys, 3 to 6: `mv_<id>_k1..k<n>` (n: the highest key the sheet draws; every key 1..n must be there, or
the sheet does not carry the move). Its bridges:

    mv_<id>_b1          READY -> k1
    mv_<id>_b<i>        k<i> -> k<i+1> for i = 2..n-1; after the last key, k<n> -> READY

so a three-key move has b1, b2 (k2 -> k3) and b3 (k3 -> READY), as before the rule, and there is never a bridge
between k1 and k2. A move plays ready, b1, k1, k2, b2, k3, b3, ... k<n>, b<n> (`play`).

On the attack sheet a six-key move is one block of two rows of three, read left to right, top then bottom: the
layout names the six boxes by key (`MV_<ID>_K1..K6`), so the importer reads them as it reads any key (the selftest
cuts such a sheet).

  python3 -I assets-src/gen/hero_hw_newmoves.py selftest
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

KEYS_MIN, KEYS_MAX = 3, 6
MOVE_KEY = re.compile(r"^mv_([a-z0-9]+(?:_[a-z0-9]+)*)_k([1-6])$")
MOVE_FRAME = re.compile(r"^mv_([a-z0-9]+(?:_[a-z0-9]+)*)_(k|b)([1-6])$")


def move_keys(keys) -> dict[str, int]:
    """{move id: its number of keys} for the moves a sheet draws (keys 1..n all there, n at least 3), in the order
    of `keys`. Case is the caller's: a layout's keys are upper case, a sheet's poses lower."""
    ks = set(keys)
    top: dict[str, int] = {}
    for n in keys:
        m = MOVE_KEY.match(n)
        if m:
            top[m.group(1)] = max(top.get(m.group(1), 0), int(m.group(2)))
    return {i: n for i, n in top.items() if n >= KEYS_MIN and all(f"mv_{i}_k{j}" in ks for j in range(1, n + 1))}


def move_ids(keys) -> list[str]:
    """The moves a sheet draws (every key of each there), in the order of `keys`."""
    return list(move_keys(list(dict.fromkeys(keys))))


def drop_unplayed(rec: dict | None, *tables: dict) -> list[str]:
    """RA-I-116: the recipe's `unplayed` moves (drawn on a sheet, taken from the class by a ruling) leave the import:
    their keys go from every per-key table before the sheet is laid out, so the approved sheet and the atlas hold no
    cell nothing plays. The renders (user_art/) keep the figures. Returns the keys dropped (lower case)."""
    off = set((rec or {}).get("unplayed") or [])
    gone: list[str] = []
    for t in tables:
        for n in [n for n in t if (m := MOVE_KEY.match(n)) and m.group(1) in off]:
            del t[n]
            if n not in gone:
                gone.append(n)
    return sorted(gone)


def order(base: list[str], figs, rec: dict | None) -> list[str]:
    """The sheet's pose order: hero_hw.ORDER, then each move's keys (the recipe's move order, then any other)."""
    names = [n for n in base if n in figs]
    mv = [n for n in figs if MOVE_KEY.match(n)]
    rank = {m: i for i, m in enumerate((rec or {}).get("moves") or [])}
    return names + sorted(mv, key=lambda n: (rank.get(MOVE_KEY.match(n).group(1), len(rank)), n))


def bridges(mid: str, n: int) -> dict[str, tuple[str, str]]:
    """{bridge frame: (from, to)} of a move of n keys."""
    p = f"mv_{mid}"
    out = {f"{p}_b1": ("ready", f"{p}_k1")}
    for i in range(2, n + 1):
        out[f"{p}_b{i}"] = (f"{p}_k{i}", f"{p}_k{i + 1}" if i < n else "ready")
    return out


def play(mid: str, n: int) -> list[str]:
    """The frames of a move after READY, in play order: b1, k1, then each later key followed by its bridge."""
    p = f"mv_{mid}"
    return [f"{p}_b1", f"{p}_k1"] + [f for i in range(2, n + 1) for f in (f"{p}_k{i}", f"{p}_b{i}")]


def key_times(times: tuple[int, ...], n: int) -> list[int]:
    """Review times for n keys from the three-key default (wind, strike, follow): the wind for k1, the follow for the
    last key, the strike for every key between."""
    return [times[0]] + [times[1]] * (n - 2) + [times[2]]


def _sheet(cols: int, rows: int, box: int = 100, gap: int = 12):
    """A synthetic attack sheet of cols x rows figures (each its own size and colour, feet on one line a row), its
    layout with the boxes named `MV_X_K1..` left to right, top then bottom."""
    import numpy as np
    w, h = cols * (box + gap) + gap, rows * (box + gap) + gap
    rgb = np.full((h, w, 3), (255, 0, 255), np.uint8)
    lay = {"canvas": [w, h], "keys": [], "boxes": {}, "scale": 1.0, "grips": {}}
    for i in range(cols * rows):
        c, r = i % cols, i // cols
        x0, y0 = gap + c * (box + gap), gap + r * (box + gap)
        key = f"MV_X_K{i + 1}"
        lay["keys"].append(key)
        lay["boxes"][key] = [x0, y0, x0 + box, y0 + box]
        lay["grips"][key] = "front"
        rgb[y0 + 20 + i:y0 + 90, x0 + 30:x0 + 60 + 2 * i] = (40 + 30 * i, 90, 200 - 20 * i)
    return rgb, lay


def selftest() -> list[str]:
    import numpy as np
    from gen import hero_drawn as HD
    from gen import monster_sheet_cut as C
    bad = []
    ks = ["ready", "mv_stab_k1", "mv_stab_k2", "mv_stab_k3", "mv_over_hand_k1", "mv_over_hand_k2", "slash_wind"]
    if move_ids(ks) != ["stab"]:
        bad.append(f"move_ids: {move_ids(ks)} (a move counts with all its keys, three at least)")
    six = [f"mv_cross_k{j}" for j in range(1, 7)]
    if move_keys(["ready"] + six + ks[1:4]) != {"cross": 6, "stab": 3}:
        bad.append(f"move_keys: {move_keys(['ready'] + six + ks[1:4])}")
    if move_ids(six[:3] + six[4:]) != [] or move_ids(six + ["mv_cross_k7"]) != ["cross"]:
        bad.append("move_keys: a move with a key missing below its highest is not carried; a seventh key is no key")
    if MOVE_KEY.match("mv_cross_k7") or not MOVE_FRAME.match("mv_leap_cross_b6") or MOVE_FRAME.match("mv_x_b7"):
        bad.append("MOVE_KEY / MOVE_FRAME: keys and bridges 1 to 6")
    figs = dict.fromkeys(["mv_b_k1", "walk_a", "mv_a_k2", "ready", "mv_b_k2", "mv_a_k1"])
    if order(["ready", "cast", "walk_a"], figs, {"moves": ["b", "a"]}) != \
            ["ready", "walk_a", "mv_b_k1", "mv_b_k2", "mv_a_k1", "mv_a_k2"]:
        bad.append(f"order: {order(['ready', 'cast', 'walk_a'], figs, {'moves': ['b', 'a']})}")
    # the bridge rule: three keys give exactly b1, b2 = k2 -> k3 and b3 = k3 -> ready
    if bridges("stab", 3) != {"mv_stab_b1": ("ready", "mv_stab_k1"), "mv_stab_b2": ("mv_stab_k2", "mv_stab_k3"),
                              "mv_stab_b3": ("mv_stab_k3", "ready")}:
        bad.append(f"bridges: a three-key move: {bridges('stab', 3)}")
    b6 = bridges("cross", 6)
    if list(b6) != [f"mv_cross_b{i}" for i in range(1, 7)] or b6["mv_cross_b2"] != ("mv_cross_k2", "mv_cross_k3") \
            or b6["mv_cross_b5"] != ("mv_cross_k5", "mv_cross_k6") or b6["mv_cross_b6"] != ("mv_cross_k6", "ready"):
        bad.append(f"bridges: a six-key move: {b6}")
    if play("stab", 3) != ["mv_stab_b1", "mv_stab_k1", "mv_stab_k2", "mv_stab_b2", "mv_stab_k3", "mv_stab_b3"] \
            or len(play("cross", 6)) != 12 or play("cross", 6)[-2:] != ["mv_cross_k6", "mv_cross_b6"]:
        bad.append(f"play: {play('cross', 6)}")
    if key_times((8, 6, 8), 3) != [8, 6, 8] or key_times((8, 6, 9), 6) != [8, 6, 6, 6, 6, 9]:
        bad.append("key_times")
    # hero_drawn's table: a three-key sheet is what it was; a six-key sheet has its six bridges and the core aliases
    t3 = HD.table(["ready", "mv_stab_k1", "mv_stab_k2", "mv_stab_k3"])
    want3 = {"idle_b": ("drop", "ready"), "mv_stab_b1": ("bridge", "ready", "mv_stab_k1", HD.U),
             "mv_stab_b2": ("bridge", "mv_stab_k2", "mv_stab_k3", HD.U), "mv_stab_b3": ("bridge", "mv_stab_k3", "ready", HD.U),
             "attack": ("alias", "mv_stab_k2"), "atk_wind1": ("alias", "mv_stab_b1"), "atk_wind2": ("alias", "mv_stab_k1"),
             "atk_mid": ("alias", "mv_stab_b2"), "atk_follow": ("alias", "mv_stab_k3")}
    if t3 != want3 or list(t3) != list(want3):
        bad.append(f"table: a three-key move's frames changed: {t3}")
    t6 = HD.table(["ready"] + six)
    if [n for n in t6 if n.startswith("mv_")] != list(b6) or any(t6[n] != ("bridge", *b6[n], HD.U) for n in b6) \
            or t6["attack"] != ("alias", "mv_cross_k2") or t6["atk_mid"] != ("alias", "mv_cross_b2") \
            or t6["atk_follow"] != ("alias", "mv_cross_k3"):
        bad.append(f"table: a six-key move: {t6}")
    # a 3 x 2 attack sheet is cut key by key: left to right, top then bottom
    rgb, lay = _sheet(3, 2)
    masks, _rep = C.assign(C.figure_mask(rgb), C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0])), list(lay["keys"]))
    for i, key in enumerate(lay["keys"]):
        ys, xs = np.nonzero(masks[key])
        x0, y0, x1, y1 = lay["boxes"][key]
        if not len(ys) or xs.min() < x0 or xs.max() >= x1 or ys.min() < y0 or ys.max() >= y1 \
                or tuple(rgb[ys[0], xs[0]]) != (40 + 30 * i, 90, 200 - 20 * i) or len(ys) != (70 - i) * (30 + 2 * i):
            bad.append(f"3 x 2 sheet: {key} is not the figure of column {i % 3}, row {i // 3}")
    t1, t2 = dict.fromkeys(["ready", "mv_cut_k1", "mv_cut_k2", "mv_rake_k1"]), {"mv_cut_k1": 1, "mv_lash_k1": 2}
    if drop_unplayed({"unplayed": ["cut"]}, t1, t2) != ["mv_cut_k1", "mv_cut_k2"] or list(t1) != ["ready", "mv_rake_k1"] \
            or t2 != {"mv_lash_k1": 2} or drop_unplayed({}, t1) or drop_unplayed(None, t1):
        bad.append(f"drop_unplayed: {list(t1)}, {t2}")
    names = order(["ready"], dict.fromkeys(["ready"] + [k.lower() for k in reversed(lay["keys"])]), {"moves": ["x"]})
    if names != ["ready"] + [f"mv_x_k{j}" for j in range(1, 7)] or move_keys(names) != {"x": 6}:
        bad.append(f"3 x 2 sheet: the sheet's pose order {names}")
    # ... and hero_drawn builds every frame of it (no frame checks: these figures are plain blocks)
    cell = {"ready": np.zeros((80, 80, 4), np.uint8)}
    cell["ready"][20:77, 30:46] = (90, 60, 40, 255)
    for j in range(1, 7):
        c = np.zeros((80, 80, 4), np.uint8)
        c[20 + j:77, 28 + j:46 + j] = (90, 60, 40, 255)
        cell[f"mv_x_k{j}"] = c
    grips = {n: {"at": [34.0, 40.0], "angle": 30.0 * i, "z": "front"} for i, n in enumerate(cell)}
    frames, og, _log = HD.frames(cell, grips, 76, check=False)
    want = set(cell) | {"idle_b", "attack", "atk_wind1", "atk_wind2", "atk_mid", "atk_follow"} | set(bridges("x", 6))
    if set(frames) != want or any(n not in og for n in bridges("x", 6)):
        bad.append(f"frames: a six-key sheet's frames {sorted(set(frames) ^ want)}")
    elif not (frames["atk_mid"] == frames["mv_x_b2"]).all() or og["mv_x_b6"]["angle"] != HD._turn(180.0, 0.0, HD.U):
        bad.append("frames: a six-key sheet's aliases and its last bridge (k6 -> ready)")
    return bad


if __name__ == "__main__":
    fails = selftest()
    print("\n".join(fails) if fails else "hero_hw_newmoves selftest: OK")
    sys.exit(1 if fails else 0)
