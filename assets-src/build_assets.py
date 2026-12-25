"""Build all game art/audio from assets-src into assets/.

Usage (from repo root):  python3 -I assets-src/build_assets.py [terrain|characters|battle_ai|field_ai|monsters_ai|maps|audio|fx|colossus|vehicles ...]
                         python3 -I assets-src/build_assets.py colossus --out DIR   # scratch build + manifest.sha256
With no arguments every stage runs. Sprites are authored at native SNES resolution and
upscaled with nearest-neighbour: x3 for the legacy field/terrain art (TILE_SIZE=48 in LayoutConstants.ts).
Battle art (party, monsters) is the AI-generated 2x art built from assets-src/gen/ (docs/ART_2X_PLAN.md,
docs/ART_MONSTERS_PLAN.md); battle backgrounds are staged once by assets-src/tools/stage_backgrounds.py.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from PIL import Image  # noqa: E402

import characters  # noqa: E402
import tiles  # noqa: E402
from pixel import scaled  # noqa: E402

FIELD_SCALE = 3
ATLAS_BLOCKS_PER_ROW = 4
ASSETS = HERE.parent / "assets"
PREVIEW = HERE / "preview"


def build_terrain() -> None:
    out = ASSETS / "sprites"
    out.mkdir(parents=True, exist_ok=True)
    terrain = tiles.build_terrain_sheet()
    scaled(terrain, FIELD_SCALE).save(out / "terrain.png")
    scaled(terrain, 6).save(out / "terrain-6x.png")      # stopgap for the 96 px AI-preview tiles (Phase 6 redraws terrain)
    scaled(terrain, 8).save(PREVIEW / "terrain-8x.png")
    print(f"terrain.png: {terrain.width * FIELD_SCALE}x{terrain.height * FIELD_SCALE}")


def build_characters() -> None:
    out = ASSETS / "sprites"
    out.mkdir(parents=True, exist_ok=True)
    ids = list(characters.ROSTER)
    bw, bh = characters.CELL_W * characters.BLOCK_COLS, characters.CELL_H * characters.BLOCK_ROWS
    # 2026-12-04: as the 2x field atlas (2026-12-02), the blocks per row follow the count so the scaled atlas stays
    # near square and under MAX_TEX_SIDE; the runtime reads each sheet's origin from the json
    per_row = max(ATLAS_BLOCKS_PER_ROW, math.ceil(math.sqrt(len(ids) * bh / bw)))
    rows = (len(ids) + per_row - 1) // per_row
    atlas = Image.new("RGBA", (bw * per_row, bh * rows), (0, 0, 0, 0))
    if max(atlas.size) * FIELD_SCALE > MAX_TEX_SIDE:
        raise SystemExit(f"characters: the atlas would be over {MAX_TEX_SIDE} px a side")
    index: dict[str, dict[str, int]] = {}
    for n, cid in enumerate(ids):
        x, y = (n % per_row) * bw, (n // per_row) * bh
        atlas.paste(characters.build_block(characters.ROSTER[cid]), (x, y))
        index[cid] = {"x": x, "y": y}
    scaled(atlas, FIELD_SCALE).save(out / "characters.png")
    scaled(atlas, 4).save(PREVIEW / "characters-4x.png")
    meta = {
        "cell": [characters.CELL_W, characters.CELL_H],
        "cols": characters.BLOCK_COLS,
        "rows": characters.BLOCK_ROWS,
        "fieldScale": FIELD_SCALE,
        "rowNames": ["down", "up", "left", "right", "battle"],
        "sheets": index,
    }
    (out / "characters.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"characters: {len(ids)} sheets, atlas {atlas.width}x{atlas.height} native")


APPROVED = HERE / "gen" / "approved"
AI_SCALE = 2


def apply_face_fix(sheet: Image.Image, meta: dict, gw: int, gh: int, cols: int, poses: list) -> Image.Image:
    """Review fix applied at build time (the approved sheet itself is a style reference and must stay byte-identical):
    recolour `from` colours inside `box` of one pose, plus single `extra` pixels, to `to`."""
    fix = meta.get("face_fix")
    if not fix:
        return sheet
    import numpy as np
    a = np.asarray(sheet).copy()
    i = poses.index(fix["pose"])
    ox, oy = (i % cols) * gw, (i // cols) * gh
    x0, y0, x1, y1 = fix["box"]
    sub = a[oy + y0:oy + y1, ox + x0:ox + x1]
    for c in fix["from"]:
        sub[(sub[..., :3] == c).all(-1) & (sub[..., 3] > 0), :3] = fix["to"]
    for x, y in fix.get("extra", []):
        a[oy + y, ox + x, :3] = fix["to"]
    return Image.fromarray(a)


def build_battle_ai() -> None:
    """Approved AI battle sheets (assets-src/gen/approved/<id>/battle.png, 3x2 native) -> one 6-frame row per id.

    Written to separate files so the legacy battle atlas is never touched.
    """
    out = ASSETS / "sprites"
    out.mkdir(parents=True, exist_ok=True)
    entries = []
    for meta_path in sorted(APPROVED.glob("*/battle.json")):
        meta = json.loads(meta_path.read_text())
        sheet = Image.open(meta_path.with_name("battle.png")).convert("RGBA")
        entries.append((meta, sheet))
    if not entries:
        print("battle_ai: no approved sheets")
        return
    from gen import puppet as PU, puppet_kneel as PK
    # pass CL (docs/CLASS_LANCE_PLAN.md 3): an oversize sheet (another grid) goes on its own page; the main file is
    # built from the 80 x 80 sheets exactly as before
    big = [(m, s) for m, s in entries if m["grid"] != [80, 80]]
    entries = [(m, s) for m, s in entries if m["grid"] == [80, 80]]
    # pass CB A5 (docs/CLASS_BARBARIAN_PLAN.md 15): the classes of gen/battle_pages.yaml go on overflow pages laid out
    # like the main file; they leave the main entries before entries[0] is read, so the main file is unchanged
    from gen import battle_atlas as BA
    overflow = BA.overflow_lists(APPROVED, [m["character"] for m, _ in big])
    listed = {c for page in overflow for c in page}
    by_id = {m["character"]: (m, s) for m, s in entries}
    entries = [(m, s) for m, s in entries if m["character"] not in listed]
    gw, gh = entries[0][0]["grid"]
    poses = entries[0][0]["poses"]
    # in-between poses (puppet.py, from gen/anim/<id>.yaml); a class without joints repeats its nearest keyframe
    all_poses = poses + PU.INBETWEENS + PK.KNEEL_POSES     # pass K kneel columns (docs/KNEEL_PLAN.md D-K7)
    def main_layout(rows: list) -> tuple:
        """One row per 80 x 80 class, the 18 pose columns (the main file's layout); ({cid: {row, inbetweens}}, png)."""
        atlas = Image.new("RGBA", (gw * len(all_poses), gh * len(rows)), (0, 0, 0, 0))
        out_sheets = {}
        for row, (meta, sheet) in enumerate(rows):
            if meta["grid"] != [gw, gh] or meta["poses"] != poses:
                raise SystemExit(f"battle_ai: {meta['character']} grid/poses differ from the first approved sheet")
            frames = PU.apply_review_fixes(sheet, meta)[0]      # face_fix, then facing_fix (docs/HERO_FACING_PLAN.md)
            tween = PU.battle_inbetweens(meta["character"])
            for pose in PU.INBETWEENS:
                frames[pose] = tween.get(pose, frames[PU.SOURCE[pose]])
            kneel = PK.kneel_frames(meta["character"])                 # {} without a kneel: block -> ready
            for pose in PK.KNEEL_POSES:
                frames[pose] = kneel.get(pose, frames["ready"])
            for i, pose in enumerate(all_poses):
                atlas.paste(frames[pose], (i * gw, row * gh))
            out_sheets[meta["character"]] = {"row": row, "inbetweens": bool(tween)}
        img = scaled(atlas, AI_SCALE)
        BA.page_fits(img, "the main file (list classes in gen/battle_pages.yaml `overflow`)" if rows is entries else
                     "an overflow page of gen/battle_pages.yaml")
        return out_sheets, img
    sheets, main = main_layout(entries)
    main.save(out / "battle-characters-ai.png")
    extra = {}
    pages, sheets_big = (BA.build_pages(big, all_poses, AI_SCALE) if big else ([], {}))
    for page_ids in overflow:                            # A5: after the oversize pages, in the listed order
        rows_ = [by_id[c] for c in page_ids]
        page_sheets, img = main_layout(rows_)
        n = len(pages) + 1
        for c, e in page_sheets.items():
            sheets_big[c] = {"row": e["row"], "page": n, "inbetweens": e["inbetweens"]}
        pages.append((img, list(page_ids)))
    from gen import hero_hw_atlas as HWA          # pass HW: the <class>@hw rows on one more native-scale page
    hw_pages, hw_sheets, hw_log = HWA.build(APPROVED)
    first = len(pages) + 1
    for hw_img, ids in hw_pages:
        BA.page_fits(hw_img, "a pass-HW page")
        pages.append((hw_img, ids))
    for c, e in hw_sheets.items():
        sheets_big[c] = {**{k: v for k, v in e.items() if k != "hwPage"}, "page": first + e["hwPage"]}
    for line in hw_log:
        print(f"battle_ai: hw {line}")
    if pages:
        for i, (img, _) in enumerate(pages, start=1):
            img.save(out / f"battle-characters-ai-{i}.png")
        sheets.update(sheets_big)
        extra = {"pages": [{"file": "battle-characters-ai.png", "w": main.width, "h": main.height}] +
                 [{"file": f"battle-characters-ai-{i}.png", "w": img.width, "h": img.height}
                  for i, (img, _) in enumerate(pages, start=1)]}
    (out / "battle-characters-ai.json").write_text(json.dumps({
        "cell": [gw, gh], "scale": AI_SCALE, "footRow": entries[0][0]["bottom_row"], "poses": all_poses, "sheets": sheets,
        **extra,
    }, indent=2) + "\n")
    print(f"battle_ai: {len(entries)} approved sheet(s); in-betweens for {[c for c, v in sheets.items() if v['inbetweens']]}")


FIELD_DIRS = ["down", "up", "left"]


def mirror_strip(strip: Image.Image, frame_w: int) -> Image.Image:
    """Mirror each frame of a horizontal strip in place (frame order stays stand, step L, step R)."""
    out = Image.new("RGBA", strip.size)
    for i in range(strip.width // frame_w):
        frame = strip.crop((i * frame_w, 0, (i + 1) * frame_w, strip.height))
        out.paste(frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (i * frame_w, 0))
    return out


def head_swap(row: Image.Image, gw: int, dst: int, src: int, head_rows: int) -> Image.Image:
    import numpy as np
    a = np.asarray(row.convert("RGBA")).copy()

    def head(i: int) -> tuple[int, float]:
        f = a[:, i * gw:(i + 1) * gw]
        top = int(np.where((f[..., 3] > 0).any(1))[0].min())
        xs = np.where((f[top:top + head_rows, :, 3] > 0).any(0))[0]
        return top, (xs.min() + xs.max()) / 2

    (td, cd), (ts, cs) = head(dst), head(src)
    dx = int(round(cd - cs))
    piece = a[ts:ts + head_rows, src * gw:(src + 1) * gw]
    shifted = np.zeros_like(piece)
    if dx >= 0:
        shifted[:, dx:] = piece[:, :gw - dx]
    else:
        shifted[:, :dx] = piece[:, -dx:]
    h = min(head_rows, a.shape[0] - td)
    a[td:td + h, dst * gw:(dst + 1) * gw] = shifted[:h]
    return Image.fromarray(a)


def field_rows() -> dict[str, dict]:
    """Every approved field sprite as {id: {direction: (meta, 3-frame row)}} with the review fixes applied
    (head_from, flip_frames, flip_rows, row_from); side rows face left."""
    chars: dict[str, dict] = {}
    for meta_path in sorted(APPROVED.glob("*/field_*.json")):
        meta = json.loads(meta_path.read_text())
        direction = meta["sheet"].removeprefix("field_")
        chars.setdefault(meta["character"], {})[direction] = (meta, Image.open(meta_path.with_suffix(".png")).convert("RGBA"))
    # A full field sheet (approved/<id>/field.json, 3x3: one row per direction) supersedes single-direction sheets.
    for meta_path in sorted(APPROVED.glob("*/field.json")):
        meta = json.loads(meta_path.read_text())
        sheet = Image.open(meta_path.with_suffix(".png")).convert("RGBA")
        gw, gh = meta["grid"]
        dirs = {}
        for r, direction in enumerate(meta["rows"]):
            row = sheet.crop((0, r * gh, 3 * gw, (r + 1) * gh))
            # a frame whose head was drawn wrong (e.g. eyes on the back of the head) takes the head of another
            # frame in the same row: [dst, src, rows], aligned on the top row and the head's horizontal centre
            for dst_i, src_i, head_rows in meta.get("head_from", {}).get(direction, []):
                row = head_swap(row, gw, dst_i, src_i, head_rows)
            # single frames drawn facing the other way from the rest of their row (mirrored in place first)
            for i in meta.get("flip_frames", {}).get(direction, []):
                row.paste(row.crop((i * gw, 0, (i + 1) * gw, gh)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (i * gw, 0))
            if direction in meta.get("flip_rows", []):
                row = mirror_strip(row, gw)
            dirs[direction] = (meta, row)
        # a row drawn as the wrong character takes another row's frames (review fix, e.g. Garland's side view)
        for direction, src in meta.get("row_from", {}).items():
            dirs[direction] = dirs[src]
        chars[meta["character"]] = dirs
    # static props used as NPCs (chests): one kit part, bottom-aligned on the field feet row; frame 1 is the opened
    # chest (as in the legacy atlas, ST-12), the others the closed one
    relics = APPROVED / "temple" / "relics.json"
    if relics.exists() and chars:
        if str(HERE / "tools") not in sys.path:
            sys.path.insert(0, str(HERE / "tools"))
        import kit as K                                  # M6: the sheet's build-time `paint` fixes (key fringe)
        rmeta = json.loads(relics.read_text())
        rimg = K.apply_paint(Image.open(relics.with_suffix(".png")).convert("RGBA"), rmeta.get("paint") or [],
                             "temple/relics.json")
        pos = {n: (r, c) for r, row in enumerate(rmeta["cells"]) for c, n in enumerate(row) if n}
        if "chest_closed" in pos:
            any_meta = next(iter(next(iter(chars.values())).values()))[0]
            gw, gh = any_meta["grid"]

            def prop_frame(name: str) -> Image.Image:
                r, c = pos[name]
                frame = Image.new("RGBA", (gw, gh))
                frame.alpha_composite(rimg.crop((c * 48, r * 48, (c + 1) * 48, (r + 1) * 48)),
                                      ((gw - 48) // 2, any_meta["bottom_row"] + 1 - 48))
                return frame
            closed = prop_frame("chest_closed")
            opened = prop_frame("chest_open") if "chest_open" in pos else closed
            row = Image.new("RGBA", (3 * gw, gh))
            for i, frame in enumerate((closed, opened, closed)):
                row.alpha_composite(frame, (i * gw, 0))
            chars["chest"] = {d: (any_meta, row) for d in ("down", "up", "left", "right")}
    return chars


MAX_TEX_SIDE = 8192    # WebGL MAX_TEXTURE_SIZE of headless Chromium (SwiftShader) and many integrated GPUs (Apple GPUs
                       # allow 16384); a bigger texture fails to upload and its sprites draw as black boxes
FIELD_PAGE_PX = 4096   # a field atlas page, either side (the battle atlas's MAX_PAGE_PX: WebGL1's limit)


def field_aliases(have: set[str], path: Path | None = None) -> dict[str, str]:
    """Pass CB (docs/CLASS_BARBARIAN_PLAN.md 6): the temporary field aliases of gen/field_alias.yaml {alias: target};
    refused when the alias has its own approved field sheet or the target has none."""
    import yaml
    p = path or HERE / "gen" / "field_alias.yaml"
    aliases = (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}
    for alias, target in aliases.items():
        if alias in have:
            raise SystemExit(f"field_ai: {alias} has its own field sheet; drop its alias in {p.name}")
        if target not in have:
            raise SystemExit(f"field_ai: alias {alias} -> {target}, but {target} has no field sheet")
    return dict(sorted(aliases.items()))


def build_field_ai() -> None:
    """Approved AI field sheets -> characters-ai.png/.json: rows down, up, left, right; 7 columns per direction
    (stand, then the walk cycle contact/down/pass for each foot, puppet.walk_row). Right is baked as a mirror of
    left. A direction that is not approved yet falls back to another approved direction ("fallbacks")."""
    from gen import puppet as PU
    out = ASSETS / "sprites"
    chars = field_rows()
    if not chars:
        print("field_ai: no approved field sheets")
        return
    first = next(iter(next(iter(chars.values())).values()))[0]
    gw, gh = first["grid"]
    ncol = len(PU.WALK_COLS)
    blocks = list(chars.items())
    # 2026-12-02: the atlas grew 4 blocks wide to 2688 x 24576 (past WebGL's MAX_TEXTURE_SIZE of 16384 on Apple GPUs:
    # every field sprite drew as a black box). 2026-12-25: near square it reached 8736 x 8448, past the 8192 of
    # headless Chromium (SwiftShader) and of many integrated GPUs: the same black boxes in every factory capture.
    # The blocks are now laid on pages of at most FIELD_PAGE_PX a side (characters-ai.png, characters-ai-1.png, ...);
    # the runtime reads each sheet's page and origin from the json.
    bw, bh = gw * ncol, gh * 4
    per_row, per_col = FIELD_PAGE_PX // (bw * AI_SCALE), FIELD_PAGE_PX // (bh * AI_SCALE)
    per_page = per_row * per_col
    pages = []
    for p in range((len(blocks) + per_page - 1) // per_page):
        n = min(per_page, len(blocks) - p * per_page)
        pages.append(Image.new("RGBA", (bw * min(n, per_row), bh * ((n + per_row - 1) // per_row)), (0, 0, 0, 0)))
    sheets, fallbacks = {}, {}
    for n, (cid, dirs) in enumerate(blocks):
        page, k = divmod(n, per_page)
        bx, by = (k % per_row) * bw, (k // per_row) * bh
        cfg = PU.load_cfg(cid)
        if any(m.get("walk") == "hop" for m, _ in dirs.values()):   # pass PT: the broom hops (no leg cut-outs)
            cfg = {"field": {k: {"skip": True} for k in ("down", "up", "side")}}
        rows = {}
        for d in FIELD_DIRS:
            if d in dirs:
                row = dirs[d][1]
            else:
                src = next(x for x in ("left", "down", "up") if x in dirs)
                row = dirs[src][1]
                fallbacks.setdefault(cid, []).append(f"{d}<-{src}")
            three = [row.crop((i * gw, 0, (i + 1) * gw, gh)) for i in range(3)]
            seven = PU.walk_row("side" if d == "left" else d, three, cfg, first["bottom_row"]) if cid != "chest" else \
                [three[0], three[1]] + [three[0]] * (ncol - 2)          # column 1: the opened chest
            rows[d] = Image.new("RGBA", (gw * ncol, gh))
            for i, f in enumerate(seven):
                rows[d].paste(f, (i * gw, 0))
        rows["right"] = mirror_strip(rows["left"], gw)
        if "left" not in dirs:
            fallbacks.setdefault(cid, []).append("right<-mirror(fallback)")
        for r, d in enumerate(["down", "up", "left", "right"]):
            pages[page].paste(rows[d], (bx, by + r * gh))
        sheets[cid] = {"x": bx, "y": by, **({"page": page} if page else {})}
        if any(m.get("idle") == "flap" for m, _ in dirs.values()):   # 2026-12-03: the bats flap while standing
            sheets[cid]["idle"] = "flap"
    aliases = field_aliases(set(sheets))
    for alias, target in aliases.items():              # pass CB: a class without its own field sheet yet
        sheets[alias] = dict(sheets[target])
    for stale in out.glob("characters-ai-*.png"):
        stale.unlink()
    page_meta = []
    for p, atlas in enumerate(pages):
        big = scaled(atlas, AI_SCALE)
        name = f"characters-ai-{p}.png" if p else "characters-ai.png"
        big.save(out / name)
        page_meta.append({"file": name, "w": big.size[0], "h": big.size[1]})
    (out / "characters-ai.json").write_text(json.dumps({
        "cell": [gw, gh], "cols": ncol, "rows": 4, "fieldScale": AI_SCALE, "footRow": first["bottom_row"],
        "columns": PU.WALK_COLS, "walkSequence": PU.WALK_SEQUENCE, "walkPhases": PU.WALK_PHASES,
        "rowNames": ["down", "up", "left", "right"], "pages": page_meta, "sheets": sheets, "fallbacks": fallbacks,
        **({"aliases": aliases} if aliases else {}),
    }, indent=2) + "\n")
    print(f"field_ai: {list(sheets)}; fallbacks {fallbacks}")


def build_monsters_ai() -> None:
    """Approved AI monster keyframes (approved/<id>/monster_<size>.png: idle | attack | hurt, or per-pose boss_*.png),
    the generated in-betweens (gen/monster_anim.py, docs/ENEMY_ANIM_PLAN.md) and palette-swap variants from
    gen/monsters.yaml -> a native-size atlas assets/sprites/monsters-ai.png/.json (gen/monster_atlas.py)."""
    from gen import monster_atlas
    monster_atlas.build(ASSETS / "sprites")


def build_colossus(out: Path | None = None) -> None:
    """Chaos colossus forms (docs/CHAOS_FORMS_PLAN.md 18.5): approved/chaos_forms/<form>/*.png + gen/colossus/<form>.yaml
    -> assets/sprites/colossus/ + colossus.json (gen/colossus_build.py). No approved master: writes and prints nothing."""
    from gen import colossus_build
    try:
        colossus_build.build(out)
    except ValueError as e:
        raise SystemExit(f"colossus error: {e}")


def build_optional(module_name: str) -> None:
    mod = __import__(module_name)
    mod.build(ASSETS)
    print(f"{module_name}: built")


def build_maps() -> None:
    """Compile assets-src/maps/*.yaml into baked 2x maps (assets/maps/ai/); docs/ART_TILES_PLAN.md."""
    sys.path.insert(0, str(HERE / "tools"))
    import build_map
    try:
        build_map.build()
    except build_map.MapError as e:
        raise SystemExit(f"map error: {e}")


STAGES = {
    "terrain": build_terrain,
    "characters": build_characters,
    "battle_ai": build_battle_ai,
    "field_ai": build_field_ai,
    "monsters_ai": build_monsters_ai,
    "maps": build_maps,
    "audio": lambda: build_optional("audio"),
    "fx": lambda: __import__("importlib").import_module("fx.build_fx").build(ASSETS),  # battle-fx atlas (assets-src/fx)
    "colossus": build_colossus,
    "weapons_ai": lambda: [print(f"weapons_ai: {x}") for x in __import__("gen.weapon_cut", fromlist=["build"]).build(ASSETS / "sprites")],  # pass HW
    "item_portraits": lambda: [print(f"item_portraits: {x}") for x in __import__("gen.item_portrait", fromlist=["build"]).build(ASSETS / "sprites")],  # pass IA: the item cards' pictures
    "vehicles": lambda: __import__("vehicles").build(ASSETS),  # code-drawn ship / airship / canoe (pass W, W1-A)
}


def main() -> None:
    PREVIEW.mkdir(exist_ok=True)
    args = sys.argv[1:]
    out = None
    if "--out" in args:                    # colossus only: a scratch dir for the determinism check (R26)
        i = args.index("--out")
        if i + 1 >= len(args) or args[:i] + args[i + 2:] != ["colossus"]:
            raise SystemExit("--out DIR is only for the colossus stage: build_assets.py colossus --out DIR")
        out, args = Path(args[i + 1]).resolve(), ["colossus"]
    wanted = args or list(STAGES)
    unknown = [w for w in wanted if w not in STAGES]
    if unknown:
        raise SystemExit(f"unknown stage(s) {unknown}; choose from {list(STAGES)}")
    for name in wanted:
        STAGES[name](out) if name == "colossus" else STAGES[name]()


if __name__ == "__main__":
    main()
