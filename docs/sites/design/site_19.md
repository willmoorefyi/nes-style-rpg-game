# Site 19 (cs19): The Drowned Galleon, design sheet (CS-6)

Band B6. Four decks, 12 chests. Mechanic: **flood pumps** (M2 toggles, M6 patches). **Status: self-approved (2026-12-09).**

## 1. Concept
A treasure galleon sank in Onrac's bay a hundred years ago. She sits upright on the sea bed with her decks full of the
sea. The Onrac divers hang a diving bell over her hatch. A sea serpent has coiled on the gold in her hold: the **Wreck Naga**.

## 2. Door, reach and clues
- **Door.** A town door, not a world door. Onrac's plank `=` at (43, 30) runs out over the harbour to the diving bell
  (an on-water deco at (43, 28)). The entrance `galleon` is at (44, 30).
- **The gate.** A `keyItemGates` entry on the plank needs the **oxyale** (S23). The diver's line explains it. The
  transition leads to `wat-galleon-1` arrival (CS-L102).
- **Clues (L5):**
  - `onrac_diver` at (45, 28): "two pumps: one deck floods while the other drains".
  - The look at the bell: "diving bell".
  - The sites.yaml `clues` hold both.

## 3. How a pump works
| | flooded compartment | drained compartment |
|---|---|---|
| ground | `≈`, the sea, blocked | `_`, wet planks, walkable |
| sea cock (on the face above the passage) | `sea_cock_open` | `sea_cock_shut` |
| pump wheel (1x2) | `pump_wheel_a` (off) / `pump_wheel_b` (on) | |

Each wheel toggles its flag (`CS19_PUMP_A` / `_B`), which swaps one flooded and one drained compartment. A brass plate
beside each wheel explains the rule. Both states keep the way back up open.

## 4. Decks
- **Deck 1, the top deck** (`wat-galleon-1`): the bell's ladder, the forecastle, the main deck (2 chests), the captain's
  cabin (1 chest), then the main hatch down.
- **Deck 2, the gun deck:** the gun hall and **pump A**.
  - A off: the starboard cabin is drained (2 chests).
  - A on: the port passage drains to the fore ladder.
- **Deck 3, the orlop:** the cable tier and **pump B**.
  - B off: the sail locker is drained (1 chest).
  - B on: the bilge walk drains to the hold hatch.
- **Deck 4, the hold:** the cargo rows (a chest, the apothecary's anchor), then the treasure hold. There the Wreck
  Naga waits at (19, 22) with two sahagin; the boss chest lies beyond.

## 5. Mechanics table
| Mechanic | Flag | Visible OFF / ON | Hint | No bypass |
|---|---|---|---|---|
| Pump A (deck 2) | CS19_PUMP_A | wheel A / B, cocks shut / open, `≈` / `_` | the brass plate | the fore ladder's only way is the port passage |
| Pump B (deck 3) | CS19_PUMP_B | the same | the brass plate | the hold hatch's only way is the bilge walk |

## 6. Boss: 147 Wreck Naga
- Base `water_naga`, with a green-teal recolour (`monsters.yaml` variant), at scale 2.4.
- Stats: hp 7400, attack 62, 2 hits, spells LIT2 / HOLD / SLOW. At its phase it takes 3 hits.
- Sim (400 seeds, w_s23 kit): 91.3 % at L28, 79.8 % at L27.
