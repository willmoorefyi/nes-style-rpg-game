"""Pass HW-F (the other weapon families, F1): which hero frames the grip record asks about (oracle-families design
section 4). A library of hero_hw_grip_propose.py; no pixel work, no file.

Two sets, chosen by `propose --profiles`:
  the sword set    (no `--profiles`: pass HW-S, as it was) the frames a sword or katana shows on: every drawn key but
                   the heavy, thrust, flail and punch keys, the bridges and drops hero_drawn.table derives from them,
                   and the aliases (entries that point at their source, never measured).
  a profile set    (`--profiles heavy,thrust,flail,punch`, any of them) only the NEW frames: the three drawn keys of
                   each named attack profile (heavy_raise / _strike / _follow, thrust_draw / _lunge / _recover,
                   flail_wind / _whirl / _snap, punch_chamber / _jab / _recover) and its bridges <p>_b1 .. _b3. A
                   class is asked a profile only when it plays it with a weapon (SEEDS: a family of the profile in
                   its kit; the punch keys of a class without claws are bare hands and need nothing).
A profile's bridges are carried as the slash bridges are: <p>_b2 and <p>_b3 from the profile's keys 2 and 3, <p>_b1
from `ready`. `ready` is a frame of the sword set, which the committed record already answers, so a profile set
does not ask it again: `context` turns the record's two hands into the numbered candidates <p>_b1 carries from
(proposal `source: "record"`; no sheet is drawn for it and `apply --add` never rewrites it).
`apply --add` puts a profile set's labelled frames into the class's existing record file (`added`).
"""
from __future__ import annotations

import json

from gen import hero_drawn as HDR

OTHER_PROFILES = ("heavy_", "thrust_", "flail_", "punch_")
FAMILIES = ("sword", "katana")
# the seed weapon of a profile: the class's first weapon of the first of these families it holds (design section 3:
# "hammer, knife, claw; the recorded grip for the nunchaku"; the red mages' only heavy weapon is the great sword)
SEEDS = {"heavy": ("hammer", "axe", "great_sword"), "thrust": ("knife", "rapier"), "flail": ("nunchaku",),
         "punch": ("claw",)}
HANDS = ("lead", "rear")


def profiles_arg(text: str) -> list[str] | None:
    """`propose --profiles`: None (the sword set) for an empty value, else the named profiles in SEEDS' order."""
    want = [p for p in text.split(",") if p]
    bad = sorted(set(want) - set(SEEDS))
    if bad:
        raise SystemExit(f"hero_hw_grip: unknown profile {', '.join(bad)} (one of {', '.join(SEEDS)})")
    return [p for p in SEEDS if p in want] or None


def profile_of(frame: str) -> str | None:
    """The other attack profile whose key or bridge `frame` is, or None (a frame of the sword set)."""
    p = frame.split("_")[0]
    return p if p in SEEDS and frame.startswith(OTHER_PROFILES) else None


def scope(keys: list[str], profiles: list[str] | None = None) -> dict[str, tuple]:
    """Frame -> ("key",) | hero_drawn.table's ("bridge", A, B, u) | ("drop", A) | ("alias", A), keys first.
    `profiles` None: the sword set. Else the drawn keys and the bridges of those profiles only (a profile with a key
    missing is not drawn: none of its frames); <p>_b1's key A, `ready`, is not among them (`context`)."""
    if profiles is None:
        out: dict[str, tuple] = {k: ("key",) for k in keys if not k.startswith(OTHER_PROFILES)}
        for name, spec in HDR.table(keys).items():
            if not name.startswith(OTHER_PROFILES) and spec[1] in out:
                out[name] = spec
        return out
    have = set(keys)
    drawn = [p for p in profiles if all(f"{p}_{x}" in have for x in HDR.PROFILES[p])]
    names = {f"{p}_{x}" for p in drawn for x in HDR.PROFILES[p]}
    out = {k: ("key",) for k in keys if k in names}
    for name, spec in HDR.table(keys).items():
        if spec[0] == "bridge" and profile_of(name) in drawn:
            out[name] = spec
    return out


def context(rec: dict | None, cls: str, name: str, body: str) -> dict:
    """The proposal entry of frame `name` as the committed record `rec` answers it: one candidate a boxed hand (both
    hands on one box, ruling R10, are one candidate with two seeds), numbered left to right like any frame's, and
    `hands`: the candidate each hand took (None: hidden, or drawn with no box). The record must be of this body."""
    f = ((rec or {}).get("frames") or {}).get(name)
    if not f or f.get("source") == "alias" or f.get("body") != body:
        raise SystemExit(f"hero_hw_grip propose: {cls} {name}: the committed record must answer this frame as the "
                         f"atlas has it ({body}); it has {(f or {}).get('body')!r}")
    cands: list[dict] = []
    for hand in HANDS:
        h = f["hands"][hand]
        if h.get("box") is None:
            continue
        seed = {"from": f"record:{hand}", "at": list(h["fist"]), "moved": 0.0}
        same = next((c for c in cands if c["box"] == h["box"]), None)
        if same:
            same["seeds"].append(seed)
        else:
            cands.append({"fist": list(h["fist"]), "box": list(h["box"]), "px": h["px"], "seeds": [seed]})
    cands.sort(key=lambda c: (c["fist"][0], c["fist"][1]))
    for n, c in enumerate(cands, 1):
        c["n"] = n
    took = {hand: next((c["n"] for c in cands if any(s["from"] == f"record:{hand}" for s in c["seeds"])), None)
            for hand in HANDS}
    return {"body": body, "source": "record", "candidates": cands, "hands": took}


def added(text: str, cls: str, rows: dict[str, str]) -> str:
    """`apply --add`: the record file `text` (hero_hw_grip_apply.dumps: one frame a line) with the frame lines `rows`
    (hero_hw_grip_apply.rows) in it. A frame the file has is replaced where it stands (a second `apply --add`, with
    the adjudicator's answers); the others follow the file's last frame. No other frame's bytes change."""
    end = "\n}}\n"
    if not text.endswith(end) or text.count("\n") < 3:
        raise SystemExit(f"hero_hw_grip apply --add: {cls}: the record is not in `dumps`' form, or has no frame")
    head, *lines = text[:-len(end)].split("\n")
    left = dict(rows)
    kept = [left.pop(next(iter(json.loads("{" + ln.rstrip(",") + "}"))), ln.rstrip(",")) for ln in lines]
    return head + "\n" + ",\n".join(kept + list(left.values())) + end
