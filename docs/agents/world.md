# The world map (pass NW): geography, composer, compile, terrain

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

### The world (pass NW)

Plans: `docs/NATURAL_WORLD_PLAN.md` (pass NW, rev 3.2; every tranche's result in its sections 11-16) and its edits
`docs/NW2_EDITS_PLAN.md` (pass NW2, rev 3: the gorges, Mount Duergar, the dock audit, the northern hikes, taiga, save
v5; the tranche results and the INT result at its end), on `docs/WORLD_PLAN.md` (pass W: the progression S0-S31, the
gates, the verifier proofs) and `docs/QUEST_PLAN.md`. Pass PT3's world work (the stray ford, natural ranges, the
sea rate 6/256, harbours; rev 2.1 and its "PT3-W result") is `docs/PLAYTEST_PT3_PLAN.md`.

- **Size.** The world map `overworld` is 256x256 cells (`layouts/world_api.py`: `WORLD_W`, `WORLD_H`, `CHUNK` 16, so
  256 chunks), one whole-world generator, no region boxes and no act-1 frame (NW-5 removed `A1_ORIGIN`,
  `world.frames`, `shiftA1`, `Game.pendingFrame` and `worldOffsetOf`). Cornelia's south-gate arrival is
  `CORNELIA_NW` (146, 155); every other anchor's target is `CORNELIA_NW + S_STAR x ref` (s* 1.0 since pass S1: FF1's
  scale; the reference offsets of `assets/data/world-anchors.yaml` are FF1's real offsets, but for the ruled dwarves,
  Ice Cavern, Sarda and Bahamut). The region specs keep their Cornelia-relative geometry and are scaled by `GEOM_K` =
  1 / 0.86 in one transform at `world_specs.load()` (`world_specs/scale.py`; every record field classified in
  `scale.FIELDS`, `worldgen/selftest_scale.py`); act 1 is never scaled.
- **The wrap (pass WR, `docs/WORLD_WRAP_PLAN.md`; its result at the end).** The world map is a torus, as FF1's: every
  mode steps from x 255 to 0 and y 255 to 0 (and back). `MapData.wrap: true` is written by `world.py`
  (`world_source.py`) and passed through by the compiler; the schema allows it only on a streamed baked map of whole
  chunks, so every other map (and the legacy 64x64 overworld) stays flat. One pure module, `src/systems/worldWrap.ts`
  (`canonCell`, `canonOf`, `cellIndex`, `stepTo`, `stepIndex`, `isStep`, `wrapDelta`, `nearestImage`, `SEAM_MARGIN`),
  does the maths for the game, the field rules and the verifier. Cells are canonical everywhere but in drawing:
  `fieldStep`, `canEnter`, `cellReader` and `modeAfterStep` canonicalise at the top, the lookups (`baseTerrain`,
  `gateAt`, ...) stay strict. The seam is open ocean (D-WR-2): `world.py`'s gated `wrap` line (`worldgen/gates_wrap.py`:
  every edge cell Water, no land within `SEAM_MARGIN` 4 of an edge, the components on foot, by canoe and by ship equal
  with and without the seam, patches off and on) and `seam_zones` (the ship zones on both sides of each seam of one
  `SEA_CLASS`, report-only: a sea cell keeps its zone, Q4 (b)); the compile's `check_seam` (`map_checks_wrap.py`: `wrap`
  needs `sealed_edges`; the seam's 1-px colour step against the interior chunk lines, `seam: x 5.7 (interior max 6.7),
  y 7.3 (7.7)`). The user's ruling (2026-11-22): S21's band is [25, 29] (the wrapped witnesses reach L29.2) and the
  plan's fallback seam zones (F-WR) are not used. Relocation (`worldRevalidate`, `worldReset`, `MapTransition.safeSpawn`) and
  proof (g) stay planar. `build_map.py --preview` reads a wrapped map mod W (`--preview overworld 240 90 272 120 ...`)
  and `--grid` marks the seam in magenta. Seam spots `fir_s_seam_e`, `elf_s_seam_s`, `wat_s_seam_nw` (docks at sea) and
  `wnd_s_seam_landing`; previews `?mute=1&scenario=wr_ship_east | wr_ship_south | wr_air_corner | wr_air_land |
  wr_parked`. Tests: `tests/systems/worldWrap.test.ts`, `tests/entities/playerWrap.test.ts`,
  `tests/rendering/wrapImages.test.ts`, `tests/scenes/wrapField.test.ts`, `tests/scenes/mode7/mode7Wrap.test.ts`,
  `tests/progression/wrapWorld.test.ts`, `tests/data/worldWrap.test.ts`; `python3 -I assets-src/tools/worldgen/selftest_wrap.py`.
- **Act 1** is generated with the rest round its pins: `layouts/a1/world_a1_pins.py` (the source since NW-5; derived
  by NW-3 from pass W's world) holds every act-1 site, door, gate, patch cell, spot, object, inspect cell and road
  point **Cornelia-relative** (world = CORNELIA_NW + rel; pass W's cell + (54, 44)), and `a1/world_a1_checks.py` its
  promises (the bridge the only way off the peninsula, the tomb only over the east footbridge, Pravoka's channel, 2
  key-item gates, the walks at FF1's steps: `FF1_WALKS` 65 / 104 / 83 / 109 within 0.85-1.15x, measured 68 / 111 / 86 /
  100 at S1-3, 68 / 105 / 88 / 102 at PT3-W; D-S3 replaced pass W's walks). Act 1's encounter tables stay in
  `overworld_zones.py` (the fields, the map default) and `a1/world_a1_zones.py`; its zones' cells are
  `a1/world_a1_nw.py`'s.
- **Regions** (`world_api.REGIONS`; prefix): `a1`, `elf`, `ert` (EARTH), `fir`, `ord`, `wat`, `wnd`. A region owns
  content, not ground: its spec `world_specs/<region>.py` (continent polygons, ridges, wall lines, passes, corridors,
  roads, climate hints, islands, pins, spots) and its `content(g, meta, ctx)` hook (objects, inspect, NPCs, zones,
  backdrops; `world_content.py`). Each land cell belongs to its continent's region, each sea cell to the nearest
  land's (`worldgen/owners.py`); the source carries `regions.<r>.raster` (the chunks holding r's cells) and
  `world.py --owned-chunks <r>` lists them. Pass W's door offsets of the regions outside act 1 are frozen in
  `world_specs/today_doors_data.py`. Two seas: the inland `aldi` (docks `a1_pravoka`, `elf_port`, `ert_dwarf`) and the
  `ocean` (`ert_melmond`, `fir_crescent`, `fir_ice`), joined by the `canal` patch (CANAL_OPEN, a saddle across the
  isthmus).
- **The composer.** `python3 -I assets-src/tools/layouts/world.py` (`--metrics`, `--json FILE`, `--check`, `--out
  FILE`, `--owned-chunks <r>`) merges the specs, runs `tools/worldgen/compose.py` (shape, relief, hydro, climate,
  stamps, roads, finish (seal, jogs), owners) at preset B, seed 1987, places the content, resolves the spots, writes
  FF1's encounter chances (`world_balance.py`, below) and writes `assets-src/maps/overworld.yaml`. It prints one line per
  check of plan 3.8 and exits 1 on a failure: `world`, `basins` (aldi .., ocean ..; canal joins), `docks`, `walls`
  (W_west, W_isthmus, W_arm, W_south, W_east with their minimal water cuts), `barriers` (`spine`, `western_range`,
  `duergar_range` and `ice_neck` by foot and canoe, `crescent_ring` and `ice_ring` by foot; minimal cuts >= 3),
  `routes` (the pinned canoe rivers; no unpinned river crosses a foot-only ring), `north` (the north continents are
  their own walk+canoe components), `landings` (grass only; every airship-only anchor has one within U 50 steps in its
  mode), `straits`, `prewalk` (S0-S14: every required entrance on foot from the stage's starts), `act1`, `walks`,
  `detours`, `pins`, `coverage` (every walkable / canoe cell in a zone of its owner region; act 1's fields are the map
  default), NW2's `canoe_gates`, `gorges`, `relations`, `duergar_south`, `hikes`, `dock_towns` and `taiga_share`
  (below), pass S1's `ff1_legs` (each leg of `ff1-travel.yaml` on the source's ground, `worldgen/gates_ff1.py`) and
  `approaches` (the route rules, below), PT3's `fords` (`worldgen/gates_fords.py`: every `=` cell has water on both flanks of its crossing, but the `world.fordExempt` cells (the act-1 bridge patch, jetty, footbridges, Pravoka's quay, the harbour piers of `meta["piers"]`); `hydro.crossing` bridges a river only where every flank is river, else the crossing is filled as grass, a `dry tail` ford cut; `tests/data/worldFords.test.ts`), PT3's `ranges` (`worldgen/gates_ranges.py`: over every range's cells, `meta["range_zone"]`, no straight `m` / non-`m` edge along a row or column over 8 cells (edges facing a pinned route's river exempt) and no range of one width over 10 cells; `tests/data/worldRanges.test.ts` checks act 1's mainland), PT3's `berths` (`worldgen/gates_berths.py`, below), then G-NW1 (no straight coast run over 6), G-NW2 (coast index >= 30), G-NW3 (no land-class run over 6 on a
  chunk line), land (in [33,000, 40,000] since pass S1, D-S11; 33,126 at S1-3; 33,005 at PT3-W, 5 above the floor), the
  exemptions (cap 600; 440 at S1-3, 465 at PT3-W) and the jogs. A failure names its rule, region and cells. Selftests:
  `python3 -I assets-src/tools/worldgen/selftest.py` (synthetic specs, locality, determinism, two composes in one
  process independent (the shared `Template` is never mutated: act 1's walls and the ranges' cells, an `Approach`'s
  barriers, are `meta["named"]`), NW-0's gates on the world) and `selftest_gates.py` (each check fails on its mutated
  fixture; PT3's `fords`, `ranges` and `berths` fixtures in `selftest_pt3.py`; `selftest_route.py`, the
  `approaches` cases, also runs on its own). Snow `n` and taiga `t` (TerrainType 13 / 12; D-NW9, D-NW2-4):
  walkable (taiga at forest's speed), no ship or canoe, the airship lands on grass only (`fieldRulesVehicles.ts`).
  NW2-T: taiga where `cold > T_TAIGA` (0.25, `worldgen/climate.py`) plus `cold` hints (WATER, WIND); `world.py`'s
  `taiga_share` gates it at >= 30 % of WATER / ORDEAL / WIND walkable non-snow land (`TAIGA_MIN`). Art (AR-T2): the
  AR sheet's `taiga` (lifted out of the near-black) and `snow`, with `conifer_clump` edges (the build_map fallbacks
  and `_speckle` are retired); 1x `tiles_cold.taiga`; battle backdrop `dark_forest`; a `tundra` backdrop key is refused.
  Taiga's share at NW2-INT: 34.5 % (1,903 of 5,514 cells).
- **Massif ranges (PT3 R3, `docs/PLAYTEST_PT3_PLAN.md` item 3).** `worldgen/massif.py` (called by `relief.massifs`
  after `carve`; seed `1987 ^ 0x4D41`) draws every wall line, barrier ridge, act-1 range and gorge bank as a natural
  massif: a centreline warped by 2-octave value noise (peak 1.5 cells, wavelength 14), a 2-cell impassable core (a
  wall's or barrier's own forced band, moved by the warp, never clipped by a corridor: it never was), flanks of
  0-3 cells per side (wavelength 18, 40 % bare, the edge sampled at a cell-scale jitter), spurs every 12-20 cells
  (3-6 long, 45-80 deg), ends tapering over 3 cells into scattered peaks, forest skirts at 35 % on grass. Flanks,
  spurs and tapers never paint the keep mask (act 1's kept cells, corridors, sites and doors, docks, spots), act 1's
  `KEEP_RECTS`, routes, passes, lakes or water. Act 1's former straight walls are `A1_RANGES` polylines in
  `a1/world_a1_pins.py` (Matoya's cliffs a horseshoe open to the south; only Pravoka's scarp and the temple hollow's
  floor stay kept in `TEMPLATE`, `A1_WALLS`); an `Approach` names them like any barrier. The fallback for a failing
  window, approach, walk or track is a `spec.Shrink(line, points, steps)` (flanks narrower, no spur, core untouched;
  in use: `ert_giant_spur` along Melmond's track, `bank:R-ice` along the Frost Shore's walk, Matoya's hollow); decisions D-W3-1..10 in the plan's "PT3 decisions log".
- **Harbours (PT3 R4, `docs/PLAYTEST_PT3_PLAN.md` item 7, Rev 2.1 "R4 berth invariant").** Every dock has a harbour:
  `worldgen/harbour.py` stamps the table `layouts/world_harbours.py` (`HARBOURS`, one `Harbour` record per dock,
  relative to its stamped cell) right after `stamps.docks`: a 3x4 bay of Water carved into the coast, open on the sea
  by a short mouth, a cobble quay `:` round its head (and the side-wall cells nearest it), a 2-cell plank pier `=`
  (`meta["piers"]`, exempt from `fords`). A record that would touch a kept cell, a site or its door, a pinned route or
  the canal, or carve a bay / pave Water in a wall line, massif or gorge bank, raises (the table is fixed). Pravoka's
  (`hand`) is drawn in act 1's template (`a1/world_a1_pins.py`, inside `KEEP_RECTS`); only its quay is paved. A
  dock stays `{id, x, y, basin}`: (x, y) is now the bay's **canonical berth** beside the head quay (where the ship is
  parked and every verifier reader looks; spots of kind `dock` follow), and the optional `berths` (`Dock.berths`,
  `src/types/quest.ts`, schema in `schemaValidationQuest.ts`) are the bay's other Water cells beside the quay or the
  pier. Only `fieldRules.dockFor` reads `berths`: the ship disembarks from any berth and stays parked there. The
  gated `berths` line (`worldgen/gates_berths.py`; TS twin `tests/systems/fieldRulesBerths.test.ts`) keeps the
  verifier's canonical-only model honest: with the patches off and on, each berth is in its canonical berth's ship
  component and faces only the canonical berth's walking component, never a gate, transition or patch cell (the
  source's patch records). Berths per dock at PT3-W: a1_pravoka 6, elf_port 5, ert_dwarf 5, ert_melmond 6,
  fir_crescent 5, fir_ice 5 (canonical included). Dressing (`world_harbours.content`): a non-blocking mooring post at
  each end of a mouth and a moored fishing boat where a 3x2 box of open water fits (not by elf_port; Pravoka has the
  brig). A harbour's cells are its dock's region (`owners.claim`; Pravoka's kept rectangle is a1's), its quay edges
  beside the bay exempt (at most 20 per dock), every cell frozen against the jogs; `straits` measures a harbour's
  lane from just off its mouth (`r["lane"]`). Saves: no `SAVE_VERSION` change (a ship on a paved cell moves to the
  canonical berth by `worldRevalidate`'s rule 1). Tests: `tests/data/harbours.test.ts`,
  `tests/systems/fieldRulesBerths.test.ts`, `tests/systems/harbourRevalidate.test.ts` (all six quays). Preview:
  `?mute=1&scenario=pt3_harbour_pravoka` (the brig at a quay berth, `a1_s_pravoka_berth`). Decisions D-W4-1..6.
- **NW2 geography (`docs/NW2_EDITS_PLAN.md` 4-7; the checks run only over the records the specs declare: `Gorge`,
  `Hike`, `Relation`, the barrier seeds).**
  - **Gorges (D-NW2-2, -3).** Gurgu `fir_volcano` (177, 203) is reached only by canoe from Crescent's dock: Crescent
    Lake, then the **Cinder Gorge** (R-volcano, 51 route cells, walled by the Cinder Wall ridge; 54 forced canoe steps,
    39 pass cells, E_canoe 2.16). The Ice Cavern `fir_ice` moved to the tip of Crescent's peninsula (214, 108), inside
    the foot-only `ice_ring` (the Rime Hollow, snow floor); the ship sails up the western channel to the new ocean dock
    `fir_ice` (205, 119) on the Frost Shore (zone `fir_tundra`), then the canoe climbs the **Rime Gorge** (R-ice, 47
    cells; 47 forced canoe steps, 32 pass cells, E 1.88) to the Rime Tarn. `ice_neck` closes the peninsula south of the
    tip on foot and canoe. `gorges` needs >= 26 forced canoe steps (M), >= 12 pass cells (N) and E_canoe >= 1.0 (the
    canoe's 0.5 rate counted, so `fir_rivers` is capped at 0.75); `canoe_gates`: neither site on foot from any start,
    both by foot+canoe, `fir_ice` not without its dock.
  - **Mount Duergar (R3).** The dwarves `ert_dwarf` moved north of the canal into the mainland's west lobe
    (door (92, 114), spot `ert_s_dwarf` (92, 115)); its Aldi dock `ert_dwarf` is the harbour east of it (canonical
    berth (96, 114), berths (97, 114), (98, 115), (96, 116), (97, 116), the bay's mouth east; PT3-W4). `duergar_range`
    (a massif since PT3-W3 on the centreline x about 109-112, y 95-122, `earth.DUERGAR_RANGE`, the north coast to the
    Aldi) walls the lobe off from Matoya on foot and canoe; `duergar_south` proves the lobe and the keep
    apart with the canal patch off. The old south isthmus is empty EARTH land; its cove is closed. S4's and S10's dock
    `nonLoadBearing` entries are gone (both docks are load-bearing); GT-42 proves the range (proof (e)).
  - **Dock audit (R4).** `dock_towns`: each town that needs a dock (no airship by its `bandStage`, its gate not on foot
    from Cornelia) has one in a basin the ship reaches then, its gate within 12 steps (PT3-W, from the harbours' canonical
    berths): elfheim `elf_port` 6, dwarf `ert_dwarf` 4, melmond `ert_melmond` 10, crescent `fir_crescent` 2.
  - **Hikes (R5, D-NW2-1/9/12).** Five northern sites have no landing within K 25 steps (foot+canoe) and one within
    U 50 in their mode (`world-anchors.yaml` `hike:`, read by both sides): Onrac and the caravan share the south-coast
    meadow (`wat_s_onrac_airship` (53, 85), `wat_s_caravan_airship` (52, 85); d 27 / 34 and 26 / 35), the waterfall the
    east downs (`wat_s_waterfall_airship` (85, 55), canoe mode, 26 / 35), the Mirage a north oasis in the sands
    (`wnd_s_mirage_airship` = `wnd_s_sky_airship` (191, 43), 32 / 34), Lufenia the east coast (`wnd_s_lufenia_airship`
    (243, 70), 27 / 31). `worldgen/hikes.py` fills the grass inside the floor (taiga, sand, swamp or forest by climate)
    and stamps the landing meadow; `hikes` checks d and E_hike >= 1.0. Gaia and Bahamut keep their landings. **The
    Citadel of Trials is the sixth hike** (CS-L360, classic playtest fix 2026-12-12: FF1's walk in, no parking at the
    door): `ord_citadel: walking` in `hike:`, `Hike("ord_citadel", "ord_s_citadel_airship")` in `world_specs/ordeal.py`;
    the heath round the gate is the hike's forest, the meadow (`ord_meadow` (110, 53), landing (110, 52), d 26 / 28) is
    on the heath's west edge, and the Roc's Eyrie (cs17) moved beside it (door (108, 50), `ord_s_eyrie_airship` = the
    Citadel's landing; it was 11 steps from the gate, which no floor of 25 allows). Scenario `w_cfb_citadel_air`.
- **Compile.** `python3 -I assets-src/tools/build_map.py overworld` (under the world-compile lock, one at a time;
  NW2-INT: 236 s, peak footprint 14.6 GB; AR-T2 (the ecotone painter): 335 s, 15.0 GB) writes the 256 chunks
  (palette-indexed PNGs, `build_map.save_chunk`: 38.8 MB at AR-T2, 43.9 MB of RGB before), the patch overlays and
  the Mode 7 atlas (`mode7.png` 3072x3072 at 12 px per cell, `mode7_low.png` 2048x2048 at 8 since WR, a power of two; the runtime and the dev pilot read `cellPx` from `mode7.json`).
  A map over 192x192 cells is painted in bands of 64 rows (`build_map.BAND_*`, byte-equal by chunk locality). Gates:
  `build_map.py --check-determinism --changed overworld` (TS-D; the full `--check-determinism overworld`, about 7 min
  and 13 GB, is the fallback and the integrator's `--full`), `mode7_atlas.py --check-determinism overworld`, and re-running
  `world.py` leaves `git diff --exit-code assets-src/maps` clean. A source with rasters compiles in **chunk-digest
  mode** (`terrain/region_chunks.py`): `build.chunks` per chunk; `--region r` repaints r's raster plus every chunk
  whose digest differs from the base's (at most `PAINT_LIMIT` 160 painted chunks, ring included). The compiled map's
  `build` also holds `runtime` (Python, Pillow, numpy) and `compiler`, the digest of the **compiler closure**
  (`terrain/closure.py`: every module under `assets-src/` a compile loads, with the lazily imported ones of
  `LAZY_IMPORTS`; a compile that loads a module outside the pre-compile closure fails, so add it there), the runtime
  and the kit art. Since OWA-D the kit art in that digest is only the art the compile **looked at**: `kit.Kit.track()` records every part / material / approved lookup (found or not) and the compiled map stores them as `build.art_reads`; `compiler_digest(kit, reads)` hashes just those, so a town-kit image the world never reads (TDU's props) no longer marks the world stale. A compile that walks a whole kit table falls back to hashing the whole kit and prints where (`art reads: a compile walked ...`). `art_reads_selftest.py` (in `build_map.py --selftest`) proves the reads complete: the organic selftest world and four real maps recompile byte for byte with a kit cut down to their recorded names. A new memo over kit art must key on everything it looks up (see `terrain/peaks.py`).
- **Terrain painting (AR-T2).** `tools/terrain/` paints the organic ground from the AR sheet (`kit.AR_SHEET`;
  `ecotone.tex_name` prefers `ar_<m>`, then the kit's own, then a fallback such as `beach` -> sand, so placeholder
  kits still compile). The partition is unchanged except the clamped cell core, now a disc of `CORE_R` 9 px
  (`base._core`; the metrics still read the 28 px square). On top: `@b` macro textures by low-frequency noise
  (`ecotone.macro`); water by depth (`water.depth`: shallows -> deep in clustered steps, foam at 2.2 px, a 3 px bank
  shadow under N / W shores; the sea draws `shallows` / `ar_ocean`, rivers and lakes the calm `water_calm_shallow` /
  `water_calm`, handing over to the sea's colours within 2 cells of it); a beach on grass / sand / swamp meeting the
  sea (none on snow); the land ecotones of `bands.py` (dry grass and tufts at the desert, drifts at snow and taiga,
  scree at the mountain foot lifted to the ground's luma (W14), a mud fringe at swamps), 4 px earth banks; cold
  ranges (mountain cells within `bands.COLD` 6 cells of snow or taiga) in `mountain_cold` and `_cold` peak variants
  (`kit.RECOLORS["cold_rock"]`); `conifer_clump` taiga edges, `ar_tree_clump` forest edges; the lit NW rim and the SE
  shadow on mountain and taiga; every px snapped to 15 bits. Band noise is evaluated on each band's bounding box
  (`ecotone.band`), so the painter stays local (the region and chunk-digest selftests pass unchanged). Retunes: the
  selftest's `classify` / `foothill_share` take `organic` (the classic comparison reads the kit's own textures) and
  read every texture the organic painter uses (`metrics.textures`); the W14 dark-px case runs on the scree band (the
  Bayer foothill haze, `sand_band` and the old beach / bank / shallows code are gone); no threshold changed.
- **Cardia Deep (pass CD, `docs/CARDIA_PLAN.md`; brief `docs/DRAGON_CITY_BRIEF.md`).** Cardia works as in classic
  FF1: a cave on Bahamut's isle and on the north, east, stack and west islets (`ordeal/world_ordeal_nw.py` `_mouth`,
  `DOOR_ISLES`; the hermit's islet has none, ruling R1), each a door one step north of its entrance into **one** map,
  `cardia-deep` (72x60, `layouts/ordeal/cardia_deep.py` + `cardia_people.py`): five wild warrens (zone
  `ord_deep_warrens`, the old cave's `CAVE_FIGHTS` at 24-36 on 198 walkable `%` cells) through ward arches into a
  quiet village of nine districts round the Wyrmhall, Bahamut's Court at the top of the Processional; every stair
  leads back to its own islet, and the Sea Gate stair to `ord_bahamut` is the map's first transition (NW2's
  `wayOutSearch` takes the first). The doors come from `world_specs/later_doors.py` (`DOORS`, and `RETARGET` re-points
  pass W's frozen Bahamut door; `today_doors_data.py` stays frozen), the landings are the spots
  `ord_s_{north,east,stack,west}_airship`. `bahamut-cave` and `bahamut-lair` are retired: a save inside one loads at
  `cardia-deep` `bahamut_gate` / `court` (`src/systems/retiredMaps.ts`, applied first in `SaveManager.load`; a v1-v3
  save that owns the airship still takes the D-NW8 reset). S19 is unchanged but for `maps` / `walk`. Airship only (S17
  on). Previews: `?mute=1&scenario=cd_court | cd_isles | cd_warren` (and `w_ar_lair`, `w_ar_ember`). Tests:
  `tests/quest/ordeal/ord_o_sites.test.ts`, `ord_o_world.test.ts`, `tests/systems/retiredMaps.test.ts`.
- **The Western Keep as a ruin (KEEP, playtest 2026-12-03).** FF1's keep is a ruined castle whose only residents are
  bats and Astos: `elf/keep.py` has no courtiers, guards or mirror king; 1F holds only its two chests, 2F its chests,
  the false king and Astos (one cell, the boss set-up unchanged). Cracked mossy flags (`ar_temple_floor`), fallen
  masonry `%` (walkable `ar_temple_rubble`), broken and toppled columns (the temple kit's `tpillar_broken`, `fallen_l` /
  `_r`), gargoyle plinths (`fiend_statue`), cobwebs, chains, bones; lit torches only by the throne; the second throne
  is a broken grey one with an inspect cell. Since CS-L340 / CS-L342 the crown cutscene's `fight: astos` starts the battle
  at once, and since CS-L331 / CS-L342 no line after Astos names Matoya (no next-step hints after a boss); the eye ->
  Matoya pointers are Elfheim's `elfheim_matoya_hint` and Matoya's own stolen eye (`tests/data/herbChainHints.test.ts`).
  Bats are to come (keep.py's docstring names their spots; no bat sprite yet).
  Preview: `?mute=1&scenario=ar_keep | pt3_keep_ruin`.
- **Tests of the world.** Act 1: `tests/quest/a1/` (`a1Pins`, `a1Sites`, `a1Walks`, `nwA1.ts`), the regions
  `tests/quest/<r>/<r>_o_world.test.ts` (FIRE's `fireWorld.test.ts`) on the committed source and its owner grid,
  `tests/data/worldSource.test.ts`, `worldGates.test.ts`, `tests/progression/worldAnchors.test.ts`; NW2's
  `tests/data/canoeGorges.test.ts` (the gorge figures with the canoe's rate) and the hike d / E checks in
  `tests/quest/water/wat_o_world.test.ts` and `tests/quest/wind/wnd_o_world.test.ts`; FX-S's
  `tests/data/northHikes.test.ts` (`world.py`'s `hikes` line: K 25 / U 50 from `world-anchors.yaml`'s `hike:`, the
  five sites' floor and cap) and `tests/data/dockTowns.test.ts` (`dock_towns`, re-derived from quest.yaml, plus plan
  6's other dock sites, `fir_ice` canoe-only through its own dock), both over `tests/helpers/worldGrid.ts` (the
  source's ground with `gates.with_patches`' patches, BFS) and each failing on a mutated world or input. Pass W's world
  source and anchors are frozen in `tests/fixtures/passW/` (never edit them): the act-1 pins and the regions' kept ids
  and rosters are compared with them.
