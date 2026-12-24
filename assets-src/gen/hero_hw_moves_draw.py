"""Pass RA (RA-I-118, RA-I-111): the drawing of a move for the review pages; the rules are hero_hw_moves.py's.

`frame`: one hero frame with the weapon in a state (the atlas entry is swapped for `styled_entry`'s while the Atlas
composes, so every placement rule reads the sprite the game shows). `write`: a move as <class>_attack_mv_<id>.gif,
_slow.gif (x4) and _frames.png, each segment labelled with its frame, its frames and the weapon's state.
A projectile (moveStage.ts, projectileSprite.ts) flies to a target REACH native px ahead of the cell's middle,
marked with a cyan cross (the review has no enemy; the page is EXTRA px wider on that side): an arrow or a shot is
weapon-motion.yaml `projectiles.sprites`' two-colour bar, the weapon's own sprite the angle frame that points along
its travel; a tether is one line from the hand; `blink` stands at the target. It leaves from moveProjectile.ts
`launchPoint`: the middle of the weapon's box (its own sprite), else the box's end nearest the target.
Not drawn: the hit effects, the hero's advance and return, the float place's bob (1 px) and the whirl's alternation.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from gen import hero_hw_moves as M
from gen.hero_hw_review import BG, CELL, PAD, S
from gen.hero_hw_strips import _info, label, save

REACH, EXTRA = 96, 64
MARK = (0, 255, 255, 255)


@contextmanager
def held(at, cls: str, name: str, weapon: str | None, style: dict | None):
    """The weapon id to compose frame `name` with in `style` (None: hidden), its atlas entry swapped meanwhile."""
    e = at.w["weapons"].get(weapon) if weapon else None
    place = "float" if cls in getattr(at, "floats", ()) else "held"
    new = M.styled_entry(e, M.motion(), cls, name, style, place) if e else e
    if e and new is None:
        yield None
        return
    if new is e:
        yield weapon
        return
    at.w["weapons"][weapon] = new
    try:
        yield weapon
    finally:
        at.w["weapons"][weapon] = e


def frame(at, cls: str, name: str, weapon: str | None, style: dict | None = None):
    """Atlas.frame with the weapon in `style`: (the 4x composite on magenta, the grip)."""
    with held(at, cls, name, weapon, style) as w:
        return at.frame(cls, name, w)


def drawn_box(im: Image.Image) -> tuple[int, int, int, int] | None:
    """The box (native px of the frame's canvas, x1 / y1 exclusive) of everything `frame` drew on the magenta."""
    b = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, BG[:3])).getbbox()
    return (b[0] // S, b[1] // S, -(-b[2] // S), -(-b[3] // S)) if b else None


def launch_point(own: bool, weapon, hero, aim) -> tuple[float, float]:
    """moveProjectile.ts `launchPoint`; boxes are (x0, y0, x1, y1)."""
    b = weapon or hero
    c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    return c if own and weapon else (b[0] if aim[0] < c[0] else b[2], c[1])


def _boxes(at, cls: str, name: str, weapon: str | None):
    """(the weapon's box or None, the body's box) on frame `name`, native px of the frame's canvas."""
    body, _fist, _g, w = at._layers(cls, name, weapon)
    bb = body.getchannel("A").getbbox() or (0, 0, CELL, CELL)
    wb = (w[1][0], w[1][1], w[1][0] + w[0].width, w[1][1] + w[0].height) if w else None
    return wb, (bb[0] + PAD, bb[1] + PAD, bb[2] + PAD, bb[3] + PAD)


def flight_of(at, cls: str, mid: str, move: dict, weapon: str | None, shot: dict | None):
    """(from, to, frames one way) of the move's projectile, or None when none flies."""
    data = M.motion().get("projectiles")
    if not shot or not data or not weapon:
        return None
    key = move["sequence"][max(1, min(len(move["sequence"]), shot["fromStep"])) - 1]["key"]
    to = (PAD + CELL / 2 - REACH, PAD + CELL / 2)
    wb, hb = _boxes(at, cls, f"mv_{mid}_k{key}", weapon)
    a = launch_point(shot["sprite"] == M.WEAPON_SPRITE, wb, hb, to)
    return a, to, max(data["minFrames"], math.ceil(math.hypot(to[0] - a[0], to[1] - a[1]) / data["speed"]))


def _hex(c: str) -> tuple[int, int, int, int]:
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)


def draw_shot(im: Image.Image, at, weapon: str, shot: dict, fly: dict, a, b, ox: int) -> None:
    """The projectile on the 4x page `im` (the frame's canvas starts `ox` native px in), `fly` of the way a -> b."""
    data = M.motion()["projectiles"]
    src, dst = (b, a) if fly["back"] else (a, b)
    p = 1.0 if fly["blink"] else fly["p"]
    x, y = src[0] + (dst[0] - src[0]) * p + ox, src[1] + (dst[1] - src[1]) * p
    d = ImageDraw.Draw(im)
    if shot.get("tether"):
        d.line([((a[0] + ox) * S, a[1] * S), (x * S, y * S)], fill=_hex(data["tether"]["colour"]), width=data["tether"]["width"] * S)
    if shot["sprite"] == M.WEAPON_SPRITE:
        deg = math.degrees(math.atan2(src[1] - dst[1], src[0] - dst[0]))     # travelAngleIndex
        f = at.w["weapons"][weapon]["frames"][math.floor(deg / 11.25 + 0.5) % 32]
        piece = at.wpage.crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))
        piece = piece.resize((piece.width * S, piece.height * S), Image.Resampling.NEAREST)
        im.alpha_composite(piece, (round((x - f[2] / 2) * S), round((y - f[3] / 2) * S)))
        return
    s = data["sprites"].get(shot["sprite"]) or next(iter(data["sprites"].values()))
    r = math.atan2(dst[1] - src[1], dst[0] - src[0])                           # travelRotation: the head at +x

    def quad(x0: float, x1: float):
        hw = s["width"] / 2
        return [((x + px * math.cos(r) - py * math.sin(r)) * S, (y + px * math.sin(r) + py * math.cos(r)) * S)
                for px, py in ((x0, -hw), (x1, -hw), (x1, hw), (x0, hw))]

    d.polygon(quad(-s["length"] / 2, s["length"] / 2 - s["head"]), fill=_hex(s["colours"][0]))
    d.polygon(quad(s["length"] / 2 - s["head"], s["length"] / 2), fill=_hex(s["colours"][1]))


def tiles(at, cls: str, mid: str, move: dict, weapon: str | None, rest: str = "shown"):
    """([labelled 4x tile], [its frames]) of the move with `weapon`, in play order."""
    fam = getattr(at, "families", {}).get(weapon) if weapon else None
    shot = M.flies(move, fam) if weapon else None
    fl = flight_of(at, cls, mid, move, weapon, shot)
    ox = EXTRA if fl else 0
    out, durs = [], []
    for seg in M.timeline(rest, mid, move, shot if fl else None, fl[2] if fl else 0):
        im, g = frame(at, cls, seg["name"], weapon, seg["style"])
        page = Image.new("RGBA", (im.width + ox * S, im.height), BG)
        page.paste(im, (ox * S, 0))
        if fl:
            tx, ty = (fl[1][0] + ox) * S, fl[1][1] * S
            d = ImageDraw.Draw(page)
            d.line([(tx - 8, ty), (tx + 8, ty)], fill=MARK, width=2)
            d.line([(tx, ty - 8), (tx, ty + 8)], fill=MARK, width=2)
        if seg["shot"]:
            draw_shot(page, at, weapon, shot, seg["shot"], fl[0], fl[1], ox)
        hidden = seg["style"]["overlay"] == "hidden"
        text = _info(seg["name"], seg["frames"], None if hidden else g) + ("" if hidden else M.state_text(seg["style"]))
        flying = " away" if seg["shot"] and seg["shot"]["blink"] else " back" if seg["shot"] and seg["shot"]["back"] else " out" if seg["shot"] else ""
        out.append(label(page, (f"{seg['step']}: " if seg["step"] else "") + text + (" hidden" if hidden and weapon else "") + flying))
        durs.append(seg["frames"])
    return out, durs


def write(at, cls: str, mid: str, weapon: str | None, out: Path, suffix: str = "") -> Path:
    row = M.class_moves(M.motion(), cls)
    t, durs = tiles(at, cls, mid, row["moves"][mid], weapon, row.get("rest", "shown"))
    save(t, durs, out, f"{cls}_attack_mv_{mid}{suffix}")
    return out / f"{cls}_attack_mv_{mid}{suffix}.gif"
