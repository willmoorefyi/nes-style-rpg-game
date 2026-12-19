"""Pass IA (item art; docs/ITEM_ART_PLAN.md, docs/agents/item-art.md): the item card's pictures, one per item.

  python3 -I assets-src/gen/item_portrait.py record <sheet> <render.png> <layout.json>   # an accepted card-only sheet
  python3 -I assets-src/gen/item_portrait.py check       # the pages rebuild byte for byte; item_art.yaml is consistent
  python3 -I assets-src/gen/item_portrait.py selftest
  python3 -I assets-src/gen/item_portrait.py review      # the contact sheet under $TF_WIP_DIR/review/item-art/
  (the build: `build_assets.py item_portraits` calls build())

A picture comes from the item's card-only sheet when gen/item_art.yaml records one (`sheets.<id>`: the render under
gen/user_art/items/, its sha256 and the box of each item on it; `items.<id>.sheet` names the sheet an item is read
from), else, for a weapon, from its battle shape (gen/weapon_portrait.py). `pending` lists every item with no card-only
picture yet. `record` never touches a recorded sheet: a redo goes on its own sheet id (`pi5b`) holding only the redone
items, and moves those items' `sheet` to it. The battle tools never read item_art.yaml.

Built: assets/sprites/item-portraits-<n>.png (each at most MAX_PAGE px a side; a page holds frames of one scale mode)
and item-portraits.json: {version: 2, pages: [file, ...], frames.<item id> = {page (index), mode (px | soft), src
(shape | art), x, y, w, h, artPx}}. Card-only pictures are soft frames; they keep their own cyan (no grip dot).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image

from gen import portrait_cut as P
from gen import weapon_portrait as WP
from gen.wip import wip_dir

HERE = Path(__file__).resolve().parent
ART = HERE / "item_art.yaml"
LIVE = HERE.parent.parent / "assets" / "sprites"
META = "item-portraits.json"
PAGE_W = {"px": 256, "soft": 1024}
MAX_PAGE = 2048
ART_PX = 4                       # style D: about 4 screen px per art px (a description; soft frames do not use it)
HEAD = """# Pass IA (docs/ITEM_ART_PLAN.md): the item card's card-only pictures. Written by item_portrait.py (`record`);
# edit only `brief` and, before a sheet is recorded, an item's planned `sheet`. Briefs are written from the name,
# description and effect fields of assets/data/items.yaml only. The order of `items` is the order on each sheet.
"""


def page_file(n: int) -> str:
    return f"item-portraits-{n + 1}.png"


def item_rows() -> list[dict]:
    return yaml.safe_load(WP.ITEMS.read_text())


def load(path: Path = ART) -> dict:
    d = yaml.safe_load(path.read_text()) or {}
    return {"sheets": d.get("sheets") or {}, "items": d.get("items") or {}, "pending": d.get("pending") or []}


def dump(art: dict, path: Path = ART) -> None:
    out = [HEAD + "sheets:" + ("" if art["sheets"] else " {}")]
    for sid, s in art["sheets"].items():
        boxes = ", ".join(f"{k}: {json.dumps(v)}" for k, v in s["boxes"].items())
        out += [f"  {sid}:", f"    file: {s['file']}", f"    sha256: {s['sha256']}", f"    boxes: {{{boxes}}}"]
    out.append("items:")
    out += [f"  {k}: {{sheet: {v['sheet']}, brief: {json.dumps(v['brief'])}}}" for k, v in art["items"].items()]
    lines, row = [], "pending: ["
    for k in art["pending"]:
        if len(row) + len(k) > 112:
            lines.append(row.rstrip())
            row = "  "
        row += k + ", "
    lines.append(row.rstrip(", ") + "]")
    path.write_text("\n".join(out + lines) + "\n")


def record(sheet: str, render: Path, layout: Path, path: Path = ART, base: Path = HERE) -> Path:
    art = load(path)
    lay = json.loads(layout.read_text())
    if sheet in art["sheets"]:
        raise SystemExit(f"item_portrait: sheet {sheet} is recorded; a redo goes on its own sheet id ({sheet}b)")
    unknown = sorted(set(lay["boxes"]) - set(art["items"]))
    if unknown or not lay["boxes"]:
        raise SystemExit(f"item_portrait: the layout names no item of item_art.yaml, or unknown ones: {unknown}")
    dest = base / "user_art" / "items" / f"{sheet}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(render, dest)
    with Image.open(dest) as im:
        rs = im.width / lay["canvas"][0]
    art["sheets"][sheet] = {"file": f"user_art/items/{sheet}.png", "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
                            "boxes": {k: [int(round(v * rs)) for v in b] for k, b in lay["boxes"].items()}}
    for k in lay["boxes"]:
        art["items"][k]["sheet"] = sheet
    art["pending"] = [k for k in art["pending"] if k not in lay["boxes"]]
    dump(art, path)
    return dest


def art_frames(art: dict, base: Path = HERE) -> dict[str, tuple[str, np.ndarray, int]]:
    """{item id: ("soft", RGBA, ART_PX)} for every item whose sheet is recorded (no grip-dot fill: its cyan is its own)."""
    renders: dict[str, np.ndarray] = {}
    out = {}
    for iid, row in art["items"].items():
        s = art["sheets"].get(row["sheet"])
        if not s:
            continue
        if iid not in s["boxes"]:
            raise SystemExit(f"item_portrait: {iid} names sheet {row['sheet']}, which has no box for it")
        if row["sheet"] not in renders:
            data = (base / s["file"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != s["sha256"]:
                raise SystemExit(f"item_portrait: {s['file']}: sha256 does not match item_art.yaml")
            renders[row["sheet"]] = np.asarray(Image.open(base / s["file"]).convert("RGB"))
        try:
            out[iid] = ("soft", P.cut(renders[row["sheet"]], s["boxes"][iid], float(ART_PX), False, dot=False), ART_PX)
        except SystemExit as e:
            raise SystemExit(f"{e} ({iid}, sheet {row['sheet']})") from None
    return out


def frames() -> dict[str, tuple[str, np.ndarray, int, str]]:
    """{item id: (mode, RGBA, artPx, src)}: the card-only picture, else a weapon's battle shape."""
    got = {k: (*v, "art") for k, v in art_frames(load()).items()}
    rest = {i for i in WP.weapon_ids() if i not in got}
    got.update({k: (*v, "shape") for k, v in WP.portraits(only=rest).items()} if rest else {})
    return got


def build(out_dir: Path) -> list[str]:
    fs = frames()
    meta, files, log = {}, [], []
    out_dir.mkdir(parents=True, exist_ok=True)
    for mode in ("px", "soft"):
        items = [(k, v[1]) for k, v in fs.items() if v[0] == mode]
        if not items:
            continue
        width = max(PAGE_W[mode], max(img.shape[1] for _, img in items) + 2 * P.GUTTER)
        for page, pos in P.pack_pages(items, width, MAX_PAGE):
            n = len(files)
            files.append(page_file(n))
            Image.fromarray(page).save(out_dir / files[n], optimize=False)
            for k, (x, y) in pos.items():
                _, img, art_px, src = fs[k]
                meta[k] = {"page": n, "mode": mode, "src": src, "x": x, "y": y, "w": int(img.shape[1]),
                           "h": int(img.shape[0]), "artPx": art_px}
            log.append(f"{files[n]}: {len(pos)} pictures ({mode}), {page.shape[1]} x {page.shape[0]}")
    for old in out_dir.glob("item-portraits-*.png"):
        if old.name not in files:
            old.unlink()
    (out_dir / META).write_text(json.dumps({"version": 2, "pages": files, "frames": dict(sorted(meta.items()))}, indent=1) + "\n")
    return log


def art_faults(art: dict, ids: list[str], have: dict[str, str]) -> list[str]:
    """item_art.yaml against items.yaml and the built frames (`have`: {id: src})."""
    fails = [f"{i}: an item of items.yaml without a row in item_art.yaml" for i in ids if i not in art["items"]]
    fails += [f"{i}: a row of item_art.yaml that is no item" for i in art["items"] if i not in ids]
    fails += [f"{i}: no brief or no sheet" for i, r in art["items"].items() if not (r.get("brief") or "").strip() or not r.get("sheet")]
    want = [i for i in art["items"] if have.get(i) != "art"]
    if sorted(want) != sorted(art["pending"]):
        fails.append(f"pending: lists {len(art['pending'])} ids, but {len(want)} items have no card-only picture "
                     f"(differ: {sorted(set(want) ^ set(art['pending']))[:6]})")
    fails += [f"{i}: neither a picture nor in pending" for i in ids if i not in have and i not in art["pending"]]
    return fails


def check() -> list[str]:
    fails = []
    with tempfile.TemporaryDirectory() as t:
        build(Path(t))
        names = sorted(p.name for p in Path(t).iterdir())
        for f in names:
            if not (LIVE / f).exists() or (Path(t) / f).read_bytes() != (LIVE / f).read_bytes():
                fails.append(f"{f}: does not rebuild byte for byte (build_assets.py item_portraits)")
        fails += [f"{p.name}: a page the build no longer writes" for p in LIVE.glob("item-portraits-*.png") if p.name not in names]
    if (LIVE / META).exists():
        meta = json.loads((LIVE / META).read_text())
        pages = [np.asarray(Image.open(LIVE / f).convert("RGBA")) for f in meta["pages"]]
        fails += [f"{f}: larger than {MAX_PAGE} px" for f, a in zip(meta["pages"], pages) if max(a.shape[:2]) > MAX_PAGE]
        for k, f in sorted(meta["frames"].items()):
            fails += P.frame_faults(k, f, pages[f["page"]])
        fails += art_faults(load(), [i["id"] for i in item_rows()], {k: f["src"] for k, f in meta["frames"].items()})
    return fails


def review(out: Path | None = None) -> Path:
    """The contact sheet: every picture at the shop's display size on the window blue, with its name and source."""
    fs = frames()
    order = [(i["id"], f"{i['name']} ({i['id']}, {fs[i['id']][3]})") for i in item_rows() if i["id"] in fs]
    return WP.contact({k: v[:3] for k, v in fs.items()}, order, (out or wip_dir("review", "item-art")) / "item_portraits_contact.png")


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"] and len(argv) == 4:
        print(record(argv[1], Path(argv[2]), Path(argv[3])))
        return 0
    if argv[:1] in (["check"], ["selftest"]):
        from gen import item_portrait_selftest as S
        f = check() if argv[0] == "check" else WP.selftest() + S.selftest()
        print("\n".join(f) or ("item_portraits: OK" if argv[0] == "check" else "item_portrait selftest: OK"))
        return 1 if f else 0
    if argv[:1] == ["review"]:
        print(review(Path(argv[1]) if len(argv) > 1 else None))
        return 0
    if argv[:1] == ["build"]:
        print("\n".join(build(Path(argv[1]) if len(argv) > 1 else LIVE)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
