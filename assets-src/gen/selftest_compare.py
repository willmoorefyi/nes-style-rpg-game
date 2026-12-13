"""`selftest.py --compare A B` (TS2 follow-up): two `--report` files, the serial reference and a pooled run, give the
same sections in the same order, each with the same output, FAIL lines and ok count. Masked: the wall clock in ledger
rows and temp dir names (they change from run to run); not compared: Python warning lines (see `_split_warnings`).
Exit 1 on any difference."""
from __future__ import annotations

import json
import re

_VOLATILE = [(re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d"), "<ts>"),       # ledger rows' wall clock
             (re.compile(r"tmp[a-z0-9_]{8}"), "<tmp>")]                        # a temp dir name cut short in a line
_WARNING = re.compile(r"^\S+\.py:\d+: \w*Warning: ")


def _split_warnings(out: str) -> tuple[str, list[str]]:
    """A section's output without its Python warning lines (a `file:line: XWarning: text` line and the source line
    under it), and those lines. They are not compared: numpy's RuntimeWarnings from matmul under macOS Accelerate (the
    spurious FP flags of monster_sheet_review.py:27) come and go with the process's history, so a section in a fresh
    worker can show none where the long serial process showed three."""
    keep, warns, lines, i = [], [], out.split("\n"), 0
    while i < len(lines):
        if _WARNING.match(lines[i]):
            warns.append(lines[i])
            if i + 1 < len(lines) and lines[i + 1].startswith("  "):
                i += 1
        else:
            keep.append(lines[i])
        i += 1
    return "\n".join(keep), warns


def _steady(text):
    if isinstance(text, list):
        return [_steady(t) for t in text]
    if isinstance(text, str):
        for rx, sub in _VOLATILE:
            text = rx.sub(sub, text)
    return text


def compare(a_path: str, b_path: str) -> int:
    """Two --report files: the same sections in the same order, each with the same output, FAILs and ok count (the
    wall clock in ledger rows and temp dir names, which change from run to run, masked)."""
    a, b = (json.load(open(p))["sections"] for p in (a_path, b_path))
    diffs = []
    if [r["key"] for r in a] != [r["key"] for r in b]:
        diffs.append("the section lists differ")
    notes = []
    for ra, rb in zip(a, b):
        (oa, wa), (ob, wb) = _split_warnings(ra["out"]), _split_warnings(rb["out"])
        if wa != wb:
            notes.append(f"{ra['key']}: Python warnings {len(wa)} vs {len(wb)} (not compared)")
        for f, va, vb in (("out", oa, ob), ("fails", ra["fails"], rb["fails"]), ("oks", ra["oks"], rb["oks"])):
            if _steady(va) != _steady(vb):
                diffs.append(f"{ra['key']}: {f} differs")
    if notes:
        print("\n".join(notes))
    print("\n".join(diffs) or f"same: {len(a)} sections, {sum(r['oks'] for r in a)} ok, "
                                 f"{sum(len(r['fails']) for r in a)} FAIL, every other output line equal")
    return 1 if diffs else 0
