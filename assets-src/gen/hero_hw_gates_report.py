"""Pass HW-S (sword hold, WP4): the gates' output.

  text(head, res)        what `check` prints: per gate the count of failures and, per failure, class, frame, shape,
                         the clause, the measured value and the limit
  write_json(...)        the full result: {head..., gates: {G: {name, status, checks, failures, note}}, cases}
  markdown(head, res)    a summary a person reads: per gate its failures by class and clause and the five worst
`res` = {gate: {name, checks, fails: [{gate, cls, frame, shape, clause, value, limit, why}], reports: [the same
form], note}}. `reports` (rulings R2 and R4) are measured and listed, never failures: `text` prints their count by
clause, the JSON holds every one (`reports`), the markdown their counts by clause and class.
"""
from __future__ import annotations

import json
from pathlib import Path


def status(r: dict) -> str:
    return "fail" if r["fails"] else "skipped" if r["note"].startswith("skipped") else "pass"


def _where(f: dict) -> str:
    return " ".join(str(v) for v in (f["cls"], f["frame"], f["shape"]) if v)


def _line(f: dict) -> str:
    return f"  {_where(f)}: {f['clause']}: measured {f['value']}, limit {f['limit']} ({f['why']})"


def text(head: dict, res: dict) -> str:
    out = [f"hero_hw_gates: {n}" for n in head["notes"]]
    for g, r in res.items():
        note = f" [{r['note']}]" if r["note"] else ""
        out.append(f"{g} {r['name']}: {len(r['fails'])} failure(s) in {r['checks']} check(s){note}")
        out += [_line(f) for f in r["fails"]]
        if r.get("reports"):
            out.append(f"  report-only, not failures: {_by(r['reports'], 'clause')}")
    return "\n".join(out)


def _by(items: list[dict], key: str) -> str:
    """`value n, ...` of the items' `key`, the most frequent first."""
    n: dict[str, int] = {}
    for f in items:
        n[str(f[key])] = n.get(str(f[key]), 0) + 1
    return ", ".join(f"{k} {v}" for k, v in sorted(n.items(), key=lambda t: (-t[1], t[0])))


def write_json(path: Path, head: dict, res: dict, cases: list[dict]) -> None:
    gates = {g: {"name": r["name"], "status": status(r), "checks": r["checks"], "note": r["note"],
                 "failures": r["fails"], "reports": r.get("reports", [])} for g, r in res.items()}
    path.write_text(json.dumps({**head, "gates": gates, "cases": cases}, indent=1) + "\n")


def severity(f: dict) -> float:
    """How far a failure is past its limit, as a share of the limit where both are numbers (for "the worst")."""
    v, lim = f["value"], f["limit"]
    if isinstance(v, (int, float)) and isinstance(lim, (int, float)) and not isinstance(v, bool):
        return abs(v - lim) / max(1.0, abs(lim))
    return 1e9 if v is None else 0.0


def markdown(head: dict, res: dict) -> str:
    out = ["# Sword hold gates (hero_hw_gates.py check)", "", f"Root: `{head['root']}`", f"Records: `{head['records']}`",
           f"Tables: `{head['tables']}`" if head["tables"] else "Mode: today's placements, no hold table",
           f"Classes: {len(head['classes'])} ({', '.join(head['classes'])})", ""]
    if head.get("group"):                               # HW-F: the hold group judged (none: the sword tables)
        out.insert(2, f"Hold group: `{head['group']}`")
    shapes = sorted({s for v in head["shapes"].values() for s in v})
    out += [f"Shapes judged: {', '.join(shapes)}", "", "| gate | status | failures | checks | failing frames | note |",
            "|---|---|---|---|---|---|"]
    for g, r in res.items():
        frames = len({(f["cls"], f["frame"]) for f in r["fails"]})
        out.append(f"| {g} {r['name']} | {status(r)} | {len(r['fails'])} | {r['checks']} | {frames} | {r['note']} |")
    for g, r in res.items():
        if r.get("reports"):                            # R2, R4: listed, not failed
            out += ["", f"## {g} {r['name']}: {len(r['reports'])} report-only (not failures)", "",
                    "By clause: " + _by(r["reports"], "clause"), "By class: " + _by(r["reports"], "cls")]
        if not r["fails"]:
            continue
        out += ["", f"## {g} {r['name']}: {len(r['fails'])} failure(s)", ""]
        by: dict[str, int] = {}
        for f in r["fails"]:
            by[f["clause"]] = by.get(f["clause"], 0) + 1
        out.append("By clause: " + ", ".join(f"{k} {n}" for k, n in sorted(by.items(), key=lambda t: -t[1])))
        cls: dict[str, int] = {}
        for f in r["fails"]:
            cls[str(f["cls"])] = cls.get(str(f["cls"]), 0) + 1
        out.append("By class: " + ", ".join(f"{k} {n}" for k, n in sorted(cls.items(), key=lambda t: -t[1])))
        sh: dict[str, int] = {}
        for f in r["fails"]:
            if f["shape"]:
                sh[f["shape"]] = sh.get(f["shape"], 0) + 1
        if sh:
            out.append("By shape: " + ", ".join(f"{k} {n}" for k, n in sorted(sh.items(), key=lambda t: -t[1])))
        out += ["", "The five worst:", ""]
        seen, worst = set(), []
        for f in sorted(r["fails"], key=severity, reverse=True):     # one line a frame and clause
            key = (f["cls"], f["frame"], f["clause"])
            if key not in seen:
                seen.add(key)
                worst.append(f)
        out += [f"- {_where(f)}: {f['clause']}: measured {f['value']}, limit {f['limit']}. {f['why']}" for f in worst[:5]]
    return "\n".join(out) + "\n"
