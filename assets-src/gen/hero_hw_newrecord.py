"""Pass RA (RA-I-108): `record` of a new-class recipe (the form: hero_hw_newclass.py) and the class block's writer.

`build` tracks every sheet of a pack whose rod drawing and bare copy are in `out/` and makes each sheet's recipe row.
A sheet recorded before keeps what was set by hand on its row (hero_hw_newcopy.carry_hand_set: every field `record`
does not write, and the hand-set values of the ones it does, while the render they were set for is the same file).
`dump` writes the class's block of hero_hw.yaml and puts the block's YAML comments back on the lines they stood on
(a comment whose line is gone is named in the report, never dropped silently).

The selftest records a made-up class twice from one pack, with every hand-set field set between the two, and compares
the two recipes field by field; then once more with a changed render (its hand-sets go, each named).
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

import yaml

from gen import hero_hw_newcopy as NCP
from gen import hero_hw_newgroups as NG

HERE = Path(__file__).resolve().parent
JOBS = {"A": "a1", "W": "w", "C": "c", "D": "d", "E": "e"}
LAYOUT_KEYS = ("keys", "boxes", "grips", "scale", "canvas")
_KEY = re.compile(r"^(\s*)((?:- )*)(?:([^\s#'\"{\[][^:#]*|'[^']*'|\"[^\"]*\"):(?=\s|$))?")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _split(ln: str) -> tuple[str, str]:
    """(the line's YAML, its comment from the `#` on): a `#` inside quotes or not after a blank is no comment."""
    q = None
    for i, ch in enumerate(ln):
        if q:
            q = None if ch == q else q
        elif ch in "'\"":
            q = ch
        elif ch == "#" and (i == 0 or ln[i - 1] in " \t"):
            return ln[:i].rstrip(), ln[i:].rstrip("\n")
    return ln.rstrip("\n").rstrip(), ""


def _depth(code: str) -> int:
    """The flow brackets the line leaves open (outside quotes)."""
    q, d = None, 0
    for ch in code:
        if q:
            q = None if ch == q else q
        elif ch in "'\"":
            q = ch
        else:
            d += (ch in "{[") - (ch in "}]")
    return d


def paths(lines: list[str]) -> list[tuple | None]:
    """Each line's place in the block: the keys and list indexes down to the line's own key (None: a comment-only,
    blank or continuation line). `renders: / - bare:` is (cls, 'renders', 0, 'bare')."""
    out, stack, open_ = [], [], 0          # stack: (column, key or list index)
    for ln in lines:
        code, _c = _split(ln)
        m = _KEY.match(code) if code.strip() and open_ <= 0 else None
        open_ = max(0, open_) + _depth(code)
        if not m or not (m.group(2) or m.group(3)):
            out.append(None)
            continue
        ind, dashes = len(m.group(1)), len(m.group(2)) // 2
        for d in range(dashes):            # each `- ` is the next item of the list at its column
            col = ind + 2 * d
            while stack and stack[-1][0] > col:
                stack.pop()
            last = stack.pop()[1] if stack and stack[-1][0] == col and isinstance(stack[-1][1], int) else -1
            stack.append((col, last + 1))
        if m.group(3) is not None:
            col = ind + 2 * dashes
            while stack and stack[-1][0] >= col:
                stack.pop()
            stack.append((col, m.group(3).strip().strip("'\"")))
        out.append(tuple(v for _c2, v in stack))
    return out


def keep_comments(old: list[str], new: list[str]) -> tuple[list[str], list[str]]:
    """(the `new` block with the `old` block's comments on the lines of the same place, the comments left out). A
    comment at a line's end goes to that line's end (one on a wrapped line's later part: to its first line's);
    comment lines above a line go above it, at its indent."""
    at: dict[tuple, int] = {}
    for i, p in enumerate(paths(new)):
        if p is not None:
            at.setdefault(p, i)
    tail: dict[int, str] = {}
    above: dict[int, list[str]] = {}
    lost, pend, cur = [], [], None
    for ln, p in zip(old, paths(old)):
        code, com = _split(ln)
        if p is None:
            if com and not code.strip():
                pend.append(com)
            elif com and cur in at and at[cur] not in tail:
                tail[at[cur]] = com
            elif com:
                lost.append(com)
            continue
        cur = p
        if p not in at:
            lost += pend + ([com] if com else [])
        else:
            above.setdefault(at[p], []).extend(pend)
            if com:
                tail[at[p]] = com
        pend = []
    lost += pend
    out = []
    for i, ln in enumerate(new):
        ind = ln[:len(ln) - len(ln.lstrip())]
        out += [f"{ind}{c}\n" for c in above.get(i, [])]
        out.append(ln.rstrip("\n") + f"   {tail[i]}\n" if i in tail else ln)
    return out, lost


def dump(cls: str, rec: dict, path: Path | None = None) -> list[str]:
    """Write the class's block of hero_hw.yaml (the other classes' text stays byte for byte; this class's comments are
    put back where their lines still are). Blocks are top-level keys in id order. Returns the report: the comments
    whose line is gone."""
    from gen import hero_hw as H
    path = path or H.RECIPES
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    tops = [(i, ln.split(":")[0]) for i, ln in enumerate(lines) if re.match(r"^[A-Za-z_][\w]*:", ln)]
    block = yaml.safe_dump({cls: rec}, sort_keys=True, width=120, default_flow_style=None).splitlines(keepends=True)
    at = next((k for k, (_i, n) in enumerate(tops) if n >= cls), len(tops))
    start = tops[at][0] if at < len(tops) else len(lines)
    end, lost = start, []
    if at < len(tops) and tops[at][1] == cls:
        end = tops[at + 1][0] if at + 1 < len(tops) else len(lines)
        block, lost = keep_comments(lines[start:end], block)
    path.write_text("".join(lines[:start] + block + lines[end:]))
    return [f"{cls}: comment not kept (its line is gone): {c}" for c in lost]


def build(cls: str, pack: Path, rec: dict, fallback_group: str | None = None, shared: bool = False,
          root: Path = HERE) -> list[str]:
    """`rec` (the class's recipe, {"renders": []} when new) takes every sheet of `pack` whose rod drawing and bare
    copy are in out/ (`shared`: hero_hw_newgroups.py); the files are copied under `root`. Returns the report."""
    from PIL import Image
    from gen import hero_hw as H
    from gen import monster_sheet_cut as C
    lays = {p.stem.split("_", 1)[1]: json.loads(p.read_text()) for p in sorted(pack.glob("layout_*.json"))}
    lays = {s: lay for s, lay in lays.items() if s in JOBS}      # (a fix render's layout: hero_hw_newfix.py)
    if not lays:
        raise SystemExit(f"{pack}: no layout_<sheet>.json")
    nc = [lay.get("newclass") or {} for lay in lays.values()]
    figs = [f for n in nc for f in (n.get("figures") or {}).values()]
    base = nc[0].get("base_group", "sword")
    groups = [base] + sorted(({g for f in figs for g in [*(f.get("copies") or []), f.get("rod")] if g}
                              | {g for n in nc for m in (n.get("moves") or {}).values() for g in m.get("groups") or []}) - {base})
    moves = [m for n in nc for m in (n.get("moves") or {})]
    rec.update({"form": "newclass", "scheme": "rod", "base": base, "groups": groups, "moves": moves,
                "sheets": sorted(lays), **({"fallback_group": fallback_group} if fallback_group else {}),
                **({"shared_rod": True} if shared else {})})
    dest = root / "user_art" / cls / "hw"
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for s, lay in sorted(lays.items()):
        src, bare = pack / "out" / f"{s}.png", pack / "out" / f"{s}-bare.png"
        if not (src.exists() and bare.exists()):
            out.append(f"{cls}: sheet {s}: not rendered yet ({'no rod drawing' if not src.exists() else 'no bare copy'})")
            continue
        job = JOBS[s]
        files = {"": src, "-bare": bare}
        want = sorted({g for f in (lay["newclass"].get("figures") or {}).values() for g in f.get("copies") or []})
        if shared:      # the rule's kept copies, where the pack has the file
            want, skip = NG.kept_copies(want, base, s, pack)
            out += [f"{cls}: sheet {s}: group copies not read ({', '.join(skip)}): placed from the base rod (sharedRod)"] if skip else []
        files.update({f"-rod_{g}": pack / "out" / f"{s}-rod_{g}.png" for g in want
                      if (pack / "out" / f"{s}-rod_{g}.png").exists()})
        put = {}
        for suffix, f in files.items():
            d = dest / f"hw-{cls}-{job}{suffix}.png"
            if not d.exists() or _sha(d) != _sha(f):
                shutil.copyfile(f, d)
            put[suffix] = {"file": str(d.relative_to(root)), "sha256": _sha(d)}
        for suffix in [x for x in put if x != "-bare"]:      # a dull marker: the render's own tolerance, recorded
            tol = NCP.marker_tol(*(C.render_rgb(Image.open(root / put[x]["file"])) for x in (suffix, "-bare")))
            if tol:
                put[suffix]["marker_tol"] = tol
                out.append(f"{cls}: sheet {s}{suffix}: dull rod colours, read with marker_tol {tol:g}")
        row = {"job": job, "sheet": s, **put[""], "tool": H.TOOL, "marker": "rod", "copies": want,
               "bare": {**put["-bare"], "keys": list(lay["keys"])},
               "layout": {**{k: lay[k] for k in LAYOUT_KEYS}, "grips": NCP.layout_grips(lay),
                          "model_heights": NCP.guide_heights(lay, root / "approved")},
               **NCP.row_extras(lay)}
        if shared:
            row["key_copies"] = {x: [g for g in v if g in want] for x, v in row["key_copies"].items()}
        kg = {x: f["rod"] for x, f in (lay["newclass"].get("figures") or {}).items()
              if f.get("rod") not in (None, lay["newclass"].get("base_group", "sword"))}
        if kg:      # keys whose rod drawing holds another group's rod than the base (a move of that group)
            row["key_groups"] = kg
        rods = {g: put[f"-rod_{g}"] for g in want if f"-rod_{g}" in put}
        if rods:
            row["rods"] = rods
        old = next((r for r in rec["renders"] if r["job"] == job), {})
        out += NCP.carry_hand_set(old, row, f"{cls}: sheet {s}")     # what was set by hand on the sheet's row stays
        rec["renders"] = sorted([r for r in rec["renders"] if r["job"] != job] + [row], key=lambda r: r["job"])
        out.append(f"{cls}: sheet {s} -> job {job}: rod drawing, bare copy"
                   + "".join(f", {g} copy" for g in rods) + "".join(f"; NO {g} copy yet" for g in want if g not in rods))
    return out


def record(cls: str, pack: Path, fallback_group: str | None = None, shared: bool = False) -> list[str]:
    """Track every sheet whose rod drawing and bare copy are in out/ (`shared`: hero_hw_newgroups.py); the report."""
    from gen import hero_hw as H
    rec = H.recipes().get(cls) or {"renders": []}
    out = build(cls, pack, rec, fallback_group, shared)
    return out + dump(cls, rec)



def selftest() -> list[str]:
    from gen import hero_hw_newrecord_selftest as T
    return T.selftest()
