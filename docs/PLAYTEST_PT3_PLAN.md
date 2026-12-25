# Playtest 2026-11-30 (Cornelia -> Elfheim): plan PT3

Pictures: `north_bridge.png` (the 1-cell bridge at (164,133) and act 1's straight ranges), `world.png` (the whole
world), `fords.png` (the other bridges, which are fine).

## 1. Rooms with doors (classic style), lockable

**Finding.** There is no door or room system. The Temple of Fiends' Mystic Key "alcove" is a floor gap with an
invisible key gate on it (`a1/temple.py:127`); the field animates the step onto the gate and snaps back
(`ExplorationScene.ts:463`), hence the "pushed back, no door" feel. The AR door props (iron door, bar gate, portcullis)
are wall dressing with no logic.

**Plan.**
- D1, the mechanism:
  - **Map data.** A map gets `rooms: [{id, cells (rects), doors: [{x, y, locked?: requiredItem}]}]`. A door is a walkable
    cell in the room's wall, drawn with door art (closed, plus an open frame while someone stands in it).
  - **Locked doors** are ordinary `keyItemGates` (`requiredItem: mystic_key`), so the verifier and the mutation suite
    are unchanged. Optional loot rooms get `nonLoadBearing` rows.
  - **The original's view.** From outside, a room's interior is covered by its roof (the map's wall-top material, baked by the
    compiler as a per-room overlay, like the patches). Step through the door and the roof lifts while everything
    outside the room goes black, as on the NES.
  - **No bounce.** A shut gate refuses the step in place ("Locked." / its message) instead of moving the hero in and
    back. This applies to every gate in the game, the bridge gate too.
- D2: the original's Mystic Key rooms:
  - Temple of Fiends (the treasury becomes a walled room with a locked door; the other side rooms as the original has them);
  - Cornelia Castle treasury (`castle.py` is at its line ceiling: extract first);
  - the Elfheim castle vault;
  - the Western Keep treasury;
  - Marsh Cave B3's locked room;
  - the Dwarves' strongroom.
- D3 (user ruling 2026-11-30: all the original's rooms): the original's unlocked door rooms, in Marsh Cave B2/B3, the Sea Shrine, the Sky Castle, the Temple of the Past and the
  castles' side rooms.
- **Art.** The approved AR iron door is the locked door and a plain door comes from the castle kit, so nothing new is
  needed. User ruling 2026-11-30: existing art now; a ChatGPT pack for per-dungeon doors (stone, wood, temple, sky) is made for later.

## 2. The bridge to nowhere north of the Cornelia bridge

**Finding.** It is at (164,133). When a road corridor meets a river's dry tail, `hydro.crossing` falls back to bridging
it anyway (`worldgen/hydro.py:118`), leaving a bridge with grass on both flanks. It is the only such case: the other 5
hits of a whole-world scan are the north bridge's own ends, Pravoka's jetty, and two fords over diagonal rivers that
read correctly.

**Plan.**
- A crossing must have river on both flanks; with none, the river's stub under the corridor is filled as land
  instead.
- A new `world.py` gate, `fords`: every `=` cell outside the pinned bridges, piers and patches has water on both
  flanks of its crossing.

## 3. Mountain ranges as straight lines

**Finding.** Confirmed (see `world.png`). Act 1's route barriers of the original from pass S1 are axis-aligned 2-cell rectangles in
the template (`A1_WALLS`, `world_a1_pins.py:86`): the north-shore ridge (about 70 cells straight), the vale wall,
Matoya's three-sided "box" and the spur. A few other spec walls are straight too: the east wall `W_east`, FIRE's
L-shaped ranges round Crescent and Gurgu, and the channelled river beside them. The warped ridges elsewhere (ELF,
EARTH) are uniform 2-cell ribbons.

**Plan.** A massif pass in the generator (`worldgen/relief.py`), for every wall, barrier and ridge:
- a noise-warped centreline;
- a guaranteed impassable core 2 cells wide (so every barrier's minimum cut is unchanged or larger);
- flank mass of 0-4 more cells by low-frequency noise, so ranges swell into massifs and pinch at saddles;
- spurs branching off the main line, ragged tapered ends of scattered peaks, and forest or hill skirts on the foothills.

Act 1's rectangles become polylines through the same corridors (Matoya's box becomes a horseshoe of cliffs open to the
south). The flanks never cover the keep mask (roads, sites, doors, pins, corridors).

**Gates that must hold.** Barrier cuts, `approaches` (each detour of the original still forced), `orig_legs` and travel windows,
`prewalk`, act 1's walks, land in [33k, 40k], and G-NW1..3. Then the full recompile, the mutation suite and a re-fit of
the grind for the stages whose routes move.

## 4. Sea encounter rate too low

**Finding.** Ship zones roll the original's 3/256 per step. The Pravoka -> Elfheim voyage is 133 sea steps: 1.6 battles on
average, and no battle at all on about 1 voyage in 5. You hit that case, so the rate works as designed.

**Plan.** Raise the ship chance to 6/256 (user ruling 2026-11-30): about 3.1 sea battles on that voyage, and a calm crossing only about 1 in 25.
This goes in `world_balance.py` (one constant), `orig-travel.yaml` notes and the D-S2 note. Then re-fit the grind of the
voyage stages (S2, S4, S10, S14, ...); under the standing rule, any guardrail that trips is logged and reported.

## 5 + 6. Beds are 1 cell; the sleeping prince does not lie in a bed

**Finding.**
- The approved Gemini bed is 32x58 px in a 48x96 footprint and blocks only its top cell, so it reads as about 1.2
  cells beside 2-cell people. There are 49 bed placements on 42 maps.
- The prince stands upright on a carpet "bier". Field NPCs have no lying pose.
- How to wake him: the Crown from Marsh Cave B3 -> the "king" of the Western Keep (Astos; win the fight, get the
  Crystal Eye) -> Matoya (the Herb) -> talk to the prince.

**Plan.**
- **A full-length bed** (head at the top cell, blanket over the second; blocks both cells). It is made from the approved
  bed by lengthening its blanket rows (whole-row repeats, no new colours, crisp; the same seam method as the kneel
  bridge), so no AI call is needed.
- **Every bed placement** is re-checked: the compiler's reachability check catches any room the longer bed blocks, and
  those rooms get the bed moved.
- **The sleeping prince** is a new static field sprite, `elf_prince_asleep`: his approved head on the pillow, the
  blanket over him (composited from approved pixels). It is drawn as the NPC on the bed's foot cell, so talking works
  as now. Awake, he stands beside the bed, which is empty again.
- **The chamber** gets the bed between the two orbs instead of the bier.
- **Hint audit** of the herb chain: every step (crown -> keep -> eye -> Matoya -> herb -> prince) gets a pointer line
  in Elfheim, the keep or Matoya where one is missing.
- **Optional.** A ChatGPT pack (single and double bed, a sick bed, the prince asleep) to replace the interim art later.

## 7. A real port

**Finding.**
- A dock is one unmarked Water cell (`stamps.docks`).
- The ship may land only from that exact cell (`fieldRulesVehicles.ts:90`).
- Pravoka has a 2-cell plank quay and two posts; Elfheim and the dwarves have one post each; Melmond, Crescent and the
  Frost Shore have nothing.

**Plan.**
- **A harbour stamp per dock** (all 6):
  - a small bay carved into the coast beside the town, 3-5 cells wide and 4-6 deep, open to the sea by a short mouth;
  - a stone quay (walkable, `ar_cobble` edging) round its head;
  - a plank pier with mooring posts;
  - a lantern post, and a moored fishing boat where there is room.
- **Every water cell along the quay is a berth.** `docks` cells become lists, and the ship lands from any berth. The
  verifier reads the same docks.
- **Gates.** The quay's straight edges go on the exemption list (440 of the 600 cap used). `docks` and `dock_towns`
  (gate within 12 steps) stay, and the ship legs stay in their windows.
- **Art.** Existing pieces only (cobble, planks, `dock_post`, `fishing_boat`, `lighthouse`). A ChatGPT harbour pack
  (crane, warehouse, pier head) is optional later.

## Order, review, merge

| Branch | Items | Size |
|---|---|---|
| `pt3-world` | 2, 3, 4, 7 (one world recompile, the grind re-fit) | large |
| `pt3-rooms` | 1 (D1-D3) | large |
| `pt3-beds` | 5, 6 | medium |

- **Process:**
  - Momus reviews this plan;
  - each branch gets a code review plus a browser check (`?mute=1`), with screenshots to `~/temp/ff-game/playtest2/`;
  - one integration batch with every gate;
  - then fast-forward `mainline` and push.
- **No stops.** Balance guardrails never stop the build (the standing rule); every relaxed guardrail is reported at the
  end.

---

## Rev 2 (Momus round 1: REJECT 2/5; every required and suggested fix answered here; this section binds over the above)

### R0. Branch order, ownership and merge rules (fixes 10, S3)
- **Order: `pt3-beds` -> `pt3-rooms` -> `pt3-world`.** Each branch is cut from the previous one's head once that head
  passes its own gates, so later branches inherit the earlier ones and merges are fast-forwards.
  - `pt3-beds` owns the `castle.py` extraction: move the barracks and treasury helpers into `layouts/castle_rooms.py`,
    leaving `castle.py` <= 360 lines, behaviour-neutral (byte-equal output) and committed first.
- **Shared files.**
  - `common.py` `Room`: beds add `long_bed()` (below); rooms add `room()` / `door()`.
  - `quest.yaml`: rooms edits only `nonLoadBearing`; world edits only the `grind` values.
- **Generated files are never hand-merged.** Re-run every layout script, `world.py` and the compile at each step:
  `git diff --exit-code assets assets-src/maps` after a rerun.
- **Integration expectations.**
  - The massif changes more than `PAINT_LIMIT` (160) chunks, so the compile falls back to the full compile and the full
    `--check-determinism` (about 7 min, 13 GB).
  - The mutation cache will miss (about 23 min live). Planned, not a failure.

### R1. Rooms with doors (fixes 5, 6, 7, 8)
**Data and contracts.**
- **`MapData.rooms?: RoomDef[]`** (`src/types/index.ts`), with `RoomDef = {id, rects: [x0,y0,x1,y1][], doors: {x, y}[]}`.
  - Validator: `src/core/schemaValidationRooms.ts`. It checks that rects are on the map, doors sit on a rect's border
    or the cell just outside it, doors are walkable, and rooms don't overlap.
  - The compiler copies `rooms` (`build_hooks.rooms`) and bakes one roof overlay PNG per room into
    `assets/maps/ai/<id>/roof_<room>.png`. The roof art is the map kit's wall-top material, the same one its walls use.
- **Locked doors.** A door with a lock is a `keyItemGates` entry on the same cell (`requiredItem: mystic_key`,
  `permanent: false`). The room itself carries no lock field.
- **The door cell counts as inside.** Standing in the doorway shows the room.

**Runtime view** (`src/scenes/exploration/FieldRooms.ts`, pure state in `roomState.ts`).
- **Outside a room:** its roof sprite is drawn in a new `roofLayer` above the characters and below `aboveContainer`'s
  above-art, so pillars and arches still overlap the roof.
- **Inside (the hero's cell in a room's rects or doors):**
  - the roof hides;
  - a black mask covers every cell not in the room, drawn above the characters and the above layer, below the HUD and
    dialog;
  - NPCs, wanderers, chests and ambient flames/glows whose cell is outside the room are hidden while the mask shows (by
    cell, through `FieldAmbient` and the NPC container's visibility).
- **On load:** the state is computed from the loaded cell, so a save loaded inside a room shows the inside view.
- **Door frames:** a door cell shows its closed door art (a deco), swapped for its open art while the hero or an NPC
  stands on it. This needs a new `doorArt: {closed, open}` on `RoomDef.doors[i]`, two kit parts, and a runtime sprite
  swap in `FieldRooms`. Chests stay where they are.
- **No mode 7** (dungeons and castles only). The world map has no rooms.

**No-bounce** (`src/scenes/ExplorationScene.ts` ~463-474).
- A shut gate is tested before the move starts: `fieldRules.canEnter(from, to)` returns the gate. The player turns to
  face it, the move never starts, the gate message shows, and `step.setFlags` does not run (it only ran on `ok`).
- Game rules are unchanged, and the verifier is untouched (it already treats a refused `fieldStep` as no move).
- Tests updated to the in-place refusal: `tests/scenes/Act1Blockers.test.ts`, `tests/scenes/ExplorationScene*.test.ts`,
  plus any test that asserts `setPosition(stepOrigin)`.
- New test `tests/scenes/gateNoBounce.test.ts`: the hero's cell never changes and the message shows exactly once.

**D0: the room table comes first.**
- The rooms agent's first commit is `docs/PLAYTEST_PT3_PLAN.md` section R1 table, one row per room. Columns: map id,
  room rects, door cells, locked (Y/N), chests inside (ids; moved: Y/N), the `nonLoadBearing` ref when locked and
  optional, and the original's source (NES map and room).
- It is derived from the original's maps (the public disassembly / FAQ maps, facts only) against our layout of each map. Scope:
  - Mystic Key rooms: Temple of Fiends, Cornelia Castle, Elfheim castle vault, Western Keep, Marsh Cave B3, the
    Dwarves' strongroom.
  - Unlocked door rooms that the original has on maps we built: Marsh Cave B2/B3, Sea Shrine B1-B5, Sky Castle 1F-5F, Temple
    of the Past 1-5, and Cornelia/Elfheim castle side rooms.
- **A room is placed only where our layout has a matching enclosed space.** If it would need a re-carve that changes
  `orig-travel.yaml` figures, those figures must stay in window: no chest removed, cells >= 0.8x.
- **Gear check.** For every chest newly behind the Mystic Key, check `kitSources.test.ts` (`found` gear) and the curve.
  If a kit's `found` item moves behind the key before its stage has the key, take it out of that kit's `found` and log
  it.

**Tests and gates (pt3-rooms).**
- Failing first:
  - `tests/core/schemaValidationRooms.test.ts`;
  - `tests/scenes/exploration/fieldRooms.test.ts`: roof shown and hidden, mask cells, outside NPCs and flames hidden,
    load inside a room;
  - `tests/data/rooms.test.ts`: every row of the R1 table is present in the compiled maps with its doors, and locked
    rows carry a mystic_key gate;
  - `gateNoBounce.test.ts`.
- Commands:
  - `npm run build`, `npm run test:fast`;
  - every edited layout script, `build_map.py <id>` and `--check-determinism <id>`;
  - `npm run quest -- --strict`;
  - `npm run quest -- --strict --mutate --jobs 6` (it edits `nonLoadBearing`; no element may be left uncaught);
  - `npm run travel` (every dungeon in window).
- Previews: `?mute=1&scenario=pt3_temple_room` (outside and inside the treasury), `pt3_castle_treasury`,
  `pt3_marsh_b3_room`, `pt3_sea_shrine_room`.

### R1 table (D0)

Derived 2026-11-30 from the original's public treasure lists and dungeon maps (the RPGClassics shrine, `docs/orig-facts/README.md`: "Treasure lists and
locations", which marks the locked chests (L), and its floor maps; facts only) against our compiled sources
(`assets-src/maps/<id>.yaml`), with a dead-end-chamber scan (a chamber of 2x2-walkable cells reached by one opening of
at most 2 cells) as the candidate list. Rects are inclusive interior cells `[x0, y0, x1, y1]`; a door is the opening
cell on the rect's border or just outside it (the door cell counts as inside, R1). Two door cells = a double door
(D-PT3R-3). "Locked" = a `mystic_key` gate on every door cell (`permanent: false`, but the Elfheim vault keeps its
`permanent: true` + `ELF_T_VAULT_OPEN`). Chests: ids as compiled; "moved" only where a re-carve moves them. NLB = the
`nonLoadBearing` row the stage needs (`{map, kind: gate, at}` on the stage whose `maps` hold the map).

**The original's Mystic Key rooms (7 rooms on 6 maps; the original: Corneria Castle 6 (L), ToF 3, Elf Castle 4, Northwest Castle 3, Marsh
Cave B3 3, Dwarf Cave's big locked room 9).**

| # | map | room | rects | doors | locked | chests inside (moved) | NLB (stage) | The original's source |
|---|---|---|---|---|---|---|---|---|
| L1 | temple-of-fiends | treasury (a vault up a passage since classic pass E, CS-L301) | [13,7,16,9], [14,10,14,11] | (14,12) | Y (the CG-2 gate) | chest_were_sword, chest_rune_sword (N) | exists: at [14,12] (S0) | ToF 1F, the locked room (Were Sword, Rune Sword, Soft) |
| L2 | cornelia-castle | treasury vault (re-carve, D-PT3R-5) | [39,19,41,21], [40,22,40,22] | (40,23) | Y | chest_treasury_cabin -> (39,19), chest_treasury_phoenix -> (41,19) (Y) | at [40,23] (S0) | Corneria Castle 1F, the locked treasury (6 chests, the TNT among them) |
| L3 | elfheim-castle | vault room (re-carve, D-PT3R-6, D-PT3R-18) | [19,4,22,7], [20,8,20,8] | (20,9) | Y (load-bearing: S9's TNT, GT-10) | none; the stair down to `elfheim-vault` (3 chests) moves inside, to (21-22, 6) | none (load-bearing) | Elf Castle, the locked treasury (4 chests) |
| L4 | western-keep-2f | reliquary | [4,3,4,4] | (4,5) | Y | chest_reliquary (gold_armlet) (N) | at [4,5] (S6) | Northwest Castle, the locked room (Falchion, Power Staff, Iron Gauntlet) |
| L5 | western-keep-2f | armoury | [29,3,29,4] | (29,5) | Y | chest_armoury (N) | at [29,5] (S6) | as L4 (the keep is symmetrical: the original's one room is our two niches) |
| L6 | marsh-cave-b3 | vault and embalmers' room | [23,12,29,15], [30,13,31,14], [32,4,37,14], [26,16,26,16] | (26,17) | Y | chest_elf_d_b3_vault (N) | at [26,17] (S5) | Marsh Cave B3, the locked door at the bottom (3 chests) |
| L7 | dwarf-hall | strongroom | [39,14,42,21] | (38,17), (38,18) | Y | chest_ert_o_hall_1 .. _10, chest_ert_o_hall_dragon_sword (N) | at [38,17], [38,18] (S10) | Dwarf Cave, the big locked room (9 chests, the Dragon Sword) |

**The original's unlocked door rooms (35 rooms on 17 maps; U19 dropped, D-PT3R-31).** The original has door rooms in the Temple of Fiends, Corneria Castle,
Marsh Cave B1-B3, the Earth Cave, the Ice Cave, the Waterfall, the Sea Shrine, the Sky Castle 1F-4F and the Temple of
Fiends revisited (the fiends' rooms); Gurgu, the Mirage Tower and the Castle of Ordeals have none (open floors), so
their chambers stay open.

| # | map | room | rects | doors | chests inside | The original's source |
|---|---|---|---|---|---|---|
| U1 | temple-of-fiends | north-west room | [2,3,9,9] | (7,10), (8,10) | chest_potion, chest_cabin | ToF corner rooms (Cabin, Heal) |
| U2 | temple-of-fiends | north-east room | [34,3,41,9] | (35,10), (36,10) | chest_antidote, chest_heal | ToF corner rooms |
| U3 | temple-of-fiends | west room | [1,20,3,27] | (4,23), (4,24) | chest_cap | ToF side rooms (Cap) |
| U4 | temple-of-fiends | east room | [40,20,42,27] | (39,23), (39,24) | chest_rapier | ToF side rooms |
| U5 | cornelia-castle-2f | north-west room (maid) | [2,6,10,14] | (11,10), (11,11) | - | Corneria Castle's side rooms |
| U6 | cornelia-castle-2f | north-east room (tower guard) | [33,6,41,14] | (32,10), (32,11) | - | as U5 |
| U7 | cornelia-castle-2f | south-west room (court mage) | [2,18,10,25] | (11,21), (11,22) | - | as U5 |
| U8 | cornelia-castle-2f | south-east room (chapel) | [33,18,41,25] | (32,21), (32,22) | - | as U5 |
| U9 | marsh-cave-b1 | south room | [22,23,31,27] | (26,28) | - | Marsh B1's room (south-east) |
| U10 | marsh-cave-b2 | eel-keepers' cell | [25,12,31,20] | (24,15), (24,16) | - | Marsh B2's rooms (B2-A / B2-B) |
| U11 | marsh-cave-b3 | bier hall (the crown) | [2,3,13,9] | (5,10), (6,10) | elf_d_bier (the crown's bier) | Marsh B3, the crown's room |
| U12 | marsh-cave-b3 | ossuary | [49,18,57,31] | (48,20), (48,21) | chest_elf_d_b3_ossuary | Marsh B3's grid of rooms |
| U13 | cavern-earth-b2 | annex | [2,30,10,38] | (6,39) | chest_ert_d_b2_annex | Earth Cave B2's rooms |
| U14 | cavern-earth-b3 | vampire's hall | [25,9,37,19] | (25,20), (34,20) | - (the vampire) | Earth Cave B3, the Vampire's room |
| U15 | cavern-earth-b3 | ossuary | [5,34,10,37] | (6,33) | chest_ert_d_b3_ossuary | Earth Cave B3's rooms |
| U16 | cavern-earth-b5 | lich's hall | [9,3,22,13], [23,4,26,8] | (18,14), (19,14) | - (the Lich, the altar shade) | Earth Cave B5, the Lich's room |
| U17 | ice-cavern-b3 | landing room | [2,38,10,41] | (11,39), (11,40) | chest_fir_d2_b3_landing_armor | Ice Cave B3, the Ice Armor's room |
| U18 | waterfall-cave | vault (the automaton) | [8,3,21,7] | (7,4), (7,5) | - (the automaton) | the Waterfall's robot room |
| U20 | sea-shrine-b2 | chapter house | [11,25,24,27] | (17,24), (18,24), (22,28), (23,28) | chest_wat_d_b2_chapter_power | Sea Shrine 2's rooms |
| U21 | sea-shrine-b2 | ossuary | [12,31,33,36], [12,37,12,38] | (22,30), (23,30) | chest_wat_d_b2_ossuary_staff | as U20 (Mage Staff) |
| U22 | sea-shrine-b2 | infirmary | [38,12,45,30], [42,10,42,11] | (37,21), (37,22) | chest_wat_d_b2_infirmary_axe | as U20 (Light Axe) |
| U23 | sea-shrine-b2 | refectory | [2,17,6,27], [2,28,2,29] | (7,19), (7,20) | chest_wat_d_b2_refectory | as U20 |
| U24 | sea-shrine-b5 | south vestibule | [13,49,18,51] | (19,50), (19,51) | - | Sea Shrine B2's rooms |
| U25 | sea-shrine-b5 | west vestibule | [2,52,7,55] | (2,51), (3,51) | - | as U24 |
| U26 | sky-castle-1f | chandlery | [4,36,16,42] | (15,35), (16,35) | chest_chandlery_helmet, chest_chandlery_b | Sky Castle 1F, the right treasure room (Heal Helmet, Bane Sword) |
| U27 | sky-castle-1f | loft | [23,36,36,42] | (23,35), (24,35) | chest_loft_sword, chest_loft_b | Sky Castle 1F, the left treasure room |
| U28 | sky-castle-2f | lantern room (from row 3 since classic pass E, CS-L302) | [36,3,43,8] | (35,5) | chest_lantern_a, chest_lantern_b | Sky Castle 2F's rooms |
| U29 | sky-castle-3f | sealed vault | [1,22,6,27] | (2,21) | chest_adamant | Sky Castle 2F, the Adamant's room |
| U30 | sky-castle-3f | copy room | [9,23,13,27] | (14,25) | chest_copy_room_katana | Sky Castle 3F, the left room (Katana) |
| U31 | sky-castle-3f | instrument room | [24,23,32,27] | (23,25) | chest_instrument_cape, chest_instrument_b | Sky Castle 3F, the right room (Pro Cape) |
| U32 | sky-castle-4f | boiler room | [24,30,40,35] | (30,29), (31,29) | chest_boiler_a, _b, _c | Sky Castle 4F's rooms |
| U33 | past-temple-1 | lich's hall | [13,3,26,8] | (19,9), (20,9) | - (the Lich; its 4 stair cells inside) | ToF revisited, the Lich's room |
| U34 | past-temple-2 | ashen queen's hall | [19,3,24,13] | (21,14), (22,14) | - (the queen; 2 stair cells) | ToF revisited, Kary's room |
| U35 | past-temple-2 | cross's east room | [38,17,41,26], [30,19,37,24] | (33,25) | chest_cross_east_katana | ToF revisited, Kary's floor (Katana) |
| U36 | past-temple-4 | well room | [14,16,19,21] | (14,15), (15,15) | - (the seraph; 2 stair cells) | ToF revisited, Tiamat's room |

**Total: 42 rooms on 23 maps** (7 locked, 35 open; U19, Sea Shrine B1's elder's islet, dropped by D-PT3R-31): temple-of-fiends 5, cornelia-castle 1, cornelia-castle-2f 4,
elfheim-castle 1, western-keep-2f 2, marsh-cave-b1 1, marsh-cave-b2 1, marsh-cave-b3 3, dwarf-hall 1, cavern-earth-b2 1,
cavern-earth-b3 2, cavern-earth-b5 1, ice-cavern-b3 1, waterfall-cave 1, sea-shrine-b2 4,
sea-shrine-b5 2, sky-castle-1f 2, sky-castle-2f 1, sky-castle-3f 3, sky-castle-4f 1, past-temple-1 1, past-temple-2 2,
past-temple-4 1.

**Not placed (no matching enclosed space; no re-carve):** Sea Shrine B1's elder's islet (U19, dropped by D-PT3R-31: an islet in the lagoon with no walls), Sea Shrine B3 / B4 (their halls are the route, each joined
on two or more sides; only 1-wide niches hang off them), Sky Castle 5F (the original's has none), Temple of the Past 3 / 5 (route
halls), Earth Cave B1 / B4 and Ice Cave B1 / B2 (their chambers hold the stairs or the route, and the original's rooms there do
not match a chamber of ours), Elfheim castle's side rooms (the hall is one room; the chamber is `pt3-beds`'), Cornelia
Castle 1F's wings (halls open on two corridors), every 1-wide chest niche but the keep's two (L4 / L5), and the
Dwarves' forge, drafting room and store (homes, not the original's rooms).

**Decisions (D-PT3R).**
- D-PT3R-1: the scope is the original's maps that have door rooms (above); Gurgu, the Mirage, the Citadel, the Giant's tunnel
  and Cardia keep their open chambers.
- D-PT3R-2: a room is a dead-end chamber with one opening of 1-2 cells, or a chamber whose every opening becomes a door
  (U20); route halls, stair junctions and 1-wide niches are not rooms (but the keep's L4 / L5, the original's locked chests).
- D-PT3R-3: a 2-cell opening is a double door (two door cells, each with the door art), never re-carved; side doors
  (east / west walls) are allowed, the door deco faces the room.
- D-PT3R-4: no chest is removed or moved in a dungeon; the original's chest counts are not copied (ours keep their own).
- D-PT3R-5: Cornelia's treasury hall keeps the cellar stair, the guard and the hall open (the cellar's robe and wooden
  armour stay before the key, as the early kits need); the locked vault is re-carved in its north-east corner: wall
  `W` at x 38 (y 19-23) and y 22 (x 38-41), face `F` at y 23 (x 38-41), the door (40, 23) with the passage (40, 22);
  the two chests move into it. Done in `castle_rooms.py` after the rebase onto `pt3-beds` (R0).
- D-PT3R-6: Elfheim's vault gets a room in the hall's north-east corner: wall `W` at x 18 (y 4-9) and y 8 (x 18-22),
  face `F` at y 9 (x 18-22), the door (20, 9) with the passage (20, 8); the stair down to `elfheim-vault` moves from
  (20-21, 14) to (21, 5), (22, 5), the `vault` entrance to (21, 6); the living-wood gate (its message, `permanent`,
  `ELF_T_VAULT_OPEN`) moves from the stair to the door. After the rebase (R0); `chamber()` is untouched.
- D-PT3R-7 (gear): the keep's reliquary (L4) moves the Gold Armlet behind the key, which S6-S8 do not hold: take
  `gold_armlet` out of `found` in `w_s6` (and its aliases `w_s7`, `w_s8`) and keep it from `w_s9` on (logged; then
  `grind-fit --check`). The other locked chests are consumables, or (L1, L7) already after the key or already locked.
- D-PT3R-8 (travel): the clear tours of the keep (S6) and the Marsh Cave (S5) cross locked doors whose key comes at S8;
  the original's figures count those chests, so `travelDungeon` measures a door room with its key held (doors open). If a
  dungeon's figures leave the window, that is fixed, not relaxed.
- D-PT3R-9: rows may be added by D3 only for a chamber found while building that matches a room of the original; each added row is
  logged here.

**R-D1 decisions (PT3-R1, the mechanism).**
- D-PT3R-10 (door art): no approved castle-kit plain door exists (the town house door sits in cream plaster), so the
  door frames are the approved AR dungeon props at half size (2x2 cells -> 1, box-filtered, binary alpha, 15-bit):
  `door_iron` (the iron door: a locked door, a key-item gate on its cell), `door_plain` (the bar gate: an unlocked
  door) and `door_open` (the portcullis' open arch, shown while someone stands in the door). Baked per map by
  `assets-src/tools/rooms_bake.py` into `assets/maps/ai/<id>/door_<part>.png`; no AI call, no new art.
- D-PT3R-11 (roof and inside view): a roof covers the room's rect cells and the wall-face cells `F` straight above
  each rect column (its back wall), drawn as the map's wall top `W` in the map's own pixel frame (a raster compile
  like a patch overlay). The inside view shows the rects, the doors, up to 3 unwalkable rows above each rect (the back
  wall) and every unwalkable cell 8-adjacent to those (`roomState.shownCells`); every other cell is black.
- D-PT3R-12 (what hides): NPCs, wanderers, chests and ambient flames show only in the hero's region (the same room,
  or outside every room): from outside a room its contents are hidden as well as roofed (Rev 2.1).
- D-PT3R-13 (no bounce): `PlayerController.moveGuard` asks `FieldGateRefusal.refuse` (on `fieldRules.gateRefusal`)
  before a step starts; the message shows once per press (a frame with no direction held ends the press). The old
  step-back stays as a safety net for a refusal found after a move; no gate reaches it.
- D-PT3R-14 (ceilings): `ExplorationScene.ts` 579 lines (ceiling 590 unchanged): `cleanupTempScenes` moved to
  `NpcPresence.ts` and the battle backdrop lookup to `BattleBackdrop.fieldBattleBackground`; `types/index.ts` 441
  (`RoomDef` lives in `types/rooms.ts`).
- D-PT3R-15: the temple's four corner rooms (U1-U4) are built in R-D1 with its treasury (L1); the carve is unchanged,
  so its `orig-travel.yaml` figures are too. The treasury gate's line now says "the treasury" (was "the alcove").
- D-PT3R-16: `tests/data/piranha.test.ts` failed `tsc` on mainline (`x` possibly undefined, CG-10); fixed (`x?.id`) so
  `npm run build` passes.
- D-PT3R-17: `rooms_bake.py` joins the compiler closure (`LAZY_IMPORTS`), so the world's `build.compiler` digest
  changes and its `--check-determinism --changed` falls back to the full check at integration (as `pt3-world` does).
- Known limit: a deco's above-layer art inside a room is drawn over its roof (the above layer sorts over the roof);
  none of the R-D1 rooms has one.

**R-D2 decisions (PT3-R2, the other Mystic Key rooms L2-L7).**
- D-PT3R-18 (Elfheim): the vault room is carved as D-PT3R-6 says, but the stair down is a 2x2 stairwell whose lower row
  is solid, so it stands at (21-22, 6-7) (the walkable top row (21, 6), (22, 6) leads down) and the `vault` arrival is
  (21, 5), above it; the north-east pillar (19, 8) is dropped (its cell is the new wall). The living gate (permanent,
  `ELF_T_VAULT_OPEN`, its message now "the vault's door") moved from the two stair cells to the door (20, 9). Because a
  permanent gate on a plain cell is a verifier event (not a key check on a transition), S9's `walk` gains its first
  step `elfheim-castle:gate:ELF_T_VAULT_OPEN` (quest.yaml's S9 `walk`, the one edit outside `nonLoadBearing`; a real
  fix: the replay failed "not available" without it). `elf_t_town.test.ts` now pins the gate on the vault room's
  door and the stair inside the room.
- D-PT3R-19 (Cornelia): the vault is carved as D-PT3R-5 (`castle_rooms.carve_vault`, before `faces()`); its chests move
  to (39, 19) and (41, 19), the crown cushion to (40, 19) between them (`castleLayout.test.ts` updated), the crate and
  barrel of the old (41, 19-20) to (39, 21) and (41, 21). `castle.py` 343 lines (ceiling 360).
- D-PT3R-20 (Marsh B3): the room's passage (26, 16) joins its rects, and the door is (26, 17), the passage's foot in
  the lower face row beside the corridor (as Cornelia's), not (26, 16); the `nonLoadBearing` row is at [26, 17].
- D-PT3R-21 (gear, guardrail): `gold_armlet` left `found` in `w_s6` (= `w_s7`, `w_s8`; 7 rows), kept from `w_s9` on.
  `kitSources.test.ts` now counts a chest in a locked room only once the stage or an ancestor grants the door's key.
  Astos at L11 with `w_s6` fell from 72.75 % to 59.5 % (`tests/balance/w_elf_o.test.ts`): the bound 65-85 % is
  re-baselined to 56-85 % (3 points under the measured value; the standing guardrail rule). L9 <= 50 % and L13 >=
  85 % still hold; `grind-fit --check` OK; `quest --strict` (d) astos L10.6 [10, 13].
- D-PT3R-22 (travel): `travelDungeon` already measures in the late state (every key item held), so the clear tours
  cross the locked doors with the key (D-PT3R-8) with no code change; `npm run travel` 80 / 80 in window. The curve
  model's tours and explorations ignore gates, so no stage's figures moved.
- D-PT3R-23: `nonLoadBearing` rows added: cornelia-castle [40, 23] (S0), western-keep-2f [4, 5] and [29, 5] (S6),
  marsh-cave-b3 [26, 17] (S5), dwarf-hall [38, 17] and [38, 18] (S10). The Elfheim door is load-bearing (GT-10).
- Gates at b3f40d7a: `quest --strict --mutate --jobs 4`: 123 jobs on 4 workers, wall 2524 s, cache stored
  e07da04a604a, `mutations: OK (68 gate rows; 120 elements, each removal reported)`, none uncaught; `quest --strict`
  OK (937,959 states); `travel` 80 / 80; `grind-fit --check` OK; `test:fast` 530 files (2 failures fixed above).
- D-PT3R-24 (integrator review of `15_marsh_b3_inside.png`): the cobbles at the top right and the right edge are the
  room's own cells, not a leak: L6 is one locked room of three rects, and the shot shows its embalmers' room
  [32, 4, 37, 14] (up past the view's top) and the join [30, 13, 31, 14]; its east wall (x 38-39) lies just past the
  view's right edge, so the floor seems to run off-screen. No rect takes in a corridor or hall, and the mask misses
  no cell: `fieldRooms.test.ts` now checks every view cell from inside (masked unless the room's or its walls'), the
  margin past the map on every side, and every built room on its compiled map (no walkable cell outside the room
  shows; every rect cell shows). No code change.
- D-PT3R-25 (browser check of the Elfheim vault, the keep niches, the Dwarf strongroom): all read right (roof and
  door from outside, black outside from inside). The keep 2F's AR `iron_door` dressing at (2, 4), a fake door two
  cells from the reliquary's real one, is dropped from `props_ar_maps.DRESS` (315 AR props on 43 maps now). The
  strongroom's doors are side doors (D-PT3R-3) drawn with the front-facing door art; the doors pack (R-D4) should
  add a side-door frame.
- Scenarios: `pt3_castle_treasury` (+ `_key`), `pt3_marsh_b3_room` (+ `_key`), `pt3_elfheim_vault_key`,
  `pt3_keep_niches_key`, `pt3_dwarf_strongroom_key`.

**R-D3 decisions (PT3-R3, the original's unlocked door rooms U5-U36).**
- D-PT3R-26: all 32 unlocked rows are built as tabled (rects and doors unchanged; no carve, no chest moved, no row
  added or dropped), so the room table is complete (43 rooms on 24 maps, 42 on 23 after D-PT3R-31). Each script calls
  `room()` before it writes (the caverns before `write_floor`); Cornelia 2F's four through
  `castle_rooms.side_rooms_2f` (`castle.py` 344 lines). The doors are the bar gate (`door_plain`) / open arch. No
  dungeon's cells, chests or tours changed: `npm run travel` 80 / 80 in window, no figure moved.
- D-PT3R-27 (browser check, `24_sea_shrine_b2_outside` .. `25_sea_shrine_b2_doorway`): in a north door (the chapter
  house's) the two-tile hero's head overhangs the cell above, which is outside the room, so the black mask cut it off.
  `FieldRooms.headZ` now lifts the hero over the mask while it stands in a door whose cell above is masked
  (`PlayerController.setOverMask`; `ExplorationScene.ts` 580 lines); test in `fieldRooms.test.ts`. Known limit: an
  NPC in a north door is not lifted (none stands in one).
- D-PT3R-28 (`28_sky_castle_outside`): the Sky Castle's wall top `W` is open sky, so its roofs read as empty sky with
  doors over the void. A floor with rooms now writes `roof_ground: F` (the parapet's masonry, `sky_common.py`), so a
  room reads as a building from outside.
- D-PT3R-29: superseded by D-PT3R-31.
- D-PT3R-30: no gate and no `nonLoadBearing` row changed (unlocked rooms), so `--mutate` was not re-run; the R-D2 run
  stands.
- D-PT3R-31 (integrator review of `22_sea_shrine_outside`): U19, Sea Shrine B1's elder's room, is dropped. It is an
  islet of 3 rows in the lagoon with no walls, so its roof was a flat dark block on the water that read as a hole, and
  inside the water showed as its walls; a walled hut would need the whole islet for its walls (no floor left for the
  elder), and the original's mermaid floor is an open floor. The table row is removed (42 rooms on 23 maps) and the islet stays
  open; `rooms.test.ts` expects 42 rows and builds U5-U36 but U19.
- D-PT3R-32 (integrator review of `25_sea_shrine_b2_doorway`): the "dim" chapter house is its own floor art, not a
  fade: the source paints the room in `+` (kelp-dark floor: the `carpet` material at shade 0.62, since pass W), darker
  than the corridor's `-` flagstone; standing on a door cell the roof is hidden and no room, door or back-wall cell is
  masked (a new `fieldRooms.test.ts` case on the compiled chapter house). The art is unchanged.
- Scenarios: `pt3_sea_shrine_b2_room`, `pt3_marsh_b2_room`, `pt3_sky_castle_room`,
  `pt3_past_temple_room` (each + `_inside`); screenshots `22`-`31` in `~/temp/ff-game/playtest2/rooms/`.

### PT3-R result (branch `pt3-rooms`, R-D0 to R-D4)
- **Commits.** R-D0 `112968e4` (the room table); R-D1 `639de9db` (failing first), `4377942a` (the mechanism),
  `0ae7769d` (the temple); R-D2 `e03ef07a`, `b3f40d7a`, `ddc865ea`, `991479aa` (the Mystic Key rooms, the review);
  R-D3 `531c7847`, `530810f5`, `39f89594`, `a60219e1` (the unlocked rooms, the reviews); R-D4 (this: the doors pack,
  AGENTS.md, this section). Rebased onto `pt3-beds`' B0 `64cdb658`.
- **Rooms: 42 on 23 maps, 7 locked, 35 open** (the R1 table): temple-of-fiends 5, cornelia-castle 1,
  cornelia-castle-2f 4, elfheim-castle 1, western-keep-2f 2, marsh-cave-b1 1, marsh-cave-b2 1, marsh-cave-b3 3,
  dwarf-hall 1, cavern-earth-b2 1, cavern-earth-b3 2, cavern-earth-b5 1, ice-cavern-b3 1, waterfall-cave 1,
  sea-shrine-b2 4, sea-shrine-b5 2, sky-castle-1f 2, sky-castle-2f 1, sky-castle-3f 3, sky-castle-4f 1,
  past-temple-1 1, past-temple-2 2, past-temple-4 1. Locked: the temple treasury (L1), Cornelia's royal vault (L2,
  re-carved), the Elfheim vault room (L3, re-carved, load-bearing: S9), the keep 2F reliquary and armoury (L4, L5),
  Marsh B3's vault with the embalmers' room (L6), the Dwarf strongroom's double door (L7). Not placed: see the table
  (U19 dropped, D-PT3R-31).
- **Mechanism.** `MapData.rooms` + `schemaValidationRooms.ts`; `rooms_bake.py` (roofs, door frames from the AR iron
  door / bar gate / raised portcullis; no new art, no AI call); `FieldRooms.ts` / `roomState.ts` (roof outside, black
  mask inside, hidden outside contents, door frames, load inside, the head over the mask in a north door); no bounce
  through `fieldRules.gateRefusal` (`FieldGateRefusal`, `PlayerController.moveGuard`) for every gate.
- **Gates.** `quest --strict --mutate --jobs 4` (R-D2, the only `nonLoadBearing` / gate change): 123 jobs on 4
  workers, wall 2524 s, cache stored e07da04a604a, 68 gate rows and 120 elements, none uncaught; `quest --strict` OK
  (937,959 states); `npm run travel` 80 / 80 in window (no dungeon figure moved: no dungeon re-carved); `grind-fit
  --check` OK; every edited layout script re-run clean, every changed map `--check-determinism` OK; `npm run build`
  OK; `test:fast` 530 files, 13,032 tests, all passing (R-D4).
- **Guardrail relaxed (standing rule).** Astos at L11: the win-rate bound 65-85 % re-baselined to 56-85 % (measured
  59.5 %) after `gold_armlet` left `w_s6` .. `w_s8`'s `found` (D-PT3R-7, -21).
- **Outside `nonLoadBearing`.** One `quest.yaml` edit: S9's walk opens the Elfheim vault's living gate first, the gate
  having moved from the stair to the room's door (D-PT3R-18).
- **For the integrator.** `rooms_bake.py` changes the compiler closure digest, so `--check-determinism --changed`
  falls back to the full check (D-PT3R-17). The piranha.test.ts tsc fix (D-PT3R-16) is byte-equal to mainline's
  `11fc9f28`. AGENTS.md: rooms, doors, the no-bounce rule, the AR prop count 315, the `pt3_*` previews.
- **Doors pack (R7).** `~/temp/ff-game/pt3_packs/doors/` (`reference.png` / `_x2`, `render_canvas.png` / `_x4`,
  `prompt.txt`, `README.md`, `manifest.json`): 9 dungeon families x {closed, open, locked, side closed, side open},
  the side frames for doors in east / west walls (D-PT3R-25); built offline with Pillow, no AI call.
- **Left.** The per-dungeon door art (the pack); side-door frames until then use the front-facing art; above-layer
  deco art inside a room would draw over its roof (no built room has any).

### R2. The stray ford (S2)
- **`hydro.crossing`** returns a run only when every flank cell is in WET. With none, `fords()` fills that crossing's
  river cells inside the corridor band as `.` and counts it in `cut`. The old fallback goes.
- **New gate `fords`** (`worldgen/gates_fords.py`, a line in `world.py`): every `=` cell has water on both flanks of
  its crossing axis.
  - Exempt: the pinned act-1 bridge patch (`BRIDGE_PATCH`), `JETTY`, `FOOTBRIDGE`, `CITY_FOOTBRIDGE`, `PRAVOKA_QUAY`,
    and the R4 harbour piers (listed by the stamp in `meta["piers"]`).
  - Its fixture in `selftest_gates.py` puts one dry-flanked `=` in and must fail.
- **Test** `tests/data/worldFords.test.ts` re-checks the committed source, and (164,133) is not `=`.

### R3. Natural ranges (fixes 3, 4)
**Fixed parameters** (`worldgen/massif.py`, called from `relief.py`; seed `1987 ^ 0x4D41`).
- The centreline is warped by 2-octave value noise (amplitude 1.5 cells, wavelength 14). The core is 2 cells,
  impassable, always.
- Flanks add 0-3 cells per side by noise (wavelength 18; 40 % of the length gets 0). Spurs: one every 12-20 cells,
  3-6 long, 1 wide, at 45-80 deg.
- Ends taper over 3 cells into scattered peaks at density 0.5.
- Foothill skirts are forest `f` at 35 % within 1 cell of a flank, on grass only.
- Never painted: the keep mask (roads, corridors, sites, doors, docks, spots, pins), `KEEP_RECTS`, water.

**Act 1.** `A1_WALLS` rects are replaced by polylines `A1_RANGES` through the same corridors:
- Matoya's three-sided box becomes a horseshoe of cliffs, open to the south (its door side, the original's approach unchanged);
- the north-shore ridge keeps its pass at x 15-20.

`A1_WALLS` is read only by `world_specs/a1.py`; no test or `passW` fixture compares it, so its tests (`a1Pins`) are
unaffected.

**Margins.**
- Walks: Pravoka -> Matoya is 100 (floor 92.65); Cornelia -> Matoya 86 (ceiling 95.45). Every `orig_legs` and travel
  window is kept.
- **Fallback when a window, approach or walk fails:** shrink the flanks to 0 along the failing route's cells in steps
  of 1 (spurs first), never the core, never moving a corridor. If it still fails, report it as a defect, never relax it.

**Gate `ranges`** (`worldgen/gates_ranges.py`): no straight mountain edge run (a boundary between `m` and non-`m`
along one row or column) over 8 cells, and no range of uniform width over 10 cells. Its selftest fixture is a straight
2x20 rectangle and must fail.

**Land.** Land counts every non-water cell (mountain and quay included). The massif turns land into mountain but does
not reduce land; the bays (R4) remove about 120 cells from 33,126.
- If it falls below 33,000, the mainland's `IsleField` / continent radius in its region spec is grown first (one
  step).
- Else `LAND_TARGET`'s floor is re-baselined to the measured value minus 100. That is a world-size bound, not a defect,
  and is logged.

**Tests.**
- `world.py --check` must pass every line (`ranges`, `fords`, `approaches`, `orig_legs`, `barriers`, `walks`, `act1`,
  land, G-NW1..3).
- `python3 -I assets-src/tools/worldgen/selftest.py`, `selftest_gates.py`, `selftest_route.py`.
- `npm run travel`, `npm run quest -- --strict`, `tests/data/worldGates.test.ts`, `tests/quest/**`.
- The full determinism check.

### R4. Harbours (fixes 2, S4)
- **Data stays compatible.** A dock stays `{id, x, y, basin}`; `(x, y)` is the canonical berth, where the ship is
  parked and every reader already looks. New optional `berths: [x, y][]` holds the other water cells along the quay.
  - Only `fieldRulesVehicles` (the disembark test) and `fieldRules.dockFor` read `berths`. `dockFor(cell)` matches the
    canonical berth or any berth.
  - After landing from any berth, the ship is parked at the berth it left from. That cell is open water in the same
    basin, so no reader breaks.
  - The verifier's dock readers (`questExits`, `questGeo`, `questTravel`, `questMutate*`, `questResetNw2`,
    `travelMeasure`, `questSpots`, `map_checks_spots`) keep using `(x, y)`, which stays a correct conservative model. A
    later pass may teach them berths.
- **Saves.** No `SAVE_VERSION` bump. A saved ship on a cell the bay turned into land or quay is handled by
  `worldRevalidate`'s existing "ship off open water -> open dock" rule; its new test
  `tests/systems/harbourRevalidate.test.ts` covers that case. `pre-s1-sites.yaml` is untouched (ids unchanged).
- **Stamp `worldgen/harbour.py`** (per dock, after `stamps.docks`):
  - a bay 3-5 wide, 4-6 deep, carved toward the town;
  - a cobble quay (`=`-free walkable `:` ground with `art_ground` cobble) round its head;
  - a 1-wide plank pier of 2-3 cells into it;
  - `dock_post` decos;
  - a `fishing_boat` where 3x2 fits.
- **Never touched:** `KEEP_RECTS`, the `dock_towns` gate paths, roads, and other docks' channels.
- Quay edges are added to the exemption list, at most 20 per dock (120 total; 440 + 120 = 560 <= 600).
- **Pravoka**, inside `KEEP_RECTS["pravoka"]`, is edited in the act-1 template by hand (`world_a1_pins.py`) to the same
  pattern, and its pins (`a1Pins.test.ts`: dock cell, `pravoka_mooring`) are updated in the same commit.
- **Tests.**
  - Failing first: `tests/data/harbours.test.ts` (each of the 6 docks has a bay of >= 9 water cells enclosed on 3
    sides, a quay, >= 2 berths, a pier) and `tests/systems/fieldRulesBerths.test.ts` (land from every berth, the ship
    parks at that berth).
  - Gates: `docks`, `dock_towns` (each gate <= 12), the ship legs in `npm run travel`, `dockTowns.test.ts`,
    `worldRevalidate.test.ts`.
- Preview: `?mute=1&scenario=pt3_harbour_pravoka` (the ship at a berth).

### R5. Sea rate 6/256 (fix 11)
- `world_balance.py`: the ship constant 3 -> 6.
- The figures to update in the same commit:
  - `orig-travel.yaml`'s per-map chance notes, if they list it;
  - AGENTS.md's "by ship 3" / "3 for a `modes: [ship]` zone" lines;
  - D-S2's note (`docs/STEPS_ORIG_PLAN.md`, a dated amendment).
- **Grind re-fit.**
  - Run `npm run grind-fit -- --estimate` with the trace. The stages refit are the ones whose witness has ship-mode
    steps; that list is printed and written into the plan's result.
  - Refit them with `--fit <those>`.
- **The base stays.** `docs/steps_orig_base.json` is the target (level and gold per boss), so the refit must bring every
  stage back within +-0.5 level / +-15 % gold. A stage that cannot (grind floor 1.0 already) is logged under the
  standing rule.
- **Test.** `tests/data/encounterChance.test.ts` or the existing `origTravel.test.ts` asserts that every ship zone is 6.

### R6. Beds and the prince (fix 9, S1)
- **Script `assets-src/gen/bed_long.py`** (`--check` rebuilds byte for byte): reads `approved/interior/furniture.png`
  (never edited) and writes `approved/interior/bed_long.{png,json}`.
  - Parts `bed_long_top` / `bed_long_bottom`, 48x96, the blanket rows repeated whole to about 88 px.
  - Variant `bed_long_prince`: `elf_prince`'s approved down-stand head (its top rows) composited onto the pillow, the
    blanket drawn over the rest.
  - The json records the source sha256s.
- **`Room.long_bed(x, y)`** places it and blocks both cells. It replaces every `tall("bed", ...)` (48 calls).
  - Rooms where the compiler's reachability or `no_unreachable_walkable` check then fails get the bed moved within the
    room, listed in the commit message.
  - `TALL_TOP["bed"]` goes.
- **The prince is a deco, not an NPC on the bed.**
  - The chamber places `bed_long_prince` as a deco while `PRINCE_AWAKE` is unset and a plain `bed_long` once it is.
    Decos have no flags, so this uses a two-cell map patch pair (`patches` with `flag: PRINCE_AWAKE`, the existing
    flag-driven overlay, `art` only, ground unchanged).
  - The sleeping NPC `elfheim_prince` becomes an invisible talk target: `sprite: none`, on the bed's top cell, with the
    bed blocking both cells.
    - `sprite: none` is a new NPC option: no sprite drawn, talk only. It is validated and tested
      (`tests/systems/npcNoSprite.test.ts`).
    - The player talks to it from a cell beside the bed.
  - `elfheim_prince_awake` stands beside the bed on a free cell.
- **Hint audit.** Each step of the herb chain has a pointer line; a test `tests/data/herbChainHints.test.ts` checks each
  by map and NPC id:
  - the crown -> `elfheim` (an Elfheim NPC naming the Western Keep's king and his crown);
  - the keep king (asks for the crown from the Marsh Cave);
  - the eye -> Matoya (Matoya: "my crystal eye was stolen");
  - Matoya's herb -> the prince (the chamber nurse);
  - each missing line added to its layout script.
- **Tests.** `python3 -I assets-src/gen/bed_long.py --check`, `tests/data/longBeds.test.ts` (no `bed_top` left on any
  map; every `bed_long` blocks 2 cells), the Elfheim chamber map's compile.
- Preview: `?mute=1&scenario=pt3_prince_asleep` / `pt3_prince_awake`.

### R7. Packs (user ruling: art now, packs later)
- `~/temp/ff-game/pt3_packs/{beds,doors,harbour}/` (reference sheet, `prompt.txt`, README), made by `pt3-beds`
  (beds), `pt3-rooms` (doors) and `pt3-world` (harbour).
- No AI calls.

### R8. Integration (one batch, `int-pt3`)
- AGENTS.md's six steps, plus `npm run travel` and `npm run grind-fit -- --check docs/steps_orig_base.json`.
- A browser pass over every R1-R6 preview, screenshots in `~/temp/ff-game/playtest2/`.
- Then fast-forward `mainline`, switch the main checkout, and push.

## Rev 2.1 (Momus round 2: OKAY 4/5; its required fixes)
- **R4 berth invariant (required 1).**
  - New `world.py` line `berths` (`worldgen/gates_berths.py`), with a TS twin in `fieldRulesBerths.test.ts`, checking
    patches off and on:
    - each berth is in the same ship component as its canonical `(x, y)`;
    - every walkable 4-neighbour of each berth is in the same walking component as the canonical dock's land side, and
      is not a gate, transition or patch cell.
  - Its selftest fixture (a berth facing another component) must fail.
  - With this invariant, proofs (b) and (c) still hold on the canonical-dock model.
  - When a pier splits the bay, the berths are the bay's water cells 4-adjacent to the quay or the pier. The Frost Shore
    `fir_ice` may have 1 berth if the Rime Gorge's constraints leave no room; the test allows `>= 1` there and logs it.
- **R6 bed patch (required 2).**
  - The `PRINCE_AWAKE` patch names `terrain` = the bed cells' compiled blocked terrain, so both cells stay unwalkable
    set and unset (`longBeds.test.ts` asserts both).
  - `bed_long*` draws below-layer pixels only, inside its two cells (no lift, no above rows).
  - The talk target `elfheim_prince` (`sprite: none`) sits on the bed's top cell. The player talks from the free floor
    cell beside it, named in the layout.
  - `map_checks`' talkable and static-NPC checks must accept it, or get a `sprite: none` exception with a test.
- **R1 no-bounce API (required 3).** A new `fieldRules.gateRefusal(map, from, to, mode, state): KeyItemGate | null`,
  built on `gateCheck`, so the message comes from the one rule path. `ExplorationScene` calls it before starting a
  move. `fieldStep` is unchanged: a refused step there already yields empty `setFlags`, which is why no flag is set.
- **R1 roof layer.** A roof hides whatever is inside the room from outside (NPCs, chests), as on the NES; a test pins
  this.
- **R1 gear.** `pt3-rooms` runs `grind-fit --check` itself.
- **R3 land.** A `LAND_TARGET` re-baseline is a geometry decision: logged and reported to the user, not covered by the
  standing balance rule.
- **R0 amended (parallel work).**
  - `pt3-world` runs in parallel from `mainline`; it shares no files with the other two but `quest.yaml` (`grind`
    lines).
  - `pt3-beds` and `pt3-rooms` start together. `pt3-beds`' first commit is the `castle.py` extraction; `pt3-rooms`
    leaves `castle.py`, `common.py`'s bed code and `town_elfheim_castle.py`'s chamber alone until it has rebased onto
    `pt3-beds`.
  - Merge order at integration: beds, rooms, world.

## PT3 decisions log (pt3-world)

**PT3-W3 (R3, natural ranges), 2026-11-30.** `worldgen/massif.py` with the fixed parameters of R3; `ranges` gated.
- **D-W3-1 (gate scope).** `ranges` runs over the ranges' cells (`meta["range_zone"]`: every massif line's cells,
  every wall's or barrier's forced band, every gorge's bank). NW's generated relief (the `Ridge` and `Cone`
  mountains) is measured too but only reported (`outside`, 2 at W3); the ridges get no massif (their saddles are
  walked: a 2-cell core would close them), a deviation from item 3's "every ridge", logged here.
- **D-W3-2.** A range edge facing a pinned canoe route's river is not counted (a gorge's bank follows its pinned,
  straight raster route by NW2's design; the route never moves). Its outer edge is.
- **D-W3-3 (walls and barriers).** A wall's or barrier's core is its forced band's own half-width (at least 1.0),
  moved by the centreline warp; it is clipped only where the old band was (land, off routes, off the sites' flats),
  never by a corridor's band: before PT3 a corridor that met a band never crossed it (`elfheim-keep` lost its
  forced detour, 76 -> 68 steps, while the core was clipped by the corridor). Flanks, spurs and tapers never paint
  the keep mask. `barriers`' cuts read the band with its massif (`relief.with_massif`); `walls` keeps the band
  (it measures land and water, which the massif never changes).
- **D-W3-4 (sampling details, within the fixed parameters).** The centreline offset is scaled so its peak over the
  line is 1.5 cells and fades to 0 over the last 4 cells of each end (an end still meets its coast); the flank noise
  has a half-amplitude octave at 9 beside 18 (40 % bare still); a flank's edge is measured at a cell-scale jittered
  point (std 0.75 cells), so a bare side is ragged; a spur prefers a bare side and stops at its first kept or water cell; repeated polyline
  points are dropped; a line's flank or spur cut off from its core by the clip (across a strait, behind a kept
  cell) is dropped (one stood on the forest islet north of the ice ring and left an unreachable cell); a spec lake
  is kept off at its radius (no extra ring). A gorge bank's flanks are 1..3 (never bare: the stamped bank is a straight Chebyshev band).
- **D-W3-5 (act 1).** `A1_RANGES` replace the north shore ridge, the vale wall, Matoya's cliffs (a horseshoe; a
  `Shrink` of 3 keeps its hollow), the spur and the temple hollow's east wall. Kept in `TEMPLATE`: Pravoka's scarp
  (inside `KEEP_RECTS`) and the temple hollow's 8-cell floor (the temple corridor runs through it: a massif, never
  painted on a corridor, would open it, and `cornelia-temple`'s barrier check failed, 64 = 64 without).
- **D-W3-6 (the fallback, `spec.Shrink`; core never touched).** `ert_giant_spur` 1 step along pass S1's Melmond
  track to the giant's east mouth (its flanks closed the Cavern's fork: "Melmond's track cannot be routed");
  `bank:R-ice` 3 steps along the Frost Shore's walk past the gorge's mouth and under its south bank (the tip's taiga
  was cut off: `fireWorld`'s tip taiga share 0.36-0.46 < 0.5; now 0.60, 275 of 455 cells).
- **D-W3-7 (geometry nudges, no corridor moved).** The vale wall's polyline (A1_RANGES, authored here) bends at its
  east end, `western_range`'s (32, 172) vertex moved 0.5 west and `crescent_ring` gained a vertex (203.5, 198) on
  its straight west arm: each left one 9-11-cell straight face.
- **D-W3-8.** The generated roads are not in the keep mask (they are routed over the finished ground, `roads.lay`).
- **D-W3-9.** W1's `worldFords` regression at (164, 133): a river now runs under it, so a corridor's ford may stand
  there; the test now asserts it is not dry-flanked.
- **D-W3-10 (land, a geometry figure).** Land 33,016 (was 33,126), inside [33,000, 40,000]: no `LAND_TARGET` change
  and no continent grown. W4's bays (about 120 cells) will take it under 33,000: W4 grows the mainland first (R3).

**PT3-W4 (R4 + Rev 2.1, harbours), 2026-11-30.** `worldgen/harbour.py` stamps the table `layouts/world_harbours.py`
right after `stamps.docks`; `berths` gated (`worldgen/gates_berths.py`).
- **D-W4-1 (a table, not a search).** Each harbour is a record relative to its dock's stamped cell (bay rectangle,
  mouth side, pier cells, canonical berth, the paved side walls): 3 wide and 4 deep everywhere, a 2-cell pier from the
  head, the quay the head row (corners included) plus the two side-wall cells nearest the head (Crescent: the south
  side only, its north wall is the town icon's bottom row); a side-wall cell that is Water or lake is paved so the
  bay is closed; rock is never paved. A record that would touch a kept cell, a site or its door, a pinned route or
  the canal raises. "Carved toward the town" holds for Elfheim, the dwarves and Pravoka; Crescent's bay is carved
  west into the beach south of its icon (the town stands 2 cells from the old dock), Melmond's west into the pond
  north of the old dock (the bay takes the pond's north half; a bay further north made dwarf - melmond 95 < 99, one
  further south put Melmond's gate 17 > 12 steps from the dock), and the Frost Shore's east toward the Rime Gorge's
  mouth with its north wall on the tarn (a south bay split the shore's walk in two).
- **D-W4-2 (the canonical berth moves).** A dock's (x, y) is its bay's canonical berth beside the head quay (Pravoka's
  under the town's gate, one west of pass S1's dock); `berths` are the bay's other Water cells 4-adjacent to the quay
  or the pier. The spots of kind `dock` follow (they are resolved from the dock); `pre-s1-sites.yaml` is untouched.
  The old dock posts of ELF (`world_nw.dock_post`) and EARTH (`POST_OFF`) are gone: every harbour has two mooring posts
  (non-blocking, on the water) at the ends of its mouth and, where a 3x2 box of open water fits within 4 cells of the
  mouth, a moored fishing boat (non-blocking); Pravoka's two posts (act 1's pins) moved to its mouth's ends.
- **D-W4-3 (land, a geometry decision).** The bays took land to 32,954 (< 33,000). The mainland `a1_ext` is grown one
  step: its `grow` knob 6.5 (the preset) -> 7.5 (one cell of polygon growth; 7.0 gave 32,980). Land 33,005;
  `LAND_TARGET` unchanged. (Growing act 1's two IsleFields changed nothing; WATER's IsleField would have worked but is
  not the mainland; ELF's continent at 8.5 failed `straits`.)
- **D-W4-4 (checks that read the dock).** `straits` measures a harbour's ship lane from the cell just off its mouth's
  middle (`r["lane"]`; the bay, 3 wide with its pier, is narrower than a 3-cell lane by design; that cell is where the
  dock's cove met the sea before R4); act 1's road-stub check counts the quay cells as marks (a quay is no road stub).
  The composer adds every harbour cell to the content hooks' taken cells (EARTH's inlet tidy had filled the dwarves'
  mouth and turned the bay into a lake), and the dwarves' bay sits one cell east so its mouth is 3 wide.
- **D-W4-5 (exemptions).** Each harbour's quay cells beside its bay are exempt (added after the ring, at most 20 per
  dock); every harbour cell is frozen against the jogs.
- **D-W4-6 (owners).** A harbour's cells belong to its dock's region, and Pravoka's (act 1's hand harbour) claims its
  whole kept rectangle for a1 (`owners.claim`): the bay changed the neck's landmass, so FIRE's field took three
  walkable cells beside Pravoka's quay, and FIRE's `fir_ashlands` zone there raised the pirate stage to L4.0 with 0.63
  wipes per run in `questCurve.test.ts` (S4's gold to +15.3 %). With the claim the zones round Pravoka are pass S1's
  but the bay (now `a1_aldi`): no guardrail was relaxed and no grind re-fit (`grind-fit --check` OK).

**PT3-W5 (close-out: the code review's fixes), 2026-11-30.** Output-neutral: the world source and the compiled world
are byte-identical to W4's.
- **D-W5-1 (the harbour guard on ranges).** The stamp now also refuses to carve a bay or pave Water in a wall line,
  barrier ridge, massif cell or gorge bank (`rock`, passed beside the kept-cell mask). A dry land cell there may still
  be paved (grass to cobble changes no walking, canoe or ship component): the full mask as written in the review
  raised on ert_dwarf's quay cell (95, 116), a grass cell in `duergar_range`'s band, which the quay paves to no
  effect. Pravoka's `hand` exception (its quay paved over KEEP_RECTS' kept cells) is named in `harbour.py`'s doc.
- **D-W5-2 (no shared Template mutation).** The ranges' cells (an `Approach`'s barriers) go to a local copy,
  `meta["named"]`, which `gates_route.feature_mask` reads; `Template.named` stays as loaded, so two composes in one
  process are independent (`selftest.py`'s `compose twice` case).
- **D-W5-3 (`berths`' banned cells).** Built from the source's patch records (`doc["patches"]`, as the TS twin reads
  them), else every patch the meta carries; the same cells today (the bridge and the canal).
- Tests: `harbourRevalidate.test.ts` checks all six quays (the Frost Shore's from its shore spot) and that every
  harbour is listed; `worldFords.test.ts` drops a redundant branch.

## PT3-W result

Branch `pt3-world`, 2026-11-30: items 2 (the stray ford), 3 (natural ranges), 4 (the sea rate) and 7 (harbours) of
this plan, under Rev 2 / Rev 2.1. Items 1 and 5 + 6 (rooms, beds) are the other branch's.

**Commits.** W1 `46c5693c` (R2: the stray ford, `fords` gated), W2 `f42d1c68` (R5: the sea rate 3 -> 6/256, the grind
re-fit), W3 `cb634a67` (R3: `worldgen/massif.py`, `A1_RANGES`, `ranges` gated), W4 `6e039a35` (R4: harbours,
`berths` gated), W5 (this close-out: the review's fixes, this section, AGENTS.md).

**World figures (W5).** Every `world.py` line OK. Land **33,005** (S1-3 33,126; W3 33,016), the exemptions 465 of the
cap 600 (S1-3 440; the harbours' quay edges 31: a1_pravoka 4, elf_port 6, ert_dwarf 4, ert_melmond 7, fir_crescent 4,
fir_ice 6, each <= 20). `fords`: 26 bridge cells, 20 exempt, all wet-flanked; ford cuts 2 (both dry tails). `ranges`:
5,802 range mountain cells, no straight edge over 8, no width run over 10 (3 outside cells reported). Coast index 31.2,
longest non-exempt coast run 6, jogs 54.

| Dock | Berths (canonical incl.) | Canonical berth | Town gate (`dock_towns`, <= 12) |
|---|---|---|---|
| a1_pravoka | 6 | (204, 146) | (Pravoka: on foot from Cornelia) |
| elf_port | 5 | (131, 209) | elfheim 6 |
| ert_dwarf | 5 | (96, 114) | dwarf 4 |
| ert_melmond | 6 | (71, 161) | melmond 10 |
| fir_crescent | 5 | (216, 213) | crescent 2 |
| fir_ice | 5 | (210, 110) | (the Ice Cavern: canoe only) |

**Act-1 walks** (`walks`, the original within 0.85-1.15x): Cornelia - temple 68 (the original 65, 55-75), Cornelia - Pravoka 105 (104,
88-120), Cornelia - Matoya 88 (83, 71-95), Pravoka - Matoya 102 (109, 93-125).

**`npm run travel`**: 80 rows, 80 in window, 0 enforced out.

| Leg | The original | Window | Game | | Leg | The original | Window | Game |
|---|---|---|---|---|---|---|---|---|
| cornelia-temple | 65 | 55-75 | 68 | | dwarf-melmond | 116 | 99-133 | 101 |
| cornelia-pravoka | 104 | 88-120 | 105 | | melmond-earth_cave | 67 | 57-77 | 65 |
| cornelia-matoya | 83 | 71-95 | 88 | | melmond-giant_east | 57 | 48-66 | 56 |
| pravoka-matoya | 109 | 93-125 | 102 | | giant_west-sarda | 43 | 37-49 | 42 |
| pravoka-elfheim | 156 | 133-179 | 147 | | melmond-crescent | 214 | 182-246 | 196 (exempt) |
| elfheim-marsh | 102 | 87-117 | 99 | | crescent-volcano | 118 | 100-136 | 123 |
| elfheim-keep | 77 | 65-89 | 78 | | crescent-ice | 229 | 195-263 | 260 |
| elfheim-dwarf | 155 | 132-178 | 143 | | onrac-waterfall | 59 | 50-68 | 62 |

| Dungeon | Cells (the original / game) | Chests | Story (window) | Clear (window) |
|---|---|---|---|---|
| temple_of_fiends | 591 / 586 | 6 / 8 | 11 (2-14) | 210 (156-212) |
| matoya_cave | 182 / 153 | 3 / 3 | 23 (16-28) | 39 (28-40) |
| western_keep | 511 / 803 | 3 / 4 | 25 (17-29) | 220 (193-261) |
| marsh_cave | 3638 / 3238 | 18 / 18 | 167 (140-190) | 733 (665-899) |
| dwarf_hall | 465 / 719 | 10 / 11 | 67 (59-79) | 119 (108-146) |
| earth_cave_vampire | 1443 / 1527 | 16 / 18 | 233 (200-270) | 699 (639-865) |
| earth_cave_lich | 2680 / 2561 | 24 / 28 | 406 (368-498) | 1065 (905-1225) |
| giant_tunnel | 107 / 265 | 4 / 4 | 32 (25-37) | 70 (56-76) |
| sage_cave | 155 / 151 | 0 / 0 | 45 (41-55) | 51 (41-55) |
| gurgu | 3502 / 3178 | 37 / 42 | 358 (302-408) | 1120 (929-1257) |
| ice_cavern | 1271 / 1704 | 16 / 15 | 274 (236-320) | 477 (377-509) |
| citadel | 854 / 1342 | 10 / 10 | 176 (149-201) | 323 (251-339) |
| waterfall_cave | 1069 / 957 | 6 / 7 | 167 (144-194) | 175 (146-198) |
| sea_shrine | 4197 / 3718 | 32 / 32 | 316 (308-416) | 1242 (985-1333) |
| mirage_sky | 5144 / 4390 | 52 / 49 | 325 (292-394) | 1217 (916-1240) |
| temple_of_the_past | 4695 / 3874 | 7 / 20 | 572 (475-643) | 916 (793-1073) |

No dungeon map changed on this branch; the dungeon rows are pass S1's.

**The W2 grind re-fit** (the stages whose curve witness has ship steps: S5, S7, S8, S10, S11, S14, S16, S17):
S5 5.5 -> 5.0, S7 1.5 -> 1.0 (the grind floor, logged: L10.83 against the base 10.86, in window), S8 1.5 -> 2.0,
S10 16.0 -> 11.0, S14 12.5 -> 11.5; S11 4.0, S16 2.5, S17 1.5 kept. `grind-fit --check` OK after W2 and at every later
tranche (W4's harbours needed no re-fit).

**Guardrails.** None relaxed or re-baselined. The only standing-rule log line is S7 at the grind floor 1.0.

**LAND_TARGET.** Unchanged ([33,000, 40,000]); no decision was needed. W4's bays took land to 32,954, and the mainland
`a1_ext` was grown one step (`grow` 6.5 -> 7.5, D-W4-3) for 33,005. **The margin is thin: 5 cells above the floor**;
any later edit that removes land (a new bay, a wider gorge, a lake) must grow land first or face the floor.

**Known limitations.**
- FIRE's gorge rivers (R-volcano, R-ice) are still straight: they are pinned raster routes (NW2), and the massif pass
  only warps their banks' outer edges (D-W3-2).
- NW's generated `Ridge` / `Cone` mountains get no massif and are not gated by `ranges` (reported only, D-W3-1).
- `W_east`'s minimal water cut fell 8 -> 4 with the massifs (the floor is 3): one more narrowing there fails `walls`.
- The verifier still models only each dock's canonical berth; the other berths are the field's (`dockFor`), kept
  equivalent by the gated `berths` line and its TS twin, not by the state search.
- Gates for the integrator (R8): `--mutate`, `--from-reset` and `test:full` were not run on this branch.

## PT3-B result (branch `pt3-beds`)
- **B0** `64cdb658`: `castle.py`'s barracks and treasury dressing moved to `layouts/castle_rooms.py`
  (`dress_barracks`, `dress_treasury`); `castle.py` 342 lines (ceiling 360, now pinned in `fileCeilings.test.ts`),
  the generated castle sources byte-equal.
- **B1** `71ba9a91`: `gen/bed_long.py` (`--check`), `approved/interior/bed_long.{png,json}`: the approved bed's
  blanket band (rows 62-76) lengthened 15 -> 45 rows by whole-row repeats, 88 px in the 48x96 footprint; the prince
  variant with `elf_prince`'s down-stand head on the pillow. No AI call. Review previews in
  `~/temp/ff-game/playtest2/beds/`.
- **B2** `99abdd1d`: `Room.long_bed(x, y)` blocks both cells; the 48 `tall("bed", ...)` calls (85 beds, 42 maps)
  replaced, `TALL_TOP["bed"]` removed. Beds moved (`no_unreachable_walkable`): `lufenia-inn` (3, 3) -> (2, 3) and
  (9, 3) -> (10, 3); `onrac-inn` (9, 6) -> (10, 6). `castleLayout` / `corneliaLayout` tests now pin the 2-cell rule.
- **B3** `8da6376e`: the chamber's bier became `bed_long_prince` at (7, 3)-(7, 4) between the orbs (moved to (5, 3) /
  (9, 3)); the `PRINCE_AWAKE` patch `elf_prince_bed` (plain bed art, terrain Wall: both cells block set and unset);
  `sprite: none` NPCs (talk only, validated, `npcNoSprite.test.ts`); `elfheim_prince` invisible on the bed's head
  cell, talked to from `PRINCE_TALK` (6, 3); the woken prince at (8, 3); the prince's eyes redrawn closed; scenarios
  `pt3_prince_asleep` / `pt3_prince_awake` with the new scenario key `facing`; S8 `nonLoadBearing` lists the art-only
  bed patch. Browser screenshots in `~/temp/ff-game/playtest2/beds/`.
- **B4**: the herb-chain audit (`tests/data/herbChainHints.test.ts`, by map, NPC id and dialog condition). Every step
  had a line but two: the keep king now names the Marsh Cave (`western-keep-2f` `false_king`), and the keep courtier
  (`western-keep-1f` `courtier_vell`, after `ASTOS_DEFEATED`) points the crystal eye to Matoya. Elfheim
  (`elfheim_marsh_hint`, `elfheim_matoya_hint`), Matoya and the chamber nurse already pointed on.
- **B5**: the ChatGPT beds pack `~/temp/ff-game/pt3_packs/beds/` (reference sheet on the 240x96 render grid: single
  bed, double bed 96x96, sick bed, the prince asleep; `prompt.txt`, `README.md`, `manifest.json`, `returned/`); no AI
  call; no importer yet (a later pass). AGENTS.md notes: beds, `sprite: none`, the `pt3_*` scenarios and `facing`.
- **Decisions.** The double and sick beds exist only as pack guides; no map uses them yet. No balance guardrail
  tripped.
