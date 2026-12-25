# World landmark art, ambient effects, NPC field sheets

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

Part of "The world (pass NW)" (`world.md`).

- **Landmark art** below gives pass W's cells for the icons; on the NW world each icon is placed by its door offset.
- **Landmark art (OWA, user ruling 2026-12-06).** Every icon of the three landmark sheets is now the user's own ChatGPT render: seven sheets from the packs in `~/temp/ff-game/ow_packs/` (tile grid and door tiles marked in each reference), tracked in `gen/user_art/landmarks/<pack>.png` and decoded on their exact pixel grid by `gen/landmark_user.py` over the shared `gen/user_grid.py` (piece count, uniform blocks, footprint fit, an integer shrink if drawn too big; the props of TDU use the same decoder), into the same cells and footprints (`landmark_cut.py` builds them, `--check` and the gen selftest re-import byte for byte). Doors, `walk_cells`, the boats' waterlines (134 / 62 / 84) are unchanged; the volcano smoke moved to the new crater, art px (28, 18) (`fire/fire_tables.py` `SMOKE_AT`). The Bedrock sheets are `_retired/landmarks_lm*_v1/`; what follows describes them and their placement.
- **Landmark art (LM-INT, LM4-INT, LM5-INT).** Every `kit.py` LANDMARKS entry has approved Bedrock art, from three
  sheets (`kit.LANDMARK_SHEETS`): `gen/approved/overworld/landmarks_lm.{png,json}` (passes LM / LM2),
  `landmarks_lm4.*` (pass LM4) and `landmarks_lm5.*` (pass LM5: the Western Keep and the Citadel of Trials); cells
  `<name>_icon_<r>_<c>`, 48 px; per landmark the render's cache key, model, seed, pass and the cut and pixelize
  settings. All are re-cut offline from the render cache by `python3 -I assets-src/gen/landmark_cut.py`
  (`SPEC` / `SPEC4` / `SPEC5`; `--check`: every committed sheet rebuilds; `landmark_pix.py` holds the cutter, with LM4-INT's
  `sea_y` (the painted sea round a town's walls) and `drop` (fractional rects cut away, Pravoka's pier), and WL's
  `oval` / `oval_top` (the ground outside an ellipse round a walled town, below a row, is cut away: Melmond's and
  Crescent's renders run their ground off the frame, which left the icons flat-cut; `tests/data/wlArtFixes.test.ts`
  fails on a straight edge over a quarter of a town icon's height)). The renders
  of live art are tracked (`assets-src/gen/cache/<key>.png`); superseded and never-picked renders are parked in
  `$TF_WIP_DIR/archive/render-cache-unused/`.
  `kit.load_kit` puts their cells over the code-drawn placeholders in **every** kit; the placeholders remain only as
  the fallback while a sheet is missing. LM-INT added the 1x1 `tuft` (Gaia's fold; the `tuft` part stays the
  compiler's grass speckle). LM4-INT added the town icons `town_melmond` 4x3 (x 38-41, y 111-113), `town_onrac` 5x3
  (26-30, 36-38), `town_pravoka` 3x3 (130-132, 98-100; user ruling 2026-11-19, WORLD 2.5), `town_elfheim` 3x3,
  `town_crescent` 3x3, `town_gaia` 3x2 (150-152, 12-13) and `lufenia` 4x2 (150-153, 44-45; it replaced the two
  domes), the boats `brig` 4x3 (Pravoka (34, 35)), `fishing_boat` 3x2 and `submarine` 4x2 (Onrac (14, 37), (39, 26)),
  and `bell_tower` (Onrac), `lighthouse` (the world (138, 98) and Pravoka (41, 10)), `mirage_tower`,
  `standing_stones` (the Circle's islet) and `hermit_hut`. A town icon covers its whole ICON box with
  `collide: alpha` and its door as a `walk_cells` cell; where the art's cell beside a door is near-empty sky, a
  `tree_clump` part stands in it (Elfheim's top corners, Melmond's top-right) so the door keeps one way in (OW-2).
  WL dropped the two windmill decos beside Gaia's icon (it draws its own windmill); a `tree_clump` deco
  `gaia_door_west` (149, 13) blocks the door's west side.
  QW (playtest 2026-11-22): Melmond's door is the icon's east cell [3, 1] while its art's wall gate faces south, so
  `earth/world_earth_nw.roads` lays worn dirt tracks (ELF's router `elf/world_nw_road.route`, round the objects;
  `ROAD_CHAINS`): from the east gate (82, 158) south to (82, 161), west under the south wall to the giant's east mouth
  (68, 158), and south-west to the Cavern's mouth (70, 176); a `signpost` deco at (81, 160) points east to the gate
  (inspect: "MELMOND. The way in is the east gate, by the harbour."). The tracks are EARTH's own road network
  (`road_islands`: the gate cell); the door keeps its single way in.
  The generic `town_icon` is no longer placed anywhere, and `buried_hull` is only FIRE's airship hull. Recolours
  kept: tent `dune` (the caravan camp), windmill `stone` (Melmond), cave_mouth
  `snow` (the Ice Cavern); LM4-INT dropped tower `bright` / `stone`, buried_hull `slate`, shrine `pale_stone`, the
  hermit's tent `dune` and Elfheim's `elf` roofs (each item has its own art now). The approved icons leave their top
  rows mostly sky, so tall landmarks use `collide: alpha` (the overworld's `art_coverage` check fails on a blocked
  cell with under 25 % art).
- **Ambient effects (LM-INT).** A map source's `ambient: [{kind: smoke, x, y, ox, oy}]` (cell, art px 0-47 inside it;
  `build_hooks.ambient` checks and copies it, `schemaValidationAmbient.ts` validates it) is drawn by
  `src/scenes/exploration/FieldAmbient.ts` over the map and the characters: `smoke` is the steam billows of the
  Field engine notes ("Ambient smoke"). X  `ambient`).
- **LM5-INT.** A third sheet `landmarks_lm5.*` (SPEC5, pass LM5): `western_keep` 2x3 at (59, 122) (door (60, 124),
  the stair foot at the bottom right; anchor `elf_keep` (60, 125); its top two rows on the crag's rock `m` (KEEP, playtest 2026-12-03: the slate watchtower beside it is gone), the
  moat at x 61) and `citadel` 3x3 at (74, 25) (door (75, 27) bottom centre; anchor `ord_citadel` (75, 28); the broken
  pillars at (73, 26) and (77, 26); its top row on the crag, rows 26-27 grass), both `collide: alpha`; the shared
  `castle_icon` is no longer placed on the world map. The keep is re-cut on a solid rock plinth: `landmark_pix`'s
  `solid_y` (below that row the figure is closed and its holes filled, then cut to the `oval` again), with a wide flat
  oval under the stair foot and `apron` 0.3. The NPC field sheets `approved/fairy/field.*` and
  `approved/mermaid/field.*` are LM5 Bedrock control-structure renders re-cut offline by
  `python3 -I assets-src/gen/npc_field_cut.py` (`--check`; LM5's sheetcut, then the post steps: the fairy pixelized
  at 2/3 scale, about 62 of a hero's 90 px, the down row's step_right = its step_left mirrored; the mermaid's back row
  remapped onto the front rows' teal ramp by nearest value); both walk with the default puppet boxes (no
  `gen/anim/<id>.yaml`: that directory is the hero classes', and the kneel tools read every file in it). The gen
  selftests check a `backend: bedrock` (or vehicle) approved json against the BR ledger
  instead of re-planning a Gemini request. Field previews: `?mute=1&scenario=w_lm5_keep | w_lm5_citadel | w_lm5_fairy
  | w_lm5_mermaids`.
- No placeholder NPCs left: the fairy (`sprite: fairy`, Gaia's spring) and the sea-shrine mermaids (`sprite:
  mermaid`, all four on `sea-shrine-b1`, the elder included) have their own sheets, untinted.
- **The Western Keep's bats (2026-12-03).** The keep is the original's ruin: no residents but the false king / Astos and four
  wandering bats (`elf/keep.py` `bat()`, two per floor). Their sheet `bat` is the user's ChatGPT render (pack
  `~/temp/ff-game/playtest/art/packs/bat/`), imported by `gen/field_user.py` with `band: bat` (20-32 px) and the
  recipe key `hover: true`: each frame keeps its drawn height in its cell (a flier, never on row 93; it needs an on-grid
  render at s = 1.0), with `walk: hop` (it flaps through its three frames). 1x Look: `characters.bat_cell`. Test:
  `tests/data/keepBats.test.ts`.
- **NPC sheets of 2026-12-04.** The user's ChatGPT field sheets `luf_scholar`, `luf_youth` (the apprentice) and
  `luf_matron` (packs `~/temp/ff-game/playtest/art/packs/luf_*`) share Lufenia's people out with `luf_citizen_m` / `_f` and
  `luf_senator` (no sheet on more than 3 of a town's people, the PT-5 rule), and `queen` is Queen Jane. Test:
  `tests/data/npcSheets202612.test.ts`. The 1x legacy atlas `characters.png` is laid out near square like the 2x one.
- **NPC sheets redrawn (NPU, user ruling 2026-12-07).** The 26 Bedrock NPC field sheets below (the AR-N / AR-N2 / CD Lufenians, sages, robots, Dr. Unne and dragon-kin, the DW dwarves, LM5's fairy and mermaid, Bahamut) are now the user's ChatGPT walk sheets, two per 336 x 288 render (packs `~/temp/ff-game/npc_packs/`), each half cut to `gen/user_art/<id>/field_2026-12-07.png` and imported by `gen/field_user.py` (recipes in `field_user.yaml`; new bands `dwarf` 64-74, `small` 58-68, `tall` 86-95). Their Bedrock side rows faced right, so those NPCs walked backwards sideways; the new ones face left. The Bedrock sheets are archived as `approved/_retired/<id>_v1/` and `npc_field_cut.py` (`--check`) rebuilds them there; the notes below describe those Bedrock picks. Tests: `tests/data/ptNpcArt.test.ts` (the live sheets), the AR / DW / LM5 tests (the archives).
- **AR NPC sheets (AR-N, AR-N2; user rulings 2026-11-21).** 11 more field sheets from AR Stability
  control-structure renders (purpose `ar_npc`), re-cut offline by `npc_field_cut.py` (`--check` rebuilds all 13 with
  the fairy and the mermaid; `--only id[,id]`; `--raw DIR` writes each sheet before and after its edits): Lufenia's
  `luf_citizen_m`, `luf_citizen_f` (A's down / up rows, B's side row, one palette) and `luf_senator` (the elder, the
  archivist, the orrery tender), the lair's `dragon_guard` / `dragon_elder` / `dragon_youth` (two each), the Circle's
  `sage_star` (`sage_east`), `sage_earth` (`sage_moss`), `sage_flame` (`sage_ash`), `dr_unne` (`ert_unne`, Melmond)
  and `robot_sentry` (two flavour-only NPCs on `sky-castle-1f` / `-2f`), all untinted, each with a 1x `Look` in
  `characters.py`. **`sage_star`'s side row turns the head but does not walk: never give it `wander`** unless the
  side row is regenerated (`tests/data/arNpcArt.test.ts` checks it). The AR entries live in `gen/npc_field_ar.py`
  (`AR_SPEC`, merged into SPEC) in the `cells` format of `gen/npc_field_edit.py`: per-cell picks with a mirror flag,
  per-row pre-quantize hue shifts, per-render `cut` (`tol` flood tolerance, `holes`: enclosed background areas of
  >= 400 render px cut away), and post edit steps `erase` (rects, re-outlined), `ramp` (recolour the colours that
  pass a hue / sat / value predicate onto a target ramp of the sheet's own colours, `nearest` or `rank`), `fill`
  (see-through holes) and `patch` (15-bit pixels); each step's colour map is logged in the sheet's json `edits`.
  **AR-N3 (user ruling 2026-11-22):** the ancient robot `robot_ancient` is AR-N2's candidate C2: A's down row and
  back strip (green shifted to verdigris) with a true-profile walking side strip (`robot_ancient3_v1_d65_3`, flood tol
  34, holes 40; its orange accents shifted to rusty bronze, hue 32 -> 24, val x0.62); an entry's own `approved` date
  overrides `APPROVED_AR`. Two flavour-only robots (a line each, no action, flag or `wander`): `wnd_ancient_archive`
  on `sky-castle-3f` (30, 19) and `wnd_ancient_stoker` on `sky-castle-4f` (31, 13), both off the required path; the
  sentries stay on 1F / 2F. The lair's dragon-kin lines fit their dragon-kin sprites (no "man's shape"). Previews: `?mute=1&scenario=w_ar_sky3 | w_ar_sky4 | w_ar_ember`.
- **Dwarf NPC sheets (pass DW, user feedback 2026-11-22: "dwarf NPCs needed for dwarf cave").** Eight sheets from
  AR Stability control-structure renders (purpose `ar_dwarf`, 33 of 40 used), in `gen/npc_field_dw.py` (`DW_SPEC`,
  merged into SPEC; the `cells` format): `dwarf_miner` (bronze helmet, teal), `dwarf_smith` (Smyth: bald, apron),
  `dwarf_elder` (white beard, blue robe), `dwarf_guard` (bronze helm, blue), `dwarf_woman` (copper plaits, green
  dress), `dwarf_child` (the woman's cells at 0.75 scale), `dwarf_trader` (green cap, backpack) and `dwarf_nerrick`
  (the canal foreman: wide hat, leather vest). Their guides are approved field sheets squashed to a dwarf's build
  (height x0.76, width x1.12) with a drawn beard hint, so the adults stand 65-73 px (about 3/4 of the hero's 86-90),
  the child 53-55. A cut option `scale` per render (`npc_field_edit`) cuts a 3x1 strip or a large front at the 3x3
  render's height. The flaws are fixed by recorded `ramp` / `erase` steps (helmets and hats matched across facings,
  the back strips' green moved onto the front's colours). Placed untinted (the ruddy `DWARF` tint is gone): all 14
  NPCs of `dwarf-hall` (Nerrick, Smyth, the elder and the scribe, two guards, four miners, the cook, the child, the
  Melmond hint and the store keeper as traders), `melmond_dwarf_trader` (Melmond) and `elfheim_dwarf_peddler`
  (Elfheim). Only the miner and the child `wander`; the smith's and the elder's side / back steps repeat their stand,
  so do not give those `wander`. Test: `tests/data/dwNpcArt.test.ts`. Previews: `?mute=1&scenario=w_dw_hall |
  w_dw_rooms | w_dw_forge`.
