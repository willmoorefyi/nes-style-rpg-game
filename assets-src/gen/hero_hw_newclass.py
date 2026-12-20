"""Pass RA, E14 (docs/REMIX_ATTACK_PLAN.md 5.1, 5.3, 6): the new-class recipe form of hero_hw.py.

A new hero class (a variant pair's) is rendered by the tools repo's `hw/webui/newclass/` as sheets A (static), W (walk),
C (the attack moves; E a fourth move) and D (actions), each three ways: the ROD DRAWING (`out/<S>.png`), its BARE COPY
(`out/<S>-bare.png`) and one GROUP COPY per further hold group (`out/<S>-rod_<group>.png`). The recipe form:

    <class>:
      form: newclass          # every key's body from its sheet's bare copy, its grip from the rod drawing
      scheme: rod             # (D-HW42b) holds from rod copies; `base`: the hold group of the rod drawing
      base: sword
      groups: [sword, pole]   # the class's hold groups; a group but the base is read from its group copies (`rods`)
      regroup: {axe: sword}   # (optional) a family held in another group than its default
      fallback_group: knife   # (optional) the group a weapon outside the class's groups is held in (default: base)
      moves: [stab]           # the attack moves, in card order: keys mv_<id>_k1..k3 (bridges mv_<id>_b1..b3)
      sheets: [A, C, D, W]    # the sheets the pack plans; a sheet with no render row makes the import `partial`
      palette / hand_colours  # locked from sheet A (`lock`)
      renders: [{job, sheet, file, sha256, marker: rod, bare: {file, sha256, keys}, rods: {<group>: {file, sha256}},
                 key_groups: {KEY: group}, key_copies: {KEY: [group]}, layout: {canvas, keys, boxes, grips, scale}}]
      (key_groups: a key whose rod drawing holds another group's rod; `marker_tol` on a file: hero_hw_newcopy.py)

  python3 -I assets-src/gen/hero_hw_newclass.py record <class> <pack dir> [--fallback-group G]   # every sheet in out/
  python3 -I assets-src/gen/hero_hw_newclass.py lock <class>                # palette + hand colours from sheet A
  python3 -I assets-src/gen/hero_hw_newclass.py status <class>              # imported / missing sheets and copies
  python3 -I assets-src/gen/hero_hw_newclass.py selftest

Then `hero_hw.py cut | approve | check <class>` as for a classic class. Only the final names are read from a pack
(`A.png`, `A-bare.png`, `A-rod_pole.png`); `_a` / `_b` attempts are ignored. Sheet A is job `a1` (it sets the scale);
a row keeps the model's heights (`layout.model_heights`), from which the cut sizes the class (hero_hw_newfit.py: the
size, the fit in the cell, the fist on the rod's line, the layer). A class whose pack has sheets not yet rendered imports as `partial` (battle.json `partial`, the atlas
entry's `partial`): its drawn keys work, a missing move plays the engine's fallback.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml

from gen import hero_hw_newfit as NF   # noqa: E402
from gen import hero_hw_newcopy as NCP   # noqa: E402
from gen import hero_hw_newgroups as NG   # noqa: E402
from gen.hero_hw_newgroups import chain_class, groups_for   # noqa: E402,F401
from gen.hero_hw_newfit import (FIT_MAX, class_scale, fit_key, hand_mask, layer, line_slide,   # noqa: E402,F401
                                own_group, sheet_scale)

HERE = Path(__file__).resolve().parent
JOBS = {"A": "a1", "W": "w", "C": "c", "D": "d", "E": "e"}
MOVE_KEY = re.compile(r"^mv_([a-z0-9]+(?:_[a-z0-9]+)*)_k([123])$")
LAYOUT_KEYS = ("keys", "boxes", "grips", "scale", "canvas")
# plan section 3: each hold group's default families (weapon-motion.yaml `holdGroups` wins once the engine half lands)
def is_new(rec: dict | None) -> bool:
    return bool(rec) and rec.get("form") == "newclass"


def move_ids(keys) -> list[str]:
    """The moves a sheet draws (all three keys there), in the order of `keys`."""
    ks = list(dict.fromkeys(keys))
    ids = list(dict.fromkeys(m.group(1) for n in ks if (m := MOVE_KEY.match(n))))
    return [i for i in ids if all(f"mv_{i}_k{j}" in ks for j in (1, 2, 3))]


def order(base: list[str], figs, rec: dict | None) -> list[str]:
    """The sheet's pose order: hero_hw.ORDER, then each move's keys (the recipe's move order, then any other)."""
    names = [n for n in base if n in figs]
    mv = [n for n in figs if MOVE_KEY.match(n)]
    rank = {m: i for i, m in enumerate((rec or {}).get("moves") or [])}
    return names + sorted(mv, key=lambda n: (rank.get(MOVE_KEY.match(n).group(1), len(rank)), n))


def partial(rec: dict) -> dict | None:
    """{sheets: planned sheets with no render row, copies: {job: groups whose copy is missing}} or None (complete)."""
    have = {r.get("sheet"): r for r in rec["renders"]}
    miss = [s for s in rec.get("sheets") or [] if s not in have]
    want = [g for g in rec.get("groups") or [] if g != rec.get("base", "sword")]
    cop = {r["job"]: [g for g in r.get("copies", want) if g not in (r.get("rods") or {})] for r in rec["renders"]}
    cop = {j: g for j, g in cop.items() if g}
    return {"sheets": miss, "copies": cop} if miss or cop else None


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _dump(cls: str, rec: dict) -> None:
    """Write the class's block of hero_hw.yaml (the other classes' text, hand-written comments included, stays byte
    for byte; this class's own comments are not kept). Blocks are top-level keys in id order."""
    from gen import hero_hw as H
    lines = H.RECIPES.read_text().splitlines(keepends=True)
    tops = [(i, ln.split(":")[0]) for i, ln in enumerate(lines) if re.match(r"^[A-Za-z_][\w]*:", ln)]
    block = yaml.safe_dump({cls: rec}, sort_keys=True, width=120, default_flow_style=None).splitlines(keepends=True)
    at = next((k for k, (_i, n) in enumerate(tops) if n >= cls), len(tops))
    start = tops[at][0] if at < len(tops) else len(lines)
    end = start
    if at < len(tops) and tops[at][1] == cls:
        end = tops[at + 1][0] if at + 1 < len(tops) else len(lines)
    H.RECIPES.write_text("".join(lines[:start] + block + lines[end:]))


def record(cls: str, pack: Path, fallback_group: str | None = None) -> list[str]:
    """Track every sheet of the pack whose rod drawing and bare copy are in out/; returns the report lines."""
    from PIL import Image
    from gen import hero_hw as H
    from gen import monster_sheet_cut as C
    lays = {p.stem.split("_", 1)[1]: json.loads(p.read_text()) for p in sorted(pack.glob("layout_*.json"))}
    if not lays:
        raise SystemExit(f"{pack}: no layout_<sheet>.json")
    allr = H.recipes()
    rec = allr.setdefault(cls, {"renders": []})
    nc = [lay.get("newclass") or {} for lay in lays.values()]
    figs = [f for n in nc for f in (n.get("figures") or {}).values()]
    base = nc[0].get("base_group", "sword")
    groups = [base] + sorted({g for f in figs for g in [*(f.get("copies") or []), f.get("rod")] if g} - {base})
    moves = [m for n in nc for m in (n.get("moves") or {})]
    rec.update({"form": "newclass", "scheme": "rod", "base": base, "groups": groups, "moves": moves,
                "sheets": sorted(lays), **({"fallback_group": fallback_group} if fallback_group else {})})
    dest = HERE / "user_art" / cls / "hw"
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for s, lay in sorted(lays.items()):
        src, bare = pack / "out" / f"{s}.png", pack / "out" / f"{s}-bare.png"
        if not (src.exists() and bare.exists()):
            out.append(f"{cls}: sheet {s}: not rendered yet ({'no rod drawing' if not src.exists() else 'no bare copy'})")
            continue
        job = JOBS[s]
        files = {"": src, "-bare": bare}
        want = sorted({g for f in (lay["newclass"].get("figures") or {}).values() for g in f.get("copies") or []})
        files.update({f"-rod_{g}": pack / "out" / f"{s}-rod_{g}.png" for g in want
                      if (pack / "out" / f"{s}-rod_{g}.png").exists()})
        put = {}
        for suffix, f in files.items():
            d = dest / f"hw-{cls}-{job}{suffix}.png"
            shutil.copyfile(f, d)
            put[suffix] = {"file": str(d.relative_to(HERE)), "sha256": _sha(d)}
        for suffix in [x for x in put if x != "-bare"]:      # a dull marker: the render's own tolerance, recorded
            tol = NCP.marker_tol(*(C.render_rgb(Image.open(HERE / put[x]["file"])) for x in (suffix, "-bare")))
            if tol:
                put[suffix]["marker_tol"] = tol
                out.append(f"{cls}: sheet {s}{suffix}: dull rod colours, read with marker_tol {tol:g}")
        row = {"job": job, "sheet": s, **put[""], "tool": H.TOOL, "marker": "rod", "copies": want,
               "bare": {**put["-bare"], "keys": list(lay["keys"])},
               "layout": {**{k: lay[k] for k in LAYOUT_KEYS}, "grips": NCP.layout_grips(lay),
                          "model_heights": NCP.guide_heights(lay)},
               **NCP.row_extras(lay)}
        base = lay["newclass"].get("base_group", "sword")
        kg = {x: f["rod"] for x, f in (lay["newclass"].get("figures") or {}).items() if f.get("rod") not in (None, base)}
        if kg:      # keys whose rod drawing holds another group's rod than the base (a move of that group)
            row["key_groups"] = kg
        rods = {g: put[f"-rod_{g}"] for g in want if f"-rod_{g}" in put}
        if rods:
            row["rods"] = rods
        old = next((r for r in rec["renders"] if r["job"] == job), {})
        row.update({k: old[k] for k in ("key_files", "recolour", "k_lock") if k in old})     # hand-written rows stay
        rec["renders"] = sorted([r for r in rec["renders"] if r["job"] != job] + [row], key=lambda r: r["job"])
        out.append(f"{cls}: sheet {s} -> job {job}: rod drawing, bare copy"
                   + "".join(f", {g} copy" for g in rods) + "".join(f"; NO {g} copy yet" for g in want if g not in rods))
    _dump(cls, rec)
    return out


def lock(cls: str) -> list[str]:
    """The class's palette (sheet A's bare copy, hero_hw's 16 colours) and hand colours (the colours round the base
    rod's grips), written to the recipe. A locked value is kept: delete it from the recipe to lock again."""
    from gen import hero_hw as H
    from gen import monster_sheet_cut as C
    from gen import pixelize as PX
    from PIL import Image
    allr = H.recipes()
    rec = allr[cls]
    a1 = next(r for r in rec["renders"] if r["job"] == "a1")
    out = []
    if not rec.get("palette"):
        lay = a1["layout"]
        rgb = C.render_rgb(Image.open(HERE / a1["bare"]["file"]))
        masks, _ = C.assign(C.figure_mask(rgb), C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0])), list(lay["keys"]))
        k = float(lay["scale"]) * rgb.shape[1] / lay["canvas"][0]
        ms = [masks[x] for x in lay["keys"]]
        pal = PX.sheet_palette([rgb[m] for m in ms], H.COLORS, H.SEED, detail_px=C.detail_px(rgb, ms, k))
        rec["palette"] = [[int(v) for v in c] for c in pal]
        out.append(f"{cls}: palette locked from sheet A's bare copy ({len(rec['palette'])} colours)")
    if not rec.get("hand_colours"):
        trial = {**rec, "renders": [{k: v for k, v in r.items() if k not in ("bare", "rods")} for r in rec["renders"]]}
        _frames, info = H.cut(cls, rec=trial)
        rec["hand_colours"] = info["hand_colours"]
        out.append(f"{cls}: hand colours locked {rec['hand_colours']}")
    _dump(cls, rec)
    return out


def status(cls: str) -> list[str]:
    from gen import hero_hw as H
    rec = H.recipes().get(cls)
    if not is_new(rec):
        return [f"{cls}: no new-class recipe"]
    p = partial(rec)
    out = [f"{cls}: base {rec['base']}, groups {rec['groups']}, moves {rec['moves']}; imported sheets "
           f"{[r['sheet'] for r in rec['renders']]}"]
    if p:
        out.append(f"{cls}: PARTIAL: sheets not imported {p['sheets']}; group copies missing {p['copies']}")
    return out


def selftest() -> list[str]:
    bad = []
    ks = ["ready", "mv_stab_k1", "mv_stab_k2", "mv_stab_k3", "mv_over_hand_k1", "mv_over_hand_k2", "slash_wind"]
    if move_ids(ks) != ["stab"]:
        bad.append(f"move_ids: {move_ids(ks)} (a move counts with all three keys)")
    figs = dict.fromkeys(["mv_b_k1", "walk_a", "mv_a_k2", "ready", "mv_b_k2", "mv_a_k1"])
    if order(["ready", "cast", "walk_a"], figs, {"moves": ["b", "a"]}) != \
            ["ready", "walk_a", "mv_b_k1", "mv_b_k2", "mv_a_k1", "mv_a_k2"]:
        bad.append(f"order: {order(['ready', 'cast', 'walk_a'], figs, {'moves': ['b', 'a']})}")
    bad += NG.selftest() + NCP.selftest()
    bad += NF.selftest()
    rec = {"base": "sword", "groups": ["sword", "pole"], "sheets": ["A", "C"],
           "renders": [{"job": "a1", "sheet": "A", "copies": ["pole"]}]}
    if partial(rec) != {"sheets": ["C"], "copies": {"a1": ["pole"]}}:
        bad.append(f"partial: {partial(rec)}")
    rec["renders"] = [{"job": "a1", "sheet": "A", "copies": ["pole"], "rods": {"pole": {}}},
                      {"job": "c", "sheet": "C", "copies": []}]
    if partial(rec) is not None:
        bad.append("partial: a complete class")
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"] and len(argv) in (3, 5) and (len(argv) == 3 or argv[3] == "--fallback-group"):
        print("\n".join(record(argv[1], Path(argv[2]).expanduser(), argv[4] if len(argv) == 5 else None)))
    elif argv[:1] == ["lock"] and len(argv) == 2:
        print("\n".join(lock(argv[1]) or [f"{argv[1]}: palette and hand colours are locked already"]))
    elif argv[:1] == ["status"] and len(argv) == 2:
        print("\n".join(status(argv[1])))
    elif argv == ["selftest"]:
        bad = selftest()
        print("\n".join(bad) if bad else "hero_hw_newclass selftest: OK")
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
