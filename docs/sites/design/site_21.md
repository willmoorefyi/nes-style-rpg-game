# Site 21 (cs21): The Hidden Lagoon, design sheet (CS-6)

Band B6. Four maps, 9 chests. Mechanic: **the step-count tide** (M11). **Status: self-approved (2026-12-09).**

## 1. Concept
A lagoon lies hidden in a cleft of the sea cliff east of Onrac. Its reef drowns and bares as fast as breathing. The
sahagin keep an idol on its middle rock. Their prince calls himself the **Tide King**.

## 2. Door, reach and clues
- **Door.** World entrance `wat_lagoon` at (74, 51). The transition is at (75, 51), and the icon `lagoon_cleft` stands
  at (75, 50). Spot `wat_s_lagoon`.
- **Clues:**
  - Onrac's `onrac_tide_reader` at (27, 32): "Twelve steps the sea goes out, twelve it comes in".
  - The look at the cleft: "striped where the sea comes and goes".
  - The striped tide post on the beach.

## 3. The tide (M11)
- The map carries `tide: {period: 12, highFlag: CS21_HIGH}`. The counter starts at 0 (low) on every arrival and on
  every reload.
- **Low tide:** the five reef fords (A to E, each 2 cells, rows 28-29, 22-23, 17-18 and 12-13) are walkable.
- **High tide:** the patch `tide` floods them (`≈`).
- **Safety.** Every ford has land at both ends, and every islet is at least 2 cells. A party caught by the tide waits
  on the rocks, pacing, until the reef shows again. So S2 and S2' hold in both tide states.
- **The route.** The beach, ford A, the outer islet, ford B, then the idol rock. From the idol rock:
  - ford C leads to the grotto shore and the stair down;
  - ford D leads to the wreck shelf;
  - ford E leads to the shell beach.

## 4. Below
- **Grotto B1:** a kelp-curtained pool hall and the net cave (1 chest).
- **Grotto B2:** the drip gallery and the sunken nave (1 chest).
- **The pearl shrine:**
  - the coral court (1 chest, the dancer's anchor);
  - the causeway over the shrine pool, where the Tide King waits at (19, 12) with two sahagin chiefs;
  - the pearl altar beyond (the boss chest).

## 5. Mechanics table
| Mechanic | Flag | Visible low / high | Hint | No bypass |
|---|---|---|---|---|
| Tide | CS21_HIGH (derived) | reef shows / water | the tide post, the tide reader | the stair is only reached over fords B and C |

## 6. Boss: 149 Tide King
- Base `sahagin_prince`, with a red-crown recolour, at scale 2.95.
- Stats: hp 5200, attack 58.
- Sim: 91.0 % at L25, 82.5 % at L24.
