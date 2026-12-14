# Site 26 (cs26): Hrimfell, design sheet (CS-6)

Band B6. Five maps, 13 chests. Mechanics: **the cairn whiteout** (M8) and **the flame timer** (M11).
**Status: self-approved (2026-12-09).**

## 1. Concept
Hrimfell is the frost giants' hold, cut into a crag above the northern snows. It has stood empty since its last jarl
was laid in the barrow under it. The cold has sealed its doors with glacier ice. The giants kept fire in great
braziers in every hall. Now **Jarl Hrimgar** rises from his bier with his wolves.

## 2. Door, reach and clues
- **Door.** World entrance `wat_hrimfell` at (70, 18). The transition is at (69, 18), and the icon `hrimfell_cairn`
  stands at (68, 17). A snow boulder south of the door leaves it one open side. Spot `wat_s_hrimfell`.
- **Clues:**
  - Onrac's `onrac_old_whaler` at (30, 13): "cairn to cairn".
  - The look at the icon: the same words.

## 3. The whiteout (M8, the Mistwood's pattern)
- The door leads to F0, then F1, F2 and F3.
- Beside exactly one way out of each field stands a waymark cairn (`cairn_guide`). Fallen cairns or bare drifts mark
  the rest.
- **The right way:** F1 east, F2 north, F3 north, which reaches the gate of Hrimfell.
- **Every wrong way** is a transition to `lost` in F0, from which the door is always in reach.

## 4. The flame timer (M11, `wat-hrimfell-2`)
- Three doorways north are sealed with ice (`ice_seal`, the wide one `ice_seal_wide`).
- **Lighting.** Looking at a giant's brazier sets `CS26_KINDLE`. That is the timer `flame`'s start flag, never a game
  flag.
- **Burning.** For 30 steps `CS26_FLAME` holds:
  - every seal shows melted (`ice_seal_melted`);
  - the seals' gates and transitions open;
  - the braziers show lit.
- **Going out.** When the flame dies, the seals freeze again.
- **Braziers:** at (26, 42), (12, 29), (36, 16) and (16, 5). There is one in every hall past a seal, so a party relights
  where it stands. A reload starts with the flame out.
- **Why brazier 3.** Brazier 3 by the stair room was added after S2r failed: no way out after a reload there.

## 5. The hold
- **Hrimfell 1, the gate yard:**
  - the yard (1 chest, the summoner's anchor);
  - the guardhouse (1 chest);
  - the stair up.
- **Hrimfell 3, the jarl's hall:** the long tables, the throne (1 chest) and the barrow stair.
- **The barrow:** Jarl Hrimgar at (17, 15) with two winter wolves, and the boss chest (the apothecary's anchor).

## 6. Mechanics table
| Mechanic | Flag | Visible OFF / ON | Hint | No bypass |
|---|---|---|---|---|
| Waymark cairns | (layout) | cairn / fallen cairn | the whaler, the icon | every other way returns to F0 |
| Braziers | CS26_KINDLE -> CS26_FLAME (30 steps) | brazier cold / lit; seals ice / melted | the frozen banner's line | seals are gates on CS26_FLAME |

## 7. Boss: 150 Jarl Hrimgar
- Base `ogre_chief`, with an ice-blue recolour, at scale 2.9. The first pick, ice_gigas at 3.45, did not fit one page
  (CS-L103).
- Stats: hp 6800, attack 58, size large.
- Sim: 89.3 % at L27, 81.8 % at L26.
