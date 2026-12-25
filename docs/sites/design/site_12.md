# Site 12 (cs12): The Sand-Keel, design sheet (CS-4, lesson L7)

Band B5 for the site (its reach, CS-L64); treasure B4 on decks 1 and 2, B5 on deck 3. Three decks, 9 chests. Mechanic:
**sand ballast valves** (M2 toggles, M6 patches): each valve dumps the ship's ballast sand from one hold into its twin,
so one hold of a pair is choked with sifting sand and the other is clear. Plan rows: 7.1 site 12, 9.5. Atlas: section
3 site 12 ("3 sand-filled decks ... sand-flow rooms changed by a valve", Antlion, the aeronaut prologue), section 4
(Aeronaut: recover the hull's boiler coil, the Fire Cannon part, claimed at Gaia).

**Status: self-approved (the user's ruling of 2026-12-09).**

## 1. Concept and story

The original's airship lies buried in the desert south of Crescent (`fir_s_hull`, the levistone hull; untouched). It did not
fall alone. A sister ship of the same lost fleet, the **Sand-Keel**, foundered keel-up a few cells east of it, and only
its broken stern and a rib of its keel stand out of the dune. The Sand-Keel was a heavy hauler: it trimmed itself with
**ballast sand** in paired holds, moved between them by brass valves on its gun deck. The valves still turn. When the
ship broke, its sand flooded every hold; an **antlion** of the deep desert found the sand-filled keel and dug its
funnel in the lowest hold, and the aeronauts' last boiler coil lies in the engine room beside it. The Aeronauts of Gaia
(the atlas's later guild) will pay for that coil.

## 2. Where it is and how it is reached

- **Door.** A new 3x2 world icon on the sand east of the buried hull: the Sand-Keel's broken stern and keel rib
  standing out of a dune (`sand_keel` icon, art on sand / desert at (219-221, 230-231), the same size as the buried
  hull's 3x2 icon beside it). The door is the icon's east flank cell **(222, 231)**: the lake lies east and south of it,
  the icon west, so its only open side is north (222, 230). Spot `fir_s_sandkeel` (222, 231); the breach in the stern
  plating is the door. `fir_s_hull` (221, 235) and `fir_s_desert` (215, 232) are not touched; the hull's hatch NPC
  `fir_hull_hatch` (215, 231) stays.
- **Approach.** By canoe (S14): from Crescent's dock down the lake and the rivers south to the desert's lake shore:
  **193 canoe steps** (measured on the compiled world, the farthest of the four), then a few steps on the sand.
- **Why the difficulty fits.** Boss level **L21**: a S14 canoe party's top is L20; this is the farthest walk of the
  wave from Crescent, past Mistwood's forest; it sits beside the S17 airship hull. One above Mistwood, two below the
  Ember Shrine (the volcano's neighbour).
- **Clues** (L5 style, no world elements so they are not required; given as CS-3 did):
  - a Crescent sage (`fir_crescent_*`, from `CANOE_GIVEN`): "Another ship fell beside the one in the sands. Its stern
    still stands out of the dune, and the sand in it moves when no wind blows.";
  - the look cell at the door: "A stern of riveted plates, half under the dune. Sand trickles from a breach. Painted
    on it: BALLAST VALVES ON THE GUN DECK.";
  - `sites.yaml` `clues`: `{map: crescent, npc: ..., from: [CANOE_GIVEN], says: "the sand in it moves"}`,
    `{map: overworld, near: fir_s_sandkeel, says: "BALLAST VALVES"}`.

## 3. How a ballast valve works (read this first)

Every valve serves a **pair** of holds. One flag per valve (`CS12_VALVE_A` .. `_D`, toggles):

| | valve at FORE (flag off) / AFT (flag on), per its pair |
|---|---|
| the choked hold | sifting sand to the beams (`≈` with the keel set's `sandflow` material: blocked, it shimmers slowly) |
| the clear hold | deck planks under a dusting of sand (`_`, ground 2: walkable) |
| the hopper chute (wall face, at each hold's head) | pouring sand over the choked hold / dry and dark over the clear one |
| the valve (standing 1x2, on the gun-deck side of the bulkhead) | its brass pointer at the painted hold mark |

The valves always stand on the corridor (the gun deck or the trunk), never inside a hold they change, so a turn never
buries the party, and every state leaves the way back to the stair up open (S2).

## 4. Decks (the scripts are authoritative for the cells)

`#` hull (ceiling), `F` face rows (every wall over a floor is ceiling + 2 faces, L23); `.` deck planks; `_` sand-dusted
planks (ground 2); `≈` sifting sand (blocked); `V` a valve; `h` a hopper chute (on the face); `<` `>` stairs / the keel
ladder; `C` chest; `B` boss; `K` boss chest.

### Deck 1, `fir-sand-keel-1` (48x36), the gun deck

```
  aft hold (clear, flag off)          gun deck corridor              fore hold (choked, flag off)
  ##FFhFFFF##                                                       ##FFFFhFFF##
  #___C____#                                                        #≈≈≈≈≈≈≈≈>#
  #________#  captain's cabin                                       #≈≈≈≈≈≈C≈≈#
  ####.#####                                                        #####.#####
  ......V..board......................C..........................................   (y 16-19)
                         the breach passage south to the world door (arrival)
```

Valve A (`CS12_VALVE_A`): off = aft clear / fore choked; on = fore clear (the stair down, a chest) / aft choked (its
chest). The bosun's ballast board stands beside the valve (the first mechanic's hint).

### Deck 2, `fir-sand-keel-2` (48x36), the ballast trunk

The trunk corridor runs bow to stern; four holds open off it, port (north) and starboard (south), fore and aft.

| Valve | Pair | Flag off | Flag on |
|---|---|---|---|
| B (fore) | NF / SF | NF choked, SF clear | NF clear (chest), SF choked |
| C (aft) | NA / SA | NA clear (chest), SA choked | NA choked, SA clear |

SA's own door is stove in (a burst bulkhead, a lying prop). SA is reached only by the **bilge crawl** from SF's south
end, and the keel ladder down is in SA. So the way on asks for B **off** and C **on**; the two other chests want the
other states. The trunk's chest is always reachable.

### Deck 3, `fir-sand-keel-3` (44x34), the keel and the antlion's funnel

Valve D (`CS12_VALVE_D`): off = the **engine room** clear (the boiler and its coil, the aeronaut anchor
`cs12_anchor_aeronaut`, a chest) / the **keel hold** choked; on = the keel hold clear down to the antlion's funnel
(Keelmaw, `CS12_BOSS`, the boss chest behind it) / the engine room choked. The landing's chest is always reachable.

## 5. Mechanics, states and texts

| Mechanic | Flag | Visible OFF / ON | Hint | No bypass |
|---|---|---|---|---|
| Valve A (deck 1) | CS12_VALVE_A | valve FORE / AFT; chutes pouring / dry; holds sand / planks | the ballast board beside it | the holds' only doors are on the gun deck |
| Valves B, C (deck 2) | CS12_VALVE_B, _C | the same, per pair | the trunk's painted plan: "SA STOVE IN - USE BILGE" | SA's door a burst bulkhead |
| Valve D (deck 3) | CS12_VALVE_D | the same | the engineer's slate by the valve | the keel hold's only way in |

Texts: valve "A brass ballast valve, its pointer at FORE. Turn it to AFT?" / on "Sand roars in the trunk. The fore hold
drains through the floor gratings, and the aft hold fills to the beams." (per pair). The ballast board: "BALLAST. FORE
fills the fore hold, AFT the aft. Never stand in a hold while you turn the wheel."

## 6. Boss: 141 Keelmaw (base sand_worm)

- **Look (A + C).** The sand worm's sheet recoloured to a pale bone-and-ochre antlion shell (two ramps: body ochre ->
  bone, maw red -> dark rust), scale about 1.2x its base. Escorts **two Scorpions** (the desert's own small
  stingers). It must read far above them (a large base over two smalls).
- **Fight.** HP and stats tuned for L21 (band-top of B4-B5), one phase at 50 %: "Keelmaw throws sand over the funnel's
  rim and drags at you!" (one more hit). Message on the funnel: "The sand in the keel stirs. A great pale jaw rises out
  of the funnel!"
- **Reward.** Boss chest (B5 cap + 1).
