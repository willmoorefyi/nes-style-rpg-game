"""The Basilisk Mire (cs11): the gaze lanes its two maps share (design sheet ~/temp/ff-game/cs3/design/site_11.md 5;
D-CS9, CS-3-M's flag-switched hazards and real-time blinks).

A lane is the only way onward, watched by a warden statue at one end. The warden's eyes blink on real time (shut
2.5 s with a 0.5 s flicker at the end, open 2 s; each warden at its own phase): `CS11_GAZE_<n>` while they are open (a
hazard over the lane: 24 HP a step from every living member, never below 1; the pale glare drawn over every lane
cell), `CS11_EYES_<n>` while they show open (the warden's art). Cover is floor beside the lane, out of the rect, every
4-5 cells, behind a reed hummock or a stone: wait there on the open eyes, go on the shut.
"""
from __future__ import annotations

from cs_ert_common import WALL, cs3, deco_at

N = 11
DAMAGE = 24
GLARE_LINE = ["The warden's eyes burn into you. Your limbs stiffen."]


def lane(f, n: int, cells: list[tuple[int, int]], warden: tuple[int, int], *, phase: int, wall: bool = False,
         wardens: list[tuple[int, int]] | None = None, blinks: list[dict], hazards: list[dict], face: str = "",
         faces: list[str] | None = None) -> None:
    """Gaze lane n over `cells` (a straight run), its warden(s) at `warden` (the 1x2 statue's top cell; a wall relief
    with `wall`), its blink at `phase` ms. `face` "w" / "e": a profile warden looking west / east along a lane in its
    eyes' row (playtest fix 2026-12-09, CS-L117: the eyes, the drawn glare and the hazard in one line); "" the front
    warden looking south down a lane in its column. `faces` gives each of `wardens` its own facing (the temple's two
    profile wardens at the hall's ends, playtest fix 4, CS-L171).

    A profile warden's glare comes out of its eyes (CS-L171, rule 26 / 39): while the gaze is open a patch over its top
    cell (after its eyes patch, so drawn over it) draws `warden_<face>_gaze`, the open warden with the glare's fan from its
    eyes' front px to the cell edge, and the lane cell in front of it takes `gaze_fan_<face>` instead of the plain glare."""
    gaze, eyes = f"CS{N}_GAZE_{n}", f"CS{N}_EYES_{n}"
    blinks.append({"flag": gaze, "eyesFlag": eyes, "openMs": 2000, "shutMs": 2500, "warnMs": 500, "phaseMs": phase,
                   "text": GLARE_LINE})
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    hazards.append({"id": f"cs11_lane_{n}", "rects": [[min(xs), min(ys), max(xs), max(ys)]], "damage": DAMAGE,
                    "requiredFlag": gaze})
    ws = wardens or [warden]
    fs = faces or [face] * len(ws)
    fan = {(wx + (1 if fc == "e" else -1), wy): fc for (wx, wy), fc in zip(ws, fs) if fc in ("e", "w")}
    grounds: dict[str, list[tuple[int, int]]] = {}
    for c in cells:                                    # the causeway and the banks it runs onto keep their own ground
        grounds.setdefault(f.g[c], []).append(c)
    for i, (ground, part) in enumerate(sorted(grounds.items())):
        f.patch(f"cs11_glare_{n}" + (f"_{i}" if i else ""), gaze, part, ground=ground,
                objects=[deco_at(f"gaze_fan_{fan[(x, y)]}" if (x, y) in fan else "gaze_glare", x, y, block=False)
                         for x, y in part])
    for i, ((wx, wy), fc) in enumerate(zip(ws, fs)):
        shut, open_ = (("warden_wall_shut", "warden_wall_open") if wall else
                       (f"warden_{fc}_shut", f"warden_{fc}_open") if fc else ("warden_shut", "warden_open"))
        kw = {"on_wall": True} if wall else {"behind_rows": 0}
        f.deco(cs3(shut, 1, 2), wx, wy, **kw)
        f.patch(f"cs11_eyes_{n}_{i}", eyes, [(wx, wy), (wx, wy + 1)], **({"ground": "F"} if wall else {"terrain": WALL}),
                objects=[deco_at(open_, wx, wy, 1, 2, **kw)])
        if fc in ("e", "w") and not wall:
            f.patch(f"cs11_root_{n}_{i}", gaze, [(wx, wy)], terrain=WALL,
                    objects=[{"type": "deco", "parts": [[f"cs3_warden_{fc}_gaze_0_0"], [f"cs3_{open_}_1_0"]],
                              "x": wx, "y": wy, **kw}])
        f.look(wx, wy + 1, "A basilisk carved in green-black stone, its eyes two disks of old glass.",
               "They open and close, slow as breathing. When they are open, the road in front of them glares.")


def hummock(f, x: int, y: int, stone: bool = False) -> None:
    """A cover prop (a reed hummock or a fen stone, standing 1x2) at (x, y); its cover cell is beside its foot."""
    f.deco(cs3("fen_stone" if stone else "reed_hummock", 1, 2), x, y, behind_rows=0)
