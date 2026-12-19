# The grip record (pass HW-S, sword hold)

One file a class, `<class>.json`: where each in-scope hero frame's two fists are (`hands.lead`, `hands.rear`: fist
centre, tight box, closed, forearm direction, side, hand-colour px), which hand holds the weapon (`weapon.hand`, copied
from `assets/data/weapon-motion.yaml` `weaponHands`) and whether it can (`weapon.can_hold`). Each frame carries the
`body` digest of its atlas cell, so a redrawn frame makes its record stale. Schema: the oracle design's section 2
(summarised in `../hero_hw_grip.py`'s docstring).

- Written only by `python3 -I assets-src/gen/hero_hw_grip.py apply --proposal DIR --labels FILE...`, from a mechanical
  proposal (`propose`), the overlay sheets (`overlay`) and two blind labellers' answers plus an adjudicator's.
- `hero_hw.py` (`record`, `approve`), `hero_hw_redraw.py` and the atlas build never write here.
- The other attack profiles (pass HW-F, F1; `../hero_hw_grip_scope.py`): `propose --profiles heavy,thrust,flail,punch`
  proposes only those profiles' drawn keys and bridges, for the classes that play them with a weapon, and
  `apply --add --proposal DIR --labels FILE...` adds the labelled frames to the records here. No other frame is
  rewritten; `<p>_b1` carries from the record's own `ready`. `check` still asks a record for the sword set only.
- Checked by `python3 -I assets-src/gen/hero_hw_grip.py check` (gate G1; `tests/data/hwGripRecord.test.ts`). An empty
  directory passes with `0 records`.
- Hand names (the orchestrator's rulings R9 and R10, `../hero_hw_grip_names.py`): the labellers named the fists by
  their place in the image (`lead` = the left-most), `weaponHands` names the arms. Where today's sword grip sits in the
  fist the answers call the other hand, `apply` exchanges the two hands' entries, sets `crossed: true` and says so in
  the frame's `note`. Where the answers put both hands on one box (a two-hand grip), both hands carry that fist and
  box and the `note` says so. The answer files are never edited.
- `over_extra` is the one hand-edited field (extra body regions drawn over the weapon, each with a `why`); `apply`
  keeps it while the frame's digest is unchanged. On a two-hand wind-up whose weapon fist is the lower of two stacked
  fists (ruling R17: monk, ninja, black_mage `slash_wind`) it holds the second fist's rect (the other hand's box grown
  1 px), and the frame's hold row says `two_hand: true`.
- When hero art changes under a record (a native patch, a redraw): the record is stale and is made again with
  `propose` and `apply`.
- Since D-HW47 (2026-12-18, `docs/HERO_WEAPON_PLAN.md`) nothing reads a record: the hold solver, its gates and the
  atlas's hold-table reader were removed, and a class on rod copies refuses a record (`hero_hw_atlas.build`). The tool
  and its selftest are kept until the user rules on them.
