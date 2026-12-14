# Site 20 (cs20): The Lost Oasis, design sheet (CS-6)

Band B6. Four maps, 11 chests. Mechanics: **mirage doors** (M8), a **sun shutter** (M2, once) and a **dark hall** (M7).
**Status: self-approved (2026-12-09).**

## 1. Concept
A desert city lies under the dunes of the western sands. Its gate court is still open to the sky. When its well went
dry, its doorways became mirages. A sphinx of shifting light guards the city's treasure.

## 2. Door, reach and clues
- **Door.** World entrance `wat_oasis` at (27, 48). The transition is at (28, 48), and the 2x2 icon `oasis_ruin`
  stands at (28, 47). A boulder south of the door leaves it one open side. Spot `wat_s_oasis`.
- **Reach.** By airship; B6 doors have air reach (CS-L100).
- **Clues:**
  - The caravan `drover` (two new lines): "draw up the well".
  - The look at the icon: "sleeps under the sand".

## 3. The mirage doors (M8)
- **The court.** Three shimmering doorways stand in the north wall (`mirage_door`, a passage into the wall face). Each
  one's far cell is a same-map transition to `lost`, at the south gate.
- **The windlass.** It stands at the dead well (29, 31), as the pair `windlass` / `windlass_drawn`. Its look sets
  `CS20_MIRAGE` once. Then the patches wall the doorways (`mirage_gone`).
- **The true door.** Between the doorways, a sun carved on the plain wall (`true_door_hidden`) opens
  (`true_door_open`). A `keyItemGates` entry and the transition's `requiredFlag` hold it shut until then (the
  Moonwell's pattern).
- **Hint.** The sundial tablet near the well reads "the city drank before it walked".

## 4. Below
- **B1, the hall of the sun:**
  - a dark hall (M7);
  - a chain on the north wall raises the gilded sun shutter (`CS20_SHUTTER`, once, a flag-driven pair on the wall);
  - the sunbeam opens the sun door at (24, 15), with the same gate pattern, leading to the lower hall and the stair
    down.
- **B2, the tomb rows:** sarcophagi, urns and scroll niches, and the beastmaster's anchor.
- **The vault:** the Mirage Sphinx at (20, 15) with two cobras, then the treasure (the ninja's anchor).

## 5. Mechanics table
| Mechanic | Flag | Visible OFF / ON | Hint | No bypass |
|---|---|---|---|---|
| Windlass | CS20_MIRAGE | doorways shimmer / walled; the sun door carved / open | the sundial tablet, the drover | the true door is a gate on the flag |
| Sun shutter | CS20_SHUTTER | shutter shut / open; the sun door sealed / open | the sundial in B1 | a gate on the flag |

## 6. Boss: 148 Mirage Sphinx
- Base `sphinx`, with a violet recolour, at scale 2.9 (2.95 does not fit one page, CS-L103).
- Stats: hp 6200, attack 52, evade 80, 3 hits. At its phase it takes 4 hits.
- Sim: 88.3 % at L26, 73.0 % at L25.
