"""Pass HW-S (sword hold, WP1): what a labeller of the grip record is asked (oracle design section 2, step 4).

QUESTIONS goes into every `<cls>.index.json`; TEXT is LABELLING.md, written beside the overlay sheets
(hero_hw_grip_overlay.write). The answer file's schema is also in hero_hw_grip.py's docstring; hero_hw_grip_apply.py
reads it.
"""
from __future__ import annotations

QUESTIONS = {
    "per_hand": ["lead", "rear"],
    "box": "the number of the box on this hand's fist, or \"none\" (no box is on it, or the hand is not drawn)",
    "closed": "true when the hand is drawn as a closed fist; false for an open palm, a pointing hand, a hand holding "
              "something",
    "vis": "\"full\" (the whole fist shows), \"partial\" (part of it is covered or cut off), \"hidden\" (not drawn)",
    "side": "\"free\" (the fist is outside the torso's silhouette), \"front\" (drawn over the torso), \"behind\" (partly "
            "covered by the torso or the head)",
    "arrow": "in the box's close-up, the number (1..16) of the arrow that runs from the fist BACK along the forearm "
             "to the elbow, or \"unreadable\"",
    "frame": {"crossed": "true only when the arms cross, so the lead hand's fist is right of the rear hand's (say why "
                         "in note)", "note": "free text, may be empty"},
}

TEXT = """# Labelling the grip record (pass HW-S, WP1)

You are one of two blind labellers of one hero class. Do not look at another labeller's answers, at the weapon
placement data or at earlier hand labels. The mechanics have proposed fist boxes; you say which box is which hand and
describe the hand. You never give pixel coordinates.

## Files

- `<class>.index.json`: the frames, each with its sheet `file`, its `candidates` (box numbers) and `label`. Answer
  every frame with `label: true`. A frame with `label: false` is a bridge frame whose fists were carried over from
  its key frame; skip it.
- `<class>__<frame>.png`: one sheet a frame. Left: the hero alone at 8x on magenta, every candidate box outlined in
  its own colour with its number beside it. Right: one close-up per box, in the same colour, with a ring of 16
  numbered arrows round the fist (1 = screen-left, 5 = up, 9 = screen-right, 13 = down, in 22.5 degree steps).

## The two hands

The heroes face screen-left. `lead` is the fist that is left-most in the image, `rear` the other one. Only when the
arms cross (the hero's front arm reaches right of the back arm's fist) set `crossed: true` and say so in `note`;
`lead` is then the front arm's fist.

## Per hand

| Field | Answer |
|---|---|
| `box` | the number of the box that sits on this hand's fist; `"none"` when no box is on it or the hand is not drawn. Several boxes are on clothing or on an arm: ignore them |
| `closed` | `true` when the hand is drawn as a closed fist; `false` for an open palm, a pointing hand, a hand holding a potion |
| `vis` | `"full"`: the whole fist shows. `"partial"`: part of it is covered or cut off. `"hidden"`: the hand is not drawn (behind the body or the head) |
| `side` | `"free"`: the fist is outside the torso's silhouette. `"front"`: it is drawn over the torso. `"behind"`: it is partly covered by the torso or the head |
| `arrow` | in that box's close-up, the arrow that runs from the fist BACK along the forearm to the elbow (the direction you travel from the knuckles up the arm). `"unreadable"` when you cannot tell where the forearm goes |

A hand with `box: "none"` needs only `vis`.

## The answer file

Write `<class>.<your id>.json`:

```json
{"labeller": "L1", "role": "labeller", "class": "red_wizard",
 "frames": {
  "slash_strike": {
   "lead": {"box": 1, "closed": true, "vis": "full", "side": "free", "arrow": 9},
   "rear": {"box": 3, "closed": true, "vis": "full", "side": "front", "arrow": 4},
   "crossed": false, "note": ""},
  "chant_b": {
   "lead": {"box": 2, "closed": false, "vis": "full", "side": "free", "arrow": "unreadable"},
   "rear": {"box": "none", "vis": "hidden"},
   "crossed": false, "note": "the rear hand is behind the coat"}}}
```

## The adjudicator

`hero_hw_grip.py apply` merges the two files and lists, in `flags.json`, every hand where the labellers differ in
`box`, `closed` or `side`, or in `arrow` by more than one step. The adjudicator looks at the same sheets, answers
only those hands in the same format with `"role": "adjudicator"`, and `apply` is run again with all three files.
"""
