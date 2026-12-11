"""The Melmond Undercroft (cs10): the fonts, their gutters and the rot mist (design sheet
~/temp/ff-game/cs3/design/site_10.md 5; M2 `setFlag` levers, patches).

A font is a wall prop facing south (1x2 on a north face, reached only from the cell below it). Turning its tap sets
`CS10_FONT_<n>`: its patches draw the font flowing, its gutter (a stone channel on the floor, drawn from the font to
its mist bank) wet, and the bank's cells plain floor (the mist gone, nothing left behind, L22). A bank is a floor
area drawn under one mist prop and blocked while the font is dry; it drifts (`MapData.mist`, the ambient drift).
"""
from __future__ import annotations

from cs_ert_common import cs3, deco_at
from sites.site_refusals import refuse

N = 10
FLOW_MS = 2400                              # CS-L146: the font's water reaches the gutter's far end (the patch `flow`)
MIST_REFUSAL = ["The rot mist chokes you back. It fills the way from wall to wall,",
                "and nothing breathing gets through it. Clean water might drive it off."]
MIST_COLORS = [0xadb5a5, 0x394239]          # the cut mist's own greys: a light wisp and a dark heart (15-bit)


def _rows(cells: list[tuple[int, int]]) -> list[list[int]]:
    out: list[list[int]] = []
    for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
        if out and out[-1][0] == y and out[-1][2] == x - 1:
            out[-1][2] = x
        else:
            out.append([y, x, x])
    return out


SIDES = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}


def gutter_piece(sides: set[str]) -> str:
    """The gutter piece for a cell joined on `sides` (playtest fix 2026-12-09, CS-L114): a straight, the T where a
    channel from the north meets a cross channel, and a drain grate at every end (`gutter_end_<d>`: the grate on side
    d, the channel running off the other way). No gutter turns a corner."""
    if sides == {"n", "e", "w"}:
        return "gutter_t"
    if len(sides) == 1:
        (d,) = sides
        end = {"e": "w", "w": "e", "n": "s"}.get(d)
        if end is None:
            raise ValueError(f"no gutter end piece for a channel ending against the {d} side")
        return f"gutter_end_{end}"
    if sides == {"e", "w"}:
        return "gutter_ew"
    if sides == {"n", "s"}:
        return "gutter_ns"
    raise ValueError(f"no gutter piece joins {sorted(sides)}")


def font(f, n: int, x: int, y: int, gutter: list[tuple[int, int]], banks: list[tuple[int, int, int, int]],
         mist: list[dict]) -> str:
    """Font n on the face at (x, y) (its top cell; its foot at y + 1, faced from y + 2), its gutter cells in order
    (straights, the T and the drain at each end chosen by their neighbours, `gutter_piece`) and its banks (inclusive rects). Returns its flag."""
    flag = f"CS{N}_FONT_{n}"
    f.deco(cs3("font_dry", 1, 2), x, y, on_wall=True)
    f.patch(f"cs10_font_{n}", flag, [(x, y), (x, y + 1)], ground="F", objects=[deco_at("font_flowing", x, y, 1, 2, on_wall=True)])
    f.look(x, y + 1, {"condition": flag, "text": ["Clean water runs from the spout. The air round it smells of rain."]},
           {"text": ["A stone font under a bronze spout shaped like a lily. Its basin is dry and furred with grey rot.",
                     "A tap is set under the spout. Turn it?"]}, setFlag=flag, once=True,
           onText=["Far off, pipes knock. Then water, clear and cold, runs from the spout into the basin and down the gutter.",
                   "Where it runs, the mist draws back."])
    wet = []
    cells = set(gutter) | {(x, y + 1)}                # the font's foot feeds the first cell from the north
    inbank = {(bx, by) for x0, y0, x1, y1 in banks for by in range(y0, y1 + 1) for bx in range(x0, x1 + 1)}
    flow = {"from": list(gutter[0]), "ms": FLOW_MS}   # CS-L146: the clean water runs down the gutter, then the mist parts
    for gx, gy in gutter:
        piece = gutter_piece({d for d, (dx, dy) in SIDES.items() if (gx + dx, gy + dy) in cells})
        if (gx, gy) not in inbank:                    # under a bank only the mist shows until it parts
            f.deco(cs3(f"{piece}_dry"), gx, gy, block=False)
        wet.append(deco_at(f"{piece}_wet", gx, gy, block=False))
    open_ = [c for c in gutter if c not in inbank]
    f.patch(f"cs10_gutter_{n}", flag, open_, ground=f.g[gutter[0]], objects=[o for o in wet if (o["x"], o["y"]) in open_], flow=flow)
    for i, (x0, y0, x1, y1) in enumerate(banks):
        bank = [(bx, by) for by in range(y0, y1 + 1) for bx in range(x0, x1 + 1)]
        for c in bank:
            f.g.set(*c, "-")
        parts = [[f"cs3_mist_bank_{by % 2}_{bx % 2}" for bx in range(x0, x1 + 1)] for by in range(y0, y1 + 1)]
        f.deco(parts, x0, y0, behind_rows=0)
        # the drain lies under the mist (CS-L146): its wet piece is the bank's, shown as the bank clears
        f.patch(f"cs10_bank_{n}_{i}", flag, bank, ground="-", objects=[o for o in wet if (o["x"], o["y"]) in bank], flow=flow)
        mist.append({"flag": flag, "rows": _rows(bank), "colors": MIST_COLORS})
        refuse(f, [(x0, y0, x1, y1)], MIST_REFUSAL, unless=flag)   # CS-L172 (rule 38): walked into, it says why
        edge = [(bx, by) for bx, by in bank if any((bx + dx, by + dy) not in bank and f.g[bx + dx, by + dy] in "-_+%"
                                                for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
        for bx, by in edge:                            # every face of the bank answers (and says nothing once clear)
            f.look(bx, by, {"condition": flag, "text": []},
                   {"text": ["Grey-green mist fills the passage from wall to wall. Its breath is sour and thick.",
                             "You cannot go on in it."]})
    return flag

