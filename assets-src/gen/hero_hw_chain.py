"""Pass RA E8, RA-I-222: a chain weapon with a head (a flail) on the review pages, the twin of chainSwing.ts and of
twoStick.ts's head case. hero_hw_review.Atlas.frame composes every chain weapon through `compose`.

A weapon without a head (the nunchaku) is hero_hw_nunchaku.compose's, unchanged. A headed one is its handle (the
weapon's 32 angle frames) at the frame's grip, chain links from the handle's tip and the head (`twoStick.head`,
32 angles): hanging (hero_hw_nunchaku.layout, the head's length for the floor rule), or, on a move's frame but its
hit key, swung: it trails the handle's turn since the frame before by `swing.lag` steps, sags by `swing.sag` and
never passes the floor (`swing_layout` = chainSwingLayout). The hit key's taut whole sprite is not drawn here: the
caller swaps the entry for its `drawn` set (hero_hw_moves.styled_entry), which has no chain.
Native px of the hero's cell; angle indices of 32 (0 = screen-left, 8 = up).
"""
from __future__ import annotations

import math

from gen import hero_hw_nunchaku as N

ANGLES, HALF = 32, 16


def _round(v: float) -> int:
    return math.floor(v + 0.5)         # Math.round


def index_of(g: dict) -> int:
    """gripPlacement.ts `angleIndex`."""
    a = g.get("a")
    return (a if isinstance(a, int) else _round(g["angle"] / (360 / ANGLES))) % ANGLES


def turn_of(a: int, b: int) -> int:
    """How far a handle turned from index `a` to `b`, the short way (-16 to 15)."""
    return (b - a + HALF) % ANGLES - HALF


def _sign(v: int) -> int:
    return (v > 0) - (v < 0)


def head_set(cfg: dict, cls: str, frame: str) -> int | None:
    """chainSwing.ts `headSet`: the hand-set way the head points on `frame` of `cls` (`swing.heads`), or None."""
    v = ((cfg.get("swing") or {}).get("heads") or {}).get(cls, {}).get(frame)
    return None if v is None else v % ANGLES


def swing_layout(cfg: dict, g: dict, before: dict, stick: dict, floor: float | None, head: int | None = None) -> dict | None:
    """chainSwing.ts `chainSwingLayout`: the layout of a swung head, or None (the handle hardly turned: it hangs).
    `head`: the frame's hand-set direction (`head_set`), which replaces the trailing one, whatever the turn."""
    sw = cfg.get("swing")
    a = index_of(g)
    turn = turn_of(index_of(before), a)
    if not sw or (head is None and abs(turn) < sw["minTurn"]):
        return None
    hx, hy = N.direction(a)
    tip = (g["x"] + hx * stick["reach"], g["y"] + hy * stick["reach"])
    tx, ty = N.direction(a - _sign(turn) * sw["lag"] + (HALF if stick["reach"] < 0 else 0))   # a chain at the butt
    d = _round(math.degrees(math.atan2(-(ty + sw["sag"]), -tx)) / (360 / ANGLES)) % ANGLES if head is None else head
    length = sw["chain"] + stick.get("headLength", stick["length"])
    level = HALF if N.direction(d)[0] > 0 else 0
    for _ in range(HALF):
        if floor is None or d == level or tip[1] + N.direction(d)[1] * length <= floor:
            break
        d = (d + _sign(turn_of(d, level))) % ANGLES
    dx, dy = N.direction(d)
    end = (tip[0] + dx * sw["chain"], tip[1] + dy * sw["chain"])
    n = max(1, _round(sw["chain"] / cfg["step"]))
    links = [(tip[0] + (end[0] - tip[0]) * i / n, tip[1] + (end[1] - tip[1]) * i / n) for i in range(1, n)]
    return {"held": {"a": a, "x": g["x"], "y": g["y"], "z": g["z"]}, "links": links, "linkZ": g["z"],
            "second": {"a": (d + HALF) % ANGLES, "end": end, "z": g["z"]}, "tuck": False}


def _grip(at, cls: str, frame: str, weapon: str) -> dict | None:
    """The grip the game places the weapon at (HoldAtlas.grip: the hold row, the hand rules), else the recorded one."""
    g = at.grip(cls, frame, weapon=weapon)[0] if hasattr(at, "grip") else at.entry(cls)["grips"].get(frame)
    return None if not g or g.get("drop") else g


def layout(at, cls: str, frame: str, weapon: str, cfg: dict, mo: dict) -> dict | None:
    """chainSwing.ts `chainLayout` for a headed weapon: swung on a move's frame, else hanging (never tucked)."""
    from gen import hero_hw_hold as HD
    from gen import hero_hw_moves as M
    g = _grip(at, cls, frame, weapon)
    if not g:
        return None
    two = at.w["weapons"][weapon]["twoStick"]
    floor = HD.foot_row(at.a, at.entry(cls)) + 1
    prev = M.swing_from(mo, cls, frame)
    before = _grip(at, cls, prev, weapon) if prev and prev in at.entry(cls)["poses"] else None
    lay = swing_layout(cfg, g, before, two, floor, head_set(cfg, cls, frame)) if before else None
    row = {"x": g["x"], "y": g["y"], "a": index_of(g), "z": g["z"]}
    return lay or N.layout({**cfg, "tuck": None}, cls, frame, row, {"reach": two["reach"], "length": two.get("headLength", two["length"])}, floor)


def pieces(at, cls: str, frame: str, weapon: str, family: str | None = None) -> list | None:
    """[(image, (x, y), z, kind)]: the pieces the game draws for chain weapon `weapon` on `frame` of `cls`
    (HeroWeaponView.show, TwoStickSprites), in draw order within a layer (`z`: back = under the body; `kind`: held,
    link or far), top-lefts in the cell's native px: a tucked far piece, the held piece (a stick or the handle) at
    the placed grip (`at.grip`: the hold row, the fallback group, the hand rules), the links, a hanging or swung far
    piece (a second stick or the head).
    None: not a chain weapon as held here (a taut or named entry has no `twoStick`), a nunchaku's flail key, a
    family the rule does not draw (`family`, when given), or no grip."""
    w = at.w["weapons"][weapon]
    two = w.get("twoStick")
    if not two:
        return None
    from gen import hero_hw_moves as M
    cfg = M.motion().get("twoStick")           # weapon-motion.yaml, read once
    if not cfg or not N.applies(cfg, family or cfg["families"][0], frame):
        return None
    g = _grip(at, cls, frame, weapon)
    if not g:
        return None
    head = two.get("head")
    if head is None:
        from gen import hero_hw_hold as HD
        row = {"x": g["x"], "y": g["y"], "a": index_of(g), "z": g["z"]}
        lay = N.layout(cfg, cls, frame, row, two, HD.foot_row(at.a, at.entry(cls)) + 1)
    else:
        lay = layout(at, cls, frame, weapon, cfg, M.motion())
    if not lay:
        return None

    def piece(kind, f, x, y, z):
        return at.wpage.crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), (_round(x), _round(y)), z, kind

    s = lay["second"]
    frames, reach = (w["frames"], two["reach"]) if head is None else (head, two.get("headReach", 0))
    far = piece("far", frames[s["a"]], *N.top_left(frames, s["a"], s["end"], reach), s["z"])
    f = w["frames"][lay["held"]["a"]]
    return ([far] if lay["tuck"] else []) + [piece("held", f, lay["held"]["x"] - f[4], lay["held"]["y"] - f[5], lay["held"]["z"])] \
        + [piece("link", two["link"], x - two["link"][4], y - two["link"][5], lay["linkZ"]) for x, y in lay["links"]] \
        + ([] if lay["tuck"] else [far])


def compose(at, cls: str, frame: str, weapon: str, pad: int = 40):
    """Frame `frame` of `cls` holding chain weapon `weapon` on a transparent canvas (the cell at (pad, pad)), the
    runtime's layers (TwoStickSprites: the chain and a hanging head over the handle, under the fist; a tucked head
    under the body); None when the chain rule does not draw the frame (the caller then draws the weapon plainly)."""
    from PIL import Image
    if at.w["weapons"][weapon]["twoStick"].get("head") is None:
        return N.compose(at, cls, frame, weapon, pad=pad)
    parts = pieces(at, cls, frame, weapon)
    if not parts:
        return None
    body, fist, g, _w = at._layers(cls, frame, weapon)
    im = Image.new("RGBA", (80 + 2 * pad, 80 + 2 * pad), (0, 0, 0, 0))
    for z in ("back", "front"):
        if z == "front":
            im.alpha_composite(body, (pad, pad))
        for part, (x, y), pz, _kind in parts:
            if pz == z:
                im.alpha_composite(part, (pad + x, pad + y))
    if any(k == "held" and z == "front" for _p, _at, z, k in parts) and g and g.get("z") == "front":
        im.alpha_composite(fist, (pad, pad))
    return im
