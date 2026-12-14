"""Pass MSR (docs/MONSTER_REGEN_PLAN.md 3.3, 4 P2): import a ChatGPT render of N keys (one Drive job's image, or a
boss's two: part a, the attack keys, and part b, the rest) as an approved monster sheet.

The render is keyed on magenta, its pieces assigned to the pack's guide boxes (layout.json, written by
terminal-fantasy-tools/packs/build_monster_jobs.py; recorded in the recipe) and the format rules of plan 5 item 1
applied (monster_sheet_cut); each key is brought to native px by majority colour at one k per sheet that holds the new
idle within 10 % of the parent idle's height, with one house palette (<= 16, 15-bit, PX.OUTLINE the darkest; the
recipe's `reserve` as in monster_user.yaml), and placed with its feet on the feet row (monster_sheet_place). Two modes:

- `redraw` (G-R): approved/<id>/monster_<size>.{png,json} (one row: idle, attack, hurt, then the drawn keys, poses
  named in the json) + kneel.{png,json}; the parent sheet must be archived first (retire.py <id>), its rig moved
  (retire.py --move-rig <id>); approve then writes the drawn rig anim/monsters/<id>.yaml (`mode: drawn`).
- `add` (G-A, an EF-H sheet): approved/<id>/msr_keys.{png,json}, the NEW boxes only, mapped onto the approved
  palette, in the approved cell; the rig takes `mode: hybrid` (monster_drawn.py).

  python3 -I assets-src/gen/monster_sheet.py record <id> <job_dir> <render.png> [--part b] [--date D]  # recipe entry
  python3 -I assets-src/gen/monster_sheet.py cut <id> [--out DIR]   # review page $TF_WIP_DIR/review/msr/<id>/
  python3 -I assets-src/gen/monster_sheet.py approve <id>
  python3 -I assets-src/gen/monster_sheet.py check <id>             # the approved files re-import byte for byte
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image

from gen import monster_sheet_cut as C
from gen import monster_sheet_place as P
from gen import monster_sheet_review as R

HERE = Path(__file__).resolve().parent
RECIPES = HERE / "monster_sheet.yaml"
TOOL = P.TOOL
POSE = {"IDLE": "idle", "WIND": "wind", "RAISE": "attack_raise", "SWING": "swing", "ATTACK": "attack",
        "FOLLOW": "follow", "CAST": "cast", "SPECIAL": "special", "CHARGE": "charge", "HURT": "hurt", "KNEEL": "kneel"}
ROW = ["idle", "attack", "hurt", "wind", "attack_raise", "swing", "follow", "cast", "special", "charge"]
COLORS, SEED = 16, 0
check = R.check


def recipe(sid: str, path: Path | None = None) -> dict:
    rec = (yaml.safe_load((path or RECIPES).read_text()) or {}).get(sid)
    if not rec:
        raise SystemExit(f"{sid}: no recipe in {(path or RECIPES).name}")
    if rec.get("mode", "redraw") not in ("redraw", "add") or not rec.get("renders"):
        raise SystemExit(f"{sid}: recipe needs mode redraw | add and at least one render")
    return rec


def source(r: dict, gen: Path = HERE) -> np.ndarray:
    """A tracked render's RGB, checked against its recorded sha256."""
    data = (gen / r["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != r["sha256"]:
        raise SystemExit(f"{r['file']}: sha256 does not match the recipe")
    return C.render_rgb(Image.open(gen / r["file"]))


def _split(rec: dict, r: dict, rgb: np.ndarray) -> tuple[dict, dict, float, float]:
    """(masks by key, assignment report, k at the guide, render px per guide px) of one render."""
    lay = r["layout"]
    key = rec.get("key") or {}
    fg = C.figure_mask(rgb, float(key.get("tol", C.KEY_TOL)), bool(key.get("fringe", True)), int(key.get("band", 2)))
    boxes = C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0]))
    masks, rep = C.assign(fg, boxes, list(lay["keys"]))
    rs = rgb.shape[1] / lay["canvas"][0]
    return masks, rep, float(lay["scale"]) * rs, rs


def cut(sid: str, rec: dict | None = None, gen: Path = HERE) -> tuple[dict[str, np.ndarray], dict]:
    """{pose: placed RGBA cell} (G-R: every key, the kneel too; G-A: the new keys) and the import measures."""
    rec = rec or recipe(sid)
    add = rec.get("mode") == "add"
    par = P.parent(gen, sid, rec)
    h_parent = P.opaque_height(par["keys"]["idle"])
    figs, gaps, pix, pieces, heights, k_used = {}, {}, [], {}, {}, []
    k_idle = h_idle = None
    split = []
    for i, r in enumerate(rec["renders"]):
        rgb = source(r, gen)
        masks, rep, gk, rs = _split(rec, r, rgb)
        hi = C.height(masks["IDLE"])
        if i == 0:
            k, why = (hi / h_parent, "G-A: the keep idle at the approved idle's height") if add else \
                P.scale(hi, gk, h_parent)
            k_idle, h_idle = k, hi
        else:                                         # part b: its idle (A's, prefilled) sets the shared scale
            k, why = k_idle * hi / h_idle, "part b: scaled by its idle to part a's"
        k_used.append({"render": r["job"], "k": round(k, 4), "why": why})
        cut_keys = [x for x in r["layout"]["keys"] if not (add and x in r["layout"].get("existing", []))
                    and not (i > 0 and x == "IDLE")]
        split.append((rgb, masks, k, cut_keys, r["layout"], rs))
        pieces[r["job"]] = rep
        for x in cut_keys:
            pix.append(rgb[masks[x]])
    if add:
        pal = P.approved_palette(par["keys"])
        tone = {x: P.map_check(rgb, m[x], pal, x) for rgb, m, _, ks, _, _ in split for x in ks}
    else:
        from gen import monster_user_palette as UP
        from gen import pixelize as PX
        det = np.concatenate([C.detail_px(rgb, [m[x] for x in ks], k) for rgb, m, k, ks, _, _ in split])
        pal = PX.sheet_palette(pix, COLORS, SEED, detail_px=det)
        rgb0, m0 = split[0][0], split[0][1]
        if rec.get("reserve"):
            img = C.rgba(rgb0, np.any([m0[x] for x in split[0][3]], axis=0))
            pal = UP.reserve(pal, img, rec, UP.masks(img, rec), SEED)
        tone = None
    for rgb, masks, k, ks, lay, rs in split:
        for x in ks:
            f = C.native(rgb, masks[x], k, pal)
            figs[POSE[x]] = f
            heights[POSE[x]] = P.opaque_height(f)
            bx0, by0, _, _ = C.scaled_boxes(lay, (rgb.shape[1], rgb.shape[0]))[x]
            ground = by0 + (lay["foot"] + 0.5) * lay["scale"] * rs
            gaps[POSE[x]] = (ground - C.bbox(masks[x])[3]) / k
    names = [n for n in ROW + ["kneel"] if n in figs]
    floating = bool(par["floating"] or rec.get("floating"))
    if add:
        idle = par["keys"]["idle"]
        low = int(np.nonzero((idle[..., 3] > 0).any(1))[0].max())
        rows = [low if not floating else int(round(low - (gaps[n] - gaps.get("idle", gaps[n])))) for n in names]
        placed = P.place_into([figs[n] for n in names], par["cell"], P.foot_anchor(idle), rows)
        info = {"cw": par["cell"][0], "ch": par["cell"][1], "foot": par["foot"], "tones": tone}
    else:
        cell, foot, frame = par["cell"], par["foot"], par["size"]
        if par["size"] == "large":
            from gen import monster_user_frame as UF
            frame, band = UF.frame_of("large", [heights[n] for n in names])
            if frame == "tall":
                cell, foot = (max(cell[0], UF.MIN_W), band.cell), band.foot_row
        idle = par["keys"]["idle"]
        low = int(np.nonzero((idle[..., 3] > 0).any(1))[0].max()) + (foot - par["foot"])
        rows = P.float_rows([gaps[n] for n in names], names, low) if floating else None
        placed, info = P.place([figs[n] for n in names], names, cell, foot, rec.get("anchor"), rows)
        info["frame"] = frame
    frames = dict(zip(names, placed))
    new_idle = frames.get("idle", par["keys"]["idle"])
    info.update({"k": k_used[0]["k"], "k_why": k_used[0]["why"], "renders": k_used, "size": par["size"],
                 "floating": floating, "native_heights": heights, "parent_idle_height": h_parent,
                 "palette": [[int(v) for v in c] for c in pal], "pieces": pieces, "parent": par["dir"],
                 "palette_de": R.palette_de(par["keys"]["idle"], new_idle)})
    return frames, info


def poses_of(frames: dict) -> list[str]:
    return [n for n in ROW if n in frames]


def images(frames: dict[str, np.ndarray], info: dict, rec: dict) -> dict[str, Image.Image]:
    """{approved sheet name: image}: monster_<size> (one row of the poses) and kneel, or msr_keys (G-A)."""
    poses = poses_of(frames)
    h, w = frames[poses[0]].shape[:2]
    row = Image.new("RGBA", (w * len(poses), h))
    for i, n in enumerate(poses):
        row.paste(Image.fromarray(frames[n], "RGBA"), (i * w, 0))
    if rec.get("mode") == "add":
        return {"msr_keys": row}
    return {f"monster_{rec.get('size') or info['size']}": row, "kneel": Image.fromarray(frames["kneel"], "RGBA")}


def approve(sid: str, root: Path | None = None, today: str | None = None) -> list[Path]:
    """Write the approved files behind the archive gates (monster_sheet_approve)."""
    from gen import monster_sheet_approve as MSA
    return MSA.approve(sid, root, today)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["record", "cut", "approve", "check"])
    ap.add_argument("id")
    ap.add_argument("job", nargs="?", type=Path)
    ap.add_argument("render", nargs="?", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--part", choices=["a", "b"], default="a")
    ap.add_argument("--date", default=time.strftime("%Y-%m-%d"))
    a = ap.parse_args(argv)
    if a.cmd == "record":
        from gen import monster_sheet_approve as MSA
        if not (a.job and a.render):
            raise SystemExit("record needs <job_dir> <render.png>")
        return print(MSA.record(a.id, a.job, a.render, a.part, a.date)) or 0
    if a.cmd == "cut":
        rec = recipe(a.id)
        frames, info = cut(a.id, rec)
        par = P.parent(HERE, a.id, rec)
        paths = R.write_review(a.id, par["keys"]["idle"], frames, info, a.out)
        print(json.dumps({k: info[k] for k in ("k", "k_why", "native_heights", "palette_de", "cw", "ch", "foot")}))
        return print("\n".join(map(str, paths))) or 0
    if a.cmd == "approve":
        return print("\n".join(f"approved: {p}" for p in approve(a.id))) or 0
    bad = [f"{p.stem}: {why}" for p in sorted((HERE / "approved" / a.id).glob("*.json"))
           if json.loads(p.read_text()).get("tool") == TOOL and (why := check(json.loads(p.read_text())))]
    print("\n".join(bad) or f"{a.id}: OK (re-import byte-identical)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
