"""Drawn one-way drops and teleport pads as reusable pieces (Classic pass T0, CS-L206; rules 21 and 43).

`drop_holes` puts a drawn, walkable hole prop on every drop cell (a 2x2 `wide` piece where a 2x2 block of cells fits,
else the `small` pieces in turn) with its transition, and, given `cue`, a look on each hole cell, so a drop always
reads as one (rule 21: never a plain stone, never an unexplained fall). A hole kind with a shared line in
site_props (e.g. the Ice Cavern's thin ice) needs no `cue`. Any floor with `deco`, `look` and `transitions`
(SiteFloor, ClassicFloor) can use it; `art(piece, w, h)` names the floor's pack cells.

`warp_pad` is a teleport pad (rule 43, "no unexplained teleport"): a walkable pad prop, its transition with
`effect: warp` (the field's pillar of light, src/scenes/exploration/warp/) and an idle glow (a flame ambient with no
prop: the glow only, cyan by default). `exit_pad` (CS-L344, rule 46) is a crystal's quick exit: the same pad drawn by a
patch on the crystal's flag, its warps and glow on that flag too, out to the floor's own `exit` (its world entrance).
"""
from __future__ import annotations

from typing import Callable

Cell = tuple[int, int]


def _order(cells) -> list[Cell]:
    return sorted({(c[0], c[1]) for c in cells}, key=lambda c: (c[1], c[0]))


def drop_holes(floor, cells, to: Callable[[int, int], tuple[str, str]], art: Callable[..., list], *,
               small: tuple[str, ...], wide: str | None = None, cue: list[str] | None = None) -> list[dict]:
    """The drop holes on `cells`; `to(x, y) -> (map, entrance)` is each cell's landing. Returns the hole objects."""
    left = set(_order(cells))
    made: list[dict] = []
    for x, y in _order(left):
        blk = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        if wide and blk <= left:
            floor.deco(art(wide, 2, 2), x, y, block=False)
            made.append(floor.objects[-1])
            left -= blk
    for x, y in _order(left):
        floor.deco(art(small[(x + y) % len(small)]), x, y, block=False)
        made.append(floor.objects[-1])
    for x, y in _order(cells):
        m, e = to(x, y)
        floor.transitions.append({"x": x, "y": y, "targetMap": m, "targetEntrance": e})
        if cue:
            floor.look(x, y, *cue)
    return made


def warp_pad(floor, x: int, y: int, to_map: str, to_entrance: str, art: Callable[..., list], *,
             piece: str = "warp_pad", style: str = "cyan", glow: int = 30, w: int = 1, h: int = 1) -> dict:
    """A teleport pad at (x, y) (w x h cells, every cell a warp to `to_map` / `to_entrance`)."""
    floor.deco(art(piece, w, h), x, y, block=False, behind_rows=0)
    pad = floor.objects[-1]
    for j in range(h):
        for i in range(w):
            floor.transitions.append({"x": x + i, "y": y + j, "targetMap": to_map, "targetEntrance": to_entrance,
                                      "effect": "warp"})
    cx, cy = 48 * x + 24 * w, 48 * y + 24 * h                # the pad's centre in art px (48 a cell)
    floor.ambient.append({"kind": "flame", "x": cx // 48, "y": cy // 48, "ox": cx % 48, "oy": cy % 48,
                          "style": style, "glow": glow})
    return pad


def exit_pad(floor, x: int, y: int, flag: str, art: Callable[..., list], *, piece: str = "exit_pad",
             style: str = "cyan", glow: int = 30, w: int = 1, h: int = 1,
             look: str = "A ring of light hums on the floor. It would carry you back out to the open air.") -> None:
    """CS-L344 (rule 46): once `flag` is set (the crystal lit) a pad appears at (x, y) (w x h floor cells) and every
    cell of it warps out to the floor's `exit` (effect warp); before that the cells are plain floor (no art, no warp,
    no glow). The pad is a patch over the cells' own floor (terrain Road, so no opening faces are made). Each cell
    answers `look` while the flag is set (rule L27's cue; nothing before it)."""
    cells = [(x + i, y + j) for j in range(h) for i in range(w)]
    grounds = {floor.g.g[cy][cx] for cx, cy in cells}
    if len(grounds) != 1 or not grounds <= set("-_%+="):
        raise SystemExit(f"exit_pad: {floor.id} ({x}, {y}) is not on one floor ground ({sorted(grounds)})")
    floor.deco(art(piece, w, h), x, y, block=False, behind_rows=0)
    pad = floor.objects.pop()
    floor.patch(f"{floor.id}_exit_pad", flag, cells, ground=grounds.pop(), terrain=8, objects=[pad])
    floor.transitions += [{"x": cx, "y": cy, "targetMap": floor.exit["map"], "targetEntrance": floor.exit["entrance"],
                           "effect": "warp", "requiredFlag": flag} for cx, cy in cells]
    cx, cy = 48 * x + 24 * w, 48 * y + 24 * h
    floor.ambient.append({"kind": "flame", "x": cx // 48, "y": cy // 48, "ox": cx % 48, "oy": cy % 48,
                          "style": style, "glow": glow, "requiredFlag": flag})
    floor.inspect += [{"x": cx, "y": cy, "text": [{"condition": flag, "text": [look]}]} for cx, cy in cells]
