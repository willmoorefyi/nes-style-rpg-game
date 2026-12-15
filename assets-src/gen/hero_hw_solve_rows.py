"""Pass HW-S (sword hold, WP3; WP5b): one frame of hero_hw_solve_class: its own limits, its row, its report lines.

  own_failures(...)        every limit of the frame's own a placement breaks (H3's window, then H1-H6)
  blockers(...)            which limits leave a frame without a candidate (the report's line)
  row_of(s, c)             the hold row of candidate `c`
  finish(s, note, pick)    the frame's final row and status, with the orchestrator's rulings R14 to R16 (below)
  proposals(...)           the proposed `front` exceptions
`s` is hero_hw_solve_class._prepare's state of a frame ({fr, rule, today, status, why, fails, ...}); `note` its report
note ({status, why, conflicts: the sequence limits the soft pass could not meet on it, ...}).

The rulings (WP5b):
  R14 lock rows   A frame the solver has a pick for, where that pick meets every limit of the frame's own and the
                  sequence breaks only continuity with a neighbour (every limit named in `conflicts` is a
                  "continuity u -> v" term, gate G5), is written at that pick as a `lock` row whose `why` says so, with
                  `by: solver`. Both frames of the broken step are written that way. G5 lists the step of a locked
                  row without failing (hero_hw_gates_table) and the blind judges rule on the strip. `by: solver`
                  tells the row from a hand-set lock: the hold tool re-derives it at every solve and rebuild instead
                  of reading it back (hero_hw_blade_hold._locks), so it never outlives the records it came from.
  R15 loose hands A weapon hand the record says cannot hold a hilt (`can_hold: false`: an open or pointing hand, or
                  under 8 px) is solved under the same limits as any other; its row carries `loose_hand: true` and a
                  blind judge decides whether the hand as drawn reads as holding. (A hidden weapon hand is
                  `can_hold: "inferred"`: on `back`, no mask, as before.)
  R16 the rest    A frame that is still infeasible (no candidate meets H1-H6; a `front` exception is pending; its
                  sequence breaks one of its own windows) keeps today's placement: its row carries `skip` with the
                  reason, which hero_hw_blade_hold.build turns into NO row, so the game draws the frame exactly as
                  before the pass (the recorded grip, the weaponHands override, the old fist patch) and no hold gate
                  judges it. Its neighbours were solved against today's placement.
"""
from __future__ import annotations

from gen import hero_hw_solve as SV
from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_limits as SL

CONTINUITY = "continuity "          # the label of hero_hw_solve_intent.pair_term's terms (G5)
BY_SOLVER = "solver"                # a lock row's `by`: written by ruling R14, re-derived at every solve


def own_failures(intent: dict, ctx: dict, fr: dict, rule: dict, x: float, y: float, a: int, first: bool = False) -> list[str]:
    """Every limit of the frame's own the placement breaks: H3's absolute window, then H1, H2, H3's arm clause, H4, H5, H6
    (WP4: H6 = G15, the depth rule; hero_hw_solve_limits)."""
    out = [] if SI.static_ok(rule, a * SV.STEP) else [f"H3 {a * SV.STEP:g} is outside the window {rule['window']} ({rule['intent']})"]
    return out if first and out else out + SL.failures(ctx, fr, x, y, a, first)


def blockers(intent: dict, ctx: dict, s: dict) -> str:
    """Which limits leave a frame without a candidate: per limit, how many of the 32 angles it refuses at the
    frame's point (each angle counted at the first limit it breaks, in the order H3, H1, H2, H4, H5, H6)."""
    fr, today = s["fr"], s["today"]
    fist = (fr["rec"] or {}).get("fist")
    x, y = (today["x"], today["y"]) if today and (fr["hidden"] or not fist) else (fist or (0.0, 0.0))
    count: dict[str, int] = {}
    for a in range(SV.ANGLES):
        f = own_failures(intent, ctx, fr, s["rule"], x, y, a, first=True)
        if f:
            count[f[0][:2]] = count.get(f[0][:2], 0) + 1
    return "H1-H6 at " + f"{x:g},{y:g}: " + ", ".join(f"{k} refuses {n}" for k, n in sorted(count.items())) + " of 32 angles"


def row_of(s: dict, c: dict) -> dict:
    fr = s["fr"]
    if s["status"] == "locked":
        return dict(fr["lock"])
    # R4: `keep` = the reference shape's placement of today (todays[0]), not any shape's; R5: on today's layer
    # (HW-F: and of the same kind: a planted placement is not a carried one at the same point and angle)
    same = any(abs(c["x"] - t["x"]) < 0.005 and abs(c["y"] - t["y"]) < 0.005 and (c["a"], fr["z"]) == (t["a"], t["z"])
               and bool(c.get("plant")) == bool(t.get("plant")) for t in fr["todays"][:1])
    row = {"x": round(float(c["x"]), 2), "y": round(float(c["y"]), 2), "a": int(c["a"]), "z": fr["z"],
           "over": bool(fr["z"] == "front" and not fr["hidden"] and fr["fmask"].any()), "keep": same, "body": fr["body"]}
    if c.get("plant"):
        row["plant"] = True                               # HW-F: upright through the point, its foot on the ground
    if fr.get("two_hand"):
        row["two_hand"] = True                            # HW-F: a second fist on the haft, drawn over it (R17)
    if s["why"]:
        row["why"] = s["why"]
    return row


def finish(s: dict, note: dict, pick: dict) -> dict:
    """The frame's row; sets the note's final `status` and `why` (the module docstring words the three rulings)."""
    today, broke = s["today"], note["conflicts"]
    if broke and s["status"] == "solved" and all(b.startswith(CONTINUITY) for b in broke):
        # R14: the pick meets the frame's own limits (it is one of its free candidates or its kept placement) and
        # only the step to a neighbour is over the limit: a lock row at the pick, for the judges
        row = row_of(s, pick)
        why = ("R14: the solver's pick meets the frame's own limits and breaks only " + "; ".join(dict.fromkeys(broke))
               + " (G5 lists the step; the blind judges rule on the strip)")
        row.update(why=why, lock=True, by=BY_SOLVER)
        note.update(status="locked", why=why)
    elif broke:
        row = row_of(s, today or pick)                    # WP5: infeasible = today's stands
        note["status"] = "infeasible"
        row["why"] = note["why"] = "the sequence breaks: " + "; ".join(dict.fromkeys(broke))
    else:
        row = row_of(s, pick)
        if s["status"] == "solved" and row["keep"]:
            note["status"] = "keep"                       # the row is a placement drawn today
    if note["status"] == "infeasible":
        row["skip"] = f"R16: today's placement stands, no hold row ({note['why']})"
    elif s["fr"].get("can_hold") is False and s["status"] != "locked":
        row["loose_hand"] = True                          # R15 (a hand-set lock row is left as it was written)
    return row


def proposals(intent: dict, ctx: dict, st: dict) -> list[dict]:
    """The layer rule: a `front` exception is proposed, never applied, for a lead-hand frame whose fist is drawn
    over the torso (`side: front`) and whose placement today fails H5 behind the body (D-HW40: the layer follows the
    hand; an exception is the user's, with a why). `passes`: today's placement meets H1-H6 once in front."""
    out = []
    for n, s in st.items():
        if s["propose"]:
            t = s["today"]
            front = own_failures(intent, ctx, {**s["fr"], "z": "front"}, s["rule"], t["x"], t["y"], t["a"])
            out.append({"frame": n, "fails": [f for f in s["fails"] if f.startswith("H5")], "passes": not front})
    return out
