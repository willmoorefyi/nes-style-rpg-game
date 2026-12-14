"""Pass TD (docs/TOWN_DRESS_PLAN.md): re-cut the approved town props of Onrac and Gaia from the render cache.

    python3 -I assets-src/gen/town_dress_cut.py              # write approved/town/props_td.{png,json}
    python3 -I assets-src/gen/town_dress_cut.py --check      # rebuild in memory, exit 1 if the committed sheet differs
    python3 -I assets-src/gen/town_dress_cut.py --native DIR     # also write each prop at native size into DIR
    python3 -I assets-src/gen/town_dress_cut.py --review DIR [tag ...]   # every variant of each render, x4 sheets

No Bedrock or Gemini call: every render (gen/town_dress_spec.py RENDERS, its key `bedrock.cache_key(*request(tag))`)
is read from the content-addressed cache assets-src/gen/cache/<key>.png; a missing key is an error. The renders are
unledgered (user ruling 2026-12-04): each prop records its render's provenance (model, seed, prompt_sha256, cache_key,
render_sha256), which the gen selftests check against the cache (bedrock.provenance_ok). The cut is the AR-P dungeon props' (gen/prop_cut.py `objects`: flood the white,
clean the sticker rim, split the variants in reading order; gen/landmark_pix.py `pix`: 48 px cells, a 15-bit k-means
palette, binary alpha, a selective outline, bottom aligned). Cells are td_<id>_<r>_<c> in a `town` kit sheet, so every
map listing the town kit can place them (kit.load_kit reads every json in approved/town).
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from gen import bedrock as B  # noqa: E402
from gen import landmark_pix as LP  # noqa: E402
from gen import town_dress_net as NET  # noqa: E402
from gen import town_dress_user as TDU  # noqa: E402
from gen.prop_cut import objects  # noqa: E402
from gen.town_dress_spec import CELLS, RENDERS, SPEC, request  # noqa: E402

T = 48
OUT = HERE / "approved" / "town" / "props_td"
APPROVED = "2026-12-04"
SHEET_W = 16
PREFIX = "td_"


def key_of(tag: str) -> str:
    return B.cache_key(*request(tag))


def raw(tag: str) -> Image.Image:
    path = B.CACHE / f"{key_of(tag)}.png"
    if not path.is_file():
        raise SystemExit(f"town_dress_cut: cache miss {tag} {path.stem} (live renders are tracked; a superseded one is "
                         "parked in $TF_WIP_DIR/archive/render-cache-unused; this tool never calls Bedrock)")
    return Image.open(path)


def cut(tag: str, n: int, size: tuple[int, int], o: dict, figures=None) -> tuple[Image.Image, list[int]]:
    rgb, objs = figures or objects(raw(tag), tol=o.get("tol", 30), rim=o.get("rim", 4), pocket=o.get("pocket", 6))
    part = objs[n]
    if o.get("clean"):
        part = LP.clean(rgb, part, **o["clean"])
    im, fig = LP.pix(size, rgb, part, fill=o.get("fill", 0.9))
    if o.get("net"):                                  # pass TDN: the net drawn in code on the cut frame
        im = NET.draw(im, o["net"])
    return im, fig


def build() -> tuple[Image.Image, dict]:
    shelves: list[list[str]] = [[]]
    used = 0
    for pid in SPEC:                                  # shelf packing: rows of SHEET_W cells, each 2 cells high
        w = SPEC[pid][2][0]
        if used + w > SHEET_W:
            shelves.append([]); used = 0
        shelves[-1].append(pid); used += w
    sh = 2
    sheet = Image.new("RGBA", (SHEET_W * T, len(shelves) * sh * T), (0, 0, 0, 0))
    cells: list[list[str | None]] = [[None] * SHEET_W for _ in range(len(shelves) * sh)]
    props = {}
    user = TDU.frames()                               # pass TDU: the user's ChatGPT renders replace every Bedrock pick
    for si, shelf in enumerate(shelves):
        cx = 0
        for pid in shelf:
            tag, n, size, o = SPEC[pid]
            w, h = size
            r0 = si * sh
            if pid in user:
                sheet.alpha_composite(user[pid]["frame"], (cx * T, r0 * T))
                for r in range(h):
                    for c in range(w):
                        cells[r0 + r][cx + c] = f"{PREFIX}{pid}_{r}_{c}"
                props[pid] = {"tag": pid, "cells": list(size), "town": RENDERS[tag][0], **TDU.record(pid, user[pid]),
                              "at": [r0, cx]}
                cx += w
                continue
            im, fig = cut(tag, n, size, o)
            sheet.alpha_composite(im, (cx * T, r0 * T))
            for r in range(h):
                for c in range(w):
                    cells[r0 + r][cx + c] = f"{PREFIX}{pid}_{r}_{c}"
            model, body = request(tag)
            key = key_of(tag)
            props[pid] = {"tag": tag, "cache_key": key, "object": n, "cells": list(size), "town": RENDERS[tag][0],
                          "model": model, "seed": body["seed"],
                          "prompt_sha256": hashlib.sha256(body["prompt"].encode()).hexdigest(),
                          "render_sha256": hashlib.sha256((B.CACHE / f"{key}.png").read_bytes()).hexdigest(),
                          "cut": {"mode": "flood", "tol": 30, "rim": 4, "pocket": 6, "join": 3,
                                  **{k: v for k, v in o.items() if k not in ("fill", "net")}},   # tol / rim override
                          "pixelize": {"fill": o.get("fill", 0.9), "colors": 14, "seed": 0, "sharpen": 1.0,
                                       "outline": "selective", "apron": 0.0},
                          "fig_px": fig, "at": [r0, cx]}
            if o.get("net"):                          # pass TDN: the code-drawn net and its settings
                props[pid]["mesh"] = {"tool": "assets-src/gen/town_dress_net.py", **o["net"]}
            cx += w
    every_user = all(p.get("source") == "user" for p in props.values())
    meta = {"kit": "town", "sheet": "props_td", "backend": "user" if every_user else "bedrock",
            "tool": "assets-src/gen/town_dress_cut.py",
            "approved": TDU.APPROVED if every_user else APPROVED, "tile": T, "cells": cells, "materials": {},
            "props": props,
            "note": ("Pass TD (docs/TOWN_DRESS_PLAN.md; user ruling 2026-12-04): new static town props for Onrac and "
                     "Gaia in their approved themes (docs/TOWN_THEMES.md 8, 9), Stable Image Ultra renders (2x2 "
                     "variant grids on white) re-cut offline from the render cache; unledgered renders (user ruling "
                     "2026-12-04), provenance per prop; no Gemini, no OpenAI. Pass TDU (user ruling 2026-12-06): every "
                     "prop is now the user's own ChatGPT render (gen/user_art/props_td/, gen/town_dress_user.py), "
                     "decoded on its exact pixel grid; the Bedrock sheet is archived in approved/_retired/props_td_v3")}
    return sheet, meta


def _png_bytes(im: Image.Image) -> bytes:
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=False); return buf.getvalue()


def review(d: Path, tags: list[str], o: dict | None = None) -> None:
    """One x4 sheet per render: every variant cut at its planned size on a mid-grey and a grass-green ground, the
    raw render beside it."""
    d.mkdir(parents=True, exist_ok=True)
    for tag in tags or list(RENDERS):
        try:
            im = raw(tag)
        except SystemExit as err:
            print(err)
            continue
        o = o or {}
        figures = objects(im, tol=o.get("tol", 30), rim=o.get("rim", 4), pocket=o.get("pocket", 6))
        size = CELLS[tag.rsplit("_", 1)[0] if tag not in CELLS else tag]
        cw, ch = size[0] * T * 4, size[1] * T * 4
        pad = 16
        n = len(figures[1])
        W = pad + n * (cw + pad)
        H = pad + 2 * (ch + pad) + 20
        sheet = Image.new("RGBA", (max(W, 512) + 512 + pad, max(H, 512 + 2 * pad)), (40, 40, 48, 255))
        draw = ImageDraw.Draw(sheet)
        for i in range(n):
            try:
                cell, _ = cut(tag, i, size, o, figures)
            except Exception as err:        # a stray piece too small to pixelize: shown as a gap, logged
                print(f"{tag} #{i}: {err}")
                continue
            big = cell.resize((cw, ch), Image.NEAREST)
            x = pad + i * (cw + pad)
            for row, bg in enumerate(((128, 128, 128, 255), (88, 140, 70, 255))):
                y = pad + 20 + row * (ch + pad)
                sheet.paste(Image.new("RGBA", (cw, ch), bg), (x, y))
                sheet.alpha_composite(big, (x, y))
            draw.text((x, 2), f"#{i}", fill=(255, 255, 255, 255))
        sheet.alpha_composite(im.convert("RGBA").resize((512, 512)), (sheet.width - 512 - pad // 2, pad))
        draw.text((pad, sheet.height - 14), f"{tag} {size[0]}x{size[1]} {key_of(tag)}", fill=(255, 255, 0, 255))
        sheet.convert("RGB").save(d / f"{tag}.png")
        print(f"review: {d / (tag + '.png')} ({n} variants)")


def main(argv: list[str]) -> int:
    if "--review" in argv:
        i = argv.index("--review")
        opts = {k: int(argv[argv.index(f"--{k}") + 1]) for k in ("tol", "rim", "pocket") if f"--{k}" in argv}
        rest = [a for j, a in enumerate(argv[i + 2:], i + 2) if not a.startswith("--") and argv[j - 1] not in ("--tol", "--rim", "--pocket")]
        review(Path(argv[i + 1]), rest, opts)
        return 0
    sheet, meta = build()
    text = json.dumps(meta, indent=2) + "\n"
    if "--native" in argv:
        d = Path(argv[argv.index("--native") + 1]); d.mkdir(parents=True, exist_ok=True)
        for pid, p in meta["props"].items():
            (r0, c0), (w, h) = p["at"], p["cells"]
            sheet.crop((c0 * T, r0 * T, (c0 + w) * T, (r0 + h) * T)).save(d / f"{pid}.png")
    if "--check" in argv:
        png, js = OUT.with_suffix(".png"), OUT.with_suffix(".json")
        same = (png.is_file() and js.is_file() and js.read_text() == text
                and np.array_equal(np.asarray(Image.open(png).convert("RGBA")), np.asarray(sheet)))
        print("town_dress_cut: props_td OK (the committed sheet rebuilds)" if same
              else "town_dress_cut: props_td DIFFERS")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.with_suffix(".png").write_bytes(_png_bytes(sheet))
    OUT.with_suffix(".json").write_text(text)
    print(f"town_dress_cut: wrote {OUT.with_suffix('.png')} {sheet.size} ({len(SPEC)} props)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
