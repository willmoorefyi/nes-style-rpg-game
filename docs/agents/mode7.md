# Mode 7 flight view and airship art

> Moved verbatim from `AGENTS.md` on 2026-12-17 (the split by topic). The index is `AGENTS.md` "Topic guides"; new pass notes go here, not in `AGENTS.md`.

Part of "The world (pass NW)" (`world.md`).

- **Mode 7 far atlas (M7-1, `docs/MODE7_PLAN.md` 3.1).** Every full and `--region` world compile re-bakes
  `assets/maps/ai/overworld/mode7.png` (3072x3072 RGB, 12 px per cell on the 256-cell world since NW-5: `cellPx = 3072 // width`), `mode7_low.png` (2048x2048, 8 px per cell since WR: `POT_LOW // width`, a power of two that repeats and mips under WebGL1)
  and `mode7.json` (`version`, `cellPx`, `size`, `lowCellPx`, `lowSize`, `inputs` = the sha256 over the 256 chunk
  files in `art.below` order) through `build_hooks.bake_mode7`, called in `build_map.write()` right after
  `bake_patches` (only for `MODE7_MAPS` = `overworld`, so the selftest worlds bake none). The baker,
  `assets-src/tools/mode7_atlas.py`, box-averages the below chunks (4x4, 8x8 at 12 px per cell; integers, round half up), adds no
  border and refuses a world whose 4 edges are not all Water; the patches stay out (the runtime `WorldAtlas`,
  `src/scenes/exploration/mode7/WorldAtlas.ts`, draws them over it while their flags are set, builds the mips when
  `atlasMips` (WebGL2, or a power of two under WebGL1), samples it with `REPEAT` on a wrapped map (clamp-to-edge on a
  flat one; `atlasSize` rejects an NPOT atlas of a wrapped map under WebGL1 into the `failed` path), and frees the
  source image after the compose). Gates: `mode7_atlas.py --check-determinism overworld`
  (two bakes under PYTHONHASHSEED 0 / 1 into temp dirs) and `build_map.py overworld && git diff --exit-code assets
  assets-src/maps`; `tests/data/mode7Atlas.test.ts` fails on a stale atlas. Never hand-merge `mode7*.png`:
  recompile the world at the merge (risk R13). A by-hand bake: `mode7_atlas.py overworld [--maps DIR] [--out DIR]`
  (it takes the world-compile lock when it writes into the map folder).
- **Mode 7 flight view (M7-2, `docs/MODE7_PLAN.md` 4, 7, 8).** On `overworld` in the airship, `FlightView`
  (`src/scenes/exploration/mode7/`, no PixiJS) follows `game.fieldMode` through the states of `mode7Tilt.ts` (`off`,
  `loading` with its `takeoff` / `restore` reason, `tiltIn`, `flying`, `tiltOut`; the tilts since M7-4) and draws
  through the lazily imported `FlightRenderer` (far atlas strips, sky, ship, shadow, landing marker). The profile is
  `mode7Toggle.mode7Enabled`: `?mode7=0` / `?mode7=1`, then the GPU caps (`capsOf(game.app.renderer)`; a mock game has
  none, so older scene tests never load the renderer), then Config's "Airship view" (`Settings.airshipView`, default
  `mode7` since M7-3, D-M8; `?mode7=low` forces the low profile). A missing atlas logs one `console.error` and the
  flight stays top-down. `window.__mode7` reports the state, history, shadowCell, marker, GL string, the resident
  textures (`textures`: atlas, near detail, chunks, recentres, late draws, split row) and the steady-flight p95s (the
  upload frames left out, reported in `heavy`). Rules are unchanged: scene tests
  `tests/scenes/mode7/mode7Parity.test.ts`, `mode7Activation.test.ts` (harness `flightHarness.ts`, which `vi.mock`s
  `FlightRenderer.js`).
- **Mode 7 near detail (M7-3, `docs/MODE7_PLAN.md` 3.2, 3.3).** `NearDetail` draws the flight window (4x4 chunks at
  48 px per cell, 3072²; low 3x3 at 32 px, 1536²) into a render texture: the far atlas square as the underlay, the
  streamed chunks, the set patches; a recentre (the ship kept in the window's middle 16 cells, `flightWindow` in
  `chunkStreaming.ts`) or a patch flag change redraws it, a late chunk (`StreamedChunks.onChunkLoaded`) only its
  square. `GroundStrips` draws the far mesh down to the split (`D_SPLIT` 25, low 16; moved down past any row the
  window does not cover), 8 one-row seam meshes at alpha 1/9..8/9, and the near mesh; `FlightSky` adds the fog sprite
  (haze, alpha 0.6 to 0 over 120 rows under the horizon). While the view shows, `FlightStream` sets the streamer's
  window (`StreamedChunks.setWindow`: the window plus 1 chunk ahead, at most 25 / 16) and cap (`ChunkStreamer.setCap`,
  36 / 16, trimmed least recently wanted first), and the step hold reads the flight window of the target cell
  (D-M11); hiding the view restores the top-down window and the cap of 60. Tests: `tests/rendering/streamWindow.test.ts`,
  `tests/scenes/mode7/nearDetail.test.ts`, `flightStats.test.ts`, and the streamed parity variant.
- **Mode 7 tilt (M7-4, `docs/MODE7_PLAN.md` 4.3).** A take-off and a landing tilt for 42 frames of `dt` (700 ms,
  `TILT_FRAMES`; `t += dt / 42`, the first frame drawn at t 0 in, 1 out): `tiltParams(t, start, tileSize)`
  (`mode7Tilt.ts`, eased in-out) takes theta 90 deg to 18, kappa 0 to 1/600, h `f / tileSize` to 6, `back` 0 to 11.3,
  (cx, cy) from the hero's screen point in the live `Camera` (clamped at the map edges too) to the flight values, and
  the ship from its top-down foot to (960, 750); at t 0 the projection is the top-down camera's mapping, so the switch
  is pixel-identical (browser: 100 % of the field above the HUD band at the meadow and two clamped edges). While a
  tilt plays `FlightView.busy` holds the field (the one behavioural change; a held direction moves on the frame it
  ends), the marker hides, the shadow check holds; at its end `holdOff(TILT_HOLDOFF_FRAMES)` (8). The near mesh's
  square is open on the map's edges and rows wholly off the map are the far atlas's (`rowFits(..., map)`,
  `rowOffMap`), so the near detail draws by a clamped edge too; on a wrapped map (WR) there is no edge: no open side,
  no off-map row, the near window's rect is canonical with its image origin `ix0` / `iy0` nearest the ship (no recentre
  at a seam step), `NearDetail.wrapBoxes` splits its underlay at the seams, billboards stand at their image nearest P
  and the clouds read an odometer; the camera never clamps, so a tilt starts centred. Tests: `tests/scenes/mode7/mode7Tilt.test.ts` (the
  t 0 match corner by corner against a real `Camera`), `mode7TiltScene.test.ts`, the parity tests (each tilt 42 held
  frames, the end state equal).
- **Mode 7 billboards and clouds (M7-5, `docs/MODE7_PLAN.md` 5).** In flight the parked vehicles (the field's
  `vehicle:*` sprites but the airship's) and the map's NPCs (`FlightViewDeps.npcs`) stand up as billboards:
  `propMath.propSources` / `placeProps` (pure) put each field sprite at `cellToScreen` of its ground point, scaled by
  that row's px per cell over `TILE_SIZE` (so at a tilt's t = 0 it is exactly the top-down sprite), cull it beyond
  `PROP_RANGE` 40 cells of P (fading over the last 4) and haze it through the fog; `FlightProps` keeps the sprites and
  `FlightBillboards` sorts them with the airship by depth (nearer than P in front of the hull). `FlightSky.clouds`: the
  4 clouds of `cloudMath.ts` (15-bit, binary alpha, a fixed height over the horizon, drifting and sliding with the
  ship's x), behind the ground. `window.__mode7.textures.props` counts the billboards drawn. Preview:
  `?mute=1&scenario=m7_parked` (the ship at Pravoka's dock, the tomb's chest and the bridge workers). Tests:
  `tests/scenes/mode7/propMath.test.ts`, `cloudMath.test.ts`, `flightBillboards.test.ts`, `mode7Props.test.ts`.
- **Airship art (ASU, user ruling 2026-12-07).** All five airship frames (the side b_7, back, back turn, front turn, front) are the user's ChatGPT render, one 768 x 128 sheet (`gen/user_art/airship_views/`, recipe `gen/airship_user.yaml`), imported by `gen/airship_user.py` (`write` / `check`: one shared 15-bit palette, a 1 px outline, the side in its 192 x 96 frame, the views anchored by the centroid rule from the new b_7, D7 9.83; vehicle_view_edit's gates). The Bedrock frames are `approved/_retired/airship_v1/`, which `vehicle_view_cut.py --check` now rebuilds; the AV notes below describe the heading model, unchanged.
- **Airship views (AV, `docs/AIRSHIP_VIEWS_PLAN.md`; T-2 done).** The airship has a back 3/4 view (flying up / north, away from the camera), a front 3/4 view (down / south, toward it) and two turn in-betweens, besides b_7 (left / right). `src/scenes/exploration/airshipHeading.ts` is the pure model (`boardHeading`, `nextHeading`, `headingFrame`; `TURN_MS` 100: the turn frame shows between the side and an end view that lean the same way; a left / right flip and a back / front swap are instant; the end views lean toward the last side facing, mirrored for left). Its one owner is `FieldVehicleSprites` (`noteHeading()` per frame from the ridden hero; `FieldVehicles.airshipHeading()` / `noteHeading()` forward it): the top-down view and the Mode 7 flight (`FlightBillboards`, `ShipDraw.heading`) draw the same frame, so a tilt's t 0 matches. D-AV10: the heading takes the hero's direction only when it changes or a step starts, so boarding (a confirm on the airship's cell) keeps the parked heading; a landed airship keeps its heading for the session (not saved). The shadow follows the drawn frame (w 0.6 of it, h 8 side / 10 ends). A sheet without the frames shows b_7 for every heading. `window.__mode7.ship` = `{frame, flip, turning, end, side}` (`FlightRenderer.shipPick`). This supersedes D-M9. Previews: `?mute=1&scenario=av_flight` (in flight north of Cornelia), `av_headings` (parked by the south gate; `&mode7=0` for top-down). Tests: `tests/scenes/airshipHeading.test.ts`, `fieldVehicleArt.test.ts`, `mode7/mode7Heading.test.ts`, `flightBillboards.test.ts`, `mode7TiltScene.test.ts`. `fieldStateOf` now lives in `src/scenes/exploration/fieldState.ts`.
- **Mode 7 fallbacks (M7-6, `docs/MODE7_PLAN.md` 7).** Context loss: `FlightRenderer` watches the canvas
  (`watchFlightContext`, `FlightContext.ts`); while the context is lost or the restore runs, `FlightView` hides the
  view and the top-down world shows; on `webglcontextrestored` the atlas reloads its freed source and recomposes
  (`WorldAtlas.restore`, which rejects on a failure) and the near detail redraws its window; a failed restore logs one
  `console.error`, sets `failed` and the airship flies top-down. The frame-time switch (`SlowRule` in `mode7Toggle.ts`,
  fed by `FlightStats`'s steady frames): the p95 of the last 120 steady frames above 20 ms for 120 steady frames in a
  row sets `slow` for the session (`slowThisSession`) with `console.warn`, and the view ends and frees its textures;
  `?mode7=1` / `?mode7=low` keep the view (they still warn), and choosing Mode 7 again in Config clears it. Tests:
  `tests/scenes/mode7/mode7Fallback.test.ts`. Browser check: `WEBGL_lose_context` (`loseContext`, `restoreContext`)
  on `app.renderer.gl`; a slow GPU can be faked from the page with a busy-wait `requestAnimationFrame` callback.
- **Mode 7 teardown (FX-S).** Pixi 8 draws every unbatched mesh without a shader of its own (the ground strips)
  through one shared shader of the mesh pipe, whose bind group destroys itself when the last texture source bound in
  it is destroyed; the next such mesh then throws "Cannot read properties of null (reading '0')" in
  `BindGroup.setResource` every frame (the crash on a scene change or a teleport mid-flight). So
  `FlightRenderer.destroy` (and `Mode7PilotScene.exit`) destroy the meshes, then call `releaseMeshTextures(renderer)`
  (`mode7/meshRelease.ts`: one unbatched `Texture.EMPTY` quad drawn into a 1x1 target), and only then free the atlas
  and the near detail. Any new unbatched mesh over a texture it frees must do the same. Tests:
  `tests/scenes/mode7/mode7Teardown.test.ts` (the real renderer over a stub that binds like `GlMeshAdaptor`),
  `mode7Activation.test.ts` (exit and enter mid-flight).
