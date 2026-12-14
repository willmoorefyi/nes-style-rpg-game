"""The CS-3 pack's code-made pieces (gen/cs3_art_cut.py; $TF_WIP_DIR/archive/job-packs/cs3_art_pack/RESULTS.md: three
tries at the curves and two at the riding cart came back unusable, so they are made from approved pieces,
deterministically):

- `rail_curve_se`, `_sw`, `_ne`, `_nw`: the cut `rail_ns` bent round a cell corner. A curve joining two cell edges is
  centred on their shared corner; an output px at radius r and angle t from it samples rail_ns at x = 48 - r (so the
  rails at native x 12 and 36 run on the radii 36 and 12 and meet rail_ns / rail_ew at the cell edges) and at
  y = 48 t / 90 deg (so the sleepers turn radial and the ends keep rail_ns's sleeper phase). Nearest px, no new
  colour, binary alpha. SE is drawn; SW, NE and NW are its mirrors.
- `points_left`, `points_right` (playtest fix 2026-12-09: the render's two frames were the same drawing, a stem from
  the north splitting west and SOUTH, while the Deepmine B3 junction's lines leave north to WEST and north to EAST):
  both curves of the junction cell, `rail_curve_nw` (LEFT) and `rail_curve_ne` (RIGHT); the line not set keeps its
  sleepers but loses its rails' last `POINTS_GAP` px at the stem (the blades thrown away), drawn under the set one.
- `trestle_open_ns`, `_ew` and `trestle_open_curve_se`, `_sw`, `_ne`, `_nw` (playtest fix 2 2026-12-10, CS-L150): the
  deckless trestle over a chasm with a depth layer (Deepmine B2): the rail piece itself, its sleepers open between
  (the deep works show through), with a dark oak stringer under each sleeper end (`STRINGERS`, in the gaps only, in the
  sleepers' own two darkest colours); the curves are `trestle_open_ns` bent as the rail curves are, so every join
  meets the rail pieces' rails and sleeper phase exactly.
- `warden_e_gaze` / `_w`, `gaze_fan_e` / `_w` (playtest fix 4 2026-12-10, CS-L171, rule 26 / 39): the glare out of
  a profile warden's eyes. The eyes are the px where `warden_<e|w>_open` differs from its `_shut` (top cell); the
  warden's gaze cell is its open top cell with `gaze_glare` over it inside a fan from the eyes' front px (half height
  `FAN[0]` there) to the cell edge (`FAN[1]`); the fan is the first lane cell, `gaze_glare` inside the fan's continuation from
  `FAN[1]` to the full cell height at its far edge. `_w` pieces are measured on the `_w` warden (the eyes' left px).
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


SIDE_FLOOR = {"x": 7, "y0": 4, "y": 37}    # the side-steps renders' own floor round the flight (px of the _e piece)


def side_steps(piece: np.ndarray, way: str) -> np.ndarray:
    """The fix1210 side-steps render with its own floor cut away (CS-L148, rule 23): the flagstones west of the flight
    (columns < x below the lintel) and every row from y down, so the map's floor shows round it and the cell has no
    square edge. `way` e as drawn, w mirrored (the flight's foot on the west)."""
    a = piece.copy()
    cols = slice(0, SIDE_FLOOR["x"]) if way == "e" else slice(T - SIDE_FLOOR["x"], T)
    a[SIDE_FLOOR["y0"]:, cols, 3] = 0
    a[SIDE_FLOOR["y"]:, :, 3] = 0
    a[a[..., 3] == 0] = 0
    return a


def _luma(c: np.ndarray) -> np.ndarray:
    c = c.astype(int)
    return (299 * c[..., 0] + 587 * c[..., 1] + 114 * c[..., 2]) // 1000


def ruin_tone(hatch: np.ndarray, ruin: np.ndarray) -> tuple[np.ndarray, int]:
    """The hatch's grey stone rim in the ruin's own stone (playtest fix 2, 2026-12-10, CS-L144): every grey px of the
    hatch (a cool grey: channel spread <= 24 and blue not under red; not green-led: the mist; luma >= 30: the outline and the dark hole kept) takes the
    warm stone colour of the ruin (R over B, spread <= 90: its flags, not its wood or moss) nearest its luma. Only the
    ruin's own colours, so the rim is drawn in the house's palette."""
    rp = ruin[ruin[..., 3] > 0][:, :3].astype(int)
    warm = np.unique(rp[(rp[:, 0] > rp[:, 2]) & (rp.max(1) - rp.min(1) <= 90) & (rp[:, 1] <= rp[:, 0])], axis=0)
    wl = _luma(warm)
    c = hatch[..., :3].astype(int)
    green = (c[..., 1] > c[..., 0]) & (c[..., 1] - c[..., 0] > 6) & (c[..., 1] >= c[..., 2])
    grey = (hatch[..., 3] > 0) & (c.max(-1) - c.min(-1) <= 24) & (c[..., 2] >= c[..., 0]) & ~green & (_luma(c) >= 30)
    out = hatch.copy()
    hl = _luma(c[grey])
    out[grey, :3] = warm[np.abs(hl[:, None] - wl[None, :]).argmin(1)].astype(np.uint8)
    return out, int(grey.sum())


def ruin_hatches(ruins: dict[str, np.ndarray], hatch: np.ndarray,
                 own: dict[str, np.ndarray] | None = None) -> dict[str, np.ndarray]:
    """The Undercroft's cellar hatch set into each Melmond ruin's courtyard floor (playtest fix 2026-12-09, CS-L116): the
    ruin's cell (2, 2) with the hatch drawn over it, so the hatch cell keeps the ruin's flags round the boards. A ruin
    with its own hatch render (`own`, by ruin name: the rose-stone rim drawn for it, CS-L144) takes that as drawn; else
    the grey hatch's rim is recoloured into the ruin's stone (`ruin_tone`)."""
    out = {}
    for name, ruin in ruins.items():
        cell = ruin[2 * T:3 * T, 2 * T:3 * T].copy()
        toned = (own or {}).get(name)
        if toned is None:
            toned, _ = ruin_tone(hatch, ruin)
        on = toned[..., 3] > 0
        cell[on] = toned[on]
        out[name.replace("melmond_ruin", "ruin_hatch")] = cell
    return out


# the stringers' columns of an open trestle (ns; rows for ew), outside the rails at x 10-12 and 34-35
STRINGERS = (range(3, 7), range(41, 45))


def trestle_open(rail: np.ndarray, axis: str) -> np.ndarray:
    """The rail piece with a stringer under both sleeper ends, drawn only where the piece is clear (the gaps)."""
    a = rail.copy()
    op = a[..., 3] > 0
    cols = a[op][:, :3].astype(int)
    lum = cols.sum(1)
    order = np.unique(cols[lum > 60], axis=0)                   # the sleepers' wood, darkest two (not the outline)
    order = order[np.argsort(order.sum(1), kind="stable")]
    dark, mid = order[0], order[min(1, len(order) - 1)]
    outline = cols[np.argmin(lum)]
    v = a if axis == "ns" else np.transpose(a, (1, 0, 2))
    clear = v[..., 3] == 0
    for band in STRINGERS:
        for x in band:
            c = outline if x in (band.start, band.stop - 1) else (mid if x == band.start + 1 else dark)
            v[clear[:, x], x, :3] = c
            v[clear[:, x], x, 3] = 255
    return a if axis == "ns" else np.transpose(v, (1, 0, 2)).copy()


def trestles(rail_ns: np.ndarray, rail_ew: np.ndarray) -> dict[str, np.ndarray]:
    ns = trestle_open(rail_ns, "ns")
    out = {"trestle_open_ns": ns, "trestle_open_ew": trestle_open(rail_ew, "ew")}
    out.update({k.replace("rail_curve", "trestle_open_curve"): v for k, v in curves(ns).items()})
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


# the gaze fan's half heights (native px): at the eyes' front px, at the warden cell's edge (the fan cell's near
# edge); it reaches the cell's full height (T / 2) at the fan cell's far edge
FAN = (3, 13)


def eye_box(open_: np.ndarray, shut: np.ndarray) -> tuple[int, int, int, int]:
    """(x0, x1, y0, y1) inclusive of the px where the open warden's top cell differs from the shut one's."""
    d = np.any(open_[:T] != shut[:T], axis=2)
    ys, xs = np.nonzero(d)
    if not len(xs):
        raise SystemExit("cs3_art_make: the warden's open and shut art do not differ (no eyes)")
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())


def _fan(glare: np.ndarray, cy: float, x_from: int, h0: float, h1: float, x_to: int) -> np.ndarray:
    """`glare` kept inside |y - cy| <= h(x), h linear from h0 at x_from to h1 at x_to (east-going, x_from < x_to)."""
    out = np.zeros_like(glare)
    for x in range(max(0, x_from), T):
        t = 1.0 if x_to == x_from else min(1.0, (x - x_from) / (x_to - x_from))
        h = h0 + (h1 - h0) * t
        for y in range(T):
            if abs(y + 0.5 - cy) <= h:
                out[y, x] = glare[y, x]
    return out


def gaze_fans(glare: np.ndarray, wardens: dict[str, tuple[np.ndarray, np.ndarray]]) -> dict[str, np.ndarray]:
    """`warden_<f>_gaze` (the open warden's top cell with the fan's root over it) and `gaze_fan_<f>` (the first lane cell) for f in e, w; a `_w`
    piece is made east-going on the mirrored warden and mirrored back, so both are drawn by one rule."""
    out = {}
    for f, (op, sh) in sorted(wardens.items()):
        if f == "w":
            op, sh = op[:, ::-1], sh[:, ::-1]
        g = glare if f == "e" else glare[:, ::-1]
        x0, x1, y0, y1 = eye_box(op, sh)
        cy = (y0 + y1 + 1) / 2
        root = _fan(g, cy, x1 + 1, FAN[0], FAN[1], T)
        # the fan cell: from FAN[1] at x 0 to the full half height at its far edge, centred where the root ends and
        # eased to the cell's middle, so the next (full) glare cell joins it
        fan = np.zeros_like(g)
        for x in range(T):
            t = x / (T - 1)
            h = FAN[1] + (T / 2 - FAN[1]) * t
            c = cy + (T / 2 - cy) * t
            for y in range(T):
                if abs(y + 0.5 - c) <= h:
                    fan[y, x] = g[y, x]
        top = op[:T].copy()
        m = root[..., 3] > 0
        top[m] = root[m]
        if f == "w":
            top, fan = top[:, ::-1].copy(), fan[:, ::-1].copy()
        out[f"warden_{f}_gaze"], out[f"gaze_fan_{f}"] = top, fan
    return out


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
