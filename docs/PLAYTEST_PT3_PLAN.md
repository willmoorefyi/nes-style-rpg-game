# Playtest 2026-11-30 (Cornelia -> Elfheim): plan PT3

Pictures: `north_bridge.png` (the 1-cell bridge at (164,133) and act 1's straight ranges), `world.png` (the whole
world), `fords.png` (the other bridges, which are fine).

## 1. Rooms with doors (FF1 style), lockable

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
  - **The FF1 view.** From outside, a room's interior is covered by its roof (the map's wall-top material, baked by the
    compiler as a per-room overlay, like the patches). Step through the door and the roof lifts while everything
    outside the room goes black, as on the NES.
  - **No bounce.** A shut gate refuses the step in place ("Locked." / its message) instead of moving the hero in and
    back. This applies to every gate in the game, the bridge gate too.
- D2: FF1's Mystic Key rooms:
  - Temple of Fiends (the treasury becomes a walled room with a locked door; the other side rooms as FF1 has them);
  - Cornelia Castle treasury (`castle.py` is at its line ceiling: extract first);
  - the Elfheim castle vault;
  - the Western Keep treasury;
  - Marsh Cave B3's locked room;
  - the Dwarves' strongroom.
- D3 (user ruling 2026-11-30: all FF1 rooms): FF1's unlocked door rooms, in Marsh Cave B2/B3, the Sea Shrine, the Sky Castle, the Temple of the Past and the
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

**Finding.** Confirmed (see `world.png`). Act 1's FF1 route barriers from pass S1 are axis-aligned 2-cell rectangles in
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

**Gates that must hold.** Barrier cuts, `approaches` (each FF1 detour still forced), `ff1_legs` and travel windows,
`prewalk`, act 1's walks, land in [33k, 40k], and G-NW1..3. Then the full recompile, the mutation suite and a re-fit of
the grind for the stages whose routes move.

## 4. Sea encounter rate too low

**Finding.** Ship zones roll FF1's 3/256 per step. The Pravoka -> Elfheim voyage is 133 sea steps: 1.6 battles on
average, and no battle at all on about 1 voyage in 5. You hit that case, so the rate works as designed.

**Plan.** Raise the ship chance to 6/256 (user ruling 2026-11-30): about 3.1 sea battles on that voyage, and a calm crossing only about 1 in 25.
This goes in `world_balance.py` (one constant), `ff1-travel.yaml` notes and the D-S2 note. Then re-fit the grind of the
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
  optional, and the FF1 source (NES map and room).
- It is derived from FF1's maps (the public disassembly / FAQ maps, facts only) against our layout of each map. Scope:
  - Mystic Key rooms: Temple of Fiends, Cornelia Castle, Elfheim castle vault, Western Keep, Marsh Cave B3, the
    Dwarves' strongroom.
  - Unlocked door rooms that FF1 has on maps we built: Marsh Cave B2/B3, Sea Shrine B1-B5, Sky Castle 1F-5F, Temple
    of the Past 1-5, and Cornelia/Elfheim castle side rooms.
- **A room is placed only where our layout has a matching enclosed space.** If it would need a re-carve that changes
  `ff1-travel.yaml` figures, those figures must stay in window: no chest removed, cells >= 0.8x.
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
- Matoya's three-sided box becomes a horseshoe of cliffs, open to the south (its door side, FF1's approach unchanged);
- the north-shore ridge keeps its pass at x 15-20.

`A1_WALLS` is read only by `world_specs/a1.py`; no test or `passW` fixture compares it, so its tests (`a1Pins`) are
unaffected.

**Margins.**
- Walks: Pravoka -> Matoya is 100 (floor 92.65); Cornelia -> Matoya 86 (ceiling 95.45). Every `ff1_legs` and travel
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
- `world.py --check` must pass every line (`ranges`, `fords`, `approaches`, `ff1_legs`, `barriers`, `walks`, `act1`,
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
  - `ff1-travel.yaml`'s per-map chance notes, if they list it;
  - AGENTS.md's "by ship 3" / "3 for a `modes: [ship]` zone" lines;
  - D-S2's note (`docs/STEPS_FF1_PLAN.md`, a dated amendment).
- **Grind re-fit.**
  - Run `npm run grind-fit -- --estimate` with the trace. The stages refit are the ones whose witness has ship-mode
    steps; that list is printed and written into the plan's result.
  - Refit them with `--fit <those>`.
- **The base stays.** `docs/steps_ff1_base.json` is the target (level and gold per boss), so the refit must bring every
  stage back within +-0.5 level / +-15 % gold. A stage that cannot (grind floor 1.0 already) is logged under the
  standing rule.
- **Test.** `tests/data/encounterChance.test.ts` or the existing `ff1Travel.test.ts` asserts that every ship zone is 6.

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
- AGENTS.md's six steps, plus `npm run travel` and `npm run grind-fit -- --check docs/steps_ff1_base.json`.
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

**Act-1 walks** (`walks`, FF1 within 0.85-1.15x): Cornelia - temple 68 (FF1 65, 55-75), Cornelia - Pravoka 105 (104,
88-120), Cornelia - Matoya 88 (83, 71-95), Pravoka - Matoya 102 (109, 93-125).

**`npm run travel`**: 80 rows, 80 in window, 0 enforced out.

| Leg | FF1 | Window | Game | | Leg | FF1 | Window | Game |
|---|---|---|---|---|---|---|---|---|
| cornelia-temple | 65 | 55-75 | 68 | | dwarf-melmond | 116 | 99-133 | 101 |
| cornelia-pravoka | 104 | 88-120 | 105 | | melmond-earth_cave | 67 | 57-77 | 65 |
| cornelia-matoya | 83 | 71-95 | 88 | | melmond-giant_east | 57 | 48-66 | 56 |
| pravoka-matoya | 109 | 93-125 | 102 | | giant_west-sarda | 43 | 37-49 | 42 |
| pravoka-elfheim | 156 | 133-179 | 147 | | melmond-crescent | 214 | 182-246 | 196 (exempt) |
| elfheim-marsh | 102 | 87-117 | 99 | | crescent-volcano | 118 | 100-136 | 123 |
| elfheim-keep | 77 | 65-89 | 78 | | crescent-ice | 229 | 195-263 | 260 |
| elfheim-dwarf | 155 | 132-178 | 143 | | onrac-waterfall | 59 | 50-68 | 62 |

| Dungeon | Cells (FF1 / game) | Chests | Story (window) | Clear (window) |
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
