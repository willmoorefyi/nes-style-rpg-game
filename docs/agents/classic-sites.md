# Classic sites (pass CS)

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### Classic sites (pass CS, `docs/CLASSIC_SITES_PLAN.md`)

28 optional Classic dungeons from the Remix atlas (`docs/REMIX_ATLAS_PLAN.md`), built in waves by region; the plan's
"CS-0/CS-1 implementation log" records the build's decisions.
- **Data.** `assets/data/sites.yaml` is the one source (D-CS3): the treasure bands, and per site its maps (each with a
  band and, CS-1L, its `place` type), every door (`kind: world | town`, the entrance its way out arrives at,
  `reachNeeds`), `clues` (CS-1L, L5), `worldElements` (a site
  patch on a non-site map, with its `pocket`), `needs`, `shortcuts`, the boss flag, the chest count, the Remix anchors
  (named entrances `cs<nn>_anchor_<role>`) and `tableExceptions`. Validated by `src/core/schemaValidationSites.ts`.
- **Ids (D-CS2).** Site `cs<nn>`; map ids `<rp>-<slug>[-bN | -Nf | -N]` (`rp` in a1 elf ert fir ord wat wnd, never a
  stage or town glob); flags `CS<nn>_<NAME>` / `CHEST_CS<nn>_<NAME>` (`GameFlags.SITE_FLAG`, known to `isKnownFlag`),
  the boss `CS<nn>_BOSS`; a site map sets only its own site's flags and gives no key or verifier-read item (D-CS21).
- **Music (music tranche 8, `docs/MUSIC_PLAN.md` 13).** A site's maps play one track, chosen by a glob row of
  `assets/data/music-map.yaml` (`site_grave`, `site_wild`, `site_works`, or `cave` / `volcano`; the generated maps keep
  `music: dungeon`). A new site needs a row there, a row of the plan's table and of `SITE_TRACKS` in
  `tests/data/musicMap.test.ts`, which fails a site map that still plays `dungeon`.
- **Mechanics** (pure rules in `src/systems/fieldRulesSites.ts`, scene side `src/scenes/exploration/FieldSites.ts`,
  types `src/types/sites.ts`, allowed on site maps only, D-CS18): M1 gold chests (`MapNPC.chestGold`, `goldFoundText`),
  M2 levers on inspect cells (`setFlag | clearFlag | toggleFlag`, `requiredFlag`, `blockedText`, `onText`, `offText`,
  `once`; `GameFlags.delete`), M3 plates and ordered stones (`MapData.sequences`, progress in memory), M4 one-way drops
  and M8 same-map transitions (layout only), M13 a world patch set from inside a site (the beacon causeway); CS-2: M7
  dark halls (`MapData.dark: {rects | all, lightFlag, radius, radiusUnlit}`, the pure `darkView`, the overlay
  `src/scenes/exploration/FieldDark.ts` owned by `FieldSites`: a round light, radius 4 with the lamp and 1 without,
  drawing only) and a sequence's `stepText` / `resetText` (a line per correct step and per reset); CS-3 (CS-3-M,
  `src/systems/fieldRulesRails.ts`, validators `src/core/schemaValidationRails.ts`): M5 rail lines
  (`MapData.conveyors: [{id, path, requiredFlag?, ride?: cart, back?}]`: a step onto `path[0]`, the parked cart,
  boards the first line there whose flag holds (shared boarding cells: the points); the hero rolls every cell with
  input held (`PlayerController.ride`), rail-only cells included (a trestle over a chasm, a line over clay); a
  transition on the path ends the ride and is taken (`FieldSites.rideDone`); one encounter roll at the end; the cart
  drawn under and over the hero, `FieldRide.ts`, `assets/sprites/cs3_cart_ride.*`; int-beacon: `ride: slide` is a chute,
  no cart and faster, the Gloam B1's gaolers' chute (head to the passage below its lip, its other cells ride-only), with
  a one-cell push line off the lip (`keepFacing`, `back`, `text` shown once a map load at the ride's end through
  `FieldSitesDeps.say`): the chute is never climbed; preview `cs_08_chute`, `cs0_maze` the push), flag-switched hazards
  (`Hazard.requiredFlag`) on the wardens' real-time blinks (`MapData.blinks: [{flag, eyesFlag, openMs, shutMs,
  warnMs, phaseMs, text?}]`, derived flags in `FieldSites.has`, the one flag view the patches and the collision read;
  never saved, never a gate: S4 skips them, `siteFlagsItems.test.ts` keeps them out of gates and levers), the water
  shimmer following its patches (`MapData.water.patches`, written by the compiler, `site_paint.water_patches`), the
  rot mist's drift (`MapData.mist`, `src/scenes/exploration/mist/`), a 0.5 s crossfade on every lever-driven patch
  (`BakedMapRenderer`, `PATCH_FADE_MS`). The solver rides the lines; S6 treats a flagged line as a gate and fails a
  line whose far end is reached without riding it unless some state then has no way out (`linesNeeded`, a return line
  `back` excepted; the Gloam's chute is the gallery's only way off); the compiler's
  reachability follows rides (`map_graph.RIDES`). CS-4: M5 glare ice (`MapData.slick: [x0, y0, x1, y1][]`, the pure
  `fieldRulesIce.slideFrom`: a step ending on slick carries on in its direction until the next cell blocks or is not
  slick; `FieldSites` plays it as a `slide` ride keeping the facing; the solver follows it) and `MapData.noCanoe`
  (every site map, written by `SiteFloor.write_floor`: `stepMode` refuses the canoe there, so lava and sand channels
  stay gates for a canoe-owning party; CS-L70; since CS-L330 the field rule refuses the canoe on every map but the
  world map, `fieldRulesVehicles.canoeAllowedOn`, so `noCanoe` is belt and braces). CS-5 (`src/systems/fieldRulesWind.ts`, validators
  `schemaValidationWind.ts`): M5 gusts (`MapData.gusts: [{id, rects, dir, cells, requiredFlag?, calmFlag?}]`: a step
  ending in a blowing gust drifts the party `cells` cells (1 or 2, `MAX_GUST_CELLS`, CS-L180) along `dir` as a `drift`
  ride, no battle roll on its cells and one at its end; a step against a 1-cell drift is blown straight back, so a gust
  out of a passage is a real gate; a wheel flag that calms one gust and is `requiredFlag` of another is a swap) and M9
  cracks (`MapData.cracks: [{id, cells, drop: {map, entrance}, flags?, once?, brokenFlag?, text?}]`, at most 6 cells a
  map: the first step marks a cell and sets its display flag, the second drops the party to `drop`; marks clear on a
  new map; the solver keeps them in its progress and S2 fails a drop with no way out; CS-L181: `once: true` gives way
  at the first step, sets the saved display flag `brokenFlag` (the hole's patch, excluded from S4 like a display
  flag), shakes the camera `CRACK_SHAKE_MS`, says `text` and drops when the line is read (`FieldSitesDeps.sayThen`),
  and the hole drops again later; a `once` crack takes no `flags`); a world door may say `vehicle: airship` (reached by a grass
  landing within 12 steps, `worldgen/gates_sites_air.py`); a site may have no boss (cs18). CS-6: M11 step counters
  (`src/systems/fieldRulesTide.ts`, types `src/types/sitesTide.ts`; per map, in memory, reset on every map load):
  `MapData.tide {period, highFlag}` (the lagoon's tide, `highFlag` while floor(steps / period) is odd) and
  `MapData.timers [{id, startFlag, litFlag, steps}]` (Hrimfell's braziers: a lever's `startFlag` is never a game flag,
  it restarts the timer; `litFlag` holds for `steps` steps); the solver keeps the counters (`#tide`, `#timer:<id>`) in
  its progress list (CS-L106); a band whose first stage owns the airship (B6, B7) reaches its doors from any grass
  landing (`gates_sites_air.air_reach`, CS-L100). CS-7: M10 herd NPCs (`MapNPC.placements`, its own cell first; each
  map entry picks a seeded placement, skipping the hero's load cell and the other beasts'; `src/systems/fieldRulesHerd.ts`,
  `FieldSites.placeHerd`; in memory, never saved; the solver blocks every placement, `siteLoad.herdBlocked`) and M12
  linked levers (an inspect lever's `requiredFlags`, all must hold, else `blockedText`; read by the field, the solver and
  `map_checks.INSPECT_KEYS`; Cairnmoor's capstone, Castle Nocturne's moon doors, CS-L133); a gate on a lever's own cell keeps only its open line, a conditional message that is empty while shut, and `FieldGateRefusal` refuses it silently so the press reaches the lever, CS-L138). Later waves add their
  mechanics at their start (D-CS7).
- **Verifier scope (plan 4).** `src/progression/questSites.ts` loads sites.yaml (in the mutation-cache fingerprint);
  `buildQuestWorld` leaves the site maps out of `QuestWorld.maps` (they are `siteMaps`), so a door into one is a dead
  end. Each `worldElements` entry is a `CS-W` row (questMutateRows.ts, inverted polarity: forced on, a new failure
  fails the run); `questMutateGeneric.siteExcuse` is the excuse rule. Tests: `tests/progression/siteScope.test.ts`.
- **The solver.** `src/sites/siteSolver.ts` (outside the verifier's closure; loader `siteLoad.ts`), `npm run sites`:
  S1 every chest, boss and anchor from each door, S2 / S2' a way out (no EXIT spell) from every state and from its
  reload, S3 transitions, S4 every site flag read is load-bearing or a `shortcut`, S5 floors reach a door, S6 (L3,
  below) every mechanic is a real gate, S7 (playtest fix 4, CS-L160, `src/sites/siteBoss.ts`; the loader sets
  `bossCheck`) the boss can never be walked past: with its flag never set and its trigger cells shut, something must be
  lost (a cell, chest or way out), every trigger needs a walkable neighbour that is lost without the fight, exactly one
  near-side neighbour (the approach cell P) and no walkable side cell beside P (single file); guard-chest bosses and
  quiet sites are skipped. The state graph is `siteGraph.ts` (`blocked`: cells shut for a probe). Tests:
  `tests/sites/` (one per site, plus `siteSolver.test.ts`'s fixtures and `siteBoss.test.ts`'s RED cases).
- **Boss approaches (playtest fix 4, CS-L161, fix round 1 CS-L163..166).** A boss whose hall was walked past now waits
  on a one-cell span, 8 cells long (an anchor on the floor at each end, six middles over the pit), crossing a ragged
  pit (`layouts/sites/site_span.py`: `pit(f, x, y0, y1, left, right, kind="water" | "void", seed=, keep=)` before the
  faces, then `span(f, piece, x, y0, y1, approach)` after them, which returns the trigger partway along with the cell
  before it a span cell too; every row walkable, `on_water` / `on_void`). `pit`'s sides widen to a seeded row and narrow
  again, its rims bite into the rooms, `keep` (a stair and its face, props) is never taken, and each column's pit rows
  are one run with 0 rows or a wall top and a 2-row face left over or under it (no loose face). A `water` pit is the
  place's `≈`; a `void` pit is `x` over the map's depth layers (`depth(f, far, mid)` gives the map's `depth` entry; the
  layers `assets/sprites/depth/<site>_{far,mid}.png` are composed by `python3 -I assets-src/gen/r4b_depth_art.py`
  (`--add PACK`, `--check`) from the user's pieces in `gen/user_art/r4b_depth/`). Each site has its own piece (hanging
  rope bridge, gangway, fallen column, ice bridge, log trackway, star span, tusk bridge, catwalk, Castle Nocturne's
  balcony runner), drawn with posts at both ends, side rails or ropes and end caps, cells `r4b_<piece>_<n|a|b|s>_0_0`
  (north end, middles repeating a, b, a ..., south end) on `gen/approved/town/r4b_sites`, cut from the user's renders
  by `python3 -I assets-src/gen/r4b_art_cut.py` (`--add PACK [date]`, `--check`, `--selftest`; one column per
  crossing, cut whole, its repeat seam recorded; a `-fix<n>` job replaces the columns it redraws). Test:
  `tests/data/bossSpans.test.ts`.
- **Layouts.** `assets-src/tools/layouts/sites/` (`site_floor.SiteFloor`, `site_loot` the seeded treasure draw,
  `site_tables` the band pools, `site_ids`, `world_pin`); a site's floor scripts live in its region directory
  (A1: `a1/crypt_b1.py`, `crypt_b2.py`, `rotting_row.py`, `rotting_row_b1.py`, `lighthouse.py` (three floors),
  `cove_b1.py`, `cove_b2.py`, `hollow.py`, `hollow_b1.py`, shared `a1/cs_a1_common.py`). A1's world doors, icons, spots,
  the cove islet and the causeway patch are `a1/world_a1_sites.py` (never `world_a1_pins.py`); Pravoka's ruin is
  `a1/town_pravoka_row.py`. ELF (CS-2): `elf/barrow_b1.py` .. `barrow_b3.py` (+ `barrow_common.py`), `moonwell.py`,
  `moonwell_b1.py`, `webwood.py`, `webwood_b1.py`, `gloam_b1.py` .. `gloam_b3.py`, shared `elf/cs_elf_common.py`;
  the world doors (hand-pinned, no ground stamped, CS-L38) `elf/world_sites_cs.py`, joined to act 1's in `world.py`'s
  `CSW` (since CS-3 `layouts/world_sites_all.py`). EARTH (CS-3): `earth/deepmine_b1.py` .. `_b4.py` (+
  `deepmine_common.py`: the rail drawing, the falls, the powder cache), `millrace_b1.py` .. `_b3.py` (+
  `millrace_common.py`: the lock chamber), `undercroft_b1.py`, `_b2.py` (+ `undercroft_common.py`: the fonts, gutters
  and mist banks), `mire.py`, `mire_temple.py` (+ `mire_common.py`: the gaze lanes), shared `earth/cs_ert_common.py`;
  the world doors `earth/world_sites_cs.py` (their spots added after the compose, `LATE_SPOTS`: a composer spot is a
  kept cell that would shave the Duergar range's flank); Melmond's two hatches `earth/town_melmond_undercroft.py`. The
  `sites` line walks through the Giant's Tunnel between its mouths (`gates_sites.PASSES`) and reaches a canal-era
  band's doors with the canal cut (`canal_bands`) and a canoe band's doors by canoe (CS-L64). FIRE (CS-4):
  `fire/keel_1.py` .. `keel_3.py`, `mistwood.py`, `shadow_glen.py`, `ember_b1.py`, `ember_b2.py`, `frost_b1.py`,
  `frost_b2.py` (+ `frost_common.py`: the ice fields), shared `fire/cs_fir_common.py` (`swap`: an M2 toggle with its
  M6 patch pair and its OFF / ON props; `plan`: a room from an ASCII plan); the world doors `fire/world_sites_cs.py`;
  Crescent's clue lines `fire/town_crescent_people.py`. Elfheim's barrow mound `elf/town_elfheim_barrow.py`; the Elfheim clue lines `town_elfheim_people.CS_CLUES`.
  The `sites` line reaches a ship band's doors by sea from Pravoka's dock (CS-L39). World checks: `world.py`'s `sites` and `sites_basins` lines (`worldgen/gates_sites.py`,
  `selftest_sites.py`), TS twin `tests/data/siteWorld.test.ts`. Other tests: `tests/data/sites.test.ts`,
  `siteTreasure.test.ts`, `siteFlagsItems.test.ts`, `siteTables.test.ts`, `worldPatchBeacon.test.ts`.
- **Every site map**: `encounterChance` 8 (0 quiet), the original's five-row table, `canSave`, no `camp`, an `exit`, its door
  as the ground floor's first transition, an `orig-travel.yaml` `exempt` row and `chances.maps` entry.
- **The CS-1 lessons' checks (CS-1L, plan 18 and 9.2a; run them in every wave).**
  - **L1** every interactive prop answers: `layouts/sites/site_props.json` gives each interactive prop kind (graves,
    coffins, levers, stones, plates, braziers, barrels, kegs, shelves, crates, doors, stands, altars, cages ...) one
    shared line; `SiteFloor.prop_looks` puts it on the foot of every such prop without its own inspect cell (on one of
    its cells, or a blocked cell beside it). A new interactive kind needs an entry. Test `tests/data/siteProps.test.ts`.
  - **L3** gates are real gates: the solver's S6 (`src/sites/siteGates.ts`) holds every mechanic's flag (a lever's
    `setFlag` / `toggleFlag`, a sequence's `flag`) off and fails when it gates nothing (no cell, chest, boss or way out
    lost) or when one of its gates (cells it opens, a transition or a door's `reachNeeds` on it) is bypassed. Part of
    `npm run sites`; fixtures `tests/sites/siteGates.test.ts`.
  - **L4** every flag-driven prop (lever, plate, patch prop, lamp) has off and on art: `src/sites/statePairs.ts`,
    `npm run sites:pairs [-- --missing] [--only cs01]` prints the table for the wave's art pack brief (L6). Test
    `tests/data/siteStatePairs.test.ts`. A missing pair gets a code-made placeholder (A1: Rotting Row's pressed stones,
    the cracked stone `style: ashen`) and a row in the user's next pack (`$TF_WIP_DIR/archive/job-packs/cs1l/art_needed.md`).
  - **L5** a site with `worldElements` lists `clues` in sites.yaml (`{map, npc | near: <spot or entrance>, from?,
    says}`): one speaks from the band's start, one stands in a town, each speaks on its flags; and a hint stands
    within 6 cells of the first mechanic on the walkthrough route (and, in `siteMechanicsVisible.test.ts`, of every
    lever, plate and drop). Test `tests/data/siteClues.test.ts`.
  - **L8** the fresh-save browser walkthrough: `npm run sites:walk [-- --only cs01,cs03] [--port 5199] [--url URL]
    [--shots DIR]` (`scripts/sites-walk.ts`, `sitesWalkBrowser.ts`; not a vitest test, about a minute a site). It
    starts its own dev server on port 5199 (never 5173) unless `--url` names one, and needs Playwright's Chromium (the
    project's `playwright` if installed, else `PLAYWRIGHT_MODULE`, else the npx cache; `npx playwright install
    chromium` once; `CHROME_PATH` overrides the browser). Per site: the door scenario (a field start at the door with
    no site flag, checked), the party raised and random fights off, then the solver's witness route
    (`src/sites/siteRoute.ts`, `tests/sites/siteRoute.test.ts`) key by key, each step checked: in at the door, every
    lever and plate, the boss fight; save in slot 1, reload the page, load from the title, same cell and flags; the
    route out through a door; back in and EXIT lands on the map's `exit`. One line per site; exit 1 on a failure.
  - **L10** materials by place type: every sites.yaml map names its `place` (crypt, cellar, house, tower, sea_cave,
    den ...), `SiteFloor(place=...)` takes that type's materials and kits (`site_floor.PLACES`), and
    `layouts/sites/site_places.json` lists the floors, walls and props each type may use. Test
    `tests/data/siteMaterials.test.ts`.
- **Art (CS-2).** The CS-2 pack (`~/temp/ff-game/cs2_art_pack/README.md`; the user's 7 ChatGPT sheets and 13 Bedrock
  textures, imported 2026-12-07, CS-L51) is cut by `python3 -I assets-src/gen/cs2_art_cut.py` (`--add-sheets DIR
  LAYOUT` records the sheets with the guide's boxes, each blob to the box it overlaps most and each ON realigned to its
  OFF; `--add-textures DIR SIDECARS` the textures, one file each, swappable; `--add DIR` single renders; `--check`;
  `--selftest`; recipe `gen/user_art/cs2/recipe.yaml`) into `gen/approved/town/cs2_sites` (cells
  `cs2_<piece>_<r>_<c>`): a render of any size is keyed on magenta and brought to native px by the majority colour per
  native pixel (never rejected for its size), 15-bit, binary alpha, its place-type textures as the sheet's `materials`
  (`cs2_barrow_floor` ...); a piece without a render falls back to its code-drawn placeholder (`gen/cs2_placeholder*.py`).
  **CS art (2026-12-08, `~/temp/ff-game/cs_art_fix/README.md`):** the leftover jobs are round-2 sheets
  (`cs2_art_cut.py --add-job PACK RENDER SHEET_ID`: the pack's `layout.json` boxes; `round: 2`, so a piece they redraw
  replaces its earlier box, recorded as `replaces`): `r2_props` (grave goods, birch, `den_pit`), `r2_moonstones`,
  `r2_chute` (the Gloam chute's six floor tiles, `elf/gloam_b1.chute_tiles`, kind `gaolers_chute`) and `r2_icons`
  (the beacon tower 1x2 `cs2_beacon_tower` / `_lit`, door [0, 1] on (200, 153), its sign west and guard stone east of the
  door; the Gloam mouth, the Webwood thicket, the crypt stair `cs2_crypt_stair`). The CS-1 3x4 tower and stair stay
  unused in `cs1_sites`.
- **Matched texture sets (CS-2 fix, the user's ruling 2026-12-07).** One set per place type (brief
  `~/temp/ff-game/cs2_texture_pack/README.md`; each pack's `layout.json`): the user's ChatGPT render is recorded by
  `python3 -I assets-src/gen/cs2_tex_cut.py --add PACK_DIR RENDER` (recipe `gen/user_art/cs2tex/recipe.yaml`, sha256 and
  the layout) and cut by `cs2_tex_cut.py` (`--check`; steps in `cs2_tex_ops.py`: majority colour per native px, the
  ceiling + face block cut together, 15-bit, the set quantised to 32 colours and each texture to 16, despeckle, the
  wrap seam measured and repaired on x over 1.25, the join checks recorded) into `gen/approved/town/cs2_textures`
  (one band per set: materials `cs2t_<place>_<piece>`, the rubble decals as cells `cs2t_<place>_rubble_a_0_0` ...).
  The place type's row in `site_floor.PLACES` takes them and its `edges.rubble` names the decals (E7). First: the
  barrow (`01_barrow`); since CS art (2026-12-08) A1's crypt (`09_crypt`), cellar (`10_cellar`), house (`11_house`:
  boards `_`, earth `-` its ground 2) and tower (`12_tower`: the brazier platform `+`) too, so every Classic place type
  has its own set and decals. Test: `tests/data/siteTextures.test.ts`.
- **Construction rules (CS-2 fix, lessons L13-L20).** `SiteFloor.write_floor` applies `layouts/sites/site_rules.py`:
  every prop kind is `lying` / `floor` / `standing` (`site_props.json` `poses`; a lying prop blocks every cell, nothing
  walks behind a prop on the ground, an unclassified kind stops the build), flag-driven props are drawn whole below
  (`behind_rows: 0`), a multi-cell prop answers from any side, no wall face without a wall top above it; every site
  source sets `face_phase: band_top` and `edge_blend: <its place type's edges>` (`site_places.json`; `tools/site_paint.py`, `site_edges*.py`: faces phased and fitted from each
  run's top; every exact-fit edge made in code from the loaded textures: floor borders, shore, wall foot in water,
  ceiling rims, face ends); a secret door is a seam on the real wall
  (`gen/cs2_art_sheets.SECRET`). `sites:walk` also diffs every flag-driven prop on screen when its flag is set. A display prop under the hero's feet (CS-5's marked cracks) is diffed once he steps off it (CS-L82).
  Test: `tests/data/siteCraft.test.ts`.
- **Construction rules, round 3 (CS-2 fix2, lessons L21-L29).** `SiteFloor.write_floor` also runs
  `layouts/sites/site_walls.py`: every wall over a floor is a wall top over a 2-row face (no 1-row face, no loose wall
  top: thin stacks grow up, else down; `pad_top` adds wall rows over top rooms; a stack that cannot grow stops the
  build). A wall prop belongs to one face (reached only from below its foot); a rubble cell is its floor plus an E7
  decal; an opened secret door is a bare carved passage; no transition without art or a cue (the Gloam's gaolers'
  chute replaced the gallery jump). A sequence's `stepFlags` light each stone as it is stepped (display only); site
  water shimmers (`MapData.water`, written by the compiler, `src/scenes/exploration/water/`); `sites.yaml` `bossLevel`
  must suit the door's walk from Cornelia (`tests/sites/siteDistance.test.ts`). Tests: `tests/data/siteCraft2.test.ts`,
  `tests/scenes/exploration/water.test.ts`; `sites:walk` diffs the game's own flags and counts the steps lit.
- **Boss looks.** A site boss reads above its escorts (user ruling 2026-12-06, CS-L47): at least about 1.15x its
  base's scale and 10 % taller on screen than its tallest escort, not a fixed 1.2x (`siteBossLook.test.ts`).
- **Playtest fix 2026-12-09 (branch `cs-fix-1209`; the plan's "Playtest fix result", CS-L110..CS-L118).**
  - Camera shake: a lever's `shake: <ms>` (1-2000; levers only) jolts the field camera when it acts (`src/rendering/cameraShake.ts`, pure, whole px; `Camera.shake`, the container only). The Deepmine's blasts use it.
  - Story order: the Sand-Keel's funnel is a drop into the Keelmaw's pit (the boss after the hole).
  - Mistwood: once `CS13_BOSS` is set, the ninjas' trail runs east out of the first clearing to the glen. It is a gate plus patches, and the boss flag is an S4 `shortcut` (`siteRoute` skips the boss flag among shortcuts).
  - Gutters and steps: the Undercroft's gutters take their piece from their joins (`undercroft_common.gutter_piece`: T and drain ends). E-W steps are `slipway_steps_e` / `_w` (code-made, `gen/cs3_art_make.steps_ew`).
  - Mire: each warden faces its glare (`warden_w` / `_e`).
  - Edges: `tests/data/siteEdges.test.ts` fails on a site prop whose opaque box is a solid square with three or more straight sides (a baked square of ground). Floor, wall-face and the listed by-design pieces are exempt.
- **Playtest fix 2 2026-12-10 (branches `cs-fix-1210a`, `cs-fix-1210b`; the plan's "Playtest fix 2", CS-L143..CS-L150).**
  - Patch `flow: {from: [x, y], ms}` (`SiteFloor.patch(flow=...)`, copied by `build_hooks.passthrough`, `MapPatch.flow`): when the flag is set, the patch's cells are revealed in order of their BFS distance from `from` over all patches of that flag and source, each fading in over `FLOW_EDGE_MS` (`src/rendering/patchFlow.ts`, pure; `BakedMapRenderer`). It is renderer-only and never saved: a map loaded with the flag already set shows the patch whole. Mist nodes on the cells part as the water reaches them (`MistDrift`). The Undercroft's fonts use 2.4 s. Test `tests/rendering/patchFlow.test.ts`.
  - Patch `bake_with: [patch ids]` (compile only, `build_hooks.bake_patches`): the named sibling patches are painted into this patch's raster, so two adjoining patches of one flag meet without a shore line. Example: the Millrace barge hull's solid patch inside the drained bed.
  - Flooded props (rule 32, `site_rules.solid_states`): a chest or NPC on a flooding patch gets `hideIf` and one on a draining patch gets `showIf`. The compiler judges a `showIf` NPC that a drain patch lays bare in that flag state (`map_graph.shown_by_patch`). Test `tests/data/siteFix1210.test.ts`.
  - The Millrace B2 locks are both found HIGH. The Millrace's east-west steps are side-view art (`fix1210-millrace-steps`), and Melmond's hatches have rims of the ruins' rose stone (`fix1210-melmond-hatch`). The Undercroft's T and drains are built from its straights (`gen/cs3_art_gutters.py`), and the drains lie under the mist banks.
  - Previews `cs_10_flow` and `cs_28_flooded`.
  - Deepmine door: the mine mouth stands in a rock spur of the Duergar range (`earth/world_sites_cs.py` `SPUR`, `stamp`: the forest tongue there turned to rock), walked up to over a grass apron from the south as the Millrace's is; the icon cells stand on `m`.
  - Depth layers (a map option): a source's `depth: {rects, layers: [{image, factor}]}` (cells inclusive; images `assets/sprites/depth/<name>.png`, far to near, 0 < factor < 1) makes the void cells inside its rects clear in the compiled chunks (`tools/depth_bake.py`: the keyed void, a ragged rock lip and a cliff face under each north rim, cleared to alpha 0 at write) and is passed through as `art.depth`. The field draws the layers tiled under the below chunks, each moving with `factor` of the camera's travel in whole art px (`src/rendering/DepthLayers.ts`, pure maths `depthMath.ts`; types `src/types/depth.ts`, validator `schemaValidationDepth.ts`). Props on such a void need `on_void` (`build_map` refuses them elsewhere). First use: the Deepmine B2's Gap. The layers are composed by `gen/depth_art.py` (`--check`) from the user's renders in `gen/user_art/depth/`. Tests: `tests/rendering/depthLayers.test.ts`, `tests/data/deepmineDepth.test.ts`.
- **Playtest fix 3 2026-12-10 (branch `cs-fix-1210c`; the plan's "Playtest fix 3", CS-L151, CS-L152).**
  - Patch-bound NPCs (CS-L151): the `showIf` / `hideIf` refresh is `src/scenes/exploration/FieldNpcPresence.ts` (out of ExplorationScene). A chest or NPC on a lever-driven patch of its own flag (`src/rendering/patchCellFade.ts`: `leverFlags`, `patchFadeAt`, `fadeProgress`) changes when the lever acts, under its dialog too, and its sprite fades with the patch at its cell (`PATCH_FADE_MS`, or a `flow` front plus `FLOW_EDGE_MS`). Its talk and collision change at once, as the patch's terrain does. Every other presence change still waits for the dialog to close. Test `tests/scenes/exploration/npcPatchFade.test.ts`; preview `cs_28_gauge`.
  - The Deepmine B4 Rift (CS-L152): the Heart lies across a chasm over depth layers. The old Heart line, an open trestle of B2's pieces, crosses it on foot (`deepmine_common.footbridge`: its void cells carry `walk_cells`). The Deep Delver waits on its landing. Test `tests/data/deepmineRift.test.ts`; previews `cs_09_rift`, `cs_09_boss`.
  - Open trestles: `deepmine_common.line(..., open_trestle=True)` lays the deckless `cs3_trestle_open_{ns,ew,curve_*}` pieces (the rail pieces with oak stringers in their gaps, `gen/cs3_art_make.trestles`) on the rail-only cells over a depth void. B2 is 70x46; its Gap winds through six bends round rock fins; chests, gates and solver results unchanged. Previews `cs0_rails` (one step down boards the cart), `cs_09_gap`.
- **Playtest fix 4 2026-12-11 (batch `int-r4`; the plan's "Playtest fix 4": `cs-r4-small` CS-L170..CS-L175, `cs-r4-mech` CS-L180..CS-L184, `cs-r4-boss` CS-L160..CS-L166, `ice-cavern` CS-L190..CS-L199).**
  - Refusals (CS-L172, rule 38): a site source's `refusals: [{rects, text, unlessFlag?}]` (`layouts/sites/site_refusals.refuse`, copied by `build_hooks.passthrough`, validated in `schemaValidationRails.ts`, type `MapRefusal`) says `text` once per press when the hero walks into a blocked cell of `rects` (until `unlessFlag` is held). The pure lookup is `src/systems/fieldRefusals.ts`; `PlayerController.moveGuard(to, blocked)` passes a blocked step to `FieldGateRefusal.blocked`, which shares the gate refusal's once-per-press key. The cells block by their own terrain; the refusal is text only. First use: the Undercroft's plague mist banks. Test `tests/scenes/blockedRefusal.test.ts`.
  - The basilisk wardens' gaze (CS-L171): a profile warden (`mire_common.lane(faces=...)`) gets a root patch on its gaze flag with `cs3_warden_<e|w>_gaze` (the open warden's top cell with a glare fan from the eye's front pixel), and the lane's first cell is `cs3_gaze_fan_<e|w>`; both are made in code from the warden art (`gen/cs3_art_make.gaze_fans`). The Sunken Temple's hall has two profile wardens at its ends. Preview `cs_11_hall`.
  - The Mire's temple stair (CS-L170) is entered on its steps from the south.
  - The Frost Shrine's world door (CS-L173) is on the Frost Shore's east lobe, beyond the pinned meltwater stream `R-frost` (`world_specs/fire.py`; a cold hint makes its snowfield). It stays canoe country (band B5): the dock's walk ends at the stream.
  - The Frost Shrine B2 cross field (CS-L174) takes five slides. `tests/sites/cs15_frost.test.ts` pins the fewest slides of both B2 fields (`fewestSlides`, over `fieldRulesIce.slideFrom`).
  - The Shadow Glen's homes (CS-L175): once `CS13_BOSS` is set the four houses open. Each house is a gate (`requiredFlag`, its shut line) plus a transition on its door cell, and a patch pair draws it open (`glen_house_<a|b>_open`). The rooms are one quiet map, `fir-shadow-glen-homes` (`fire/shadow_glen_homes.py`, place type `glen_home`), with four rooms, the villagers and one chest. Preview `cs_13_homes`.
  - Wind in motion (CS-L180): every blowing gust cell draws animated wind (`src/scenes/exploration/wind/`: `windMotion.ts` pure, 16 frames x 45 ms, streaks racing downwind with 2-px heads and dithered tails, spray motes; `WindStreaks.ts` one node per cell over the characters, shared `GraphicsContext`s, shown while the gust blows on the live flags; owned by `FieldAmbient`). The Stormspire's static streak decals and their patches are gone. Test `tests/scenes/exploration/wind.test.ts`; preview `cs0_gust`.
  - The Eyrie's rotten bridge (CS-L181): the only way on over the chasm of B1 is a 2-cell bridge whose first cell is a `once` crack; the fall lands in B2's roost, whose only way out is the root ladder in Old Talon's den (past the boss). `cs_ord_common.crack_once`. Test `tests/sites/cs17_eyrie.test.ts`; preview `cs0_crack`.
  - The Hermit's trial (CS-L182): Oddo's hatch (a `once` lever) opens a trapdoor to `ord-hermit-cellar` (place `cellar`): five carved stones (M3 sequence `cs18_trial`, `stepFlags`) walked in his journal's order unseal a box (a chest with `showIf: CS18_TRIAL`); the journal hints at the ORDEAL sites. Quiet, no boss. The site solver now honours a chest's `showIf` / `hideIf` (`siteGraph.mark`). Test `tests/sites/cs18_hermit.test.ts`; preview `cs_18_cellar`.
  - The Lost Oasis in the dark (CS-L183): every floor under the sand is `dark: {all: true}`; B2 and the vault stair have sun shutters (levers, `oasis_ruin.shutter`) that widen the light radius 2 -> 5, listed as S4 `shortcuts`. Preview `cs_20_tomb_dark`.
  - Whiteout transitions (CS-L184): a transition's `effect: whiteout` (beside `door` and the fade) blows snow up the screen to white, swaps the map under it and plays the frames back at the new place (`src/scenes/exploration/whiteout/`: `whiteoutMotion.ts` pure, 40 frames x 16 ms, 220 flakes, 15-bit; `WhiteoutOverlay.ts`; played by `FieldTransition` through its host, falling back to the fade). Hrimfell's drifts use it. Test `tests/scenes/exploration/whiteout.test.ts`; preview `cs_26_whiteout`.
- **Wave results.** CS-1 (A1, sites 1-4): 11 maps, 24 chests; land 33,017; see the plan's implementation log.
  CS-1L: the lessons' checks above, run on A1; the fixes they forced are the plan's "CS-1L result". CS-2 (ELF, sites
  5-8): 10 maps, 29 chests, 3 world doors and 1 town door, bosses 133-136; land unchanged; the plan's "CS-2 result".
  CS-3 (EARTH, sites 9, 10, 11, 28): 11 maps, 36 chests, 3 world doors (two boarded until CANAL_OPEN, their icons a
  patch pair) and 2 town doors, bosses 137-140; land unchanged; the plan's "CS-3 result".
  CS-4 (FIRE, sites 12-15): 9 maps, 34 chests, 4 world doors (all canoe country, band B5), bosses 141-144; land
  unchanged; the plan's "CS-4 result".
  CS-5 (ORDEAL, sites 16-18): 7 maps, 19 chests, 3 airship-only world doors (the Stormspire's new sea stack, the
  Eyrie, the hermit's hut, CS-L73), bosses 145-146 (cs18 none); place types `storm`, `eyrie`, `hut`; the plan's
  "CS-5 result".
  CS-6 (WATER, sites 19-21, 26): 17 maps, 45 chests, 3 world doors (airship country, band B6) and Onrac's diving-bell
  plank (needs the Oxyale), bosses 147-150 (`tests/helpers/siteBossNums.ts`);
  layouts `water/galleon_*.py`, `oasis*.py`, `lagoon*.py`, `hrimfell_*.py`, Onrac's `town_onrac_cs.py`, the world doors
  `water/world_sites_cs.py`; art `gen/cs6_art_cut.py`, `cs2_tex_cut.py --pack cs6`; the plan's "CS-6 result".
  int-cs56 merged CS-5 and CS-6: 23 sites, 22 site bosses (bestiary total 150), 135 hi-res sheets on 80 atlas pages
  (`MAX_EXTRA_PAGES` 68); the plan's "int-cs56 result".
  CS-7 (WIND, sites 22-25, 27): 20 maps, 62 chests, 7 world doors (Cairnmoor's four barrow mouths, B6; the Windworks'
  and Castle Nocturne's new land with airship landings; the Tusk Barrens on foot from Lufenia) and Lufenia's vault stair,
  bosses 151-155 (bestiary 155, 140 hi-res sheets, `MAX_EXTRA_PAGES` 73, CS-L131); layouts `wind/cairnmoor_*.py`,
  `windworks_*.py`, `star_vaults.py`, `nocturne_*.py`, `tusk_*.py` (+ `cs_wnd_common.py`), the world doors
  `wind/world_sites_cs.py`, `lufenia_vaults.py`, `town_gaia_cs.py`; art `gen/cs7_art_cut.py`, `cs2_tex_cut.py --pack
  cs7`, the mammoth field sheet; the plan's "CS-7 result".
  int-cs7 merged the playtest fixes (cs-fix-1209) and CS-7: all 28 sites, 27 site bosses (bestiary total 155), 140
  hi-res sheets on 85 atlas pages (`MAX_EXTRA_PAGES` 73), 43 world-map site icons; the plan's "int-cs7 result".
- Previews (`?mute=1&scenario=...`): `cs0_gold`, `cs0_lever`, `cs0_stones`, `cs0_maze`; `cs_01_crypt`, `cs_01_boss`,
  `cs_02_row`, `cs_02_boss`, `cs_03_cove`, `cs_03_beacon`, `cs_03_causeway`, `cs_03_boss`, `cs_04_hollow`, `cs_04_boss`;
  CS-2: `cs0_dark`, `cs0_moonstones`, `cs_05_barrow`, `cs_05_boss`, `cs_06_moonwell`, `cs_06_boss`, `cs_07_webwood`,
  `cs_07_web`, `cs_07_boss`, `cs_08_gloam`, `cs_08_rim`, `cs_08_chute`, `cs_08_boss` and the battles `cs_05_fight` .. `cs_08_fight`;
  CS-3: `cs0_rails`, `cs0_water`, `cs_09_deepmine`, `cs_09_points`, `cs_09_gap`, `cs_09_boss`, `cs_10_undercroft`, `cs_10_boss`,
  `cs_11_mire`, `cs_11_lane`, `cs_11_boss`, `cs_28_millrace`, `cs_28_boss` and the battles `cs_09_fight`,
  `cs_10_fight`, `cs_11_fight`, `cs_28_fight`; CS-4: `cs0_ice`, `cs0_sluice`, `cs_12_sandkeel`, `cs_12_boss`,
  `cs_13_mistwood`, `cs_13_lost`, `cs_13_glen`, `cs_13_boss`, `cs_14_ember`, `cs_14_boss`, `cs_15_frost`, `cs_15_boss`
  and the battles `cs_12_fight` .. `cs_15_fight`; CS-5: `cs0_gust`, `cs0_crack`, `cs_16_stormspire`, `cs_16_boss`,
  `cs_17_eyrie`, `cs_17_boss`, `cs_18_hermit` and the battles `cs_16_fight`, `cs_17_fight`; CS-6: `cs0_tide`,
  `cs0_flame`, `cs_19_galleon`, `cs_19_boss`, `cs_20_oasis`, `cs_20_boss`, `cs_21_lagoon`, `cs_21_boss`,
  `cs_26_hrimfell`, `cs_26_boss` and the battles `cs_19_fight`, `cs_20_fight`, `cs_21_fight`, `cs_26_fight`; CS-7:
  `cs0_herd`, `cs_22_cairnmoor`, `cs_23_windworks`, `cs_24_vaults`, `cs_25_nocturne`, `cs_27_barrens`, `cs_22_boss` ..
  `cs_27_boss` and the battles `cs_22_fight` .. `cs_27_fight`.
