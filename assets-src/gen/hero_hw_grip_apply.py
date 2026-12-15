"""Pass HW-S (sword hold, WP1): the grip records, from a proposal and the labellers' answers (oracle design section
2, steps 4 and 5 and "Derived frames"). A library of hero_hw_grip.py (`apply`).

build(prop, labels) is pure: a class's proposal and its answers ({"labeller": {id: frames}, "adjudicator": {...}},
hero_hw_grip_merge.read) give (record, flags). A frame is written only when it is resolved; `flags` holds
  unresolved  what keeps a frame out of the record: `disagree` (box, closed or side, no adjudicator), `no_label`,
              `needs_label` (a derived frame whose key fist did not carry and nobody labelled), `no_box` (the weapon
              hand is drawn but no box is on it: give `propose --seeds` a point), `order` (lead not left of rear and
              not `crossed`), `bad_answer`, `weapon_hands`, `key` (its key frame is unresolved)
  flags       what the adjudicator should look at but does not block: `fore_null`, `vis`, `fore_vs_importer` (step 5:
              `fore` over 25 degrees, mod 180, from the importer's forearm), `open` (an "open?" box some labeller did
              not call closed: `closed` is false), `no_box` (the other hand), `single_labeller`
Step 5's "open?" rule: on a box flagged `open` by the proposal, `closed` needs every labeller's yes; a hand the
adjudicator answered takes the adjudicator's `closed` (its answer wins every field, hero_hw_grip_merge.merge).
A derived frame's hand is carried when its key A's chosen box carried (the proposal's `carry`): fist, box and px are
the derived frame's own, `vis`, `closed`, `side` and `fore` are A's (the nearer key: hero_drawn's bridges are all at
u 0.35, which `propose` asserts). A hand that did not carry, or that an adjudicator answered on the derived frame
itself, takes the answers for the derived frame, like a key's; the frame's `source` is then `measured`.
WP5b, rulings R9 and R10 (hero_hw_grip_names.py): where today's grip sits in the fist the answers call the other
hand, the two hands' entries are exchanged (`crossed: true` and a `note`; a derived frame carries its key's exchanged
hands on); both hands on one box is a two-hand grip, recorded as such with a `note` (it was `same_box`, unresolved).
write() checks every proposal frame's digest against the atlas, keeps an existing record's `over_extra` where the
frame's digest is unchanged, and writes `<cls>.json` and the flags file.
HW-F F1 (`apply --add`, a profile set's proposal: hero_hw_grip_scope.py): a proposal frame of `source: "record"`
(`ready`) is the existing record's own frame: build(prop, labels, old) gives its hands and the boxes they took to the
bridges carried from it and leaves it out of the result; write(..., add=True) puts the built frames' lines into the
record file (hero_hw_grip_scope.added): no frame outside the proposal is rewritten.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from gen import hero_hand as HH
from gen import hero_hw_frames as HF
from gen import hero_hw_grip_merge as GM
from gen import hero_hw_grip_names as GN
from gen import hero_hw_grip_scope as GSC
from gen import hero_hw_grip_snap as GS

FORE_TOL = 25.0     # step 5: degrees (mod 180) `fore` may sit from the importer's forearm line
VERSION = 1
HIDDEN = {"vis": "hidden", "fist": None, "box": None, "closed": None, "fore": None, "side": "behind", "px": 0}


def _line(f: dict, c: dict) -> float | None:
    """The measured forearm line of candidate `c`: the importer's when the recorded grip is this hand's, else
    hero_hand.settle's (the proposal's `mech`)."""
    imp = f.get("importer")
    if imp and math.dist(imp["at"], c["fist"]) <= GS.R_NEAR:
        return imp["forearm"]
    return c["mech"]["forearm"]


def _inferred(f: dict, hand: str) -> list[float] | None:
    """H7: a hidden weapon hand's point is today's placement; the other hand has none."""
    if [hand] != f["weapon_hand"] or not f.get("placement"):
        return None
    return [GS.half(f["placement"][0]), GS.half(f["placement"][1])]


def _hand(name: str, f: dict, hand: str, labels: dict, fl: dict) -> tuple[dict | None, int | None, list[str], bool]:
    """(the record's hand entry or None when unresolved, the chosen box, who labelled it, did they agree) of a
    labelled frame."""
    def out(kind: str, **kw) -> tuple:
        fl["unresolved"].append({"frame": name, "hand": hand, "kind": kind, **kw})
        return None, None, [], False

    def flag(kind: str, detail: str) -> None:
        fl["flags"].append({"frame": name, "hand": hand, "kind": kind, "detail": detail})

    cands = {c["n"]: c for c in f["candidates"]}
    answers, adj = [], None
    for role, files in labels.items():
        for who, frames in files.items():
            a = (frames.get(name) or {}).get(hand)
            if a is None:
                continue
            bad = GM.bad_hand(a, len(cands))
            if bad:
                return out("bad_answer", by=who, detail=bad)
            if role == "adjudicator":
                adj = (who, a)
            else:
                answers.append((who, a))
    if not answers and adj:                 # an adjudicator alone labels the hand
        answers, adj = [adj], None
    if not answers:
        return out("no_label")
    m = GM.merge(answers, adj, lambda n: _line(f, cands[n]))
    if m["ans"] is None:
        return out("disagree", fields=m["diff"], answers=dict(answers))
    for note in m["notes"]:
        flag("fore_null" if "fore" in note else "vis", note)
    a = m["ans"]
    if a["box"] == "none":
        if a["vis"] == "hidden":
            return {**HIDDEN, "fist": _inferred(f, hand)}, None, m["by"], m["agree"]
        # drawn, but no box is on it. The weapon hand's is unresolved unless ruling R9 gives it the other hand's
        # box, which `build` knows once it has both hands (so it is not refused here)
        if [hand] != f["weapon_hand"]:
            flag("no_box", "drawn, but no box is on it")
        return {**HIDDEN, "vis": a["vis"], "side": None}, None, m["by"], m["agree"]
    c = cands[a["box"]]
    closed = a["closed"]
    # the "open?" rule is the labellers' (step 5); the adjudicator's `closed` stands. A labeller who put no box on the
    # hand gave no `closed` (a hand without a box needs only `vis`): that is not a yes
    if adj is None and c["open"] and closed and not all(x.get("closed") for _w, x in answers):
        closed = False
        flag("open", f"box {c['n']} is flagged open? and not every labeller says closed")
    imp = f.get("importer")
    if (a["fore"] is not None and imp and math.dist(imp["at"], c["fist"]) <= GS.R_NEAR
            and GM._gap(a["fore"], imp["forearm"], 180.0) > FORE_TOL):
        flag("fore_vs_importer", f"fore {a['fore']} against the importer's forearm line {imp['forearm']}")
    return ({"vis": a["vis"], "fist": c["fist"], "box": c["box"], "closed": closed, "fore": a["fore"],
             "side": a["side"], "px": c["px"]}, c["n"], m["by"], m["agree"])


def _carried(f: dict, hand: str, src: dict, chosen: int | None) -> tuple[dict, int | None] | None:
    """A derived frame's hand from its key's entry `src` and the box chosen there, or None when that box did not
    carry (the proposal's `carry`)."""
    if src["box"] is None:                  # hidden, or drawn without a box: nothing to carry
        return {**src, "fist": _inferred(f, hand) if src["vis"] == "hidden" else None}, None
    c = f["carry"].get(str(chosen)) or {}
    if not c.get("ok"):
        return None
    d = next(k for k in f["candidates"] if k["n"] == c["to"])
    return {**src, "fist": d["fist"], "box": d["box"], "px": d["px"]}, d["n"]


def _weapon(f: dict, hands: dict) -> dict:
    h = hands[f["weapon_hand"][0]]
    hold = "inferred" if h["vis"] == "hidden" else bool(h["closed"] and h["px"] >= HH.MIN_PX)
    return {"hand": f["weapon_hand"][0], "can_hold": hold}


def build(prop: dict, labels: dict, old: dict | None = None) -> tuple[dict, dict]:
    """`old`: the existing record's frames, for a proposal frame of `source: "record"` (HW-F F1)."""
    lab = labels.get("labeller") or {}
    fl: dict = {"labellers": sorted(lab), "adjudicators": sorted(labels.get("adjudicator") or {}), "unresolved": [],
                "flags": []}
    if len(lab) < 2:
        fl["flags"].append({"kind": "single_labeller", "detail": f"{len(lab)} labeller file(s); the design asks two"})
    frames: dict[str, dict] = {}
    chosen: dict[str, dict] = {}            # frame -> hand -> the box taken there (a derived frame carries it on)
    for name, f in prop["frames"].items():
        def out(kind: str, **kw) -> None:
            fl["unresolved"].append({"frame": name, "kind": kind, **kw})

        if f["source"] == "alias":
            if f["of"] in frames:
                frames[name] = {"body": f["body"], "source": "alias", "of": f["of"]}
            continue
        if f["source"] == "record":         # HW-F F1: the record's own frame, the key of a profile's first bridge
            if (old or {}).get(name, {}).get("body") == f["body"]:
                frames[name], chosen[name] = old[name], f["hands"]
            continue
        if len(f["weapon_hand"]) != 1:
            out("weapon_hands", detail=f"weaponHands gives {f['weapon_hand']} for {f['anims']}")
            continue
        key = frames.get(f["of"]) if f["source"] == "carried" else None
        if f["source"] == "carried" and key is None:
            out("key", detail=f"its key {f['of']} is unresolved")
            continue
        adjs = labels.get("adjudicator") or {}
        labelled = any(name in fr for fr in (*lab.values(), *adjs.values()))
        hands, pick, by, agree, src = {}, {}, [], True, f["source"]
        before = len(fl["unresolved"])
        for hand in GM.HANDS:
            # an adjudicator's answer for this very frame's hand wins over the carry of its key's answers
            judged = any((fr.get(name) or {}).get(hand) is not None for fr in adjs.values())
            got = _carried(f, hand, key["hands"][hand], chosen[f["of"]][hand]) if key and not judged else None
            if key and got is None and not labelled:
                out("needs_label", hand=hand, detail=f"box {chosen[f['of']][hand]} of {f['of']} did not carry")
                continue
            if got is None:                 # a key, or a derived frame's hand labelled like a key's
                src = "measured"
                entry, n, who, ok = _hand(name, f, hand, labels, fl)
                got, by, agree = (entry, n), list(dict.fromkeys(by + who)), agree and ok
            hands[hand], pick[hand] = got
        if len(fl["unresolved"]) > before:
            continue
        crossed = (key.get("crossed", False) if src == "carried"
                   else any((fr.get(name) or {}).get("crossed") for fr in (*lab.values(), *adjs.values())))
        # a derived frame's hands are its key's, as exchanged there (R9) or shared there (R10): the note says whose
        note = f"as its key {f['of']}: {key['note']}" if src == "carried" and key.get("note") else None
        swap = GN.held_by_other(f, hands)       # R9: the weapon fist is the labelled fist that holds today's grip
        whand = f["weapon_hand"][0]
        if swap:
            hands, pick, crossed, note = GN.exchange(hands), GN.exchange(pick), True, GN.join(note, swap)
            other = GM.HANDS[1 - GM.HANDS.index(whand)]
            if hands[other]["box"] is None and hands[other]["vis"] != "hidden":     # as `_hand` flags the other hand
                fl["flags"].append({"frame": name, "hand": other, "kind": "no_box", "detail": "drawn, but no box is on it"})
        if hands[whand]["box"] is None and hands[whand]["vis"] != "hidden":
            out("no_box", hand=whand, detail="the weapon hand is drawn but no box is on it")
            continue
        lead, rear = hands["lead"], hands["rear"]
        if GN.shared(pick):                     # R10: a two-hand grip; one fist, nothing for the order rule to order
            note = GN.join(note, None if src == "carried" else GN.R10.format(n=pick["lead"]))
        elif lead["fist"] and rear["fist"] and lead["fist"][0] >= rear["fist"][0] and not crossed:
            out("order", detail=f"lead {lead['fist']} is not left of rear {rear['fist']} and the frame is not crossed")
            continue
        frames[name] = {"body": f["body"], "source": src, **({"of": f["of"]} if "of" in f else {}), "hands": hands,
                        **({"crossed": True} if crossed else {}), **({"note": note} if note else {}),
                        "weapon": _weapon(f, hands), "over_extra": [],
                        "label": key["label"] if src == "carried" else {"by": by, "agree": agree}}
        chosen[name] = pick
    frames = {n: f for n, f in frames.items() if prop["frames"][n]["source"] != "record"}
    return {"class": prop["class"], "version": VERSION, "frames": frames}, fl


def dumps(rec: dict) -> str:
    """One frame a line, in the proposal's order: a record diff shows the frames that changed."""
    head = f'{{"class": {json.dumps(rec["class"])}, "version": {rec["version"]}, "frames": {{\n'
    return head + ",\n".join(rows(rec).values()) + "\n}}\n"


def rows(rec: dict) -> dict[str, str]:
    """Frame -> its line of `dumps`, without the comma."""
    return {n: f' {json.dumps(n)}: {json.dumps(f)}' for n, f in rec["frames"].items()}


def write(root: Path, proposal: Path, classes: list[str], labels: dict, out: Path, flags_file: Path,
          add: bool = False) -> dict:
    """`labels`: hero_hw_grip_merge.read's {class: {role: {id: frames}}}. `add`: HW-F F1, see the module docstring."""
    cells, _atlas = HF.cells(root)
    out.mkdir(parents=True, exist_ok=True)
    flags = {}
    for cls in classes:
        prop = json.loads((proposal / f"{cls}.proposal.json").read_text())
        stale = [n for n, f in prop["frames"].items() if HF._cell(cells[cls][n][0]) != f["body"]]
        if stale:
            raise SystemExit(f"hero_hw_grip apply: {cls}: {', '.join(stale)} changed since the proposal (re-propose)")
        p = out / f"{cls}.json"
        if add and not p.is_file():
            raise SystemExit(f"hero_hw_grip apply --add: {cls}: no record {p} to add to")
        old = json.loads(p.read_text())["frames"] if p.is_file() else {}
        rec, flags[cls] = build(prop, labels.get(cls) or {}, old)
        for n, f in rec["frames"].items():      # an evaluator's extra regions outlive a re-label of the same px
            if "over_extra" in f and old.get(n, {}).get("body") == f["body"]:
                f["over_extra"] = old[n].get("over_extra", [])
        p.write_text(GSC.added(p.read_text(), cls, rows(rec)) if add else dumps(rec))
    flags_file.parent.mkdir(parents=True, exist_ok=True)
    flags_file.write_text(json.dumps(flags, indent=1) + "\n")
    return flags
