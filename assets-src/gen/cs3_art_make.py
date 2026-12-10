"""The CS-3 pack's code-made pieces (gen/cs3_art_cut.py; ~/temp/ff-game/cs3_art_pack/RESULTS.md: three tries at the
curves and two at the riding cart came back unusable, so they are made from approved pieces, deterministically):

- `rail_curve_se`, `_sw`, `_ne`, `_nw`: the cut `rail_ns` bent round a cell corner. A curve joining two cell edges is
  centred on their shared corner; an output px at radius r and angle t from it samples rail_ns at x = 48 - r (so the
  rails at native x 12 and 36 run on the radii 36 and 12 and meet rail_ns / rail_ew at the cell edges) and at
  y = 48 t / 90 deg (so the sleepers turn radial and the ends keep rail_ns's sleeper phase). Nearest px, no new
  colour, binary alpha. SE is drawn; SW, NE and NW are its mirrors.
- `points_left`, `points_right` (playtest fix 2026-12-09: the render's two frames were the same drawing, a stem from
  the north splitting west and SOUTH, while the Deepmine B3 junction's lines leave north to WEST and north to EAST):
  both curves of the junction cell, `rail_curve_nw` (LEFT) and `rail_curve_ne` (RIGHT); the line not set keeps its
  sleepers but loses its rails' last `POINTS_GAP` px at the stem (the blades thrown away), drawn under the set one.
- `cart_ride_<ew|ns>_back` / `_front`: the parked cart without the rails it stands on (its rows from the cart's top
  to the wheels' foot, its columns inside the body), drawn under the hero; and that piece's bottom rows (the near
  side and the wheels, from the rim down), drawn over the hero's legs.
"""
from __future__ import annotations

import io
import json
import math

import numpy as np
from PIL import Image
from gen import cs2_tex_ops as O  # noqa: E402

T = 48
# the parked carts' rows and body columns (native px, measured on the cut pieces, recorded in the sheet's json):
# [first row, last row + 1) of the cart with its wheels, [x0, x1) of its body, and the row its near side starts at
CART = {"ew": {"rows": (0, 40), "cols": (4, 44), "front": 20}, "ns": {"rows": (5, 40), "cols": (8, 38), "front": 22}}
RIDE_ORDER = ("ew_back", "ew_front", "ns_back", "ns_front")


def curve_se(rail_ns: np.ndarray) -> np.ndarray:
    """rail_ns bent round the cell's bottom-right corner: it joins the south edge to the east edge."""
    out = np.zeros_like(rail_ns)
    for py in range(T):
        for px in range(T):
            dx, dy = T - (px + 0.5), T - (py + 0.5)
            r = math.hypot(dx, dy)
            t = math.atan2(dy, dx)                         # 0 on the south edge's line, pi / 2 on the east edge's
            sx = int(math.floor(T - r))
            sy = min(T - 1, int(math.floor(T - t / (math.pi / 2) * T)))
            if 0 <= sx < T and 0 <= sy < T:
                out[py, px] = rail_ns[sy, sx]
    return out


def curves(rail_ns: np.ndarray) -> dict[str, np.ndarray]:
    se = curve_se(rail_ns)
    return {"rail_curve_se": se, "rail_curve_sw": se[:, ::-1].copy(), "rail_curve_ne": se[::-1].copy(),
            "rail_curve_nw": se[::-1, ::-1].copy()}


# the rails' metal columns of rail_ns (native px, measured on the cut piece) and how far from the stem edge a thrown
# line's rails stop
RAIL_COLS = (range(8, 17), range(32, 40))
POINTS_GAP = 16


def points(rail_ns: np.ndarray) -> dict[str, np.ndarray]:
    """The points tile in its two states: `points_left` joins north to west, `points_right` north to east."""
    thrown = rail_ns.copy()
    for cols in RAIL_COLS:
        thrown[T - POINTS_GAP:, cols.start:cols.stop, 3] = 0     # rail_ns's bottom rows are a bent curve's stem end
    full, cut = curves(rail_ns), curves(thrown)
    out = {}
    for name, on, off in (("points_left", "rail_curve_nw", "rail_curve_ne"), ("points_right", "rail_curve_ne", "rail_curve_nw")):
        a = cut[off].copy()
        top = full[on][..., 3] > 0
        a[top] = full[on][top]
        out[name] = a
    return out


def steps_ew(steps_ns: np.ndarray) -> dict[str, np.ndarray]:
    """The slipway steps for a ledge beside a bed east or west of it (playtest fix 2026-12-09, CS-L118): the approved
    north-south piece (its treads lit on their north nosing, so it descends south) turned a quarter, so `slipway_steps_e`
    descends east (nosings on the west) and `slipway_steps_w` west. Same px, same palette."""
    return {"slipway_steps_e": np.rot90(steps_ns, 1).copy(), "slipway_steps_w": np.rot90(steps_ns, -1).copy()}


def ruin_hatches(ruins: dict[str, np.ndarray], hatch: np.ndarray) -> dict[str, np.ndarray]:
    """The Undercroft's cellar hatch set into each Melmond ruin's courtyard floor (playtest fix 2026-12-09, CS-L116): the
    ruin's cell (2, 2) with the hatch drawn over it, so the hatch cell keeps the ruin's flags round the boards."""
    out = {}
    for name, ruin in ruins.items():
        cell = ruin[2 * T:3 * T, 2 * T:3 * T].copy()
        on = hatch[..., 3] > 0
        cell[on] = hatch[on]
        out[name.replace("melmond_ruin", "ruin_hatch")] = cell
    return out


def ride(cart: np.ndarray, way: str) -> tuple[np.ndarray, np.ndarray]:
    """(back, front) of a parked cart (`ew` / `ns`), each a 48 x 48 RGBA cell."""
    c = CART[way]
    back = np.zeros_like(cart)
    (y0, y1), (x0, x1) = c["rows"], c["cols"]
    back[y0:y1, x0:x1] = cart[y0:y1, x0:x1]
    front = np.zeros_like(cart)
    front[c["front"]:y1] = back[c["front"]:y1]
    return back, front


def rides(cart_ew: np.ndarray, cart_ns: np.ndarray) -> dict[str, np.ndarray]:
    out = {}
    for way, cart in (("ew", cart_ew), ("ns", cart_ns)):
        out[f"cart_ride_{way}_back"], out[f"cart_ride_{way}_front"] = ride(cart, way)
    return out


def ride_asset(pieces: dict[str, np.ndarray]) -> tuple[bytes, str]:
    """The runtime ride sprite (assets/sprites/cs3_cart_ride.png + .json): the four ride frames side by side at the
    compiled maps' art scale (48 px a cell, the chunks' own; the field draws both at TILE_SIZE / 48)."""
    sheet = np.concatenate([pieces[f"cart_ride_{n}"] for n in RIDE_ORDER], axis=1)
    buf = io.BytesIO()
    Image.fromarray(sheet).save(buf, "PNG", optimize=True)
    meta = {"cell": T, "source": "assets-src/gen/cs3_art_cut.py (cart_ride_* of gen/approved/town/cs3_sites)",
            "frames": {n: [i * T, 0, T, T] for i, n in enumerate(RIDE_ORDER)}}
    return buf.getvalue(), json.dumps(meta, indent=1) + "\n"


def selftest() -> list[str]:
    """A synthetic rail_ns (rails at x 12 and 36, a sleeper every 16 rows from row 8) bent: the south edge's row keeps the rails
    at x 12 and 36, the east edge's column at y 12 and 36, the mirrors join the other corners."""
    bad = []
    r = np.zeros((T, T, 4), np.uint8)
    r[:, 12, :] = r[:, 36, :] = (200, 200, 200, 255)
    r[8::16, 4:44, :] = (150, 90, 40, 255)
    c = curves(r)
    grey = lambda a: set(np.nonzero((a[..., 0] == 200) & (a[..., 3] > 0))[0])  # noqa: E731
    south = set(np.nonzero((c["rail_curve_se"][T - 1, :, 0] == 200))[0])
    east = set(np.nonzero((c["rail_curve_se"][:, T - 1, 0] == 200))[0])
    if not ({12, 36} <= south | {s + 1 for s in south} | {s - 1 for s in south}):
        bad.append(f"rail_curve_se: south edge rails at {sorted(south)}, not 12 and 36")
    if not ({12, 36} <= east | {s + 1 for s in east} | {s - 1 for s in east}):
        bad.append(f"rail_curve_se: east edge rails at {sorted(east)}, not 12 and 36")
    if c["rail_curve_se"][:2, :2, 3].any():
        bad.append("rail_curve_se: art in the far (north-west) corner")
    if not np.array_equal(c["rail_curve_nw"], c["rail_curve_se"][::-1, ::-1]):
        bad.append("rail_curve_nw is not the SE curve turned")
    del grey
    return bad


CLAY = "cs3t_mine_clay"
CLAY_CROP = 3
CLAY_NOTE = (f"the cut clay_sink (2x2) as a ground material for the Deepmine's sink (rails stand on it): its outer "
             f"{CLAY_CROP} px were a smeared band (edge rows repeated), so they are cropped and the tile's wrap seam "
             "repaired on x and y with cs2_tex_ops.repair_x (24 px zones, px copied, never mixed)")


def clay_material(a: np.ndarray) -> np.ndarray:
    """The clay sink as a seamless opaque material (CS-3: Deepmine B3's sink is ground, not a deco)."""
    b = a[CLAY_CROP:a.shape[0] - CLAY_CROP, CLAY_CROP:a.shape[1] - CLAY_CROP].copy()
    if not (b[..., 3] > 0).all():
        raise SystemExit("cs3_art_cut: the clay sink is not opaque inside its smeared border")
    b = O.repair_x(b)[0]
    return np.transpose(O.repair_x(np.transpose(b, (1, 0, 2)))[0], (1, 0, 2))
