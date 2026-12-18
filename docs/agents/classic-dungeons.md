# Classic dungeons on the site path

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### Classic dungeons on the site path (playtest fix 4, `docs/CLASSIC_SITES_PLAN.md` "Playtest fix 4", its `ice-cavern` subsection)

The main-quest dungeons are being rebuilt one by one to the Classic sites' construction rules (audit
`~/temp/ff-game/classic_pass/audit.md`). The Ice Cavern is the pilot (CS-L190..CS-L199).
- **Classic playtest rules (2026-12-12, CS-L330..CS-L332, rules 44, 45, 47).** No NPC past a main-quest dungeon's
  entryway: every non-chest NPC on those maps is a boss, a robot, a mermaid, a creature (the keep's bats), a
  `sprite: none` thing, a mechanism statue, a story actor or a person in the entry room
  (`tests/data/dungeonNpcs.test.ts`, its `ALLOW` list and `ENTRY_ROOMS`; a new NPC needs a row); Cardia Deep's warrens
  hold nobody. No boss's post-fight scene or line names the next place to go (the town clues do). The canoe floats
  only on the world map (`fieldRulesVehicles.canoeAllowedOn`; a fixture standing in for the world says `canoe: true`,
  test-dock; `tests/systems/canoeWorldOnly.test.ts`). Previews `?mute=1&scenario=cfb_ice_shelf | cfb_marsh_canoe`.
- **`layouts/classic/classic_floor.py` `ClassicFloor(SiteFloor)`.** It applies the site rules (a wall top over a 2-row
  face, posed and answering props, edges in code) but never pads: `write_classic` refuses a top deficit, so the script
  keeps its top floor on row 3 or lower and grows down or right. It requires the map's own `chance` (0-255, FF1's from
  `ff1-travel.yaml`) and table; `SiteFloor.write_floor(chance=)` defaults to the site rule (8 with a table, else 0).
  Helpers: `prop` (the pack's `<pack>_<piece>` cells), `holes` (drawn walkable one-way drops plus their transitions,
  `cue` a look on each), `pad` (a teleport pad, `effect: warp`), `stairs_down` / `stairs_up` (a pack's 2x2 stair cut
  into the floor or a 2-row face), `keep` (cells the wall growth leaves walkable).
- **Pins.** Before converting a map, run `python3 -I assets-src/tools/layouts/classic/classic_pins.py <map>`. It writes
  `tests/fixtures/classicPins/<map>.json` from the merge base. `tests/data/classicPins.test.ts` fails on a pin (size,
  entrance, NPC or chest, patch, gate, scripted encounter, room, exit) that moved without a `moved` entry and its
  reason. It also fails on a stale quest.yaml `nonLoadBearing at:`, a debug scenario that starts on a blocked cell, a
  bad cutscene warp, and a dungeon map that is neither converted nor pending.
- **Tests.** Move the converted map from `CLASSIC_PENDING` to `CLASSIC_MAPS` (`tests/helpers/sitesRepo.ts`; with its
  place type). The site construction tests (`siteCraft`, `siteCraft2`, `siteProps`, `siteMaterials`, `siteEdges`)
  then cover it through `BUILT_MAP_IDS`.
- **Ice Cavern art.** Texture set `cs2_tex_cut.py --pack ice` -> `gen/approved/town/ice_textures` (place type
  `ice_cave`). Props `gen/ice_art_cut.py` (`--add PACK`, the pack parked in `$TF_WIP_DIR/archive/job-packs/r4/ice-cavern/pack`; `--check`, `--selftest`) ->
  `gen/approved/town/ice_props` (cells `ice_<piece>_<r>_<c>`; a `-fix<n>` job replaces the pieces it redraws). NPC
  sheets `ice_cutter_hesk` (since CS-L335 Hesk lives on Crescent's quay, `crescent` `ice_cutter`), `ice_cutter_brannoc` (`field_user.py`). Test:
  `tests/data/siteTexturesIce.test.ts`.
- **Ice Cavern layout.** B2's thin ice drops into two sealed pockets on B3, each with a stair back up to B2's arrival.
  The ice shelf is struck by talking to it (`fir_d2_shelf`, a `sprite: none` target on a shelf cell; CS-L330: Hesk is
  gone, Brannoc in B1's arrival room says where to strike).
  The levistone's plinth swaps to its empty art on `EVIL_EYE_DEFEATED` (patch `fir_d2_plinth`).
  Previews: `?mute=1&scenario=ic_door | ic_b1_hall | ic_b2_shelf | ic_b2_arrival | ic_b3_vault | ic_b3_pocket`.
- **Classic pass T0 (the shared machinery, CS-L200..CS-L219; plan "Classic pass T0").** Tranche briefs A-E and the
  pack status were scratch notes (`classic_pass/tranche_<X>.md`, `packs.md`); the packs: `$TF_WIP_DIR/archive/job-packs/classic_pass/`.
  - **Pins for every dungeon.** Every `CLASSIC_PENDING` map has its fixture already (taken at mainline 1840c95c), and
    `classicPins.test.ts` holds pending maps to it too, so a cell moves only with a `moved` entry and reason.
  - **`extra` moves with padding.** `sites/site_shift.py` `shift_extra(extra, k)` moves every place a source carries
    (XY records, rects, cell lists, rows) when `site_walls.pad_top` pads a site floor; an unknown key raises.
    `thicken(..., ways, keep)`: a `ClassicFloor` grows walls only up or down and never over its `keep()` cells, a
    room door or a place of `extra`. `write_classic` refuses a room door off its room's border.
  - **Split registries, loaded together.** `props_ar_maps.DRESS` is merged from `layouts/props_ar_dress/<dungeon>.py`
    (a map dressed twice raises). `site_places.json` / `site_props.json` take fragments `site_places.d/*.json` /
    `site_props.d/*.json` (`sites/site_registry.py`; TS `tests/helpers/siteRegistry.ts`; a key given twice raises),
    and `site_places_<pack>.py`'s `PLACES_*` / `HOUSE_PLACES_*` are collected by `site_registry.materials()`. The
    texture packs of `cs2_tex_cut.py` are `assets-src/gen/tex_packs/<pack>.json` (`--pack <id>`).
  - **Classic texture sets.** 12 packs `cl_*` (14 place types: `fiend_ruin`, `fiend_past`, `marsh_bog`, `keep_ruin`,
    `cave_dwelling`, `earth_cave`, `earth_deep`, `volcano`, `citadel`, `dragon_warren`, `waterfall_cave`,
    `sea_shrine`, `mirage`, `sky_tech`) -> `gen/approved/town/cl_<pack>_textures`, materials `clt_<place>_<piece>`;
    place types `site_places.d/classic.json`, kits `site_places_classic.py` (`~` the set's fifth piece: water, Gurgu's
    lava, the Mirage shaft, the Sky Castle's sky). Test `tests/data/siteTexturesClassic.test.ts`.
  - **Teleport pads.** A transition `effect: warp` plays a pillar of light out and in (`src/scenes/exploration/warp/`:
    pure `warpMotion.ts`, `WarpOverlay.ts`; `FieldTransition`'s host `warp`); `ClassicFloor.pad()` /
    `sites/site_holes.warp_pad` draws the pad, its warp transition and an idle cyan glow. Test
    `tests/scenes/exploration/warp.test.ts`.
  - **Lava in motion.** A source's `lava: {ground: <legend name>}` makes the compiler write `MapData.lava` (the water's
    shape, `site_paint.lava_field`, patch-aware); the field draws it with `WaterShimmer` under `LAVA_MOTION`
    (`src/scenes/exploration/lava/lavaMotion.ts`: veins creeping east, bubbles swelling and bursting). Gurgu B1-B5
    carry it (`gurgu_common`). Test `tests/scenes/exploration/lava.test.ts`.
  - **Drawn drops.** `sites/site_holes.drop_holes` (any floor; `ClassicFloor.holes`): a walkable hole prop per cell,
    its transition, and with `cue` a look on each (rule 21; the Ice Cavern's thin ice now says it will give way).
  - **Main-boss approach (the S7 equivalent).** `src/sites/mainBoss.ts` `MAIN_BOSSES`: on its own map, from its
    near-side entrances, a boss is `bypassed` when nothing behind it is lost while it stands, `wide` when it is met
    from more than one cell. `tests/sites/mainBoss.test.ts` pins today's findings in
    `tests/fixtures/mainBossFindings.json` (a list that only shrinks; a converted map takes no new row).
  - **Construction tests on every converted map.** `siteOpenings`, `siteGraves` and `siteMechanicsVisible` now run on
    `BUILT_MAP_IDS` too (a pack's `<pack>_stair_*` counts as a stair).
- **Classic pass tranche A (the Western Keep, Marsh Cave, Matoya's cave; CS-L220..CS-L239; plan "Classic pass
  tranche A").** All six maps are `ClassicFloor`s in `CLASSIC_MAPS`: `elf/keep.py` (+ `keep_2f.py`, `keep_common.py`; place `keep_ruin`), `elf/marsh_b1.py`
  .. `marsh_b3.py` over `elf/marsh_common.Floor` (`marsh_bog`; the set's water, peat banks, `coffin()` a lying 2x1 that
  speaks), `a1/matoya.py` (`cave_dwelling`; the broom's backwards line kept). Their AR rows moved into the scripts
  (`props_ar_dress/keep.py` and `marsh.py` deleted). Prop packs (the user's ChatGPT renders via Drive, self-approved):
  `gen/approved/town/keep_props`, `marsh_props`, `dwell_props` (cells `keep_*`, `marsh_*`, `dwell_*`; tranche B's Sage
  cave may use `dwell_*`), cut by `python3 -I assets-src/gen/cla_art_cut.py` (`--check`, `--add PACK`, `--selftest`;
  renders `gen/user_art/cla_<pack>/`; a later `-fix<n>` job replaces its pieces: the cot). Kinds and lines in
  `site_props.d/classic_a.json`. Bosses single file: Astos is met only from (14, 8) up a rubble aisle; the Marsh
  crown's keepers only from the B3 causeway (7, 4), the bier at (7, 3) (patch `elf_d_bier_taken` drops the crown on
  `MARSH_GUARD_DEFEATED`). The B2 east pit is a drawn 2x2 `holes(..., cue=)`. `cs2_tex_cut.py` takes a recipe's
  `spill: {piece: tol}` (a wider despill, logged; the marsh tuft decal). Fix round (CS-L237): the marsh set is
  `cl-tex-marsh-bog-fix1` (dark ceiling 35, lit face 118, peat floor 79, pale boardwalk 143, green-teal bog water 58;
  T0's set in `_retired/cl_marsh_textures_v1/`). The marsh's floor lights (lantern, mushrooms, cauldron, B3's
  braziers) are placed unlit with a glow-only light of 12 / 16 px (`marsh_common.dress_ar`, `LIGHTS`): a prop flame's
  wide runtime glow read as a dithered box on the dark peat, which siteEdges cannot see. Test
  `tests/data/classicPropsA.test.ts`.
- **Classic pass tranche B (EARTH; CS-L240..CS-L259, plan "Classic pass tranche B").** The Cavern of Earth B1-B5,
  the Giant's Tunnel and Sarda's cave are `ClassicFloor`s. The cavern uses `earth/cavern_common.Floor`: `earth_cave` for
  B1-B3 and `earth_deep` for B4-B5. The tunnel is `earth_cave` and Sarda's cave is `cave_dwelling`. Their props are the
  `erc` pack (`gen/approved/town/erc_props`, cut by `gen/earth_art_cut.py --add PACK | --check`; the pack's jobs are in
  `~/temp/ff-game/classic_pass/b/pack/`; kinds and poses are in `site_props.d/earth.json`).
  - **Bosses.** Each boss is met single file. The vampire waits in a notch at (34, 13)/(34, 14) and the charnel stair
    behind him leads to the rod seal. The Sovereign stands at the head of a one-cell dais stair at (15, 7)/(15, 6), with
    the altar behind him.
  - **Behind the bosses.** Each far side has a root entrance (`charnel`, `dais`), because a static NPC blocks the
    compiler's reach.
  - **State patches.** The state props are art-only patches with `nonLoadBearing` rows: `ert_d_bier`, `ert_d_seal`,
    `ert_d_altar`, `ert_giant_moved` and `ert_giant_sleeps`.
  - **The giant.** He is a floor prop with a talk-only NPC (`sprite: none`); the NPC alone closes the throat (GT-36).
  - **Walk-start scenarios.** `clb_earth_door`, `clb_earth_seal`, `clb_giant_door`, `clb_sage_door`.
- **Classic pass tranche C (FIRE + ORDEAL, CS-L260..CS-L281; plan "Classic pass tranche C").** Gurgu B1-B5
  (`fire/gurgu_*.py`), the Citadel 1F-3F (`ordeal/citadel.py`) and Cardia Deep (`ordeal/cardia_deep.py`) are
  `ClassicFloor`s on their sets (`volcano`, `citadel`, `dragon_warren` for the warrens; the village keeps `drg_wall` /
  `drg_floor`). Their AR dressing moved into the scripts (`props_ar_dress/gurgu.py`, `citadel.py` and `cardia.py` are gone).
  - **Gurgu's lava** is now `_`, the set's fifth piece, under the `floor` legend name: walkable, 1 HP a step (`gurgu_common.lava_rects`),
    and moving with `lava: {ground: floor}`. Since the review (CS-L280) every pool, stream and field is drawn by
    `fire/gurgu_lava.py` (`pool`, `ford_stream`, `shore`, `limit_runs`; no straight lava edge over 4 cells), banked with
    the set's rubble decals as a cooled crust (`crust`, `%`).
  - **The Citadel's rock** is `temple_wall_top` in deep slate, not the set's pale gridded ceiling (CS-L281). The Ashen Queen kneels in B5's one cleft (14, 21-23), with the crystal's altar
    (patch `gurgu_b5_altar`) behind her.
  - **The Citadel.** Citadel 2F's teleports are warp pads (`pad`). 1F's throne and arch veil are patches on `ORD_O_THRONE`.
    3F's guardian kneels in a wall's one gap (7-8, 10).
  - **The Evil Eye** (`ice_b3.py`) waits in a 1-cell mouth (33, 4), with the plinth (35, 3) behind it and the ward patch `fir_d2_ward`; since CS-L341 it is a step trigger (no NPC), the cell free once `EVIL_EYE_DEFEATED` is set.
  - **Prop packs** (Drive, the user's ChatGPT renders) are cut by `python3 -I assets-src/gen/classic_c_art_cut.py` (`--add PACK`,
    `--check`, `--selftest`; recipe `gen/user_art/classic_c/recipe.yaml`) into `gen/approved/town/{gurgu,citadel,warren}_props`
    (cells `<sheet>_<piece>_r_c`). The prop kinds are in `site_props.d/c.json`.
  - **Walk scenarios:** `?mute=1&scenario=clc_gurgu_door | clc_citadel_door | clc_cardia_door` (a level-40 party at the world door,
    encounters off).
- **Classic pass tranche D (CS-L280..CS-L299; plan "Classic pass tranche D").**
  - **Converted maps.** `waterfall-cave`, `sea-shrine-b1` .. `-b5` and `mirage-1f` .. `-3f` are on `ClassicFloor`, through
    `layouts/classic/tranche_d.py` `DFloor`, and all are in `CLASSIC_MAPS`. `DFloor` adds `put` (the prop pose), stairs that face their entry, and `write_*` `roots` (entrance names or cells).
  - **Packs.** The prop packs are `approved/town/{wfc,ssh,mrg}_props`, cut by `gen/cld_art_cut.py` (`--check`) from
    `gen/user_art/classic_d/`, with kinds in `site_props.d/d.json`.
  - **Mirage shaft.** 2F's open shaft draws the depth layers `mirage_far` / `_mid` (`gen/cld_depth_art.py`). Its
    cracked span is a drawn hole down to 1F `shaft`.
  - **Mirage ring.** 3F's ring transitions are `effect: warp`, and its console and ring patches light on `SKY_FORTRESS_OPEN`.
  - **Sea Shrine boss.** B5's Sovereign is met single file at the end of a coiled causeway (`shrine_b5.COIL`).
  - **Thin margins for E.** The Mirage + Sky clear tour has 20 steps left (1220 of 1240), and its chests 2.
  - **Balance and preview.** S31's grind is 13.5. Preview `?mute=1&scenario=w_cld_waterfall_door`.
- **Classic pass tranche E (CS-L300..CS-L319; the plan's "Classic pass tranche E").** The Temple of Fiends (`fiend_ruin`), the Sky Castle 1F-5F (`sky_tech`) and the Temple of the Past 1-5 plus `past-chaos` (`fiend_past`) are on ClassicFloor and in `CLASSIC_MAPS`. Every boss is met single file: Garland at the top of a rubble neck, the hollow seraph on 5F's altar bridge, each fiend of the past at the end of a one-cell neck, and Chaos under the dais. `mainBossFindings.json` has no row left for these maps.
  - **Art.** Prop sheets `gen/approved/town/clsky_props` and `clfiend_props` (cells `clsky_<piece>_<r>_<c>`, `clfiend_...`) are cut by `python3 -I assets-src/gen/cl_e_art_cut.py` (`--pack sky | fiend`, `--check`, `--add PACK DATE`, `--selftest`; recipes `gen/user_art/cl_e/`). A `-fix<n>` render replaces only the pieces it redraws (the painted shadow).
  - **Off / on pairs.** The past's floor-2 wards draw `clfiend_ward_closed` / `_open`.
  - **Warp pads.** The Sky Castle 2F teleports are warp pads (`ClassicFloor.pad`). `arProps.test.ts` leaves out their glows.
  - **Cloud sea (CS-L352).** The Sky Castle's open sky (1F, 2F, 5F) is void `x` over three parallax depth layers `skycastle_far` / `_mid` / `_near` (factors 0.2 / 0.45 / 0.7; `wind/sky_common.open_sky`; composer `python3 -I assets-src/gen/sky_depth_art.py`, `--check`; render `gen/user_art/sky_depth/`). Test `tests/data/skyCastleDepth.test.ts`; previews `cfb_sky_1f | _2f | _5f`.
  - **Tests and figures.** `readRgbaPng` reads 1-, 2- and 4-bit palette PNGs. The thin travel row is the Temple of Fiends clear tour, 210 against a window of 156-212.
- **int-classic (the merged pass, CS-L320..CS-L323; plan "int-classic result").** Every main-quest dungeon but `dwarf-hall` (still `CLASSIC_PENDING`) is in `CLASSIC_MAPS`. The S31 grind is 16.0. A prop kind has one pose across the `site_props.d` fragments (`skulls` is `floor`). Sky Castle 1F's beam down to the Mirage is two warp pads. Art-only patches and GT-34's refight stairs behind a single-file boss neck carry `nonLoadBearing` rows. On a loaded machine the mutation suite needs `QUEST_MUTATE_JOB_TIMEOUT_S=3600`: job G#4, cavern-earth-b3's `ert_d_seal`, took 1,447 s.
- **Classic playtest fix, group story (CS-L340..CS-L349; plan "Classic playtest fix (2026-12-12)").**
  - **Cutscene fights.** An NPC `cutscene` may name `fight: <npc id>`: when the cutscene ends, that NPC's scripted encounter starts (`FieldNpcActions`; test `tests/scenes/exploration/cutsceneFight.test.ts`). The Western Keep's false king uses it (crown -> Astos at once); the false king and Astos wear their own sheet `false_king`.
  - **Waterfall guardian.** `waterfall-cave` (4, 8): a boss-flagged step fight `WATERFALL_GUARD_DEFEATED` (S21's grant since CS-L373, was the local `WAT_O_FALLS_GUARD`; a save holding the old id loads with the new one, `src/systems/renamedFlags.ts`) (3 dragon zombies + 2 king mummies) in the one-cell passage to the robot's vault. Test `tests/balance/w_wat_o.test.ts`.
  - **Crystal exits.** `ClassicFloor.exit_pad(x, y, flag, piece=...)` (`sites/site_holes.exit_pad`): a patch `<map>_exit_pad` on the flag, a `warp` transition per cell to the map's `exit`, gated by `requiredFlag`, and a glow. Placed by the four crystal altars (cavern-earth-b5, gurgu-b5, sea-shrine-b5, sky-castle-5f). Test `tests/data/crystalExits.test.ts`.
