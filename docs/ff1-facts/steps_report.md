# Steps and encounter rate: this game vs NES Final Fantasy (phase 1, measure only)

Branch `steps-ff1` (cut from `mainline` 9b07bab7). Nothing in the repo changed. All scratch work is in
`/tmp/steps-ff1/`. The raw data and scripts are beside this file (`*.json`, `scripts/`).

## Verdict

**Both parts of the assessment are true where they count, but the overworld half needs one correction.**

1. **Distances and dungeons are smaller. True.**
   - Cornelia to the Temple of Fiends is **25 steps here against 65 in FF1 (0.38x)**.
   - The temple interior has **228 reachable cells against 591 (0.39x)**. Its full clear is **70 steps against 184 (0.38x)**.
   - Over 16 overworld legs the game takes 0.73x FF1's steps: 1,273 against 1,754 (median leg 0.66x, range 0.38-1.33x).
   - The combat dungeons, summed, have 0.60x FF1's floor area, 0.60x its chests (130 against 215) and 0.61x its story steps. Their full clears take 0.64x the steps.
   - **Correction:** the overworld's *total walkable area is not smaller*. It is **20,841 walkable cells against FF1's 12,059 (1.73x)**. The land is bigger, but the places on it sit closer together. Act 1 and the west are compressed the most. The extra land is space between and around sites, not distance along the routes.
2. **A higher encounter rate compensates. True.**
   - Encounters per step are about 1.5-2.8x FF1's, so the *expected battles per route are about the same as FF1's*:
     - overworld legs: 1.07x FF1's battles on 0.73x the steps;
     - combat-dungeon story routes: 0.93x the battles on 0.61x the steps;
     - full clears: 1.05x the battles on 0.64x the steps.
   - The Cornelia to temple approach is the sharpest case. Its `temple_approach` zone rolls every 13 steps, against FF1's 25.6, and it gives 1.75 expected battles against FF1's 1.64. **That is 2.8x the battles per step.**
   - Inside the temple a battle comes every 17 steps, against FF1's 32 (1.9x per step).
   - At sea the gap is largest: Pravoka to Elfheim gives **8.5 expected battles against FF1's 2.3** (`a1_aldi` rolls every 11.5 steps; FF1's ship rolls every 85).
   - The game's countdown is uniform between a min and a max (overworld 10-22). FF1 makes an independent roll on each step. So here battles come at a steady beat, never within `min` steps of the last one. That probably makes them feel more frequent than the mean alone would suggest.

There is one more structural point, for phase 2 and not part of the verdict. The level bands are not reached on the routes alone. The curve model (the verifier's) counts 1,273 fights to Chaos:

| Source of fights | Fights |
|---|---|
| Story route, steps as walked | 242 |
| Exploring each dungeon or town map once | 718 |
| The rest: the per-stage `grind` multipliers (1.0-7.0) on route fights | about 313 |

So the balance already assumes heavy extra walking. More steps at FF1's lower rate would replace some of that grind, rather than add XP on top of it.

## 1. FF1 reference (sources)

Numbers are from the NES ROM data and code as published in two public repositories. Maps were decoded in scratch
(`/tmp/steps-ff1/ff1src`), measured, and only the derived figures are kept; no FF1 data enters the repo.

- **Disch's FF1 disassembly** (github.com/Entroper/FF1Disassembly, `Final Fantasy Disassembly/`):
  - `bank_0F.asm` `OWCanMove`, the overworld rule: `@Fighting: LDA #10 ; 10/256 chance ... CPX #$04 (ship) ... LDA #3 ; 3/256 chance`. A roll is made only on tiles whose property byte 1 has bit 6 ("fighting occurs on this tile") set. The canoe uses the land rate, because only the ship is special-cased.
  - `SMMove_Battle`, the standard-map rule: a roll is made only on random-battle tiles, `BattleStepRNG < battlerate`. The rate is `lut_BattleRates+1+map` (`bin/0B_8C00_mapencounterrates.bin`).
  - `BattleStepRNG` walks the 256-byte `lut_RNG` (`bin/0F_F100_rngtable.bin`). The table is verified to be a permutation of 0-255, so the long-run chance is exactly rate/256.
  - Maps were decoded with `LoadOWMapRow` / `DecompressMap` (overworld: bank 01) and `LoadStandardMap` (banks 04-07). Tile properties are in bank 00 (`lut_OWTileset`, `lut_SMTilesetProp`). Teleports are `lut_EntrTele_*` / `lut_NormTele_*`, map objects `lut_MapObjects`, and new-game vehicle data is at bank 00 $3000.
- **FF1Randomizer** (github.com/FiendsOfTheElements/FF1Randomizer, `dev`):
  - `FF1Lib/maps/default.json` `OverworldCoordinates` (the vanilla entrance tiles);
  - `FF1Lib/Enums.cs` `MapIndex`;
  - `FF1Lib/Teleporters.cs` (vanilla teleport destinations, which match the ROM table);
  - `FF1Lib/ItemLocations.cs` (the key-item chest indices: Crown 0x1C, Floater 0x72, Rat's Tail 0x83).
- Vanilla new-game data (bank 00 $3000): ship at (210, 153), airship at (221, 237), bridge at (152, 152), canal at (102, 164), start at (153, 165).

**FF1 encounter rates (mean steps per battle = 256 / rate):**

| Where | Chance per step | Mean steps |
|---|---|---|
| Overworld land, on foot (fight tiles: 11,773 of 12,059 walkable tiles) | 10/256 | 25.6 |
| Rivers by canoe | 10/256 | 25.6 |
| Sea by ship | 3/256 | 85.3 |
| Airship | none | - |
| Every dungeon floor (battle tiles only, which are most of the floor) | 8/256 | 32 |
| Flying Fortress 5F | 24/256 | 10.7 |
| Temple of Fiends (past), fiend floors Earth / Fire / Water / Air | 9 / 10 / 11 / 12 (/256) | 28.4 / 25.6 / 23.3 / 21.3 |
| Chaos floor | no battle tiles | - |

Towns, castles, the Northwest Castle, the Dwarf, Matoya and Sarda caves and both Bahamut floors have no battle tiles.

**Unverifiable, or a stated approximation:**

- **No-battle tiles are approximate.** Moves count as 1 step each, and map objects (NPCs) are not counted as obstacles.
- **Fiend positions are approximate.** Lich, Kary, Kraken and Tiamat are taken at the post-fight exit tile of the last floor, which is beside the fiend. The Waterfall robot and Chaos are taken as the farthest object on their floor.
- **The FF1 ship is idealised.** It boards from any dock and lands only on DOCKSHIP tiles; it does not track its parked position. The game side uses the same idealisation.
- **FF1 airship landing is read from the tile data, not confirmed.** It is taken as "property bit 3 clear": grass only.
- **"Typical total battles in an FF1 playthrough" is not measured.** Grinding is player-dependent, so there is no ROM figure for it.

## 2. Method (this game)

- **The world and its legs.** I ran a BFS on the compiled `assets/maps/ai/overworld.yaml`, using the field rules' terrain sets:
  - modes: walking, the canoe on River / Lake, the ship on Water;
  - the ship boards and disembarks at the `docks`;
  - every patch is open, the world wraps, static NPCs block, and transitions end a walk.
  - The expected battles on a step are the mode multiplier (walk 1, canoe 0.5, ship 1) divided by the mean of the cell's zone rate, or of the map default (10-22). These are the rates after `world_balance.py`'s step-mean factors.
  - FF1 used the same BFS on its decoded map. Both games count from the origin door to the target door.
- **Dungeons.** I loaded each compiled map with every patch open and every `hideIf` NPC gone.
  - **Story:** the shortest route through the stairs, from the entrance arrival to the boss's encounter cell (or NPC).
  - **Full clear:** for each walkable section of each floor that holds an arrival, a tour from the arrival over every chest (its open cell), every stair and the boss. I used nearest neighbour then 2-opt on the floor's BFS distances. I applied the same code to FF1's decoded floors.
  - I added up the expected battles on every cell each path steps on.
- **The story route (verifier).** I took the curve model's witness walk (`questCurve.ts`), run from an instrumented scratch copy with no repo change. It gives the steps per stage by mode, the route fights and the exploration fights (table 6).

## 3. Overworld legs

| Leg | Modes | FF1 steps | Game steps | game/FF1 | FF1 battles | Game battles | game/FF1 |
|---|---|---|---|---|---|---|---|
| Cornelia - Temple of Fiends | walk | 65 | 25 | **0.38** | 1.64 | 1.75 | 1.06 |
| Cornelia - Pravoka (bridge) | walk | 104 | 83 | 0.80 | 3.32 | 5.12 | 1.54 |
| Cornelia - Matoya | walk | 83 | 63 | 0.76 | 2.54 | 3.88 | 1.53 |
| Pravoka - Matoya | walk | 109 | 84 | 0.77 | 4.10 | 5.19 | 1.26 |
| Pravoka - Elfheim | ship + walk | 156 | 108 | 0.69 | 2.25 | 8.52 | **3.79** |
| Elfheim - Marsh Cave | walk | 102 | 60 | 0.59 | 3.95 | 2.41 | 0.61 |
| Elfheim - Western Keep | walk | 77 | 49 | 0.64 | 2.97 | 2.68 | 0.90 |
| Elfheim - Dwarves | ship + walk | 155 | 115 | 0.74 | 3.23 | 4.82 | 1.49 |
| Dwarves - Melmond (canal) | ship + walk | 116 | 71 | 0.61 | 2.39 | 2.14 | 0.90 |
| Melmond - Cavern of Earth | walk | 67 | 32 | 0.48 | 2.54 | 1.27 | 0.50 |
| Melmond - Giant's / Titan's tunnel | walk | 57 | 22 | 0.39 | 2.11 | 0.58 | 0.27 |
| Tunnel west - Sarda | walk | 43 | 44 | 1.02 | 1.64 | 1.18 | 0.72 |
| Melmond - Crescent Lake | ship + walk | 214 | 284 | 1.33 | 4.29 | 7.75 | 1.81 |
| Crescent - Gurgu Volcano | canoe + walk | 118 | 68 | 0.58 | 4.53 | 2.54 | 0.56 |
| Crescent - Ice Cavern | canoe + ship + walk | 229 | 124 | 0.54 | 7.26 | 4.00 | 0.55 |
| Onrac - Waterfall | canoe + walk | 59 | 41 | 0.69 | 2.27 | 0.95 | 0.42 |
| **Total (16 legs)** | | **1,754** | **1,273** | **0.73** | **51.0** | **54.8** | **1.07** |

**Battles per step:**

| | Overall | On foot | At sea |
|---|---|---|---|
| FF1 | 0.029 | 0.039 | 0.012 |
| Game | 0.043 (1.48x FF1) | about 0.05-0.08 in act 1 and Elfland, 0.03 in the late zones | 0.03-0.09 |

**Airship hikes** (fewest steps from the nearest landing to the site, on foot plus canoe):

| Site | FF1 | Game |
|---|---|---|
| Citadel / Ordeals | 96 | 1 |
| Onrac | 49 | 28 |
| Waterfall | 82 | 27 |
| Caravan | 17 | 27 |
| Gaia | 1 | 1 |
| Mirage | 25 | 33 |
| Lufenia / Lefein | 83 | 28 |
| Bahamut | 5 | 1 |

The NW2 hike floor (no landing within K 25 steps) puts most of the game's hikes at 27-34 steps. FF1's are longer at Ordeals, Lufenia and the Waterfall, and shorter at Gaia, Bahamut and the Caravan.

**Walkable area:**

| | FF1 | Game |
|---|---|---|
| On foot | 12,059 tiles (11,773 with fights) | 20,841 cells |
| River / lake | 893 | 1,111 |
| Ship water | 45,007 | 38,602 |

**Anchor geography (side finding):** `assets/data/world-anchors.yaml`'s `ref` offsets were written "from general knowledge" (WORLD_PLAN 2.1). Against FF1's real entrance tiles (`anchors_cmp.json`), most are within 2-6 tiles. These are off:

| Anchor | FF1's real offset | `ref` | Note |
|---|---|---|---|
| Matoya | (16, -45), north-east of Cornelia | (-40, -36), north-west | |
| Bahamut | (-56, -111) | (20, -80) | |
| Crescent | (67, 56) | (68, 20) | |
| Elfheim | (-16, 60) | (-16, 48) | |
| Titan's east mouth | (-110, 12) | (-92, 4) | |
| Dwarves | | | moved by ruling D-NW2-5 |
| Ice | | | moved by ruling D-NW2-5 |

The Cornelia to Temple pair is `distanceExempt` ("act-1 compression"). Its straight-line distance is 15 cells here against 45 tiles in FF1 (0.34x).

## 4. Dungeons

Cells are the reachable walkable cells. "Story" runs from the entrance to the boss; "clear" is the tour over every chest, every stair and the boss. Battles are expected values.

| Dungeon | Floors FF1 / game | Cells FF1 / game (g/F) | Chests FF1 / game | Story steps FF1 / game (g/F) | Story battles FF1 / game | Clear steps FF1 / game (g/F) | Clear battles FF1 / game (g/F) |
|---|---|---|---|---|---|---|---|
| **Temple of Fiends** | 1 / 1 | 591 / 228 (**0.39**) | 6 / 4 | 8 / 14 | 0.2 / 0.8 | 184 / 70 (**0.38**) | 4.8 / 3.9 (0.81) |
| Matoya's cave | 1 / 1 | 182 / 91 | 3 / 0 | 22 / 11 | - | 34 / 13 | - |
| Western Keep (NW Castle) | 1 / 2 | 511 / 807 | 3 / 4 | 23 / 59 | 0 / 2.6 | 227 / 205 (0.90) | 0 / 8.9 (FF1 has none) |
| Marsh Cave | 3 / 3 | 3,638 / 1,197 (0.33) | 18 / 9 | 165 / 103 (0.62) | 4.4 / 5.0 | 782 / 361 (0.46) | 20.1 / 17.2 (0.86) |
| Dwarf cave | 1 / 1 | 465 / 600 | 10 / 0 | 69 / 22 | - | 127 / 24 | - |
| Cavern of Earth (to Lich) | 5 / 5 | 2,680 / 1,610 (0.60) | 24 / 16 | 433 / 186 (0.43) | 13.0 / 7.6 (0.58) | 1,065 / 483 (0.45) | 30.6 / 19.0 (0.62) |
| Titan's / Giant's tunnel | 1 / 1 | 107 / 264 | 4 / 1 | 31 / 33 | 0.9 / 0 (no table) | 66 / 46 | 1.8 / 0 |
| Sarda's cave | 1 / 1 | 155 / 73 | 0 / 0 | 48 / 5 | - | 48 / 9 | - |
| Gurgu Volcano | 5 / 5 | 3,502 / 1,961 (0.56) | 37 / 17 | 355 / 159 (0.45) | 4.8 / 6.5 (1.36) | 1,093 / 548 (0.50) | 19.8 / 21.7 (1.10) |
| Ice Cavern | 3 / 3 | 1,271 / 1,574 (1.24) | 16 / 10 | 278 / 144 (0.52) | 7.8 / 7.1 | 443 / 430 (0.97) | 11.2 / 19.8 (1.76) |
| Citadel (Ordeals) | 3 / 3 | 854 / 1,234 (1.44) | 10 / 10 | 175 / 87 (0.50) | 3.4 / 3.5 | 295 / 309 (1.05) | 5.4 / 12.1 (2.22) |
| Waterfall | 1 / 1 | 1,069 / 220 (0.21) | 6 / 2 | 169 / 15 (0.09) | 5.1 / 0 (no table) | 172 / 86 (0.50) | 5.3 / 0 |
| Sea Shrine | 5 / 5 | 4,197 / 1,795 (0.43) | 32 / 14 | 362 / 109 (0.30) | 10.6 / 4.9 (0.46) | 1,159 / 519 (0.45) | 23.5 / 20.0 (0.85) |
| Mirage + Sky Castle | 8 / 8 | 5,144 / 3,158 (0.61) | 52 / 23 | 343 / 397 (1.16) | 12.1 / 16.2 | 1,078 / 967 (0.90) | 32.4 / 38.3 (1.18) |
| ToF past / Temple of the Past | 8 / 6 | 4,695 / 2,836 (0.60) | 7 / 20 | 559 / 461 (0.82) | 16.8 / 19.2 | 933 / 781 (0.84) | 29.3 / 32.2 (1.10) |
| Bahamut / Cardia Deep | 2 / 1 | 374 / 1,850 | 0 / 1 | 104 / 62 | 0 / 0.4 | 104 / 384 | 0 / 3.3 |
| **Combat dungeons, total** | | **28,259 / 16,884 (0.60)** | **215 / 130** | **2,901 / 1,767 (0.61)** | **79.0 / 73.4 (0.93)** | **7,497 / 4,805 (0.64)** | **184.3 / 193.1 (1.05)** |

The combat-dungeon total covers the Temple of Fiends, Western Keep, Marsh, Earth, Titan, Gurgu, Ice, Citadel, Waterfall, Sea Shrine, Mirage + Sky and the Temple of the Past.

**Mean steps per battle in this game's dungeons:**

| Dungeon | Steps per battle | Against FF1's 32 |
|---|---|---|
| Temple of Fiends | 17 | 1.9x per step |
| Marsh Cave | 20 | |
| Ice Cavern | 20 | |
| Western Keep | 22 | FF1 has no battles here |
| Sea Shrine | 22 (B1 none) | |
| Temple of the Past | 22 | |
| Earth, Gurgu, Citadel, Mirage, Sky | 24 | 1.3x |
| Cardia warrens | 30 | |
| Waterfall, Giant's tunnel, Sage cave | none | FF1 has battles in the Waterfall and Titan's tunnel |

Every floor of the long FF1 dungeons (Marsh B3, Gurgu B2 / B5, Sea Shrine, Earth B4) is 1.5-3x the game's floor.

## 5. The Temple of Fiends (the user's example)

| | FF1 | This game | game/FF1 |
|---|---|---|---|
| Cornelia door to temple door | 65 steps | 25 steps | 0.38 |
| Approach rate | 25.6 steps per battle | 13 (`temple_approach` 8-18) and 16 (map default) | 2.0x per step |
| Approach battles (expected) | 1.64 | 1.75 | 1.06 |
| Interior: reachable cells | 591 (64x64 map) | 228 (24x22 map) | 0.39 |
| Interior: chests | 6 | 4 | |
| Interior: entrance to Garland | 8 steps (FF1's Garland stands just inside) | 14 steps | 1.75 |
| Interior: full clear (6 / 4 chests + Garland) | 184 steps, 4.8 battles | 70 steps, 3.9 battles | 0.38 / 0.81 |
| Interior rate | 32 steps per battle | 17 | 1.9x per step |

## 6. The story route as the verifier walks it

These are the instrumented curve model's figures (`curve_by_stage.json`):

| | Steps |
|---|---|
| World map, on foot | 1,894 |
| World map, ship | 842 |
| World map, canoe | 343 |
| World map, airship | 1,417 |
| Interiors | 3,735 |

The fights it counts are:

| Fights | Count |
|---|---|
| Route fights, as walked | 241.9 (world map 129.7) |
| Exploration fights (every walkable cell of each map once, the first time it is entered) | 718.2 |
| Grind-weighted total | 1,272.8 |

Grind per stage: S11 7.0, S10 and S14 6.0, S12 5.0, S6 and S13 4.0, S15 and S17 3.0, most others 1-2.5. The stage start, its level and its band are in `curve_by_stage.json`. The Lich at L17.1 and the Chaos path at L35.7 are as `quest --strict` reports them.

## Files

- `world_pairs.json`: every leg's steps by mode, expected battles, the game zones crossed, the hikes and the areas.
- `ff1_dungeons.json`, `game_dungeons.json`: the per-floor cells, battle cells, chests and clear tours.
- `totals.json`, `anchors_cmp.json`, `curve_by_stage.json`.
- `scripts/`: the decoders and measurements, reproducible from `/tmp/steps-ff1`. `fetch*.py` downloads the public sources; `steps.ts` is the vite-node driver for the instrumented curve copy.
