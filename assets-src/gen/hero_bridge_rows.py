"""Pass HW P2, repair batch E1: recipe rows for bridge and drop frames (the bridge override).

  python3 -I assets-src/gen/hero_bridge_rows.py        # selftest: prints `hero_bridge_rows selftest: OK`

The selftest also runs in the fast test tier (tests/data/hwBridgeRows.test.ts) and inside hero_drawn's selftest.

A bridge (`<p>_b1/_b2/_b3`, `kneel_in*`, `cast_*`) or a drop (`idle_b`, `kneel_b`) is built by hero_drawn from its
keys, and until E1 a recipe row under such a name was dropped by `hero_hw.cut`, which reads rows for drawn keys only.
A bridge whose key A is unlocked turns with its own hand (`hero_drawn._rehand` / `hero_hand.rotate`), and that turn can
land the weapon where no swing goes (master `slash_b2` at 225 deg, HW2-03). The override gives such a frame its own
hold.

A bridge row takes only `angle`, `z`, `stow` and `lock_reason`:
- no `at` or `lock`: the point stays the one the bridge carries from A (its pixels are A's, re-timed), and a stamp
  never sees the row (`stamp.py` looks up `offs[n]` for every row with `at`, and a bridge has no offset);
- `lock_reason` stays in the recipe for the strict lint only; it never reaches the approved sheet;
- `angle` is a finite number (not a bool), `z` is `front` or `back`, `stow` is `true` and stands alone (with an angle
  or a z the row would say both "no weapon" and "this hold": refused, never resolved by a priority).

Every other recipe row that is not a drawn key's is refused, so a typo cannot vanish: a name that is no drawn key,
bridge or drop of the sheet, and an alias (`attack`, `atk_*`: it copies its source's grip, so the row goes on the
source). Rows of drawn keys are the cut's own (`hero_hw.cut`'s `names`, the sheet's poses) and are left alone here.
A row that could not change the build is refused as well: one on a frame whose key A holds no grip (stowed or none),
and a `z` on a dropped weapon (`hero_hw_atlas._grip_entry` always writes a drop `z: front`, so the row's z would be
discarded).

`collect` reads the rows in the cut (`info["bridge_grips"]`, written by `meta` as `bridgeGrips` only when non-empty,
so a sheet with no bridge row stays byte-identical); `apply` sets them in `hero_drawn.frames`, on the normal bridge
path and on the key-A fallback alike, and raises on a row `collect` would refuse (a hand-edited `bridgeGrips`). An
overridden grip is marked like a lock (`fit.align` "locked", `bridgeOverride`), so the gates check it as any lock is
checked. A bridge whose carried grip comes out empty (its grip point lands on no px of the bridge; never seen on a
committed sheet) cannot be told apart at cut time: `apply` logs it and the frame holds no weapon.
"""
from __future__ import annotations

import math
import sys

ALLOWED = ("angle", "z", "stow", "lock_reason")
LOCK_FIT = {"ok": True, "forearm": None, "offset": 0.0, "align": "locked", "n": 0}


def row_errors(row) -> list[str]:
    """Why a bridge row is malformed ([] when it is not): its keys, types and combinations, nothing of the sheet."""
    if not isinstance(row, dict):
        return [f"a bridge row is a mapping (has {row!r})"]
    bad = sorted(k for k in row if k not in ALLOWED)
    if bad:
        # `at` / `lock` would make a stamp look up an offset the bridge has not (KeyError) and would claim a
        # placed point the bridge never has: refused, so `approve` refuses the sheet
        return [f"bridge rows take angle, z, stow or lock_reason only (has {', '.join(bad)})"]
    out = []
    if "stow" in row:
        if row["stow"] is not True:
            out.append(f"bridge row stow {row['stow']!r} is not true (a row without stow keeps the hold)")
        elif "angle" in row or "z" in row:
            out.append("bridge row stow with angle or z is ambiguous (no weapon, or this hold?)")
    if "z" in row and row["z"] not in ("front", "back"):
        out.append(f"bridge row z {row['z']!r} is not front or back")
    if "angle" in row:
        a = row["angle"]
        if isinstance(a, bool) or not isinstance(a, (int, float)) or not math.isfinite(a):
            out.append(f"bridge row angle {a!r} is not a number")
    return out


def collect(cls: str, rows: dict | None, table: dict[str, tuple], drawn, grips: dict[str, dict]) \
        -> tuple[dict[str, dict], list[str]]:
    """({frame: row without lock_reason} for the recipe's bridge and drop rows, errors). `table` is
    `hero_drawn.table(names)`, `drawn` the sheet's drawn keys (their rows are the cut's, left out) and `grips` the keys'
    grips after the cut (a stowed key has none). Any other row is an error: unknown names and aliases are refused, and
    so is a row that could not change the build (key A without a grip; a z on a dropped weapon)."""
    out: dict[str, dict] = {}
    errors: list[str] = []
    keys = set(drawn)
    for name in sorted(rows or {}):
        if name in keys:
            continue
        spec = table.get(name)
        if spec is None:
            errors.append(f"{cls}/{name}: the recipe row names no drawn key, bridge or drop of this sheet "
                          "(a typo, or a key the sheet does not draw)")
            continue
        if spec[0] == "alias":
            errors.append(f"{cls}/{name}: the recipe row is on an alias of {spec[1]}, which copies {spec[1]}'s grip: "
                          f"put the row on {spec[1]}")
            continue
        row = rows[name] if rows[name] is not None else {}
        bad = row_errors(row)
        if bad:
            errors.append(f"{cls}/{name}: {bad[0]}")
            continue
        r = {k: v for k, v in row.items() if k != "lock_reason"}
        if not r:                  # a row holding only lock_reason changes nothing in the build
            continue
        ga = grips.get(spec[1])
        if ga is None:
            errors.append(f"{cls}/{name}: bridge row {r} has no grip to override: its key A {spec[1]} holds none "
                          "(stowed or no weapon)")
            continue
        if "z" in r and "drop" in ga:
            errors.append(f"{cls}/{name}: bridge row z on a dropped weapon: the atlas always draws a drop in front, "
                          "so the z would be discarded")
            continue
        if "angle" in r:
            r["angle"] = float(r["angle"])
        out[name] = r
    return out, errors


def apply(name: str, g: dict | None, row: dict | None, log: list[str], fallback: bool = False,
          key: str | None = None) -> dict | None:
    """The frame's grip after its bridge row: `stow` drops it (None), `angle` / `z` replace A's or the bridge's own.
    `g` is never mutated in place (on the fallback it is a shallow copy of key A's grip, whose nested dicts are A's).
    `key` is the frame's key A (for the log). Raises ValueError on a row `collect` refuses."""
    if not row:
        return g
    bad = row_errors(row) + (["a z on a dropped weapon is discarded by the atlas"] if g and "drop" in g and "z" in row
                             else [])
    if bad:
        raise ValueError(f"{name}: bridgeGrips row {row}: {'; '.join(bad)}")
    where = " (on the key-A fallback)" if fallback else ""
    if g is None:
        a = key or "key A"
        why = f"{a} holds none" if fallback else f"{a} holds none, or its grip point carried onto no px of the bridge"
        log.append(f"{name}: bridge override {row}{where}: no grip to override ({why}); the row is not applied")
        return None
    log.append(f"{name}: bridge override {row}{where}")
    if row.get("stow"):
        return None
    out = dict(g)
    if "drop" in out:              # a dropped weapon's angle lives in its `drop` entry
        out["drop"] = dict(out["drop"])
        if "angle" in row:
            out["drop"]["angle"] = row["angle"]
    elif "angle" in row:
        out["angle"] = row["angle"]
    if "z" in row:
        out["z"] = row["z"]
    if "drop" not in out:
        # the override is a hold a person chose, so it is checked as a lock: the lint skips the hand-line rule on
        # `locked` and an S-AXIS failure on it needs an AXIS entry on the row (plan 2.5); the fist is re-cut at the
        # new angle and z by hero_hw_atlas.sheet_frames
        out["fit"] = {**LOCK_FIT, "prox": list(out["at"])}
        out.pop("fist", None)
    out["bridgeOverride"] = True
    return out


def selftest_frames() -> list[str]:
    """hero_drawn.frames with and without an override, on the normal and the key-A fallback path (synthetic keys)."""
    import copy

    import numpy as np
    from gen import hero_drawn as HD
    from gen import kneel_checks as KC
    fails: list[str] = []
    keys, grips = {}, {}
    for i, n in enumerate(("ready", "slash_wind", "slash_strike", "slash_follow")):
        a = np.zeros((80, 80, 4), np.uint8)
        a[30:77, 30 + i:46 + i] = (90, 60, 40, 255)
        a[30:77, 30 + i] = a[30:77, 45 + i] = a[30, 30 + i:46 + i] = a[76, 30 + i:46 + i] = (16, 16, 16, 255)
        keys[n] = a
        grips[n] = {"at": [36.0 + i, 50.0], "angle": [315.0, 120.0, 330.0, 225.0][i], "z": "front", "hand": "n"}
    ov = {"slash_b2": {"angle": 303.75}}
    snap = copy.deepcopy(grips)
    real = KC.bridge_frame
    for fb in (False, True):
        tag = "fallback" if fb else "normal"
        if fb:                     # a forced failing slash_b2: it falls back to the whole key slash_strike
            KC.bridge_frame = lambda nm, *a, **k: ["forced"] if nm == "slash_b2" else real(nm, *a, **k)
        try:
            f0, g0, _ = HD.frames(keys, grips, 76, check=fb)
            f1, g1, log = HD.frames(keys, grips, 76, check=fb, overrides=ov)
            f2, g2, _ = HD.frames(keys, grips, 76, check=fb, overrides={"slash_b2": {"stow": True}})
            g3 = {k: v for k, v in grips.items() if k != "slash_strike"}       # key A without a grip
            _, _, log3 = HD.frames(keys, g3, 76, check=fb, overrides=ov)
        finally:
            KC.bridge_frame = real
        moved = sorted(n for n in set(g0) | set(g1) if g0.get(n) != g1.get(n))
        if moved != ["atk_mid", "slash_b2"]:
            fails.append(f"{tag}: the override moved {moved}, not exactly slash_b2 and its alias atk_mid")
        b2 = g1.get("slash_b2") or {}
        if b2.get("angle") != 303.75 or (b2.get("fit") or {}).get("align") != "locked" or not b2.get("bridgeOverride"):
            fails.append(f"{tag}: slash_b2 not overridden as a lock: {b2}")
        if g1.get("atk_mid") != b2:
            fails.append(f"{tag}: atk_mid does not follow the overridden slash_b2")
        if b2.get("at") != (g0.get("slash_b2") or {}).get("at"):
            fails.append(f"{tag}: the override moved the carried point")
        if any(not np.array_equal(f0[n], f1[n]) for n in f0) or set(f0) != set(f1):
            fails.append(f"{tag}: the override changed frame pixels")
        if grips != snap or g1.get("slash_strike") != snap["slash_strike"]:
            fails.append(f"{tag}: the override mutated key A's grip")
        want = "slash_b2: bridge override {'angle': 303.75}" + (" (on the key-A fallback)" if fb else "")
        if want not in log:
            fails.append(f"{tag}: no override log line {want!r}")
        if "slash_b2" in g2 or "atk_mid" in g2 or sorted(set(g0) - set(g2)) != ["atk_mid", "slash_b2"]:
            fails.append(f"{tag}: stow did not drop exactly slash_b2 and atk_mid")
        why = "slash_strike holds none" + ("" if fb else ", or its grip point carried onto no px of the bridge")
        if not any(ln.startswith(want) and f"no grip to override ({why}); the row is not applied" in ln for ln in log3):
            fails.append(f"{tag}: no no-grip log line naming key A ({why}): {log3}")
    return fails


def selftest_collect() -> list[str]:
    """collect's refusals: every malformed, unknown, alias and ineffective row; drawn-key rows left to the cut."""
    from gen import hero_drawn as HD
    fails: list[str] = []
    drawn = ["ready", "kneel", "slash_wind", "slash_strike", "slash_follow"]
    t = HD.table(drawn)
    grips = {n: {"at": [1.0, 2.0], "angle": 10.0, "z": "front"} for n in drawn}
    grips["kneel"] = {"drop": {"at": [1.0, 2.0], "angle": 0.0, "length": 9}, "z": "back"}
    rows = {"slash_strike": {"angle": 1.0, "lock": True, "at": [1, 2]}, "slash_b2": {"angle": 303, "lock_reason": [1]},
            "kneel_b": {"angle": 5.0}, "idle_b": {"lock_reason": [1]}, "slash_b1": {"stow": True}}
    got, err = collect("t", rows, t, drawn, grips)
    if got != {"slash_b2": {"angle": 303.0}, "kneel_b": {"angle": 5.0}, "slash_b1": {"stow": True}} or err:
        fails.append(f"collect: {got} {err}")
    if not isinstance(got.get("slash_b2", {}).get("angle"), float):
        fails.append("collect: the angle is not stored as a float")
    refuse = {"at": ("slash_b2", {"at": [1, 2], "angle": 3.0}), "lock": ("slash_b2", {"lock": True}),
              "z side": ("slash_b2", {"z": "side"}), "angle str": ("slash_b2", {"angle": "x"}),
              "angle bool": ("slash_b2", {"angle": True}), "angle nan": ("slash_b2", {"angle": float("nan")}),
              "stow false": ("slash_b2", {"stow": False}), "stow str": ("slash_b2", {"stow": "yes"}),
              "stow + angle": ("slash_b2", {"stow": True, "angle": 3.0}),
              "stow + z": ("slash_b2", {"stow": True, "z": "back"}),
              "not a mapping": ("slash_b2", [1]), "unknown": ("slash_b4", {"angle": 3.0}),
              "undrawn key": ("heavy_raise", {"z": "back"}), "undrawn bridge": ("heavy_b2", {"angle": 3.0}),
              "alias of a key": ("attack", {"angle": 3.0}), "alias of a bridge": ("atk_mid", {"angle": 2.0}),
              "drop z": ("kneel_b", {"z": "front"}), "gripless key A": ("cast_rise", {"angle": 3.0})}
    for why, (n, row) in refuse.items():
        gs = {k: v for k, v in grips.items() if k != "slash_strike"} if why == "gripless key A" else grips
        tt = {**t, "cast_rise": ("bridge", "slash_strike", "ready", 0.35)} if why == "gripless key A" else t
        got, err = collect("t", {n: row}, tt, drawn, gs)
        if len(err) != 1 or got or not err[0].startswith(f"t/{n}: "):
            fails.append(f"collect did not refuse {why} ({n}: {row}): {got} {err}")
    _, err = collect("t", {"atk_mid": {"angle": 2.0}}, t, drawn, grips)
    if not err or "put the row on slash_b2" not in err[0]:
        fails.append(f"collect: the alias refusal does not name its source: {err}")
    return fails


def selftest() -> list[str]:
    fails: list[str] = selftest_collect()
    log: list[str] = []
    g = {"at": [1.0, 2.0], "angle": 10.0, "z": "front", "fist": [[1, 2]], "fit": {"align": "perp"}}
    o = apply("x", g, {"angle": 20.0, "z": "back"}, log)
    if o is None or o["angle"] != 20.0 or o["z"] != "back" or "fist" in o or g["angle"] != 10.0 or "fist" not in g:
        fails.append(f"apply: {o} / {g}")
    if apply("x", g, None, log) is not g or apply("x", g, {"stow": True}, log) is not None:
        fails.append("apply: no row / stow")
    gd = {"drop": {"at": [1.0, 2.0], "angle": 0.0, "length": 9}, "z": "back"}
    od = apply("x", gd, {"angle": 40.0}, log)
    if not od or od["drop"]["angle"] != 40.0 or gd["drop"]["angle"] != 0.0 or "fit" in od:
        fails.append(f"apply: drop angle {od} / {gd}")
    for row, gg in (({"z": "front"}, gd), ({"angle": True}, g), ({"stow": True, "z": "back"}, g), ({"at": [1, 2]}, g)):
        try:
            apply("x", gg, row, log)
            fails.append(f"apply did not raise on {row}")
        except ValueError:
            pass
    return fails + selftest_frames()


if __name__ == "__main__":
    from pathlib import Path
    if str(Path(__file__).resolve().parent.parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    f = selftest()
    for line in f:
        print("FAIL", line)
    print("hero_bridge_rows selftest:", "OK" if not f else f"{len(f)} failures")
    sys.exit(1 if f else 0)
