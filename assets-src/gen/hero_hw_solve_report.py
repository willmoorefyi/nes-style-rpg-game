"""Pass HW-S (sword hold, WP3): the hold table's file text and the solve report.

  table_text(cls, families, rows, order)   the bytes of assets-src/gen/hero_hw_hold/<cls>.json (one frame a line, the
                                           sheet's frame order, so a row's change is a one-line diff; G14 compares it)
  summary(results)                         the report as data (hero_hw_blade_hold writes it as report.json)
  markdown(results, head)                  the report a person reads: per class the counts of keep / solved / locked /
                                           infeasible rows, every frame whose placement changes with its old and new
                                           angle and layer and the limit it broke, every proposed `front` exception,
                                           every frame with no feasible candidate and why, every frame skipped
                                           (no row) and why; WP5b: every lock row with its `why` (R14: `by solver`),
                                           the `loose_hand` rows (R15); an infeasible frame has no row (R16)
`results` = {cls: hero_hw_solve_class.solve_class's result + {aliases, sources}}.
"""
from __future__ import annotations

import json

from gen import hero_hw_solve as SV

STATUSES = ("keep", "solved", "locked", "infeasible")
VERSION = 1


def table_text(cls: str, families: list[str], rows: dict[str, dict], order: list[str], group: dict | None = None) -> str:
    """HW-F: `group`: a hold group's header keys ({group, mid?, minHead?}; hero_hw_blade.sheet_hold reads them); its
    rows keyed `<frame>@<animation>` follow their frame's plain row."""
    names = [n for n in order if n in rows]
    if group:
        names = sorted(rows, key=lambda k: (order.index(k.split("@")[0]), k))
    head = json.dumps({"class": cls, "version": VERSION, "families": families, **(group or {})})[:-1]
    body = ",\n".join(f"  {json.dumps(n)}: {json.dumps(rows[n])}" for n in names)
    return f'{head}, "frames": {{\n{body}\n}}}}\n'


def _place(p: dict | None) -> str:
    return "none" if p is None else f"{p['a'] * SV.STEP:g} {p['z']} at {p['x']:g},{p['y']:g}"


def _moved(old: dict | None, new: dict | None) -> bool:
    return (old is None) != (new is None) or bool(old and new and (
        old["a"] != new["a"] or old["z"] != new["z"] or abs(old["x"] - new["x"]) > 0.005 or abs(old["y"] - new["y"]) > 0.005))


def summary(results: dict[str, dict]) -> dict:
    """{classes: {cls: {counts, changed, infeasible, proposals, aliases, shapes, sources, skipped, locks, loose}}};
    a `changed` entry = {frame, old, new, angle: the angle changed, why: the limit today's placement broke or why it
    was released}; `locks` = [{frame, at, why, by}] (WP5b: every lock row; `by` solver = ruling R14's), `loose` = the
    frames whose row says `loose_hand` (R15); `skipped` = {frame: why} of every frame without a row (R16's too)."""
    out: dict = {"classes": {}}
    for cls, r in results.items():
        notes = r["frames"]
        changed = [{"frame": n, "old": v["old"], "new": v["new"], "status": v["status"],
                    "angle": bool(v["old"] and v["new"] and v["old"]["a"] != v["new"]["a"]),
                    "why": "; ".join(v["fails"]) or (f"released: {v['unpinned']}" if v["unpinned"] else
                                                     v["why"] if v["status"] == "locked" and v["why"] else
                                                     "none: the point takes its neighbours' offset from the fist (G5)")}
                   for n, v in notes.items() if v["new"] is not None and _moved(v["old"], v["new"])]
        out["classes"][cls] = {
            "counts": {s: sum(1 for v in notes.values() if v["status"] == s) for s in STATUSES},
            "changed": changed,
            "infeasible": [{"frame": n, "why": v["why"], "today": v["old"], "fails": v["fails"]}
                           for n, v in notes.items() if v["status"] == "infeasible"],
            "proposals": r["proposals"], "aliases": r.get("aliases", []),
            "shapes": [n for n, v in notes.items() if v["shapes"]], "sources": r.get("sources", {}),
            "skipped": r.get("skipped", {}),
            "locks": [{"frame": n, "at": {k: r["rows"][n][k] for k in ("x", "y", "a", "z")}, "why": r["rows"][n].get("why"),
                       "by": r["rows"][n].get("by", "hand")} for n in notes if r["rows"].get(n, {}).get("lock")],
            "loose": [n for n in notes if r["rows"].get(n, {}).get("loose_hand")]}
    return out


def markdown(results: dict[str, dict], head: list[str]) -> str:
    s = summary(results)["classes"]
    out = ["# Sword hold solve report (hero_hw_blade_hold.py solve)", "", *head, "",
           "Angles: 0 = screen-left, 90 = up, 180 = right, 270 = down. A placement reads `angle layer at x,y`.", "",
           "## Counts", "",
           "`infeasible` frames have no row (R16); `loose_hand` rows are counted in their own status too (R15); "
           "`no row` counts every frame without a row, aliases included.", "",
           "| class | keep | solved | locked | infeasible | loose_hand | no row | record sources |", "|---|---|---|---|---|---|---|---|"]
    for cls, c in s.items():
        src = ", ".join(f"{k} {n}" for k, n in sorted(c["sources"].items()))
        out.append(f"| {cls} | " + " | ".join(str(c["counts"][k]) for k in STATUSES)
                   + f" | {len(c['loose'])} | {len(c['skipped'])} | {src} |")
    tot = {k: sum(c["counts"][k] for c in s.values()) for k in STATUSES}
    out += ["| all | " + " | ".join(str(tot[k]) for k in STATUSES)
            + f" | {sum(len(c['loose']) for c in s.values())} | {sum(len(c['skipped']) for c in s.values())} | |", "",
            "## Lock rows (R14 `by solver`: the pick breaks only continuity with a neighbour; `by hand`: a set row)", "",
            *([f"- {cls} {e['frame']} ({_place(e['at'])}, by {e['by']}): {e['why']}" for cls, c in s.items() for e in c["locks"]]
              or ["- none"]), "",
            "## Loose hands (R15: solved under the same limits; a blind judge decides if the hand reads as holding)", "",
            *([f"- {cls}: {', '.join(c['loose'])}" for cls, c in s.items() if c["loose"]] or ["- none"]), "",
            "## Frames whose placement changes", "",
            "| class | frame | old | new | angle changed | limit broken today |", "|---|---|---|---|---|---|"]
    for cls, c in s.items():
        out += [f"| {cls} | {e['frame']} | {_place(e['old'])} | {_place(e['new'])} | {'yes' if e['angle'] else 'no'} | {e['why']} |"
                for e in c["changed"]]
    out += ["", "## Proposed `front` exceptions (never applied: the layer follows the hand, D-HW40)", ""]
    props = [f"- {cls} {p['frame']}: a lead-hand fist drawn across the torso; today {'; '.join(p['fails'])}. In front "
             f"today's placement {'meets' if p['passes'] else 'still fails'} H1-H6."
             for cls, c in s.items() for p in c["proposals"]]
    out += props or ["- none"]
    out += ["", "## Frames with no feasible candidate (today's placement stands, no row: R16; design section 5 decides)", ""]
    bad = [f"- {cls} {e['frame']} ({_place(e['today'])}): {e['why']}" + (f". Today: {'; '.join(e['fails'])}" if e["fails"] else "")
           for cls, c in s.items() for e in c["infeasible"]]
    out += bad or ["- none"]
    out += ["", "## Frames with no hold row (skipped: the game draws them as today)", ""]
    out += [f"- {cls} {n}: {why}" for cls, c in s.items() for n, why in c["skipped"].items()] or ["- none"]
    out += ["", "## Alias frames whose placement changes (an alias takes its slash source's row)", ""]
    ali = [f"- {cls} {a['frame']} (= {a['of']}): {_place(a['old'])} -> {_place(a['new'])}"
           for cls, c in s.items() for a in c["aliases"]]
    out += ali or ["- none"]
    out += ["", "## Frames whose placement today differs between art shapes (the ground rule moved some)", ""]
    out += [f"- {cls}: {', '.join(c['shapes'])}" for cls, c in s.items() if c["shapes"]] or ["- none"]
    return "\n".join(out) + "\n"


def alias_notes(data: dict, rows: dict[str, dict]) -> list[dict]:
    """The alias frames whose row differs from what the alias draws today (the longest shape's placement). An alias
    with no row (its source has none) is drawn as today: not a change."""
    out = []
    for alias, src in data.get("aliases", {}).items():
        old = src["todays"][0] if src.get("todays") else None
        new = {k: rows[alias][k] for k in ("x", "y", "a", "z")} if alias in rows else None
        if new is not None and _moved(old, new):
            out.append({"frame": alias, "of": src["of"], "old": old, "new": new})
    return out
