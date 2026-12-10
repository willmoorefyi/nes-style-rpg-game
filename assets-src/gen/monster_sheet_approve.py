"""Pass MSR (docs/MONSTER_REGEN_PLAN.md 4 P2, "retire before approve"): gen/monster_sheet.py's `approve` and `record`.

approve (G-R, mode redraw): refuses unless every approved/<id>/ file it replaces or removes has a byte-identical copy
under approved/_retired/<id>_vN/ (retire.py <id>) and the live joint rig is gone (retire.py --move-rig <id>: it needs
the rig's archive copy too); then writes monster_<size>.{png,json} and kneel.{png,json}, removes the parent's other
sheets (boss_*.*, the other size's monster_*.*) and writes the drawn rig anim/monsters/<id>.yaml when there is none.
`monster_anim.py lock <id>` follows the review. approve (G-A, mode add): writes msr_keys.{png,json} beside the EF-H
sheet, which stays untouched; the rig must say `mode: hybrid` for the keys to be read.

record: copies a returned render into user_art/<id>/msr_<date>[_b].png and writes its recipe entry in
monster_sheet.yaml (file, sha256, job, the pack's layout.json, provenance: the sha256 of the pack's images and prompt).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path

import yaml

from gen import monster_sheet as MS

HEADER = """\
# Pass MSR (docs/MONSTER_REGEN_PLAN.md 3.3, 4 P2): ChatGPT renders imported by gen/monster_sheet.py. One entry per
# sprite, written by `monster_sheet.py record <id> <job_dir> <render.png> [--part b]` and then edited by hand where a
# sheet needs it. Keys:
#   mode: redraw (G-R: a new sheet) | add (G-A: new keys beside an EF-H sheet)
#   size: the parent's size class; parent: the retired archive id of the parent sheet (approved/_retired/<parent>/)
#   renders: [{file (relative to assets-src/gen/), sha256, job, layout (the pack's layout.json)}, part b ...]
#   key: {tol, fringe, band}     (optional: the magenta key's distance, the fringe cut and its band in render px, default 2)
#   reserve: [...]               (optional: monster_user_palette regions, boxes in part a's render px)
#   anchor: {<pose>: bbox}       (optional: monster_user_frame.anchors)
#   points: {mouth: [x, y], hand: [x, y]}   (optional: native cell px, marked at review; atlas anchors)
#   floating: true               (optional: overrides the parent's flag)
#   provenance: {tool, pack, refs: {<pack file>: sha256}, b_refs (part b's)}   (the Drive pack's images and prompt)
#   rendered, author
"""


def _sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def _gate(gen: Path, sid: str, path: Path) -> None:
    from gen import retire as RT
    meta = path.with_suffix(".json")
    if meta.is_file() and json.loads(meta.read_text()).get("msr"):   # a fix job replacing this pass's own sheet
        return                                                       # (its earlier version is in git, not retired)
    if path.exists() and not RT.has_archived_copy(RT.Tree(gen), sid, path.name, path.read_bytes()):
        raise SystemExit(f"refused: approved/{sid}/{path.name} has no byte-identical copy under "
                         f"approved/_retired/{sid}_vN/ (run retire.py {sid} first)")


def drawn_rig(sid: str, floating: bool) -> str:
    return (f"# Pass MSR drawn rig (docs/MONSTER_REGEN_PLAN.md 2.4, gen/monster_drawn.py): every frame from the drawn\n"
            f"# keys of approved/{sid}/ (whole keys, one-source bridges, the 1 px drop); no joints.\n"
            f"sprite: {sid}\nmode: drawn\n" + ("floating: true\n" if floating else "") + "kneel:\n  source: user\n")


def approve(sid: str, root: Path | None = None, today: str | None = None) -> list[Path]:
    root = root or MS.HERE / "approved"
    gen = root.parent
    rec = MS.recipe(sid, gen / "monster_sheet.yaml")
    frames, info = MS.cut(sid, rec, gen)
    imgs = MS.images(frames, info, rec)
    metas = MS.R.metas(sid, rec, info, MS.poses_of(frames), today or time.strftime("%Y-%m-%d"), MS.TOOL)
    dst = root / sid
    add = rec.get("mode") == "add"
    if not add:
        keep = {f"{n}.{e}" for n in imgs for e in ("png", "json")}
        live = sorted(p for p in dst.iterdir() if p.is_file()) if dst.is_dir() else []
        for p in live:                                # replaced or removed: archived first
            if p.name in keep and p.suffix == ".png" and p.read_bytes() == _png_bytes(imgs[p.stem]):
                continue
            _gate(gen, sid, p)
        rigs = gen / "anim" / "monsters"
        rig = rigs / f"{sid}.yaml"
        if rig.exists() and (yaml.safe_load(rig.read_text()) or {}).get("mode") != "drawn":
            raise SystemExit(f"refused: anim/monsters/{sid}.yaml is a joint rig (retire.py --move-rig {sid} first)")
        for p in live:
            if p.name not in keep:
                p.unlink()
        if not rig.exists():
            rig.write_text(drawn_rig(sid, bool(info.get("floating"))))
            (rigs / f"{sid}.lock.json").unlink(missing_ok=True)
    dst.mkdir(parents=True, exist_ok=True)
    out = []
    for name, img in imgs.items():
        img.save(dst / f"{name}.png")
        (dst / f"{name}.json").write_text(json.dumps(metas[name], indent=2) + "\n")
        out += [dst / f"{name}.png", dst / f"{name}.json"]
    if add:
        rig = gen / "anim" / "monsters" / f"{sid}.yaml"
        if (yaml.safe_load(rig.read_text()) if rig.exists() else {}).get("mode") != "hybrid":
            print(f"note: anim/monsters/{sid}.yaml needs `mode: hybrid` for msr_keys to be read")
    return out


def _png_bytes(img) -> bytes:
    import io
    b = io.BytesIO()
    img.save(b, format="PNG")
    return b.getvalue()


def load(path: Path) -> dict:
    return (yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


def write(path: Path, data: dict) -> None:
    path.write_text(HEADER + (yaml.safe_dump(data, sort_keys=True, width=118) if data else "{}\n"))


def parent_id(gen: Path, sid: str, arch: list[Path]) -> str:
    """The archive that holds the live sheet byte for byte (retire.py already run), else the next free <id>_vN (the
    id `retire.py <id> --as` must be given before approve)."""
    import re
    live = sorted((gen / "approved" / sid).glob("*.png"))
    if arch and any(json.loads(p.read_text()).get("tool") == MS.TOOL for p in (gen / "approved" / sid).glob("*.json")):
        return arch[-1].name                          # the live sheet is already this pass's: its parent is archived
    for d in arch:
        if live and all((d / p.name).is_file() and (d / p.name).read_bytes() == p.read_bytes() for p in live):
            return d.name
    ns = [int(m.group(1)) for d in arch if (m := re.search(r"_v([0-9]+)", d.name[len(sid):]))]
    return f"{sid}_v{max(ns, default=0) + 1}"


def record(sid: str, job: Path, render: Path, part: str = "a", date: str | None = None,
           gen: Path | None = None) -> str:
    """Track the render and write / extend the recipe entry; returns the entry as yaml."""
    gen = gen or MS.HERE
    date = date or time.strftime("%Y-%m-%d")
    lay = json.loads((job / "layout.json").read_text())
    if lay.get("sprite") != sid:
        raise SystemExit(f"{job}/layout.json is for {lay.get('sprite')}, not {sid}")
    rel = f"user_art/{sid}/msr_{date}{'_b' if part == 'b' else ''}.png"
    (gen / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(render, gen / rel)
    path = gen / "monster_sheet.yaml"
    data = load(path)
    rec = data.get(sid) or {}
    r = {"file": rel, "sha256": _sha(gen / rel), "job": job.name, "layout": lay}
    old = rec.get("renders") or []
    if part == "b" and not old:
        raise SystemExit(f"{sid}: record part a first (part b is aligned on part a's idle)")
    renders = [r] + old[1:] if part == "a" else [old[0], r]
    from gen import retire as RT
    tree = RT.Tree(gen)
    arch = RT.archives_of(tree, sid)
    user = (yaml.safe_load((gen / "monster_user.yaml").read_text()) or {})
    rec.update({"mode": "add" if sid in user else "redraw", "renders": renders, "rendered": date,
                "author": "user (ChatGPT via the Drive pipeline)"})
    if rec["mode"] == "redraw":
        rec.setdefault("parent", parent_id(gen, sid, arch))
    prov = rec.get("provenance") or {"tool": "ChatGPT via Drive (gdrive_jobs.py)", "pack": str(job)}
    prov[f"{'b_' if part == 'b' else ''}refs"] = {
        n: _sha(job / n) for n in ("1_this_monster.png", "2_layout_guide.png", "3_existing_poses.png", "3_part_a.png",
                                   "prompt.txt") if (job / n).is_file()}
    rec["provenance"] = prov
    data[sid] = rec
    write(path, data)
    return yaml.safe_dump({sid: {k: v for k, v in rec.items() if k != "renders"}}, sort_keys=True)
