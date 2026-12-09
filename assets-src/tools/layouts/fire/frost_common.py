"""Pass CS-4: the Frost Shrine's floors share their ice (M5, `MapData.slick`; design sheet
~/temp/ff-game/cs4/design/site_15.md 3). A field is an ASCII plan: `~` glare ice (ground 2, slick), `o` an ice post on
the ice (a stopper), `b` a snow bank on snow, `.` and every other mark snow flagstones. Each plan was proved with a
slide simulator before it was drawn (CS-L67: every stop slides or walks back to the field's entry, the goals are
reached in the slides the design asks for); the site solver proves it again on the compiled map (S1, S2, S2').
"""
from __future__ import annotations

from cs_fir_common import cs4, plan

LEGEND = {"~": "_", "o": "_", "b": "-", ".": "-"}


def field(f, x0: int, y0: int, rows: list[str], slick: list) -> dict[str, list[tuple[int, int]]]:
    """Carve a field at (x0, y0) (its walls `#` left as they are), place its posts and banks, add its ice to `slick`
    (one rect per run of ice in a row) and return the other marks' cells."""
    legend = {**LEGEND, **{ch: "-" for r in rows for ch in r if ch not in LEGEND and ch not in "#-_%≈W "}}
    marks = plan(f, x0, y0, [r.replace("#", " ") for r in rows], legend)
    for x, y in marks.get("o", []):
        f.deco(cs4("ice_post"), x, y)
    for x, y in marks.get("b", []):
        f.deco(cs4("snow_bank"), x, y)
    for j, r in enumerate(rows):
        i = 0
        while i < len(r):
            if r[i] in "~o":
                k = i
                while k + 1 < len(r) and r[k + 1] in "~o":
                    k += 1
                slick.append([x0 + i, y0 + j, x0 + k, y0 + j])
                i = k + 1
            else:
                i += 1
    return marks
