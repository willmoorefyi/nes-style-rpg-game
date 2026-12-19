# Cutscenes, input, typed text, field engine notes, shared helpers, inspect cells

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### New Cutscene

Cutscenes are scripts in `assets/data/cutscenes.yaml`, played by `CutsceneManager` (`src/systems/`) through injected `CutsceneDeps`.

- Steps: `dialog` (`text`), `fade_out` / `fade_in` / `wait` (`duration` ms), `set_flag` (`flag`), `heal_party`, `warp` (`map` plus a named `entrance` or `x`/`y`, optional `facing`; put it behind a fade) and `backdrop` (`image`: a staged background id, or `null` to clear; optional `dim` in (0, 1], e.g. the opening's first page at 0.35).
- `CutsceneRegistry` drops (with `console.error`) a script with an unknown step type, a `warp` without a map and place, or a `dim` outside (0, 1].
- A host without the `warp` or `backdrop` dep logs `console.error` and the cutscene goes on.
- Staging steps (CS-L351, `src/systems/cutsceneStage.ts`; field host `src/scenes/exploration/FieldActors.ts`): `actor` (`npc`, `sprite`, `x`, `y`, `facing?`: a cutscene-only figure from a field sheet), `npc_walk` (`npc`, `path` of 4-adjacent cells, `stepMs?` 300, `shake?: {ms, px?}` at every footstep; an actor or a map NPC), `actor_remove` (`npc`), `shake` (`duration`, `px?`) and `patch_view` (`patch`, `hidden`: hold a patch overlay out of view whatever its flag; `BakedMapRenderer.heldPatches`). All of it is released when the cutscene ends. Where things end up afterwards must be the flags' (`showIf` / `hideIf`, a patch's flag), so that a save loads them in place. First use: the giant of the tunnel (`ert_giant_feast`) walks to his niche; preview `?mute=1&scenario=cfb_giant_feast` (`cfb_giant_asleep` after it). Test `tests/systems/cutsceneStage.test.ts`.

### Input Hold-offs

`InputManager.holdOff(frames, actions?)` spends the presses so far and makes `isJustPressed` false for `frames` updates (per action; a later call keeps the larger count). `isPressed` is unaffected. It is used at:
- **scene entry:** `Game` builds `SceneManager` with `onSettled` → `holdOff(SCENE_ENTRY_HOLDOFF_FRAMES)` (8), so one confirm press never reaches the next scene;
- **dialog close (field only):** `ExplorationScene`'s `DialogManager` gets `closeHoldOffFrames: DIALOG_CLOSE_HOLDOFF_FRAMES` (24, confirm only), so mashing after a talk doesn't restart it;
- **cutscene end:** field cutscene dialog steps take confirm at once (`holdOff: false`); the 24-frame confirm hold-off comes once when the cutscene ends.
- **controls hint (FX-R, P3-R1):** the first-run hint over the field (`ControlsHint`, until `ff1_controlsSeen` is stored) is dismissed by any key and the key still acts on that frame; it used to swallow the first press of a fresh browser (the airship did not land on the first confirm).

### Typed text (QOL names)

`InputManager.typedKeys()` lists the text keys pressed since the last `update()` (printable `e.key` characters as typed, plus Backspace / Enter / Escape; key repeat kept; Ctrl / Meta / Alt chords, IME composition and a key whose action is held off left out; emptied by `update()` and `holdOff()`). A reader that acts on one calls `consumeKey(code)`, which spends that key's action for the frame. No other scene reads them, so every other scene behaves as before. The party-creation name grid (`src/ui/NameEntryGrid.ts`) is the one reader: a typed character the grid has is entered (case kept, others ignored; the cursor jumps to its key), Backspace deletes (stopping at an empty name), Escape is cancel (delete, or back to the class menu when empty), Enter finishes the name as End does; Z and X type letters there and never confirm / cancel. The arrows still move the cursor, and after an arrow move Enter and Space pick the highlighted key until the next typed character. Test mocks of the input need `typedKeys: () => []` and `consumeKey` (`tapInput` has them). Tests: `tests/core/InputManagerTyping.test.ts`, `tests/ui/NameEntryTyping.test.ts`, `tests/scenes/PartyCreationTyping.test.ts`.

### Field engine notes (FX-C)

- **The wrap (WR):** on a wrapped map `PlayerController` steps to an unwrapped drawn target (-1 or W) and normalises
  tile, sprite and camera at the step's end (one period jump, invisible); `playerMove`, `gridX`, `targetTile` and
  `facingTile` are canonical. The camera never clamps (`Camera.setMapBounds(w, h, wrap)`). Each frame
  `ExplorationScene.update` restores, runs the field (`step`), then `WrapImages.apply` (`src/rendering/wrapImages.ts`)
  shifts every world child to its image nearest the camera by its bounds; the layers take the sentinels
  `WRAP_BELOW_Z` / `WRAP_ABOVE_Z` (D-WR-10). Chunks draw at their images (`chunkStreaming.rectChunks`), patches by
  `nearestImage`. A child that places itself in `onRender` must be skipped: the vehicle parts are
  (`FieldVehicleSprites.vehicleParts`, `setVehicleWrapOffset`; D-WR-9). Dev probe: `window.__field = { cell, mode,
  zone }` (`fieldProbe.ts`).

- **Encounter zone of a step:** `playerMove` fires before `FieldVehicles.afterStep` changes the mode, so `EncounterSystem.setStepModeResolver` (set by the exploration scene to `modeAfterStep` from the step origin) makes the lookup use the mode the step ends in. A canoe step onto a river cell rolls the canoe zone, not the walking zones with a hole. `tests/data/overworldZoneCoverage.test.ts` fails when a walking or canoe cell outside act 1 falls through to the act-1 table (the Water and Wind tarns have canoe zones `wat_streams` / `wnd_tarns`).
- **Rooms with doors (pass PT3-R, `docs/PLAYTEST_PT3_PLAN.md` R1, its room table and "PT3-R result"):** a map source's
  `rooms: [{id, rects, doors: [{x, y, doorArt?}]}]` (written by the layout scripts through `common.Room.room()` /
  `door_gate()`; validated by `src/core/schemaValidationRooms.ts`: rects on the map, doors on a rect's border or just
  outside it, walkable, rooms disjoint). The compiler (`tools/rooms_bake.py`, from `build_hooks`, in the compiler
  closure) copies them, adds each room's `roof` box and bakes `roof_<room>.png` (the map's wall top over the interior
  and its back wall; the Sky Castle's parapet masonry, its wall top being open sky) and the door frames `door_iron`
  (a locked door), `door_plain` (unlocked) and `door_open` (while someone stands in it): the AR iron door, bar gate and
  raised portcullis at half size. A **locked** door is an ordinary `keyItemGates` entry on the door cell (`mystic_key`;
  optional loot rooms have `nonLoadBearing` rows in `quest.yaml`), so the verifier and `--mutate` are unchanged.
  Runtime: `FieldRooms.ts` on the pure `roomState.ts`. Outside, the roof is drawn at zIndex `aboveZIndex(map) - 1` (above the characters,
  below the above-art) and the room's NPCs, chests and flames are hidden; inside (the door cell counts as inside), the
  roof hides and a black mask covers every cell outside the room (above the characters and the above layer, below the
  HUD), outside NPCs / chests / flames hidden; a hero in a north door draws over the mask (`FieldRooms.headZ`); a save
  loaded inside shows the inside view. 42 rooms on 23 maps (7 locked: the Temple of Fiends treasury, Cornelia's royal
  vault, the Elfheim vault, the keep's reliquary and armoury, Marsh B3's vault, the Dwarf strongroom). No rooms on the
  world map, no Mode 7. Per-dungeon door art is a later ChatGPT pack (the tools repo's `specs/pt3_packs/doors/`, with side
  doors). Tests: `tests/core/schemaValidationRooms.test.ts`, `tests/scenes/exploration/fieldRooms.test.ts` (the mask on
  every view cell of every built room, doorways), `tests/data/rooms.test.ts` (every table row in its compiled map).
  A stair cut into a room's wall has its transition row just outside the rects: `FieldRooms` reads the rooms through
  `roomState.withExits` (CS-L350), which adds every transition cell 4-adjacent to a room to that room, so the stair is never
  masked from inside (`tests/data/roomStairs.test.ts`).
  Previews: `?mute=1&scenario=pt3_temple_room` (`_key`, `_inside`), `pt3_castle_treasury` (`_key`),
  `pt3_marsh_b3_room` (`_key`), `pt3_elfheim_vault_key`, `pt3_keep_niches_key`, `pt3_dwarf_strongroom_key`,
  `pt3_sea_shrine_b2_room`, `pt3_marsh_b2_room`, `pt3_sky_castle_room`, `pt3_past_temple_room` (each + `_inside`).
- **No bounce (PT3-R):** a shut gate refuses the step in place. `PlayerController.moveGuard` asks
  `FieldGateRefusal.refuse`, built on `fieldRules.gateRefusal(map, from, to, mode, state)` (on `gateCheck`, the one rule
  path), before a move starts: the hero turns to face the gate, never moves, and the gate's message shows once per
  press. `fieldStep` is unchanged (a refused step yields no move and no flags). Every gate, the bridge too. Test:
  `tests/scenes/gateNoBounce.test.ts`.
- **Flag-driven NPCs:** `ExplorationScene.refreshNpcPresence` follows `showIf` / `hideIf` as flags change (polled each field frame by a cheap signature, plus cutscenes and `onResume`); NPCs leave and arrive (`NpcPresence.ts`, `MapLoader.createNpc`, `MapLoadResult.npcDefs` = the whole NPC list). An NPC never appears on the hero's cell or the one about to be entered.
- **`sprite: none` (PT3-B3):** a map NPC with `sprite: none` draws nothing and never wanders: a talk-only target (the sleeping prince on his bed's head cell, `elfheim_prince`, talked to from `PRINCE_TALK` (6, 3)). `NPC.ts` (`NO_SPRITE`, `npcDrawsSprite`, `talkOnly`), `MapLoader` loads no texture, the map validator refuses it with `wander` or `tint`, `build_map.validate` lets it stand on a blocked cell, asset coverage skips it. Test: `tests/systems/npcNoSprite.test.ts`.
- **Ambient smoke (SMOKE):** a map's `ambient: [{kind: smoke, x, y, ox, oy}]` (validated by `schemaValidationAmbient.ts`; the volcano's is FIRE's content's, art px (26, 12)) is drawn by `FieldAmbient.ts` as `SmokeColumn`s (`src/scenes/exploration/smoke/`) in the style `VOLCANO_SMOKE` (`smokeStyles.ts`; the user's pick, option e of the SMOKE experiment): 7 white cauliflower billows with a dark outline, lit from the top left, r 10 -> 26 art px, rising 110 art px and spreading at the top on a 5.2 s loop, fading by a Bayer dither (binary alpha, 15-bit colours, whole art px). The shapes are `smokeShapes.ts`, the pure motion `smokeMotion.ts`; the bitmaps are shared `GraphicsContext`s built once per art scale, so a frame allocates nothing. Check it with `?mute=1&scenario=smoke_volcano` (Debug on the title screen).
- **Flame ambient (AR-P2):** `{kind: flame, prop, x, y, style?}` in a map source (the prop's top-left cell; `props_ar.place` writes them) is resolved by the compiler (`tools/ambient_flame.py`, from `build_hooks.ambient`) into `{kind: flame, x, y, ox, oy (the light's centre), style: fire | purple | green | cyan | lamp, glow (radius, art px), foot (the prop's bottom row), mask: {dx, dy, rows, tongue}}` (`schemaValidationAmbient.ts`); a source flame without `prop` takes `style`, `ox`, `oy`, `glow` and draws the glow only. `FieldAmbient.ts` draws each as a `FlameLight` (`src/scenes/exploration/flame/`): the flicker (the mask's flame pixels, ramp levels by brightness, step along the style's 4-colour 15-bit ramp by a per-frame noise per 2-px row; with `tongue` some columns drop their top 1-3 px inside the flame's top quarter; lava and embers only cycle the palette) and the glow (a 1.4:1 floor ellipse of two Bayer 4x4 rings, 8/16 inside 0.55 r and 4/16 out to r, fixed to the floor's art px grid, drawn additively with the style's fixed 15-bit lift, radius breathing +-12 %), 8 frames x 110 ms, each light on its own phase (`lightPhaseMs`). The glow sits under every character (zIndex 0); the flame sorts with the characters at the prop's foot. The frames are shared `GraphicsContext`s per mask, style and art scale (`flameMotion.ts` is pure), so a frame swaps two contexts and allocates nothing. The additive lift lands within 2 of 255 of the 15-bit grid (an add cannot snap). Tests: `tests/scenes/exploration/flame.test.ts`. Previews: `?mute=1&scenario=ar_flames` (Gurgu B3), `ar_marsh`, `ar_keep`, `ar_earth`, `ar_gurgu`, `ar_ice`, `ar_shrine`, `ar_sky`, `ar_mirage`, `ar_past`, `ar_citadel`.
- **Diagnostics** (`src/core/diagnostics.ts`): `?trace=1` (or `localStorage.ff1_trace = '1'`) logs every scene change, error, rejection, page unload and Vite full reload to the console and `window.__trace`; off by default. A lost WebGL context and a halted game loop always show a banner over the page. The dev server ignores `.claude/` (`vite.config.ts`), which stopped agent worktrees from reloading the page.

### Shared helpers (U)

- `src/systems/pickupText.ts` — every pickup and gift line, by item id: `foundText`, `receivedText`, `cantCarryText`, `leftBehindText` (articles via `article()`; none for `…Armor` / `…Mail`). Use these, not ad-hoc strings.
- `src/entities/partyTargets.ts` — where a party-target cursor starts: `initialItemTargetIndex` (heal → most hurt living member, revive → first fallen, a status cure → first member with it, else member 1), `mostHurtIndex`, `firstFallenIndex`. Used by the field item and magic menus and battle targeting.

### The item card (pass ID, 2026-12-18)

The shop's detail panel and the field Item menu show one card for a weapon or armour: `ItemDetailCard` (`src/ui/itemDetail/`), the item's picture (when it has one) then the title (`<name>  <family or slot>`), the stats (`ATK n  HIT +n  CRIT n` or `DEF n  EVADE -n`), the effects (element and family bonus, battle spell, resists) and `Classes: ...` (the classic classes' `abbr`, or `all`). The text is the pure model `itemDetailLines` (46 characters wide in the shop, 56 in the Item menu); its labels are data: elements, enemy families and protections from `bestiary.yaml`, weapon families and slots from `assets/data/item-detail.yaml` (`ItemDetailLabels`, loaded in `Game.init`). The picture comes from `ItemPortraits` (`src/rendering/`; pass IA, `docs/agents/item-art.md`): the scene fetches the small index on entering (`loadIndex`) and a page is loaded only when a picture on it is needed. The card keeps a picture area (150 px in the shop, 220 px in the Item menu) for any item the index holds (`has(id)`), whether its page is loading, loaded or failed, and none for an item without a picture; a px frame is drawn at a whole number of px per art px and a soft frame at most 2x (`portraitScale`). `ShopScene` and `ItemMenuScene` take the portrait source as their last constructor argument (default the shared loader); scene tests pass `stubPortraits()` (`tests/helpers/portraitStub.ts`). Shop: the panel is shown for every buy list (pass IA: item shops too) and for a sell list with gear in the bag, decided when the list opens and kept until it closes; gear rows show the party's comparison rows under the card, a consumable row its picture (when it has one) and its title (the description stays on the help bar). Item menu: on a gear row the card and `Can equip: <names>` (`Character.canEquip`, so copy classes are right) take the place of the party rows and of the last result line, which return on a consumable or key item; on those rows the item's picture is drawn bottom-aligned in the party window under the party rows and stays during target choice and the Tent / Cabin confirm (`src/scenes/itemMenu/ItemMenuPicture.ts`). Quick equip (2026-12-19): a gear row can be confirmed (help bar: the description, then `Confirm to equip.`), which opens the shop's `EquipNowPrompt` titled `Equip on whom?` with `Cancel` as its last row, bottom-aligned in the party window under the card (`src/scenes/itemMenu/ItemMenuEquip.ts`; the prompt's place, title and last row are options, the shop's defaults unchanged). A pick equips one copy through `equipFromBag` (the worn item returns to the bag), the list is rebuilt with the cursor kept, and the result (`FGHTR equipped Rapier.`, or the full-bag refusal) is drawn on the window's last line while a card is shown; tests: `tests/scenes/ItemMenuEquip.test.ts`. Until its sheet is recorded an item other than a weapon has no picture; the Equip menu, the battle Item command and the magic shop are unchanged. Scenarios: `r_shops`, `id_item_menu`.

### New Inspect Cell

An inspect cell shows text when the player faces it and presses confirm (a grave, a sign, a statue). No NPC is needed.

1. Add an entry to the map source's `inspect` list (in the layout script for a generated map, e.g. the tomb in act 1's pins, `layouts/a1/world_a1_pins.py`): `{x, y, text: ["Here lies Erdrick."]}`. `text` is a list of strings, or a list of `{text: [...], condition: FLAG}` entries resolved like NPC dialog (first match wins); no other keys are allowed.
2. The cell is usually blocked art (an object); it must be on the map and have a reachable walkable 4-neighbour (the compiler checks both, `map_checks.py`).
3. At runtime `FieldInspect.inspectAt` returns the lines; an NPC or a shop counter in front of the player wins over an inspect cell.
4. Compile the map and add a test (e.g. `tests/data/overworldLayout.test.ts` checks the tomb text and that it is reachable only over the east bridge).
