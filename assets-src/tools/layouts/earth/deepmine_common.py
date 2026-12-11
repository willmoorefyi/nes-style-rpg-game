"""The Duergar Deepmine (cs09): the rails and the blasting its four floors share (design sheet
~/temp/ff-game/cs3/design/site_09.md 5; M5 rails, M2 levers with `requiredFlag`).

A rail line is drawn cell by cell along its path from the pack's pieces: straights, the four curves, trestles where
the line crosses a chasm or the clay sink (rail-only cells: void ground, blocked to walking), a parked cart on its
boarding cell (the only cells with a cart are the ones that ride) and a buffer stop with a spent cart on the cell past
its end (blocking). Over a chasm with depth layers (`open_trestle`, B2 since playtest fix 2, CS-L150) the void stays
void under the rails and the trestle is the deckless open kind, straights and real curves (`trestle_open_*`), so the
deep works show between its sleepers. `line()` also returns the `MapData.conveyors` record. A cave-in is a 2x2 rock fall filling a
2-wide passage; the charges from the magazine open it (a `requiredFlag` lever, a floor patch on its own flag).
"""
from __future__ import annotations

from cs_ert_common import WALL, cs3, deco_at

N = 9
CHARGES = f"CS{N:02d}_CHARGES"
DIRS = {(1, 0): "e", (-1, 0): "w", (0, 1): "s", (0, -1): "n"}


def _piece(a: str | None, b: str | None) -> str:
    """The rail piece joining the cell edges a and b (n e s w; None at a line's end: a straight)."""
    pair = {a, b} - {None}
    if pair <= {"e", "w"}:
        return "rail_ew"
    if pair <= {"n", "s"}:
        return "rail_ns"
    return "rail_curve_" + "".join(sorted(pair, key="nsew".index))


def line(f, lid: str, path: list[tuple[int, int]], *, flag: str | None = None, back: bool = False,
         rail_only: set[tuple[int, int]] = frozenset(), buffer: bool = True, skip: set[tuple[int, int]] = frozenset(),
         cart: bool = True, open_trestle: bool = False) -> dict:
    """Draw a line and return its conveyor record. `rail_only` cells are void under a trestle; `skip` cells are drawn
    by another line (a shared stem) or by the points."""
    g = f.g
    for i, (x, y) in enumerate(path):
        if (x, y) in skip:
            continue
        prev = DIRS.get((path[i - 1][0] - x, path[i - 1][1] - y)) if i else None
        nxt = DIRS.get((path[i + 1][0] - x, path[i + 1][1] - y)) if i + 1 < len(path) else None
        on_clay = g[x, y] == "~"                       # B3's clay sink: rails stand on it, blocked by the clay
        kw = {"on_water": True, "block": False} if on_clay else {"block": False}   # the clay itself blocks
        if i == 0 and not cart:                        # a cart parked by another line's start (a shared cell)
            continue
        if i == 0:                                     # the parked cart, drawn on its rails
            axis = "ew" if nxt in ("e", "w") else "ns"
            f.deco(cs3(f"cart_parked_{axis}"), x, y, block=False)
        elif (x, y) in rail_only and open_trestle:     # CS-L150: the open trestle over the depth void, blocking
            f.deco(cs3(_piece(prev, nxt).replace("rail_curve", "trestle_open_curve").replace("rail_", "trestle_open_")),
                   x, y, behind_rows=0, on_void=True)
        elif (x, y) in rail_only and not on_clay:      # a trestle over the chasm: its own art, blocking
            g.set(x, y, "-")
            axis = "ew" if {prev, nxt} <= {"e", "w", None} else "ns"
            f.deco(cs3(f"trestle_{axis}"), x, y, behind_rows=0)
        else:
            f.deco(cs3(_piece(prev, nxt)), x, y, **kw)
    if buffer and len(path) > 1:
        (ax, ay), (bx, by) = path[-2], path[-1]
        d = DIRS[(bx - ax, by - ay)]
        f.deco(cs3(f"buffer_{d}"), bx + (bx - ax), by + (by - ay), behind_rows=0)
    rec = {"id": lid, "path": [list(c) for c in path], "ride": "cart"}
    if flag:
        rec["requiredFlag"] = flag
    if back:
        rec["back"] = True
    return rec


def footbridge(f, path: list[tuple[int, int]], *, buffer: bool = True) -> list[tuple[int, int]]:
    """A haulage line with no cart left, walked on foot (B4's Heart line, playtest fix 3, CS-L152): the rail pieces on
    the floor cells of `path`, the open trestle (`trestle_open_*`, the B2 pieces) on its depth-void cells, each of those
    walkable (`walk_cells`: the sleepers carry a walker), and a buffer stop past its first cell. Returns the void cells
    it crosses."""
    g = f.g
    over = []
    for i, (x, y) in enumerate(path):
        prev = DIRS.get((path[i - 1][0] - x, path[i - 1][1] - y)) if i else None
        nxt = DIRS.get((path[i + 1][0] - x, path[i + 1][1] - y)) if i + 1 < len(path) else None
        piece = _piece(prev, nxt)
        if g[x, y] == "x":
            f.deco(cs3(piece.replace("rail_curve", "trestle_open_curve").replace("rail_", "trestle_open_")), x, y,
                   behind_rows=0, on_void=True, walk_cells=[[0, 0]])
            over.append((x, y))
        else:
            f.deco(cs3(piece), x, y, block=False)
    if buffer and len(path) > 1:
        (ax, ay), (bx, by) = path[1], path[0]
        f.deco(cs3(f"buffer_{DIRS[(bx - ax, by - ay)]}"), bx + (bx - ax), by + (by - ay), behind_rows=0)
    return over


def board(f, x: int, y: int, *lines: str) -> None:
    """A painted signboard by a line's cart (its own text), a standing 1x2 prop answering from its foot."""
    f.deco(cs3("rail_signboard", 1, 2), x, y, behind_rows=0)
    f.look(x, y + 1, *lines)


CART_LOOK = ("An ore cart on the rails, its brake off.", "Climb in, and it runs down the line to the buffers.")


def cavein(f, name: str, x: int, y: int) -> str:
    """A 2x2 rock fall at (x, y) (the passage it fills is exactly 2 wide), blasted by `CS09_BLAST_<name>`; its lever
    is on the fall's two west cells (faced from the west) needing the charges. Returns the flag."""
    flag = f"CS{N:02d}_BLAST_{name}"
    cells = [(x + i, y + j) for j in (0, 1) for i in (0, 1)]
    for c in cells:
        f.g.set(*c, "-")
    f.deco(cs3("cavein_whole", 2, 2), x, y, behind_rows=0)
    f.patch(f"cs09_{name.lower()}_blasted", flag, cells, ground="-",
            objects=[deco_at("cavein_blasted", x, y, 2, 2, block=False)])
    lines = dict(requiredFlag=CHARGES, setFlag=flag, once=True, shake=700,
                 blockedText=["The tunnel is choked with fallen rock. Drill holes have been bored into it, painted round in red.",
                              "Someone meant to blast it."],
                 onText=["You pack the holes and light the fuse, and get well back.",
                         "The fall comes down in a roar of dust. The tunnel is clear."])
    for cx, cy in cells:
        f.look(cx, cy, {"condition": flag, "text": []},
               {"text": ["Drill holes in the rock, painted round in red. A charge fits each one.", "Set the charges?"]}, **lines)
    return flag


def powder_cache(f, x: int, y: int) -> None:
    """The magazine's powder cache (2x2 standing), a `setFlag` lever on its foot: the charges."""
    f.deco(cs3("powder_cache_full", 2, 2), x, y, behind_rows=0)
    f.patch("cs09_charges_taken", CHARGES, [(x + i, y + j) for j in (0, 1) for i in (0, 1)], terrain=WALL,
            objects=[deco_at("powder_cache_taken", x, y, 2, 2, behind_rows=0)])
    for i in (0, 1):
        f.look(x + i, y + 1, {"condition": CHARGES, "text": ["The hook is empty. The kegs are too heavy to carry."]},
               {"text": ["A rack of powder kegs, dry under oiled canvas. A satchel of made-up charges hangs on the hook.",
                         "Take the charges?"]}, setFlag=CHARGES, once=True,
               onText=["You sling the satchel over your shoulder.", "Enough for every fall in the mine, by the ledger."])
