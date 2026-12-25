"""Pass HW (docs/HERO_WEAPON_PLAN.md 2.5): the weapon overlay sprites, cut from the user's ChatGPT shape sheets.

  python3 -I assets-src/gen/weapon_cut.py record <sheet> <render.png> <layout.json>   # track a shape sheet
  python3 -I assets-src/gen/weapon_cut.py review <dir>        # every weapon at its 32 angles, x4, for review
  python3 -I assets-src/gen/weapon_cut.py check               # the atlas rebuilds byte for byte
  (the build: `build_assets.py weapons_ai` calls build())

A shape sheet draws each weapon horizontal, blade left, at the hero's native scale (the guide at
`guide_px_per_art_px` render px per art px) with a 2 x 2 cyan dot on the grip. Each shape is keyed on magenta, its dot
in-painted with the handle round it, brought to native px (majority colour per native px over one palette per shape),
then recoloured per weapon (gen/weapons.yaml: `ramp`) and turned with RotSprite (rig_rotsprite: Scale2x x3, nearest
rotate, 8 x 8 mode) about the grip to 32 angles (angle i: the blade points i x 11.25 deg, 0 = left, 90 = up). A stone
copy maps every colour by luma onto STONE. Packed by shelves at native scale into assets/sprites/weapons-ai.{png,json}.
15-bit colours, binary alpha, no hash order anywhere.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import yaml
from PIL import Image

from gen import weapon_envelope as WE
from gen import weapon_lengthen as WL

HERE = Path(__file__).resolve().parent
SHAPES = HERE / "weapon_shapes.yaml"
WEAPONS = HERE / "weapons.yaml"
ANGLES = 32
PAGE_W = 2048
SHAPE_COLORS = 10
# The user's ruling (2026-12-10): swords stay at the drawn size; hammers and axes are drawn 1.5x (cut from the render at
# 1.5x the native px, not resampled) until every weapon has its own sprite. A shape row's `scale` overrides.
HEAVY = ("axe", "hammer")
HEAVY_SCALE = 1.5


def shape_scale(name: str, row: dict | None = None) -> float:
    if row and "scale" in row:
        return float(row["scale"])
    return HEAVY_SCALE if name.endswith(HEAVY) else 1.0
NAMES = {"KNIFE": "knife", "SHORT SWORD": "short_sword", "LONG SWORD": "long_sword", "GREAT SWORD": "great_sword",
         "AXE": "axe", "HAMMER": "hammer", "STAFF": "staff", "CLAW": "claw", "DAGGER": "dagger", "RAPIER": "rapier",
         "CURVED SWORD": "curved_sword", "KATANA": "katana", "GREAT AXE": "great_axe", "ROD": "rod",
         "EXCALIBUR": "excalibur", "MASAMUNE": "masamune", "DEFENDER": "defender", "SUN BLADE": "sun_blade",
         "THOR HAMMER": "thor_hammer", "LIGHT AXE": "light_axe",
         "IRON SWORD": "iron_sword", "MYTHRIL SWORD": "mythril_sword", "CORAL SWORD": "coral_sword",   # D-HW46 (w5)
         "FLAME SWORD": "flame_sword", "ICE BRAND": "ice_brand", "WERE SWORD": "were_sword",
         "DRAGON SWORD": "dragon_sword", "RUNE SWORD": "rune_sword", "VORPAL SWORD": "vorpal_sword",   # w6
         "BANE SWORD": "bane_sword", "FALCHION": "falchion", "SCIMITAR": "scimitar",
         "IRON STAFF": "iron_staff", "POWER STAFF": "power_staff", "WIZARD STAFF": "wizard_staff",   # w7
         "HEAL STAFF": "heal_staff", "MAGE STAFF": "mage_staff",
         "MYTHRIL KNIFE": "mythril_knife", "RUNE KNIFE": "rune_knife", "DRAGON CLAW": "dragon_claw",   # w8
         "SILVER AXE": "silver_axe", "MYTHRIL HAMMER": "mythril_hammer",
         "NUNCHAKU REST": "nunchaku_rest", "NUNCHAKU WIND": "nunchaku_wind", "NUNCHAKU WHIRL A": "nunchaku_whirl_a",
         "NUNCHAKU WHIRL B": "nunchaku_whirl_b", "NUNCHAKU SNAP": "nunchaku_snap",
         "JAVELIN": "javelin", "PILUM": "pilum", "MYTHRIL SPEAR": "mythril_spear", "TRIDENT": "trident",   # pass RG (w9)
         "GUNGNIR": "gungnir",
         "THROWING RING": "throwing_ring", "STEEL CHAKRAM": "steel_chakram", "MYTHRIL CHAKRAM": "mythril_chakram",   # w10
         "MOONRING": "moonring", "RISING SUN": "rising_sun"}


# Pass RW (docs/REMIX_GEAR_PLAN.md 14): a second shape of a weapon is labelled with its name and one of these words
# (SHORT BOW DRAWN -> short_bow_drawn): a bow at full draw, a whip's named frames, a chain weapon's head.
LABEL_SUFFIXES = ("DRAWN", "REST", "WIND", "SNAP", "HEAD")


def _remix_names() -> dict[str, str]:
    """Pass RG: the sheet label of every Remix piece (its name in capitals, no apostrophe) -> its id; pass RW: the
    off-hand pieces a move shows as a weapon too, and each label with a suffix of LABEL_SUFFIXES."""
    from gen.items_family import REMIX
    if not REMIX.exists():
        return {}
    out = {}
    for i in yaml.safe_load(REMIX.read_text()):
        if i.get("type") == "weapon" or i.get("slot") == "shield":
            label = i["name"].upper().replace("'", "")
            out[label] = i["id"]
            out.update({f"{label} {x}": f"{i['id']}_{x.lower()}" for x in LABEL_SUFFIXES})
    return out


NAMES.update({k: v for k, v in _remix_names().items() if k not in NAMES})
# plan 2.5: the nunchaku's five drawn frames are placed at the grip by name (`named` in the atlas), never rotated.
# D-HW45: they play on the flail keys only. Every other frame draws two separate sticks and a chain (gen/
# hero_hw_nunchaku.py, src/scenes/battle/weapon/twoStick.ts): the 32 angle slots hold ONE stick turned about the fist
# and the entry's `twoStick` the chain link. `rest` (the two sticks side by side) stays in `named`, shown by nothing.
NUNCHAKU = ["rest", "wind", "whirl_a", "whirl_b", "snap"]
# D-HW45: the single stick is the hanging stick of the `wind` frame (rows, cols of the cut frame, the w3 render), its
# ends closed with the outline colour, laid level with its chain end (the metal cap) left. STICK_GRIP: the fist's
# point on it; STICK_REACH: native px from that point to the chain end, along the stick; STICK_LENGTH: the stick's
# whole length, chain end to butt.
STICK_FROM, STICK_ROWS, STICK_COLS = "wind", (15, 29), (1, 4)
STICK_GRIP = (12.0, 2.0)
STICK_REACH = 11.5
STICK_LENGTH = 16.0
LINK_AT = (13, 4)          # a chain px of the `wind` frame: the link's colour
# P2 review (D-HW31): the w3 render drew the wind and whirl frames' grip circle at the held stick's chain end; the
# fist holds the stick's free end, so those grips move there (frame px of the cut frames, the w3 render of 2026-12-11)
NUNCHAKU_GRIP = {"wind": (15.5, 1.5), "whirl_a": (2.0, 1.5), "whirl_b": (22.0, 1.5)}


def named_frame(name: str, tick: int = 0) -> str:
    """The nunchaku frame hero frame `name` shows (the twin of gripPlacement.ts namedFrame; whirl every 3 frames)."""
    if name == "flail_wind":       # flail_b1 leaves READY: it shows `rest` (P2 review)
        return "wind"
    if name == "flail_whirl":
        return "whirl_b" if (tick // 3) % 2 else "whirl_a"
    if name in ("flail_snap", "flail_b2", "flail_b3"):
        return "snap"
    return "rest"


def atlas_frame(entry: dict, g: dict, name: str = "") -> list:
    """A weapon atlas entry's frame for grip `g` at hero frame `name`: its named frame, else its angle's."""
    if "named" in entry:
        return entry["named"][named_frame(name)]
    return entry["frames"][g["a"]]


def q15(c) -> tuple[int, int, int]:
    return tuple(int(round(v / 255 * 31)) * 255 // 31 for v in c)


def _ramp(*cols) -> list[tuple[int, int, int]]:
    return [q15(c) for c in cols]


# metal ramps, dark -> light (15-bit)
RAMPS = {
    "steel": _ramp((70, 78, 96), (128, 138, 156), (184, 192, 206), (236, 240, 248)),
    "iron": _ramp((60, 60, 66), (104, 104, 112), (150, 150, 158), (200, 200, 206)),
    "mythril": _ramp((40, 90, 120), (80, 150, 180), (140, 206, 222), (214, 246, 250)),
    "silver": _ramp((96, 104, 120), (160, 168, 184), (214, 220, 230), (255, 255, 255)),
    "gold": _ramp((120, 80, 16), (190, 140, 32), (238, 200, 72), (255, 244, 160)),
    "white": _ramp((150, 150, 170), (200, 200, 216), (232, 232, 240), (255, 255, 255)),
    "crimson": _ramp((96, 16, 32), (160, 32, 48), (214, 72, 80), (248, 150, 150)),
    "rune": _ramp((56, 32, 104), (104, 64, 176), (160, 120, 232), (216, 200, 255)),
    "coral": _ramp((136, 48, 56), (208, 96, 96), (248, 152, 136), (255, 216, 200)),
    "flame": _ramp((144, 32, 8), (224, 88, 16), (255, 160, 32), (255, 232, 120)),
    "ice": _ramp((48, 104, 168), (104, 168, 224), (176, 224, 248), (240, 255, 255)),
    "jade": _ramp((24, 88, 56), (48, 144, 88), (104, 200, 128), (192, 240, 192)),
    "dark": _ramp((32, 24, 48), (64, 56, 96), (112, 104, 152), (176, 168, 208)),
    "poison": _ramp((48, 72, 24), (88, 128, 40), (144, 184, 64), (208, 232, 128)),
}
STONE = _ramp((56, 56, 56), (96, 96, 96), (136, 136, 136), (176, 176, 176), (216, 216, 216))


def _load(p: Path) -> dict:
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def record(sheet: str, render: Path, layout: Path) -> Path:
    dest = HERE / "user_art" / "weapons" / f"{sheet}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(render, dest)
    lay = json.loads(layout.read_text())
    d = _load(SHAPES)
    d.setdefault("sheets", {})[sheet] = {"file": str(dest.relative_to(HERE)),
                                         "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
                                         "tool": "ChatGPT (user Drive pipeline)", "layout": lay}
    shapes = d.setdefault("shapes", {})
    for name, _ in lay["items"]:
        box = name[len("NUNCHAKU "):] if name.startswith("NUNCHAKU ") and name[9:] in lay["boxes"] else name
        shapes[NAMES[name]] = {**shapes.get(NAMES[name], {}), "sheet": sheet, "box": box}   # a row's `scale` stays
    SHAPES.write_text("# Pass HW weapon shape sheets (weapon_cut.py record). Generated; edit only `shapes` rows.\n"
                      + yaml.safe_dump(d, sort_keys=True, width=120))
    return dest


def _render(s: dict) -> np.ndarray:
    from gen import monster_sheet_cut as C
    data = (HERE / s["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != s["sha256"]:
        raise SystemExit(f"{s['file']}: sha256 does not match weapon_shapes.yaml")
    return C.render_rgb(Image.open(HERE / s["file"]))


def cut_shape(rgb: np.ndarray, box, k: float, name: str, dot=None, halo: int = 0, grow: int = 0, rows: bool = False) -> tuple[np.ndarray, tuple[float, float]]:
    """(native RGBA of the shape, grip point in it) from its box of the sheet render. `dot` (a shape row's `dot`, sheet
    px; pass RG): the grip point of a drawing whose render carries no cyan dot (the strung bows, sheet w12b). `halo` (a
    shape row's `dot_halo`, sheet px; sheet w14b, RA-I-228): the dot's blurred rim on a resized render, in-painted
    with the dot (the grip point stays the centre of the pure dot). `grow` (`dot_grow`, RA-I-226): see below. `rows` (`dot_rows`, sheet
    w30b): a dot as tall as a thin shaft's wood has only the outline above and below it, so the median of its surround
    is black; each dot px takes the colour of its own row instead, from just left and right of the dot."""
    from gen import hero_grip as G
    from gen import monster_sheet_cut as C
    from gen import pixelize as PX
    x0, y0, x1, y1 = (int(v) for v in box)
    sub = rgb[y0:y1, x0:x1].copy()
    fg = C.figure_mask(sub)
    cy, _ = G.marker_masks(sub)
    if not cy.any() and dot is None:
        raise SystemExit(f"weapon_cut: {name}: no cyan grip dot")
    ys, xs = np.nonzero(cy)
    dot = (float(xs.mean()), float(ys.mean())) if cy.any() else (float(dot[0]) - x0, float(dot[1]) - y0)
    for _ in range(int(halo)):
        cy = cy | (G._ring(cy) & fg)
    for _ in range(int(grow)):                   # RA-I-226 (sheet w28b): `dot_grow`, the same rim without the fg mask,
        cy = cy | G._ring(cy)                    # as the three tomes were cut for their sign-off (their frames stay px-identical)
    ring = G._ring(cy) & fg & ~cy
    for _ in range(2):
        ring = G._ring(ring | cy) & fg & ~cy
    fill = np.median(sub[ring], 0).astype(np.uint8) if ring.any() else np.array([90, 60, 40], np.uint8)
    if rows:
        fill = _row_fill(sub, cy, fg, fill)
    sub[cy] = fill
    fg = fg | cy
    pieces = G._pieces(fg, 24)
    if not pieces:
        raise SystemExit(f"weapon_cut: {name}: no figure")
    fg = max(pieces, key=lambda m: int(m.sum()))
    pal = PX.sheet_palette([sub[fg]], SHAPE_COLORS, 0)
    nat = C.native(sub, fg, k, pal)
    bx0, _, _, by1 = C.bbox(fg)
    nh = nat.shape[0] - 2
    top = by1 + 1 - nh * k
    return nat, ((dot[0] - bx0) / k + 1, (dot[1] - top) / k + 1)


def _row_fill(sub: np.ndarray, cy: np.ndarray, fg: np.ndarray, fallback: np.ndarray) -> np.ndarray:
    """`dot_rows`: per dot px, the median of the figure px of its row within 6 px left and right of the dot."""
    out = np.empty((int(cy.sum()), 3), np.uint8)
    ys, xs = np.nonzero(cy)
    for y in np.unique(ys):
        x0, x1 = int(xs[ys == y].min()), int(xs[ys == y].max())
        side = np.r_[np.arange(max(0, x0 - 6), x0), np.arange(x1 + 1, min(sub.shape[1], x1 + 7))]
        side = side[fg[y, side] & ~cy[y, side]]
        out[ys == y] = np.median(sub[y, side], 0).astype(np.uint8) if side.size else fallback
    return out


def _hsv_sat(c: np.ndarray) -> np.ndarray:
    mx, mn = c.max(-1).astype(np.float64), c.min(-1).astype(np.float64)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)


def recolour(a: np.ndarray, ramp: list | None) -> np.ndarray:
    """The shape's metal colours (saturation < 0.3, not its darkest) moved by luma rank onto `ramp`."""
    if not ramp:
        return a
    out = a.copy()
    op = a[..., 3] > 0
    cols = np.unique(a[op][:, :3], axis=0)
    luma = cols @ np.array([0.3, 0.59, 0.11])
    dark = cols[int(luma.argmin())]
    metal = [c for c in cols if _hsv_sat(c[None])[0] < 0.3 and not (c == dark).all()]
    if not metal:
        return a
    metal.sort(key=lambda c: float(c @ np.array([0.3, 0.59, 0.11])))
    for i, c in enumerate(metal):
        j = min(len(ramp) - 1, int(i * len(ramp) / len(metal)))
        m = op & (a[..., :3] == c).all(-1)
        out[m, :3] = ramp[j]
    return out


def recolour_all(a: np.ndarray, ramp: list) -> np.ndarray:
    """D-HW45 (`metal: true`, the iron nunchaku): every colour but the darkest moved by luma rank onto `ramp`."""
    out = a.copy()
    op = a[..., 3] > 0
    cols = sorted((tuple(int(v) for v in c) for c in np.unique(a[op][:, :3], axis=0)),
                  key=lambda c: (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11, c))
    for i, c in enumerate(cols[1:]):
        m = op & (a[..., :3] == c).all(-1)
        out[m, :3] = ramp[min(len(ramp) - 1, int(i * len(ramp) / max(1, len(cols) - 1)))]
    return out


def stick_parts(wind: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """D-HW45: (the single stick, level, chain end left; one chain link, 3 x 3) cut from the `wind` frame."""
    (r0, r1), (c0, c1) = STICK_ROWS, STICK_COLS
    op = wind[..., 3] > 0
    cols = wind[op][:, :3].astype(np.float64)
    dark = wind[op][int((cols @ np.array([0.3, 0.59, 0.11])).argmin())]
    body = wind[r0:r1 + 1, c0:c1 + 1]
    if not (body[..., 3] > 0).all():
        raise SystemExit("weapon_cut: the nunchaku stick's rows of the wind frame are not solid (STICK_ROWS / _COLS)")
    cap = np.zeros((1, c1 - c0 + 1, 4), np.uint8)
    cap[0, 1:-1] = dark
    stick = np.rot90(np.concatenate([cap, body, cap]), 1).copy()
    link = np.zeros((3, 3, 4), np.uint8)
    link[1, :] = link[:, 1] = dark
    link[1, 1] = wind[LINK_AT[0], LINK_AT[1]]
    if link[1, 1, 3] == 0 or (link[1, 1] == dark).all():
        raise SystemExit("weapon_cut: LINK_AT is not a chain px of the wind frame")
    return stick, link


def stone(a: np.ndarray) -> np.ndarray:
    out = a.copy()
    op = a[..., 3] > 0
    luma = a[..., :3].astype(np.float64) @ np.array([0.3, 0.59, 0.11])
    idx = np.clip((luma / 256 * len(STONE)).astype(int), 0, len(STONE) - 1)
    out[op, :3] = np.array(STONE, np.uint8)[idx[op]]
    return out


def turn(a: np.ndarray, grip: tuple[float, float], deg: float) -> tuple[np.ndarray, tuple[float, float]]:
    """`a` (blade left) turned so the blade points `deg` (90 up), about the grip: (cropped RGBA, grip in it)."""
    from gen import rig_rotsprite as RS
    m = a[..., 3] > 0
    ys, xs = np.nonzero(m)
    r = int(math.ceil(math.sqrt(((xs - grip[0]) ** 2 + (ys - grip[1]) ** 2).max()))) + 2
    size = (2 * r + 1, 2 * r + 1)
    out, om = RS.rotsprite(a, m, grip, (r, r), math.radians(deg), size)
    out[~om] = 0
    if not om.any():
        return np.zeros((1, 1, 4), np.uint8), (0.0, 0.0)
    ys, xs = np.nonzero(om)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    return out[y0:y1 + 1, x0:x1 + 1].copy(), (round(float(r - x0), 2), round(float(r - y0), 2))


def shapes() -> dict[str, tuple[np.ndarray, tuple[float, float]]]:
    d = _load(SHAPES)
    renders = {s: _render(v) for s, v in sorted((d.get("sheets") or {}).items())}
    out = {}
    for name, row in sorted((d.get("shapes") or {}).items()):
        sh = d["sheets"][row["sheet"]]
        rgb = renders[row["sheet"]]
        lay = sh["layout"]
        rs = rgb.shape[1] / lay["canvas"][0]
        x0, y0, x1, y1 = lay["boxes"][row["box"]]
        box = (x0 * rs, y0 * rs, x1 * rs, y1 * rs)
        out[name] = cut_shape(rgb, box, float(lay["guide_px_per_art_px"]) * rs / shape_scale(name, row), name, (row or {}).get("dot"),
                              int((row or {}).get("dot_halo", 0)), int((row or {}).get("dot_grow", 0)),
                              bool((row or {}).get("dot_rows")))
        if row.get("grip_dx"):                   # D-HW46: the drawn grip dot sits too far up the handle: the fist's
            out[name] = (out[name][0], (out[name][1][0] + float(row["grip_dx"]), out[name][1][1]))   # point moves (native px, + = to the butt)
    return out


def chain_parts(img: np.ndarray, grip: tuple[float, float], c: dict):
    """A `chain:` row's pieces of the level shape `img`: (handle, its grip, head with its chain end left, the chain's
    px for the link's colours, the handle column the chain leaves at). A flail lies in a line: head, chain, handle,
    split at fixed columns, the chain leaving the handle's far end. With `under: {from: [col, row], top, end}` (the
    kusarigama, factory bead tf-cmc) the chain loops back under the handle to the weight: the px at col >= `col` and
    row >= `row` are chain and weight, not handle; the head is its columns from row `top` down; the chain leaves
    the handle at column `end`, behind the fist (the butt: a negative reach)."""
    (h0, h1), (c0, c1) = c["handle"], c["head"]
    u = c.get("under")
    if not u:
        return img[:, h0:h1].copy(), (grip[0] - h0, grip[1]), img[:, c0:c1][:, ::-1].copy(), img[:, c1:h0], 1.0
    (col, row), top = u["from"], int(u.get("top", u["from"][1]))
    if not (h0 <= col < h1 and col <= c0 < c1 <= img.shape[1] and row <= top < img.shape[0] and h0 <= u["end"] < h1):
        raise SystemExit(f"weapon_cut: chain under {u}: outside the shape or the handle")
    handle = img[:, h0:h1].copy()
    handle[row:, col - h0:] = 0
    head = img[top:, c0:c1][:, ::-1]
    ys, xs = np.nonzero(head[..., 3])
    if not len(ys) or not handle[..., 3].any():
        raise SystemExit(f"weapon_cut: chain under {u}: an empty head or handle")
    head = head[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    return handle, (grip[0] - h0, grip[1]), head, img[row:, c1:], float(u["end"] - h0) + 0.5


def build_frames() -> tuple[dict, list[str]]:
    """{weapon id: {shape, standIn, frames: [(img, grip)] x 32, stone: [...]}} and the log."""
    from gen.items_family import families
    cfg = _load(WEAPONS)
    sh = shapes()
    fam = families()
    out, log = {}, []
    for wid, w in sorted(cfg["weapons"].items()):
        shape, stand = w["shape"], False
        if shape not in sh and not (shape == "nunchaku" and all(f"nunchaku_{f}" in sh for f in NUNCHAKU)):
            alt = cfg["stand_in"].get(fam.get(wid, ""))
            if alt not in sh:
                log.append(f"{wid}: no shape {shape} and no stand-in drawn: left out (the runtime's family stand-in)")
                continue
            log.append(f"{wid}: shape {shape} not drawn yet: stand-in {alt}")
            shape, stand = alt, True
        ramp = RAMPS.get(w.get("ramp")) if w.get("ramp") else None
        if shape == "nunchaku" and not stand:
            def tint(a):
                return recolour_all(a, ramp) if ramp and w.get("metal") else recolour(a, ramp)
            named = {f: (tint(sh[f"nunchaku_{f}"][0]), NUNCHAKU_GRIP.get(f, sh[f"nunchaku_{f}"][1])) for f in NUNCHAKU}
            stick, link = (tint(a) for a in stick_parts(sh[f"nunchaku_{STICK_FROM}"][0]))
            out[wid] = {"shape": shape, "standIn": False,
                        "frames": [turn(stick, STICK_GRIP, i * 360.0 / ANGLES) for i in range(ANGLES)],
                        "stone": [turn(stone(stick), STICK_GRIP, i * 360.0 / ANGLES) for i in range(ANGLES)],
                        "named": named, "namedStone": {f: (stone(a), g) for f, (a, g) in named.items()},
                        "link": (link, (1.5, 1.5)), "linkStone": (stone(link), (1.5, 1.5))}
            continue
        base, grip = sh[shape]
        if w.get("length"):       # D-HW35: the three short staves made full-length, the plain shaft lengthened (weapon_lengthen)
            base, grip = WL.lengthen(base, grip, WL.span(length_shape(wid, w["length"], sh)))
        img = recolour(base, ramp)
        frames = [turn(img, grip, i * 360.0 / ANGLES) for i in range(ANGLES)]
        st = [turn(stone(img), grip, i * 360.0 / ANGLES) for i in range(ANGLES)]
        out[wid] = {"shape": shape, "standIn": stand, "frames": frames, "stone": st}
        if w.get("named") and not stand:         # pass RW: a whip's own frames at the grip (coiled, wound back); the
            nm = {}                              # snap is the whip itself, level; no whirl is drawn: the wind stands in
            for f in NUNCHAKU:
                src = w["named"].get(f) or w["named"].get({"whirl_a": "wind", "whirl_b": "wind"}.get(f, ""))
                if src and src not in sh:
                    raise SystemExit(f"weapon_cut: {wid}: named {f}: {src} is not drawn")
                nm[f] = (recolour(sh[src][0], ramp), sh[src][1]) if src else (img, grip)
            out[wid]["named"] = nm
            out[wid]["namedStone"] = {f: (stone(a), g) for f, (a, g) in nm.items()}
        if w.get("chain") and not stand:         # pass RW: a flail as handle, chain and head (twoStick with a head): the
            (h0, h1), (c0, c1) = w["chain"]["handle"], w["chain"]["head"]   # shape's native columns; the whole flail
            whole = out[wid]                     # stays as the `drawn` set (the chain taut on a strike)
            handle, hgrip, head, mid, end = chain_parts(img, grip, w["chain"])
            pivot = (0.5, grip[1]) if "under" not in w["chain"] else (0.5, float(np.nonzero(head[:, 0, 3])[0].mean()) + 0.5)
            cols = mid[mid[..., 3] > 0][:, :3] if (mid[..., 3] > 0).any() else img[img[..., 3] > 0][:, :3]
            uniq, n = np.unique(cols, axis=0, return_counts=True)
            lum = uniq @ np.array([0.3, 0.59, 0.11])
            link = np.zeros((3, 3, 4), np.uint8)
            link[..., :3], link[..., 3] = uniq[int(lum.argmin())], 255
            link[1, 1, :3] = uniq[int(lum.argmax())]
            for k in ((0, 0), (0, 2), (2, 0), (2, 2)):
                link[k] = 0
            def turned(a, g):
                return [turn(a, g, i * 360.0 / ANGLES) for i in range(ANGLES)]
            out[wid] = {"shape": shape, "standIn": False, "frames": turned(handle, hgrip), "stone": turned(stone(handle), hgrip),
                        "drawn": whole["frames"], "drawnStone": whole["stone"],
                        "link": (link, (1.5, 1.5)), "linkStone": (stone(link), (1.5, 1.5)),
                        "head": turned(head, pivot), "headStone": turned(stone(head), pivot),
                        "chain": {"reach": round(float(hgrip[0]) - end, 1), "length": float(h1 - h0), "headLength": float(head.shape[1])}}
        if w.get("drawn") and not stand:         # pass RW: the second sprite (a bow at full draw), about its own grip
            if w["drawn"] not in sh:
                raise SystemExit(f"weapon_cut: {wid}: drawn: {w['drawn']} names a shape that is not drawn")
            dimg, dgrip = sh[w["drawn"]]
            dimg = recolour(dimg, ramp)
            out[wid]["drawn"] = [turn(dimg, dgrip, i * 360.0 / ANGLES) for i in range(ANGLES)]
            out[wid]["drawnStone"] = [turn(stone(dimg), dgrip, i * 360.0 / ANGLES) for i in range(ANGLES)]
    return out, log


def length_shape(wid: str, name: str, sh: dict) -> np.ndarray:
    """The drawn shape a `length:` row names (D-HW35), or a named error: a typo or an undrawn shape is not a KeyError."""
    if name not in sh:
        raise SystemExit(f"weapon_cut: {wid}: length: {name} names a shape that is not drawn ({', '.join(sorted(sh))})")
    return sh[name][0]


def pack(items: list[tuple[str, int, np.ndarray]]) -> tuple[np.ndarray, dict]:
    """Shelf-pack (key, index, img) by height then key, 1 px gutters: (page RGBA, {(key, index): (x, y)})."""
    order = sorted(items, key=lambda t: (-t[2].shape[0], t[0], t[1]))
    x = y = sh = 0
    pos = {}
    for key, i, img in order:
        h, w = img.shape[:2]
        if x + w + 1 > PAGE_W:
            x, y, sh = 0, y + sh + 1, 0
        pos[(key, i)] = (x, y)
        x += w + 1
        sh = max(sh, h)
    H = y + sh
    page = np.zeros((max(1, H), PAGE_W, 4), np.uint8)
    for key, i, img in order:
        px, py = pos[(key, i)]
        page[py:py + img.shape[0], px:px + img.shape[1]] = img
    return page, pos


def build(out_dir: Path) -> list[str]:
    if not SHAPES.exists():
        print("weapons_ai: no shape sheets recorded (gen/weapon_shapes.yaml)")
        return []
    ws, log = build_frames()
    items = []
    for wid, w in ws.items():
        if "named" in w:          # each named frame packed once; D-HW45: the chain link, and the stick's 32 angles below
            for j, f in enumerate(NUNCHAKU):
                items.append((wid, 2 * ANGLES + j, w["named"][f][0]))
                items.append((wid, 3 * ANGLES + j, w["namedStone"][f][0]))
        if "link" in w:
            items.append((wid, 4 * ANGLES, w["link"][0]))
            items.append((wid, 4 * ANGLES + 1, w["linkStone"][0]))
        for k, key in enumerate(("head", "headStone")):       # pass RW: slots 7 x and 8 x ANGLES
            for i, (img, _) in enumerate(w.get(key, [])):
                items.append((wid, (7 + k) * ANGLES + i, img))
        for i, (img, _) in enumerate(w["frames"]):
            items.append((wid, i, img))
        for i, (img, _) in enumerate(w["stone"]):
            items.append((wid, ANGLES + i, img))
        for k, key in enumerate(("drawn", "drawnStone")):     # pass RW: slots 5 x and 6 x ANGLES
            for i, (img, _) in enumerate(w.get(key, [])):
                items.append((wid, (5 + k) * ANGLES + i, img))
    page, pos = pack(items)
    weapons = {}
    for wid, w in ws.items():
        def row(at, img, g):
            return [*(int(v) for v in pos[(wid, at)]), int(img.shape[1]), int(img.shape[0]), float(g[0]), float(g[1])]

        def rows(fr, off):
            return [row(off + i, img, g) for i, (img, g) in enumerate(fr)]
        e = {"shape": w["shape"], "frames": rows(w["frames"], 0), "stone": rows(w["stone"], ANGLES)}
        if w["standIn"]:
            e["standIn"] = True
        if "named" in w:
            e["named"] = {f: row(2 * ANGLES + j, *w["named"][f]) for j, f in enumerate(NUNCHAKU)}
            e["namedStone"] = {f: row(3 * ANGLES + j, *w["namedStone"][f]) for j, f in enumerate(NUNCHAKU)}
        if "link" in w and "head" not in w:      # the nunchaku: the far piece is the stick's own frames
            e["twoStick"] = {"link": row(4 * ANGLES, *w["link"]), "linkStone": row(4 * ANGLES + 1, *w["linkStone"]),
                             "reach": STICK_REACH, "length": STICK_LENGTH}
        if "head" in w:                          # pass RW: a flail's head at the 32 angles, its chain end at its grip point
            c = w["chain"]
            e["twoStick"] = {"link": row(4 * ANGLES, *w["link"]), "linkStone": row(4 * ANGLES + 1, *w["linkStone"]),
                             "reach": c["reach"], "length": c["length"], "head": rows(w["head"], 7 * ANGLES),
                             "headStone": rows(w["headStone"], 8 * ANGLES), "headReach": 0, "headLength": c["headLength"]}
        if "drawn" in w:
            e["drawn"], e["drawnStone"] = rows(w["drawn"], 5 * ANGLES), rows(w["drawnStone"], 6 * ANGLES)
        weapons[wid] = e
    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(page, "RGBA").save(out_dir / "weapons-ai.png", optimize=False)
    (out_dir / "weapons-ai.json").write_text(json.dumps({
        "version": 1, "texScale": 1, "page": {"file": "weapons-ai.png", "w": PAGE_W, "h": int(page.shape[0])},
        "angles": ANGLES, "weapons": weapons}, indent=1) + "\n")
    return log


def review(out: Path, s: int = 4) -> Path:
    ws, log = build_frames()
    out.mkdir(parents=True, exist_ok=True)
    cell = max(max(max(img.shape[:2]) for img, _ in w["frames"]) for w in ws.values()) + 4
    im = Image.new("RGB", (cell * s * 8, cell * s * 4 * len(ws) // 1 + 1), (60, 60, 72))
    rows = []
    for wid, w in ws.items():
        sheet = Image.new("RGB", (cell * s * 16, cell * s * 2 + 20), (60, 60, 72))
        from PIL import ImageDraw
        dr = ImageDraw.Draw(sheet)
        dr.text((4, 2), f"{wid} ({w['shape']}{', stand-in' if w['standIn'] else ''})", fill=(240, 240, 240))
        fr = list(w["named"].values()) if "named" in w else w["frames"]
        if "drawn" in w:                         # pass RW: the drawn set in place of the lower half turn
            fr = fr[:16] + w["drawn"][:16]
        for i, (img, g) in enumerate(fr):
            c, r = i % 16, i // 16
            big = Image.fromarray(img, "RGBA").resize((img.shape[1] * s, img.shape[0] * s), Image.Resampling.NEAREST)
            ox, oy = c * cell * s + (cell * s - big.width) // 2, 20 + r * cell * s + (cell * s - big.height) // 2
            sheet.paste(big, (ox, oy), big)
            gx, gy = ox + g[0] * s, oy + g[1] * s
            dr.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], outline=(0, 255, 255))
        rows.append(sheet)
    im = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), (60, 60, 72))
    y = 0
    for r in rows:
        im.paste(r, (0, y))
        y += r.height
    p = out / "weapons_review.png"
    im.save(p)
    (out / "weapons_log.txt").write_text("\n".join(log) + "\n")
    return p


def check() -> list[str]:
    import tempfile
    live = HERE.parent.parent / "assets" / "sprites"
    with tempfile.TemporaryDirectory() as t:
        build(Path(t))
        fails = []
        for f in ("weapons-ai.png", "weapons-ai.json"):
            if (Path(t) / f).read_bytes() != (live / f).read_bytes():
                fails.append(f"{f}: does not rebuild byte for byte")
    sh = shapes()                                # D-HW46: a weapon on its own shape fits its family's envelope

    def level(n: str):                           # `rod@staff`: the rod lengthened to the staff (the mage staves' old art)
        if "@" in n:
            a, b = n.split("@")
            return turn(*WL.lengthen(*sh[a], WL.span(sh[b][0])), 0.0)
        return turn(*sh[n], 0.0)
    return fails + WE.check(_load(WEAPONS)["weapons"], build_frames()[0], level)


def selftest() -> list[str]:
    fails = []
    a = np.zeros((7, 21, 4), np.uint8)
    a[2:5, 1:16] = (200, 200, 210, 255)          # the blade, left
    a[2:5, 16:20] = (120, 70, 30, 255)           # the handle, right
    a[[1, 5], 1:20] = (16, 16, 16, 255)
    grip = (18.0, 3.0)
    for deg, want in ((0, "left"), (90, "up"), (180, "right"), (270, "down")):
        img, g = turn(a, grip, deg)
        ys, xs = np.nonzero((img[..., 3] > 0) & (img[..., 0] > 180))
        dx, dy = xs.mean() - g[0], ys.mean() - g[1]
        got = "left" if dx < -3 else "right" if dx > 3 else "up" if dy < -3 else "down" if dy > 3 else "?"
        if got != want:
            fails.append(f"turn {deg}: blade points {got}, want {want}")
    r = recolour(a, RAMPS["gold"])
    if (r[3, 5, :3] == a[3, 5, :3]).all():
        fails.append("recolour left the blade")
    if not (r[3, 17, :3] == a[3, 17, :3]).all():
        fails.append("recolour moved the handle")
    if shape_scale("hammer") != 1.5 or shape_scale("great_axe") != 1.5 or shape_scale("long_sword") != 1.0 \
            or shape_scale("thor_hammer") != 1.5 or shape_scale("hammer", {"scale": 1.2}) != 1.2:
        fails.append("shape_scale: hammers and axes 1.5x, swords 1.0")
    # the nunchaku: five named frames; D-HW45: one stick at 32 angles, its chain end STICK_REACH from the fist, a link
    rod = np.zeros((32, 9, 4), np.uint8)
    rod[1:31, 1:5] = (150, 100, 50, 255)
    rod[1:31, [1, 4]] = (16, 16, 16, 255)
    rod[13, 4] = (150, 170, 170, 255)
    import unittest.mock as M
    sh = {f"nunchaku_{f}": (rod, (4.0, 7.0)) for f in NUNCHAKU}
    with M.patch(f"{__name__}.shapes", return_value=sh), \
            M.patch(f"{__name__}._load", return_value={"weapons": {"iron_nunchaku": {"shape": "nunchaku"}}, "stand_in": {}}), \
            M.patch("gen.items_family.families", return_value={"iron_nunchaku": "nunchaku"}):
        ws, _ = build_frames()
    w = ws.get("iron_nunchaku")
    if not w or sorted(w.get("named", {})) != sorted(NUNCHAKU) or len(w["frames"]) != ANGLES or w["link"][0].shape != (3, 3, 4):
        fails.append("nunchaku: five named frames, one stick at 32 angles, a 3 x 3 link")
    else:
        for i in (0, 8, 16, 24):                # the stick's far px lies STICK_REACH from the fist, along angle i
            img, g = w["frames"][i]
            ys, xs = np.nonzero(img[..., 3] > 0)
            r = math.radians(i * 360.0 / ANGLES)
            along = (xs + 0.5 - g[0]) * -math.cos(r) + (ys + 0.5 - g[1]) * -math.sin(r)
            if abs(along.max() - STICK_REACH) > 1.0 or along.min() < -(17 - STICK_GRIP[0]) - 1.0:
                fails.append(f"nunchaku stick, angle {i}: reaches {along.max():.1f} px from the fist, want {STICK_REACH}")
        r = recolour_all(rod, RAMPS["iron"])
        if (r[5, 2, :3] == rod[5, 2, :3]).all() or not (r[5, 1, :3] == rod[5, 1, :3]).all():
            fails.append("recolour_all: the wood moves onto the ramp, the outline stays")
    try:                                         # a `length:` naming an undrawn shape: a named error, not a KeyError
        length_shape("heal_staff", "stafff", {"staff": (rod, (4.0, 7.0))})
        fails.append("length_shape: an undrawn shape passed")
    except SystemExit as e:
        if "length: stafff names a shape that is not drawn" not in str(e):
            fails.append(f"length_shape: {e}")
    # RA-I-226: `dot_grow` in-paints the soft fringe round the cyan dot too; the grip point does not move
    sheet = np.full((48, 96, 3), (255, 0, 255), np.uint8)
    sheet[8:40, 8:88] = (150, 60, 40)
    sheet[26:40, 40:54] = (40, 170, 170)         # the fringe: off cyan, outside the marker's tolerance
    sheet[29:37, 43:51] = (0, 255, 255)
    teal = lambda im: bool(((im[..., 3] > 0) & (im[..., 2].astype(int) > im[..., 0].astype(int) + 40)).any())
    (n0, g0), (n1, g1) = (cut_shape(sheet, (0, 0, 96, 48), 8.0, "selftest", None, 0, grow) for grow in (0, 4))
    if not teal(n0) or teal(n1) or abs(g0[0] - g1[0]) > 0.01:
        fails.append(f"dot_grow: the fringe stays without it ({teal(n0)}), goes with it ({not teal(n1)}), grip x {g0[0]} / {g1[0]}")
    # sheet w30b: `dot_rows` fills a dot as tall as a thin shaft's wood from its own rows, not from the outline round it
    sheet = np.full((48, 96, 3), (255, 0, 255), np.uint8)
    sheet[12:36, 8:88] = (0, 0, 0)
    sheet[20:28, 8:88] = (230, 190, 140)
    sheet[20:28, 56:72] = (0, 255, 255)
    dark = lambda im: bool((im[2, 7:9, :3].astype(int).sum(-1) < 90).any())   # the native row of the wood, at the dot
    (n0, g0), (n1, g1) = (cut_shape(sheet, (0, 0, 96, 48), 8.0, "selftest", None, 0, 0, rows) for rows in (False, True))
    if not dark(n0) or dark(n1) or abs(g0[0] - g1[0]) > 0.01:
        fails.append(f"dot_rows: the dot is black without it ({dark(n0)}), wood with it ({not dark(n1)}), grip x {g0[0]} / {g1[0]}")
    # factory bead tf-cmc: a `chain.under` row (the kusarigama): the chain's box leaves the handle, the head is the
    # weight alone with its chain end left, the chain leaves the handle at `end`; a flail's row splits at columns
    k = np.zeros((12, 22, 4), np.uint8)
    k[2:5, 0:21] = (120, 70, 30, 255)            # the handle, the blade's end left
    k[2:9, 0:3] = (200, 200, 210, 255)           # the blade, hanging down past the handle's rows
    k[5:10, 18:21] = (40, 40, 40, 255)           # the chain down from the butt ...
    k[9, 12:18] = (40, 40, 40, 255)              # ... and back under the handle
    k[8:11, 8:12] = (150, 150, 160, 255)         # the weight
    hd, hg, head, mid, end = chain_parts(k, (14.0, 3.5), {"handle": [0, 22], "head": [8, 12], "under": {"from": [4, 5], "top": 7, "end": 19}})
    if hd[5:, 4:, 3].any() or not hd[8, 1, 3] or head.shape[:2] != (3, 4) or not mid[..., 3].any() or end != 19.5 or hg != (14.0, 3.5):
        fails.append(f"chain under: the handle keeps the blade and loses the chain's box, the head is the 4 x 3 weight, end 19.5 (head {head.shape[:2]}, end {end})")
    fh, fg, fhead, _mid, fend = chain_parts(k, (14.0, 3.5), {"handle": [6, 22], "head": [0, 3]})
    if fh.shape[1] != 16 or fg != (8.0, 3.5) or fhead.shape[1] != 3 or fend != 1.0:
        fails.append("chain: a flail's row splits at its columns, the chain at the handle's far end")
    try:
        chain_parts(k, (14.0, 3.5), {"handle": [0, 22], "head": [8, 12], "under": {"from": [4, 5], "top": 7, "end": 30}})
        fails.append("chain under: an `end` outside the handle passed")
    except SystemExit as e:
        if "outside the shape or the handle" not in str(e):
            fails.append(f"chain under: {e}")
    fails += WL.selftest() + WE.selftest()
    return fails


def main(argv: list[str]) -> int:
    if argv[:1] == ["record"] and len(argv) == 4:
        print(record(argv[1], Path(argv[2]), Path(argv[3])))
    elif argv[:1] == ["review"] and len(argv) == 2:
        print(review(Path(argv[1])))
    elif argv[:1] == ["check"]:
        f = check()
        print("\n".join(f) or "weapons_ai: OK")
        return 1 if f else 0
    elif argv[:1] == ["selftest"]:
        f = selftest()
        print("\n".join(f) or "weapon_cut selftest: OK")
        return 1 if f else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
