"""Pass HW-S (sword hold, WP4): the gates of one class's hold table, on prepared data. No file is opened here.

  judge(intent, c) -> {gate: {"checks": n, "fails": [{gate, cls, frame, shape, clause, value, limit, why}],
                              "reports": [the same form: measured and listed, never a failure (ruling R2)]}}

`c` is one class of hero_hw_gates_data.load (the selftest builds a synthetic one). The gates judged here, with the
design's section 6 and the WP4 amendments:

  G2 hilt in fist, G3 wrist, G7 ground, G6 visible, G15 depth: hero_hw_gates_rules / hero_hw_gates_blade (the
      solver's own limits), at the placement the twin draws, for every art shape. G2 also: a hidden hand's weapon is
      on `back`. G7 also: the runtime ground rule leaves the hold where the row put it (`moved`).
  G4 intent: the row's angle is inside its frame's window (hero_hw_solve_intent.static_ok, relative_ok against the
      rows of the frames the window names) and, on the strike, on the line of the sword arm (rules.arm); or the row is
      `lock` with a `why`. An alias row is its source's row.
  G5 continuity: hero_hw_solve_intent.step_fault for every pair of neighbours in playback (loops closed) that holds
      the weapon in the same hand. WP5: a frame the solver skipped (no row; hero_hw_solve_inputs) stays in the
      sequence at the placement the game draws there today, as the solver read it, so its neighbours are judged
      against what is drawn and two frames that are not neighbours are never paired across it. WP5b: so does a
      frame left without a row because it stayed infeasible (ruling R16). Ruling R14: a step one of whose two rows is
      a `lock` row is listed (`reports`), not failed: the blind judges rule on the strip; hard between unlocked rows.
  G8 mask: see `_mask`.
  G9 layer: the row's `z` is the weapon hand's layer, or the frame's weaponHands `z` exception (which needs its
      `why`), or ruling R5's one layer of `ready` and `idle_b` where the animations that show `ready` draw it on
      different layers today, or (HW-F, R24) `front` where the group may hold the frame there (rules.front_hold);
      any other layer needs a `lock` row with a `why`. One weapon hand a frame across the animations showing it.
      An alias frame is its source's picture: held to its source's layer rule (and in the same hand).
  G10 parity, the twin's side: the twin places every art shape at the row's point, angle and layer; a sheet built
      with `bladeHold` carries the table's rows; the over cell is the cell the cutter gives (its px on / off).
      The runtime's side is tests/data/hwBladeGates.test.ts (every case of `cases`) and hwBladeHoldParity.test.ts.
In `today` mode (no table: what a checkout draws now) only G2-G7 and G15 are judged, at the twin's own placements.
HW-F (the weapon families): the rules of one placement are the hold group's handling model's (hero_hw_gates_rules
frame_faults, intent_faults, shape_faults), a sword's exactly as before. G4 `plant`: an unlocked row is planted
exactly when its frame's rule says so; G8 `empty`: the over cell may hold px another table of the sheet cut, or
(F4) the frame's row of another animation (`ready@walk` in front, `ready` behind: the knight).
"""
from __future__ import annotations

import numpy as np

from gen import hero_hw_gates_blade as GB
from gen import hero_hw_gates_rules as GR
from gen import hero_hw_solve as SV
from gen import hero_hw_solve_intent as SI

TABLE_GATES = ("G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G15")
TODAY_GATES = ("G2", "G3", "G4", "G5", "G6", "G7", "G15")


def pieces(m: np.ndarray) -> int:
    """8-connected pieces of a bool mask."""
    todo, n = {(int(y), int(x)) for y, x in zip(*np.nonzero(m))}, 0
    while todo:
        n += 1
        stack = [todo.pop()]
        while stack:
            y, x = stack.pop()
            for q in ((y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                if q in todo:
                    todo.remove(q)
                    stack.append(q)
    return n


def _rect(shape: tuple, box: list, grow: int = 0) -> np.ndarray:
    (x0, y0, x1, y1), out = (int(v) for v in box), np.zeros(shape, bool)
    out[max(0, y0 - grow):y1 + 1 + grow, max(0, x0 - grow):x1 + 1 + grow] = True
    return out


def _mask(lim: dict, c: dict, name: str, fr: dict, row: dict):
    """G8 of one row, as (clause, value, limit, why). The over cell (the px drawn over a `front` weapon):
      empty    it has px exactly when the row is `front` and the hand is drawn, and the row's `over` says so
      body     (a built sheet) its px are the body cell's px at the same place
      box      every px is inside the fist box grown 1 px or an `over_extra` rect
      px       `min` to `max` px (`maxExtra` with an `over_extra` region); `max` is 121 since ruling R3 (a 9 px box
               grown 1 px)
      piece    the fist's part is one 8-connected piece; so is each `over_extra` region's. Ruling R17: on a
               `two_hand` row each fist is a piece: the weapon fist's own px, and the second fist's rect less them;
               `px` is then judged a fist (`min` to `max` each), not on the two together
      two_hand (R17) hero_hw_gates_blade.two_hand: a hand-set lock with a `why`, two fists that touch, a rect on the
               second fist
      colour   at least `colour` of the fist's px are hand-colour px (the sheet's `hand_colours`). The rest of a
               correct mask is the fist's outline and highlight, which touch a hand-colour px by the way the mask is
               cut; so "px that touch a hand-colour px" is 100 % of any cut mask and gates nothing, and the share of
               true hand-colour px is kept, at a calibrated threshold (hero_hw_intent.yaml limits.mask; amendment 4)
      solver   it is the mask the solver judged the placement with (`fmask`), so G6 and G15 saw what is drawn"""
    over, want = c["over"][name], row["z"] == "front" and not fr["hidden"]
    n = int(over.sum())
    base = name.split("@")[0]      # HW-F: one cell a frame: it may be another group's row's, or `<frame>@<anim>`'s
    if n and not want and not row.get("over") and (base in c.get("over_other", ()) or any(
            k != name and k.split("@")[0] == base and r.get("over") for k, r in c["rows"].items())):
        return
    if bool(n) != want or bool(row.get("over")) != want:
        yield "empty", n, "px exactly on a front, drawn hand", (f"`over` {bool(row.get('over'))}, {n} px, on `{row['z']}`"
                                                                + (" with a hidden hand" if fr["hidden"] else ""))
        return
    if not want:
        return
    if name in c.get("over_rgba", {}) and not (c["over_rgba"][name][over] == c["cells"][name][over]).all():
        yield "body", None, "the body cell's px", "the over cell's px are not the body cell's px at the same place"
    box, extra = (fr["rec"] or {}).get("box"), fr.get("extra") or []
    fist = over & _rect(over.shape, box, 1) if box else np.zeros_like(over)
    two = bool(row.get("two_hand")) and fr.get("xmask") is not None
    if two:
        fist &= ~fr["xmask"]                           # R17: the second fist's px inside the box are its own piece
    rects = [_rect(over.shape, e["rect"]) for e in extra]
    out = over & ~fist
    for r in rects:
        out &= ~r
    if out.any():
        yield "box", int(out.sum()), 0, f"{int(out.sum())} px outside the fist box grown 1 px and the `over_extra` rects"
    cap = lim["max"] if two or not extra else lim["maxExtra"]
    for what, k in [("the fist: ", int(fist.sum())), ("the second fist: ", n - int(fist.sum()))] if two else [("", n)]:
        if not lim["min"] <= k <= cap:
            yield "px", k, [lim["min"], cap], f"{what}{k} px (needs {lim['min']} to {cap})"
    for what, part in [("the fist", fist)] + [(f"`over_extra` {e['rect']}", over & r & ~fist) for e, r in zip(extra, rects)]:
        k = pieces(part)
        if k != 1:
            yield "piece", k, 1, f"{what} is in {k} pieces"
    raw = float((fist & c["raw"][name]).sum()) / max(1, int(fist.sum()))
    if raw < lim["colour"]:
        yield "colour", round(raw, 3), lim["colour"], f"{raw:.0%} of the fist's px are hand-colour px"
    if "fmask" in fr and not (over == fr["fmask"]).all():
        d = int((over != fr["fmask"]).sum())
        yield "solver", d, 0, f"{d} px differ from the mask the solver judged with"
    if c["cut"].get(name) is not None and not (over == c["cut"][name]).all():
        yield "cut", int((over != c["cut"][name]).sum()), 0, "the over cell is not the cell hero_hw_blade.over_mask cuts"


def judge(intent: dict, c: dict) -> dict:
    cls, data, rows, table = c["cls"], c["data"], c["rows"], c["mode"] == "table"
    ctx, lim, frames, aliases = data["ctx"], intent["limits"], data["frames"], data.get("aliases", {})
    res = {g: {"checks": 0, "fails": [], "reports": []} for g in (TABLE_GATES if table else TODAY_GATES)}

    def add(gate: str, frame: str, clause: str, value, limit, why: str, shape: str | None = None,
            report: bool = False) -> None:
        if gate in res:
            res[gate]["reports" if report else "fails"].append(
                {"gate": gate, "cls": cls, "frame": frame, "shape": shape, "clause": clause, "value": value,
                 "limit": limit, "why": why})

    def count(gate: str, n: int = 1) -> None:
        if gate in res:
            res[gate]["checks"] += n

    def faults(frame: str, it) -> None:
        for f in it:                                    # a `report` fault (G6's guard clause, R2) is listed, not failed
            add(f["gate"], frame, f["clause"], f["value"], f["limit"], f["why"], f["shape"], bool(f.get("report")))

    angles = {n: r["a"] * SV.STEP for n, r in rows.items()}
    for name, row in rows.items():
        src = aliases[name]["of"] if name in aliases else name
        fr = frames.get(src)
        if fr is None:
            continue                                    # no usable record: G1's (hero_hw_gates) to report
        if name in aliases:                            # an alias: the same px under another name, its source's row
            count("G4")
            keys = ("x", "y", "a", "z", "over")
            if {k: row.get(k) for k in keys} != {k: rows.get(src, {}).get(k) for k in keys}:
                add("G4", name, "alias", None, src, f"an alias of {src} whose row is not {src}'s")
        else:
            rule = SI.rule_for(intent, cls, name, fr["hand"] == data["idle_hand"], fr.get("raised", False),
                               fr.get("planted", False))
            fr = {**fr, "tip": bool(rule.get("tip")), "z": row["z"], "two_hand": bool(row.get("two_hand")),
                  **({"plant": True} if row.get("plant") else {})}          # HW-F: the row stands the weapon up
            count("G2"), count("G3"), count("G4")
            faults(name, GR.frame_faults(ctx, fr, row["x"], row["y"], row["a"]))       # G2, G3: the model's
            if row.get("lock"):
                if not row.get("why"):
                    add("G4", name, "lock", None, "a why", "a `lock` row without a `why`")
            else:
                a = row["a"] * SV.STEP
                refs = SI._refs_of({k: v for k, v in rule.items() if k in ("near", "arc")})
                if not SI.static_ok(rule, a):
                    add("G4", name, "window", a, rule["window"], f"{a:g} is outside the window {rule['window']} ({rule['intent']})")
                elif all(r in angles for r in refs) and not SI.relative_ok(rule, a, angles):
                    lim_ = rule.get("near") or rule.get("arc")
                    add("G4", name, "window", a, lim_, f"{a:g} is outside {lim_} ({rule['intent']}; "
                                                       + ", ".join(f"{r} {angles[r]:g}" for r in refs) + ")")
                if table and bool(row.get("plant")) != bool(rule.get("plant")):
                    add("G4", name, "plant", bool(row.get("plant")), bool(rule.get("plant")),
                        f"the row is {'planted' if row.get('plant') else 'carried'}, the frame's rule ({rule['intent']}) "
                        "says the other (an exception needs a `lock` row with a `why`)")
                faults(name, GR.intent_faults(ctx, fr, row["x"], row["y"], row["a"]))  # G4's arm clause: the model's
        # the placement of every art shape, as the twin draws it
        for s in ctx["shapes"]:
            p = c["placed"][name].get(s["id"])
            count("G10")
            if p is None:
                add("G10", name, "twin", None, "a placement", "the twin draws no weapon on this frame", s["id"])
                continue
            if table and (p["a"], p["x"], p["y"], p["z"]) != (row["a"], row["x"], row["y"], row["z"]):
                gate = "G7" if p["moved"] else "G10"
                where = "off the row's point" if p["x"] is None else f"at {p['x']:g},{p['y']:g}"   # (None: a planted row)
                add(gate, name, "moved" if p["moved"] else "twin", [p["x"], p["y"], p["a"], p["z"]],
                    [row["x"], row["y"], row["a"], row["z"]],
                    ("the ground rule moves the hold" if p["moved"] else "the twin does not place the row") +
                    f": {p['a'] * SV.STEP:g} {p['z']} {where}", s["id"])
            if name in aliases:
                continue                                # the same px as its source: judged there
            jf = {**fr, "z": p["z"]}
            if p["z"] == "front":                      # in front the cover is what is drawn over the weapon
                jf["fmask"] = c["over"][name]
                if not table:
                    jf.pop("xmask", None)
            count("G6"), count("G7"), count("G15")
            if p["x"] is not None:                      # (None: a planted row the twin stands elsewhere, G10 above)
                faults(name, GR.shape_faults(ctx, jf, p["x"], p["y"], p["a"], [s]))    # G7, G6, G15: the model's
        if not table:
            continue
        count("G8")
        for clause, value, limit, why in list(_mask(lim["mask"], c, name, fr, row)) + (
                list(GB.two_hand(fr, row)) if row.get("two_hand") else []):
            add("G10" if clause == "cut" else "G8", name, clause, value, limit, why)
        lay = c["layer"][src]                          # an alias is its source's picture: its source's layer rule
        count("G9")
        if c["layer"][name]["hand"] != lay["hand"]:
            add("G9", name, "hand", c["layer"][name]["hand"], lay["hand"], f"an alias of {src} held in the other hand")
        if len(lay["hands"]) != 1:
            add("G9", name, "hand", lay["hands"], "one hand", f"the animations showing it hold the weapon in {lay['hands']}")
        if lay["exc"] and not lay["why"]:
            add("G9", name, "why", lay["exc"], "a why", "the weaponHands `z` exception has no `why`")
        want = lay.get("r5") or lay["exc"] or lay["hand_z"]     # R5: `ready` has one layer in every animation
        if row["z"] not in (want, GR.front_hold(intent, fr)) and not (row.get("lock") and row.get("why")):   # (R24)
            add("G9", name, "layer", row["z"], want, f"`{row['z']}` but the {lay['hand']} hand's layer is `{want}`"
                                                     " (an exception needs a `lock` row with a `why`)")
        if c.get("built") is not None:
            b = c["built"].get(name)
            keep = {k: row[k] for k in ("x", "y", "a", "z")} | {k: True for k in ("over", "plant") if row.get(k)}
            if b != keep:
                add("G10", name, "sheet", b, keep, "the sheet's `bladeHold` row is not the table's")
    # G5: the neighbours of every animation, on the frames that have a row (the solver's own sequence)
    facts = {n: {"hand": f["hand"], "hidden": f["hidden"], "fist": (f["rec"] or {}).get("fist"),
                 "fore": (f["rec"] or {}).get("fore")} for n, f in frames.items()}
    # a frame with no row (WP5: skipped; WP5b, R16: infeasible) is drawn as today: its place in the sequence is
    # today's placement of the reference shape, which is what the solver pinned it at
    drawn = {n: f["todays"][0] for n, f in frames.items() if n not in rows and f.get("todays")} if table else {}
    for anim in intent["playback"]:
        seq = [f for f in intent["playback"][anim] if (f in rows or f in drawn) and f in frames]
        for u, v, opening in SI.pairs({**intent, "playback": {anim: seq}}, anim) if seq else []:
            if facts[u]["hand"] != facts[v]["hand"] or (u in drawn and v in drawn):
                continue                                # the weapon changes hands: nothing to keep continuous
            count("G5")
            f = SI.step_fault(intent, u, v, facts[u], facts[v], opening, rows.get(u) or drawn[u], rows.get(v) or drawn[v])
            if f:                                       # R14: a lock row's step is the judges', listed only
                locked = [n for n in (u, v) if (rows.get(n) or {}).get("lock")]
                add("G5", v, f["clause"], f["value"], f["limit"], f"{anim}: {f['why']}"
                    + (f" ({', '.join(locked)}: a `lock` row, listed for the judges)" if locked else ""), report=bool(locked))
    return res
