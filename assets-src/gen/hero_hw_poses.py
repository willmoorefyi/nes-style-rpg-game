"""Pass HW: flat review sheets in the user's review format (AGENTS.md "Sprite review files", 2026-12-12).

  python3 -I assets-src/gen/hero_hw_poses.py <class> [<class> ...] [--out DIR] [--weapon ID] [--before-after]
                                             [--name SUFFIX] [--moves] [--offhand ID]

Writes DIR/<class>.png (DIR: `$TF_WIP_DIR/review/hw/poses` unless given): every drawn key of the class's `<class>@hw`
sheet (approved/<cls>/hw/battle.json `poses`) at once, each tile labelled with its key name, 4x nearest-neighbour on
magenta, composed the runtime way (hero_hw_hold_atlas.HoldAtlas) with weapon ID held (default: each key's sequence
weapon; a move's key: the first item of the move's families, in the state of its step) and the idle hold applied
(hero_hw_hold, D-HW34). `--before-after` writes DIR/idle_before_after.png instead: each class's `ready` with the
weapon, the old hold over the idle hold, and the ground line (the soles' bottom edge) in cyan.
`--name SUFFIX` writes DIR/<class>_<SUFFIX>.png (one page a weapon). `--moves` (pass RA, docs/REMIX_ATTACK_PLAN.md 6;
RA-I-118) also writes each attack move of the sheet as the game plays it: DIR/<class>_attack_mv_<id>[_SUFFIX].gif,
_slow.gif and _frames.png, from the move's `sequence` in weapon-motion.yaml: its own frame times, each step's weapon
state (hidden, the drawn string, a whip's named frame, a flail's taut strike) and its projectile (hero_hw_moves.py,
hero_hw_moves_draw.py). `--offhand ID` (pass RA3, a dual class): weapon ID is drawn in the off hand too, at each
frame's `off` grip (hero atlas, written by gen/hero_hw_dual.py), on that grip's layer, under its fist patch (the
off-over band, hero_hw_review.Atlas._off_over) on a `front` grip.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))
from gen import hero_hw_hold as HD                                   # noqa: E402
from gen.hero_hw_hold_atlas import HoldAtlas                         # noqa: E402,F401
from gen import hero_hw_moves as M                                   # noqa: E402
from gen import hero_hw_moves_draw as MD                             # noqa: E402
from gen import hero_hw_review as R                                  # noqa: E402
from gen.hero_hw_review import BG, CELL, PAD, S, Atlas, label, weapon_for   # noqa: E402

COLS = 8
GROUND = (0, 255, 255, 255)


def weapon_of(name: str, forced: str | None) -> str | None:
    return forced or weapon_for(name)


def held_on(at: Atlas, cls: str, name: str, forced: str | None) -> tuple[str | None, dict | None]:
    """(weapon, state) a tile of frame `name` is drawn with. A key of one of the class's moves: the forced weapon,
    else the first item of the move's families, in the state of the step that shows the key (RA-I-118)."""
    f = M.move_of(M.motion(), cls, name)
    if not f:
        return weapon_of(name, forced), None
    _mid, move, kind, n = f
    wid = forced or M.default_weapon(move, getattr(at, "families", {}), at.w["weapons"], weapon_for(name))
    return wid, M.key_style(move, n) if kind == "k" else None


def poses_sheet(at: Atlas, cls: str, out: Path, forced: str | None, suffix: str = "") -> Path:
    """Every drawn key on one page, in one window round every tile's body and weapon (4 px margin, label room)."""
    names = json.loads((ROOT / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["poses"]
    ims = []
    for n in names:
        wid, style = held_on(at, cls, n, forced)
        ims.append((MD.frame(at, cls, n, wid, style)[0], n + M.state_text(style)))
    x0, y0, x1, y1 = PAD, PAD, PAD + CELL, PAD + CELL
    for im, _n in ims:
        b = MD.drawn_box(im)          # what was drawn (a chain's links and head too), not the layers' boxes
        if b:
            x0, y0, x1, y1 = min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])
    full = CELL + 2 * PAD
    cx0, cy0, cx1, cy1 = max(0, x0 - 4), max(0, y0 - 9), min(full, x1 + 4), min(full, y1 + 4)
    tiles = [label(im.crop((cx0 * S, cy0 * S, cx1 * S, cy1 * S)), n) for im, n in ims]
    tw, th = tiles[0].size
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (min(COLS, len(tiles)) * (tw + 4), rows * (th + 4)), BG)
    for k, t in enumerate(tiles):
        sheet.paste(t, (k % COLS * (tw + 4), k // COLS * (th + 4)))
    p = out / f"{cls}{suffix}.png"
    sheet.save(p)
    return p


def moves(at: Atlas, cls: str, out: Path, forced: str | None, suffix: str = "") -> list[Path]:
    """Pass RA: every attack move of the sheet as the game plays it (hero_hw_moves: the move's own steps, frame
    times and weapon states, its projectile), with the forced weapon, else the first item of the move's families."""
    row = M.class_moves(M.motion(), cls) or {"moves": {}}
    done = []
    seqs = R.sequences(at.entry(cls)["poses"])
    for mid in R.move_ids(at.entry(cls)["poses"]):
        if mid not in row["moves"]:      # keys the class no longer plays: the plain weapon at the review's key times
            print(f"{cls}: the sheet draws mv_{mid} but weapon-motion.yaml has no such move: fixed key times", file=sys.stderr)
            R.write(at, cls, f"attack_mv_{mid}{suffix}", seqs[f"attack_mv_{mid}"][0], forced or R.HELD, out)
            done.append(out / f"{cls}_attack_mv_{mid}{suffix}.gif")
            continue
        wid = forced or M.default_weapon(row["moves"][mid], getattr(at, "families", {}), at.w["weapons"], R.HELD)
        done.append(MD.write(at, cls, mid, wid, out, suffix))
    return done


def before_after(classes: list[str], out: Path, forced: str | None) -> Path:
    old, new = HoldAtlas(hold=False), HoldAtlas()
    tiles = []
    for at in (old, new):
        row = []
        for cls in classes:
            im = at.frame(cls, "ready", weapon_of("ready", forced))[0]
            d = ImageDraw.Draw(im)
            gy = (PAD + HD.foot_row(at.a, at.entry(cls)) + 1) * S   # the soles' bottom edge (footRowOf's page rule)
            d.line([(0, gy), (im.width, gy)], fill=GROUND, width=2)
            row.append(label(im.crop((PAD // 2 * S, PAD // 4 * S, (CELL + PAD * 3 // 2) * S, (CELL + PAD * 3 // 2) * S)),
                             f"{cls} {'after' if at is new else 'before'}"))
        tiles.append(row)
    tw, th = tiles[0][0].size
    sheet = Image.new("RGBA", (len(classes) * (tw + 4), 2 * (th + 4)), BG)
    for r, row in enumerate(tiles):
        for k, t in enumerate(row):
            sheet.paste(t, (k * (tw + 4), r * (th + 4)))
    p = out / "idle_before_after.png"
    sheet.save(p)
    return p


def main(argv: list[str]) -> int:
    if not argv or "--help" in argv:
        print(__doc__)
        return 2
    from gen.wip import wip_dir
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else wip_dir("review", "hw", "poses")
    out.mkdir(parents=True, exist_ok=True)
    forced = argv[argv.index("--weapon") + 1] if "--weapon" in argv else None
    suffix = "_" + argv[argv.index("--name") + 1] if "--name" in argv else ""
    classes = [a for i, a in enumerate(argv)
               if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--out", "--weapon", "--name", "--offhand"))]
    if "--before-after" in argv:
        print(before_after(classes, out, forced))
        return 0
    at = HoldAtlas()
    if "--offhand" in argv:      # pass RA3: a dual class's second weapon, at each frame's `off` grip
        at.offhand = argv[argv.index("--offhand") + 1]
    for cls in classes:
        if f"{cls}@hw" not in at.a["sheets"]:
            print(f"{cls}: no `{cls}@hw` sheet in the battle atlas", file=sys.stderr)
            return 1
        print(poses_sheet(at, cls, out, forced, suffix))
        if "--moves" in argv:
            for p in moves(at, cls, out, forced, suffix):
                print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
