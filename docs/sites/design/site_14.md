# Site 14 (cs14): The Ember Shrine, design sheet (CS-4, lesson L7)

Band B5. Two floors, 9 chests. Mechanic: **lava sluices** (M2 toggles, M6 patches): a sluice wheel sends the vent's
lava down one of two channels; the other cools to a black crust that can be walked. Plan rows: 7.1 site 14, 9.5.
Atlas: section 3 site 14 (volcano side vents; lava channels switched by sluice gates; the Fire spirit), section 4
(Summoner: the Fire spirit; Shaman: carry a coal across the sluices to the hearth altar, the Hearth totem).

**Status: self-approved (the user's ruling of 2026-12-09).**

## 1. Concept and story

Before Gurgu's fire went foul, the fire-keepers of the old world tended a shrine on the inner face of the Cinder Wall,
across the lake from the volcano: a hall cut into the basalt where a side vent's lava was led through channels of
dressed stone to a **hearth altar**. They opened and shut the channels with iron sluice gates worked by wheels. The
keepers are long gone; the vent still runs, and the shrine's spirit, the fire that the keepers fed, has grown wild on
the hearth: **Cinderheart**.

## 2. Where it is and how it is reached

- **Door.** A 2x2 world icon on the rock of the Cinder Wall's inner (west) face, across the cinder lake from the volcano
  (`ember_shrine`: a basalt doorway with a carved flame lintel and a glow inside, art on the mountain at about (202-203,
  200-201)); the door the sand cell **(201, 201)** at its west foot, arrival (201, 202), a boulder deco at (201, 200)
  so the door has one open side. Spot `fir_s_ember`. The volcano icon (181, 196) and its door are untouched; the
  shrine sits far enough east (20 cells) not to crowd it.
- **Approach.** By canoe (S14): across Crescent's lake, the Cinder Gorge's first reaches and the cinder lake: **144
  canoe steps**.
- **Why the difficulty fits.** Boss level **L23**: the volcano's neighbour, a S15 place (Gurgu, [21, 24]); a S14 party
  meets it after Gurgu or comes back.
- **Clues:**
  - a Crescent sage (from `CANOE_GIVEN`): "Across the cinder lake from the volcano the old fire-keepers cut a shrine.
    They led the fire where they wished with sluice wheels. Shut one channel, the other runs.";
  - the look at the door: "A doorway cut in the basalt, a flame carved on its lintel. Warm air breathes out of it.";
  - `sites.yaml` `clues`: `{map: crescent, npc: ..., from: [CANOE_GIVEN], says: "Shut one channel, the other runs"}`,
    `{map: overworld, near: fir_s_ember, says: "a flame carved on its lintel"}`.

## 3. How a sluice works (read this first)

One flag per sluice (`CS14_SLUICE_A` .. `_C`, toggles); each sluice serves a pair of channels:

| | the running channel | the shut channel |
|---|---|---|
| its cells | molten lava (`≈` with the ember set's `lava` material: blocked, it shimmers) | a black cooled crust with red cracks (`_`, ground 2: walkable) |
| its sluice gate (wall face at the channel's head) | raised, lava pouring | lowered, a glow at its foot |
| the wheel (standing 1x2, on stone) | its iron pointer at the painted channel mark | |

Every wheel stands on stone outside the channels it moves, and both states keep the way back to the stair up open.

## 4. Floors (the scripts are authoritative)

### B1, `fir-ember-shrine-b1` (52x40), the channel hall

- The entrance hall (south, from the world door), the keepers' tablet by wheel A.
- **Sluice A** swaps the **west channel** (off: running) and the **east channel** (off: shut). Off: the west wing
  (a chest, the keepers' cells) across the crust; on: the east wing across the crust.
- In the east wing, **sluice B** swaps the **north channel** (off: running; the stair down beyond it) and the **alcove
  channel** (off: shut; a chest alcove beyond it).
- So the way on asks A **on**, B **on**; the west chest wants A off, the alcove B off. The hall's chest and the north
  gallery's chest (past the stair) are always on the way. Chests 5 (B5).

### B2, `fir-ember-shrine-b2` (48x38), the hearth

- The stair foot, the vent gallery (a chest), the side shrine (a chest).
- **Sluice C** swaps the **hearth moat** (off: running; the ring of lava round the hearth altar's island) and the
  **forge channel** (off: shut; the keepers' forge beyond it, a chest). On: the moat crusts and the party crosses to the
  hearth: Cinderheart (`CS14_BOSS`), the boss chest; the Summoner's anchor `cs14_anchor_summoner` (the Fire spirit) on
  the altar and the Shaman's anchor `cs14_anchor_shaman` at the hearth's coal pan. Chests 4 (B5).

## 5. Mechanics, states and texts

| Mechanic | Flag | Visible OFF / ON | Hint | No bypass |
|---|---|---|---|---|
| Sluice A (B1) | CS14_SLUICE_A | wheel WEST / EAST; gates raised / lowered; channels lava / crust | the keepers' tablet | the wings' only ways cross a channel |
| Sluice B (B1) | CS14_SLUICE_B | the same | a carved arrow by the north channel | the stair's only way |
| Sluice C (B2) | CS14_SLUICE_C | the same | the hearth's tablet | the moat rings the island |

Texts: wheel "An iron sluice wheel, its pointer at WEST. Turn it to EAST?" / on "Iron grinds. The west gate drops and
its channel darkens to a crust; the east gate lifts and the fire pours down it." The tablet: "WE LEAD THE FIRE. Shut a
gate and its channel cools to stone; the fire takes the other way."

## 6. Boss: 143 Cinderheart (base fire_elemental)

- **Look (A + C).** The fire elemental's sheet with its flame ramp pushed white-gold at the core and deep crimson at
  the edges (two ramps), scale **3.5** (base 3; 1.17x). Escorts **two Pyrolisks** (small fire lizards). It towers over
  them.
- **Fight.** Tuned for L23, one phase at 50 %: "Cinderheart flares white on the hearth!" (one more hit); fire-immune
  as its base, weak to ice.
- **Reward.** Boss chest.
