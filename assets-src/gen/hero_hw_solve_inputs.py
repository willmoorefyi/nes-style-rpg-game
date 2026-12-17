"""Pass HW-S (sword hold, WP3; design 2026-12-13 sections 2 and 3): the hold solver's inputs, read from a checkout.

Everything the solver knows about a class comes through here, so the pure modules never open a file:
  - the grip records (design section 2, assets-src/gen/hero_hw_grip/<cls>.json), through `load_records` and
    `hand_record` ONLY: the one place that knows the record's shape. Provisional (mechanical) records and the
    labelled ones are read the same way;
  - today's drawn placement, through the repo's own twin (hero_hw_poses.HoldAtlas.placement: the recorded grip, the
    weaponHands override, the ground rule; never a blade hold, see Inputs), once per sword and katana art shape the
    class can equip;
  - the body cells and the weapon frames of the built atlases, the class's hand colours
    (approved/<cls>/hw/battle.json) and the lock rows of an existing hold table.
`gen` must already be the package of the checkout to read (hero_hw_blade_hold.bind): its twins read their own
checkout's atlas and data files.

WP5: a frame the solver cannot read a weapon fist for is SKIPPED, not a fault of the class: it gets no hold row, so
the game draws it as today (the recorded grip, the weaponHands override, the old fist patch), and the report and gate
G1 list it. Two cases (`class_data`'s `skipped`: {frame: why}):
  no record    the labelling left the frame out (an answer the record tool could not use)
  other hand   today's grip lies inside the fist box the record gives the OTHER hand and outside the weapon hand's:
               the labellers named the hands by their place in the image, weaponHands names them by the arm, and on
               this frame the two disagree (a frame drawn facing right; the sword arm cocked back across the other).
               Solving it would move the sword into the other fist, so it waits for a ruling on the hand's name.
               (WP5b: ruling R9 is that ruling. The record tool now exchanges the two hands on such a frame,
               hero_hw_grip_names.py, so a record written since has no frame of this case; the test stays for a
               record that was not re-applied.)
A skipped frame that draws a weapon today stays in the class's `frames`, pinned at today's placement as a `lock` with
`skip: why` (the solver leaves a lock alone and never checks it), so its neighbours' windows and steps read what
the game will draw there; hero_hw_blade_hold.build drops its row. One that draws nothing today is left out.
What its neighbours' continuity (G5) reads of it: held in the other hand, the fist the grip is drawn in today (the
other hand's entry: the fist's travel and the grip's offset are measured there); with no record nothing is known of
its fist, so its `hand` is None and no continuity term joins it (hero_hw_solve_intent.pair_term: a change of hand
is free). Its angle is today's either way, for the windows that read it.
A stale record or a record of another hand than the animation's stays a fault: the class is not solved.
WP5b: a frame that stays infeasible after solving also ends without a row (ruling R16, hero_hw_solve_rows.py); that
is decided by the solver, not here, and its neighbours read today's placement the same way.
HW-F (the weapon families): `Inputs.use(intent)` reads the checkout as a hold group does (hero_hw_solve_today: the
group's grip point, a planted placement, today's placement without the parts the group retires); a frame key
`<frame>@<animation>` (hero_hw_solve_intent.frame_of) reads its frame's cell and record inside that animation.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from gen import hero_hw_solve_intent as SI
from gen import hero_hw_solve_limits as SL
from gen import hero_hw_solve_today as ST
from gen.hero_hw_solve_records import HANDS, body_digest, hand_record, load_records, other_hand   # noqa: F401 (re-exported)

CELL = 80


class Inputs:
    """One checkout's atlases, data and twin."""

    def __init__(self, root: Path) -> None:
        from gen import hero_hw_hands as HN            # the checkout's own twins (see the module docstring)
        from gen import hero_hw_hold as HD
        from gen.hero_hw_poses import HoldAtlas
        self.root, self.HN, self.HD, self.at = root, HN, HD, HoldAtlas()
        # "Today's placement" is the placement BEFORE any blade hold: the recorded grip, the weaponHands override
        # and the ground rule. Once a sheet carries `bladeHold` (WP2), the twin places a sword by the hold table, the
        # solver's own output; read that way the keep rule would compare a table with itself and G14 could never
        # rebuild it. So the hold is taken off this in-memory copy of the atlas (no file is touched).
        for entry in self.at.a["sheets"].values():
            entry.pop("bladeHold", None)
        self.pages: dict[int, np.ndarray] = {}
        self.items = yaml.safe_load((root / "assets" / "data" / "items.yaml").read_text())
        self.mid: float | None = None                  # HW-F: the group's grip point (`use`); None: the art's own
        self.own: set[str] = set()                     # HW-F: the animations with a `ready@<animation>` row of their own

    def use(self, intent: dict) -> "Inputs":
        """HW-F: read the checkout as the hold group of `intent` does: its `grip.mid`, the animations that show
        `ready` under a key of their own, and today's placement without the parts `today.without` names (the hammer
        carry, D-HW39: taken off this in-memory twin, as the blade hold is). The sword table changes nothing."""
        self.mid = (intent.get("grip") or {}).get("mid")
        keys = (SI.frame_of(f) for seq in intent["playback"].values() for f in seq)
        self.own = {anim for frame, anim in keys if frame == "ready" and anim}
        if "carryGrip" in (intent.get("today") or {}).get("without", []):
            self.at.carry = None
        return self

    def classes(self) -> list[str]:
        return sorted(k[:-3] for k in self.at.a["sheets"] if k.endswith("@hw"))

    def cell(self, cls: str, frame: str) -> np.ndarray:
        """The frame's body cell (RGBA), cut as hero_hw_frames.cells cuts it."""
        e = self.at.entry(cls)
        i = e["poses"].index(frame)
        c, r = i % e["cols"], e["row"] + i // e["cols"]
        if e["page"] not in self.pages:
            self.pages[e["page"]] = np.asarray(self.at._page(e["page"]))
        return self.pages[e["page"]][r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]

    def shapes(self, cls: str, families: list[str]) -> list[dict]:
        """One weapon per art shape of `families` the class can equip (items.yaml order), the longest blade first."""
        out, seen = [], set()
        page = np.asarray(self.at.wpage)[..., 3] > 0
        for it in self.items:
            w = self.at.w["weapons"].get(it.get("id"))
            if (it.get("type") != "weapon" or it.get("family") not in families or cls not in (it.get("usableBy") or [])
                    or not w or "named" in w or w["shape"] in seen):
                continue
            seen.add(w["shape"])
            px = [np.nonzero(page[y:y + h, x:x + ww]) for x, y, ww, h, _gx, _gy in w["frames"]]
            out.append({"id": it["id"], "shape": w["shape"], "frames": w["frames"], "px": px})
        # frame 0 is level: gx = the blade past the grip (HW-F: then the group's grip point, hero_hw_solve_today)
        return ST.shaped(sorted(out, key=lambda s: -s["frames"][0][4]), self.mid)

    def todays(self, cls: str, frame: str, anim: str | None, shapes: list[dict]) -> list[dict]:
        """The frame's drawn placement today per shape ({x, y, a, z}: the grip point the weapon frame's own grip
        lands on), distinct ones only, the longest shape's first."""
        out: list[dict] = []
        for s in shapes:
            t = ST.today(self.at, cls, frame, anim, s)   # HW-F: `plant` where the idle hold stands it on the ground
            if t is not None and t not in out:
                out.append(t)
        return out

    def _layer(self, cls: str, frame: str, anim: str | None) -> tuple[str, str]:
        """(weapon hand, layer) of the frame as ONE animation draws it today: the frame's weaponHands `z` exception,
        else the hand's layer (hero_hw_hands.layer_of_hand; an inferred hand is always back)."""
        spec = self.at.hands["classes"][cls][anim]
        o = (spec.get("frames") or {}).get(frame) or {}
        z = "back" if o.get("inferred") else o.get("z") or self.HN.layer_of_hand(spec["weaponHand"])
        return spec["weaponHand"], z

    def r5(self, cls: str, frame: str) -> str | None:
        """Ruling R5 (2026-12-13): a hold row is drawn in every animation that shows its frame, so `ready` has ONE
        layer. Where its animations draw it on different layers today (the monk and the master: `front` in idle by
        the frame's exception, `back` in the walk, where the user ruled "no flicker": every walk frame behind), the
        row takes the layer D-HW40 gives the idle hand (lead: back). Idle's other frame (`idle_b`, ready's breathing
        drop) follows, or the idle loop itself would flicker. None where the animations agree (every other class)
        and for every frame outside idle. If the layer hides the sword the solver proposes `front`."""
        h = self.at.hands
        if frame not in h["animations"]["idle"]:
            return None
        # (HW-F: an animation that shows `ready` under its own key, `ready@walk`, is not drawn by this row)
        zs = {self._layer(cls, "ready", a)[1] for a, fr in h["animations"].items()
              if "ready" in fr and a in h["classes"][cls] and a not in self.own}
        return self.HN.layer_of_hand(h["classes"][cls]["idle"]["weaponHand"]) if len(zs) > 1 else None

    def layer(self, cls: str, frame: str, anim: str | None) -> tuple[str, str]:
        """(weapon hand, layer) of the frame's hold row: `_layer` in its own animation, or ruling R5's one layer.
        HW-F: `frame` may be a key `<frame>@<animation>`: that frame inside `anim`, never R5's."""
        hand, z = self._layer(cls, SI.frame_of(frame)[0], anim)
        return hand, self.r5(cls, frame) or z

    def class_data(self, cls: str, intent: dict, records: dict, locks: dict | None = None) -> tuple[dict, list[str]]:
        """(the class's solver data, the faults that make it unusable: a stale record, a hand that is not the
        animation's). `locks`: the frames of an existing hold table; its `lock: true` rows are kept. The data's
        `skipped` = {frame: why} are the frames left without a row (WP5, the module docstring)."""
        e = self.at.entry(cls)
        shapes = self.shapes(cls, intent["families"])
        ctx = {"foot": self.HD.foot_row(self.at.a, e), "limits": intent["limits"], "shapes": shapes, **ST.group_ctx(intent)}
        colours = json.loads((self.root / "assets-src" / "gen" / "approved" / cls / "hw" / "battle.json").read_text())["hand_colours"]
        ready = self.cell(cls, intent["limits"]["raised"]["of"])[..., 3] > 0
        top = int(np.nonzero(ready.any(1))[0].min())
        chest = top + intent["limits"]["raised"]["frac"] * (ctx["foot"] - top)     # limits.raised: the row to be above
        frames, faults, skipped = {}, [], {}
        names = [f for f in dict.fromkeys(f for seq in intent["playback"].values() for f in seq)
                 if SI.frame_of(f)[0] in e["poses"]]
        for name in names:
            pose, own = SI.frame_of(name)               # HW-F: `ready@walk` is `ready`'s cell and record in the walk
            anim = own or self.HN.hand_anim_of(self.at.hands, pose, None)
            hand, z = self.layer(cls, name, anim)
            cell = self.cell(cls, pose)
            hr = hand_record(records, pose)
            todays = self.todays(cls, pose, anim, shapes)
            if hr is None:                              # skipped: an empty record stands in, so the masks can be cut
                skip, hr = "no record", {"body": body_digest(cell), "source": None, "hand": hand, "rec": {}, "other": {},
                                         "hidden": False, "can_hold": None, "side": None, "extra": []}
                hand = None                             # its fist is unknown: no continuity term joins it
            elif hr["body"] != body_digest(cell) or hr["hand"] != hand:
                faults.append(f"{cls} {name}: " + (f"stale record (body {hr['body']}, "
                              f"frame {body_digest(cell)})" if hr["hand"] == hand else f"the record's hand {hr['hand']} is not {anim}'s {hand}"))
                continue
            else:
                skip = other_hand(hr, todays)
            if skip:
                skipped[name] = skip
                if not todays:
                    continue                            # nothing is drawn today: nothing for its neighbours to read
                if hr["other"]:                         # held in the other hand: its neighbours read that fist
                    hr = {**hr, "rec": hr["other"], "side": hr["other"].get("side")}
            hmask = SL.hand_mask(cell, colours)
            fist = hr["rec"].get("fist")
            box = None if hr["hidden"] else hr["rec"].get("box")
            frames[name] = {
                "name": name, "anim": anim, "hand": hand, "z": z, "hidden": hr["hidden"], "can_hold": hr["can_hold"],
                "rec": hr["rec"], "side": hr["side"], "source": hr["source"], "alpha": cell[..., 3] > 0, "hmask": hmask,
                "other": hr["other"],                   # R17: the other hand's entry (a `two_hand` row's second fist)
                "fmask": SL.fist_mask(cell, hmask, box, hr["extra"], fist),      # R11: the fist's own piece
                # WP4 (G15): the `over_extra` px that are not the fist's own (ahead of the grip only the fist covers)
                "xmask": SL.fist_mask(cell, hmask, box, hr["extra"], fist) & ~SL.fist_mask(cell, hmask, box, fist=fist),
                "body": body_digest(cell), "raised": bool(fist) and fist[1] < chest, "extra": hr["extra"],
                # R13: the fist rests on the ground: its box's bottom row within limits.planted of the ground line
                "planted": box is not None and box[3] >= ctx["foot"] + 1 - intent["limits"]["planted"]["within"],
                "r5": self.r5(cls, name) is not None,      # the layer is ruling R5's, not the one drawn today
                "todays": todays, **ST.two_fist(intent, name, hr, cls),     # HW-F: a second fist on the haft
                # a skipped frame: today's placement (the reference shape's), left alone as a lock row is
                "lock": {**todays[0], "skip": skip} if skip else
                        (locks or {}).get(name) if ((locks or {}).get(name) or {}).get("lock") else None}
        aliases = {a: {"of": s, "body": body_digest(self.cell(cls, a)),
                       "todays": self.todays(cls, a, self.HN.hand_anim_of(self.at.hands, a, None), shapes)}
                   for a, s in intent["aliases"].items() if a in e["poses"] and s in frames}
        idle = self.at.hands["classes"][cls]["idle"]["weaponHand"]
        return {"cls": cls, "ctx": ctx, "idle_hand": idle, "frames": frames, "aliases": aliases, "skipped": skipped}, faults
