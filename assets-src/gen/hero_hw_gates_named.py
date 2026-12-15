"""Pass HW-F (the weapon families, design 2026-12-13 "oracle-families" sections 2.3 and 3): the rules of the handling
model `named`: a weapon drawn as named frames that are never rotated (the nunchaku; hold group `nunchaku`).

STUB (package F0): the model is registered (hero_hw_gates_rules.MODELS), its parameters are in
hero_hw_intent_nunchaku.yaml (`stub: true`: the hold tool refuses to solve it) and the rules below are named, so
package N fills them here without editing a shared file. What N must write (design section 3, "Gates per model"):

  G2             unchanged: the held handle's grip point of the named frame in the fist (hero_hw_gates_rules.in_fist)
  G3             skipped (no angle: the frame is where the drawn art puts the free handle)
  G4             the named frame is gripPlacement.ts `namedFrame`'s for the hero frame (rest, wind, whirl_a /
                 whirl_b, snap); no window
  G5             `offset` only (limits.continuity: the grip point's offset from the fist centre)
  G6 visible_named  at least `limits.named.share` of the sprite's px show; at least `limits.named.held` px of the
                 held handle lie under the fist
  G7             no px over `limits.ground.under` px under the ground line
  G8             unchanged; G15 skipped
A row is the point, the layer and the mask; `a` has no meaning (the runtime's placeAt reads the grip and places the
named frame, so the game side needs nothing). The solver's inputs must list the named frames per weapon
(hero_hw_solve_inputs.Inputs.shapes skips a `named` weapon today) before any of this can run.
"""
from __future__ import annotations

from typing import Iterator

TODO = "the handling model `named` (the nunchaku) is a stub: package N writes hero_hw_gates_named.py"


def frame_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    raise NotImplementedError(TODO)


def intent_faults(ctx: dict, fr: dict, x: float, y: float, a: int) -> Iterator[dict]:
    raise NotImplementedError(TODO)


def shape_faults(ctx: dict, fr: dict, x: float, y: float, a: int, shapes: list) -> Iterator[dict]:
    raise NotImplementedError(TODO)
