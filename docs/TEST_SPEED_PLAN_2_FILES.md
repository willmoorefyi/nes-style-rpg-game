# TS2 appendix: every test file, its suite and why

Generated at TS2 from the baseline timings (qfix, in `9d82ecde`, `--maxWorkers=2`, seconds of collect + setup + run per file) and
the classification rules of `docs/TEST_SPEED_PLAN_2.md` 6.2, as implemented in `tests/tiers.ts` (`VERIFY_DIRS`,
`VERIFY_GROUPS`, `HEAVY_TESTS`). "Was" is the TST project. "Call" marks the 21 judgement calls (the user's ruling
2026-12-12: they stay as drafted). Times are before the TS2 speed-ups.

## verify (243 files)

| File | s (2 w) | Was | Suite | Why | Call |
|---|---|---|---|---|---|
| `progression/questMutateWorld.test.ts` | 209.3 | world | verify | world tier: real-world mutation suite / whole-graph proofs |  |
| `progression/questGraph.test.ts` | 149.0 | world | verify | world tier: real-world mutation suite / whole-graph proofs |  |
| `progression/questLate.test.ts` | 55.5 | fast | verify | quest verifier on the real world or its own machinery |  |
| `progression/questMutatePool.test.ts` | 46.8 | fast | verify | quest verifier on the real world or its own machinery |  |
| `data/ptNpcArt.test.ts` | 34.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `balance/questCurve.test.ts` | 31.9 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `progression/curveReplay.test.ts` | 28.6 | fast | verify | quest verifier on the real world or its own machinery |  |
| `systems/DebugScenarioField.test.ts` | 27.5 | fast | verify | every debug scenario starts on a free cell (dev tool, not the game) | judgement |
| `quest/water/wat_d_shrine.test.ts` | 24.0 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_t_walk.test.ts` | 22.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/elf/elf_t_walk.test.ts` | 20.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `scenes/battle/lungeClearance.test.ts` | 18.6 | fast | verify | every atlas sheet x every frame under the message window (art geometry) | judgement |
| `data/siteClues.test.ts` | 18.4 | fast | verify | Classic-site construction / design rule |  |
| `quest/past/pst_walk.test.ts` | 18.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `sites/siteRoute.test.ts` | 18.0 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/water/wat_o_sites.test.ts` | 18.0 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_d_walk.test.ts` | 16.8 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_o_walk.test.ts` | 16.8 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/water/wat_t_walk.test.ts` | 16.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `sites/cs27_barrens.test.ts` | 12.9 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `data/origLegsAgree.test.ts` | 12.8 | fast | verify | world-generation geography property |  |
| `rendering/scholarArt.test.ts` | 12.5 | fast | verify | committed hero / monster art pixels |  |
| `rendering/clockmakerArt.test.ts` | 11.9 | fast | verify | committed hero / monster art pixels |  |
| `rendering/bardArt.test.ts` | 11.8 | fast | verify | committed hero / monster art pixels |  |
| `rendering/apothecaryArt.test.ts` | 11.7 | fast | verify | committed hero / monster art pixels |  |
| `rendering/fencerArt.test.ts` | 11.7 | fast | verify | committed hero / monster art pixels |  |
| `rendering/arquebusierArt.test.ts` | 11.6 | fast | verify | committed hero / monster art pixels |  |
| `rendering/runeKnightArt.test.ts` | 11.6 | fast | verify | committed hero / monster art pixels |  |
| `rendering/tinkerArt.test.ts` | 11.6 | fast | verify | committed hero / monster art pixels |  |
| `quest/fire/fir_d2_ice.test.ts` | 10.8 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/fire/fir_d1_walk.test.ts` | 10.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_d2_walk.test.ts` | 10.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_t_walk.test.ts` | 10.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_d1_walk.test.ts` | 9.9 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `progression/stageEarlyShops.test.ts` | 9.8 | fast | verify | quest verifier on the real world or its own machinery |  |
| `quest/wind/wnd_o_walk.test.ts` | 9.7 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/siteTables.test.ts` | 9.6 | fast | verify | Classic-site construction / design rule |  |
| `data/siteTextures.test.ts` | 9.1 | fast | verify | Classic-site construction / design rule |  |
| `sites/cs25_nocturne.test.ts` | 9.0 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `data/efSizes.test.ts` | 8.4 | fast | verify | monster display sizes (art) | judgement |
| `progression/questMutate.test.ts` | 8.3 | fast | verify | quest verifier on the real world or its own machinery |  |
| `quest/a1/a1_o_walk.test.ts` | 8.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `rendering/aeronautArt.test.ts` | 8.2 | fast | verify | committed hero / monster art pixels |  |
| `rendering/gravityArt.test.ts` | 8.2 | fast | verify | committed hero / monster art pixels |  |
| `quest/elf/elf_d_marsh.test.ts` | 8.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `rendering/shieldmaidenArt.test.ts` | 7.6 | fast | verify | committed hero / monster art pixels |  |
| `scenes/bestiary/bestiaryReach.test.ts` | 7.3 | fast | verify | every bestiary enemy is met somewhere (content) | judgement |
| `rendering/diverArt.test.ts` | 7.2 | fast | verify | committed hero / monster art pixels |  |
| `quest/elf/elf_o_keep.test.ts` | 7.0 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `rendering/automatonArt.test.ts` | 6.9 | fast | verify | committed hero / monster art pixels |  |
| `rendering/jesterArt.test.ts` | 6.9 | fast | verify | committed hero / monster art pixels |  |
| `rendering/overflowPage.test.ts` | 6.8 | fast | verify | committed hero / monster art pixels |  |
| `rendering/witchHunterArt.test.ts` | 6.8 | fast | verify | committed hero / monster art pixels |  |
| `data/siteBossLook.test.ts` | 6.3 | fast | verify | Classic-site construction / design rule |  |
| `data/siteCraft.test.ts` | 6.2 | fast | verify | Classic-site construction / design rule |  |
| `quest/fire/fir_t_walk.test.ts` | 6.0 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `rendering/shamanArt.test.ts` | 5.8 | fast | verify | committed hero / monster art pixels |  |
| `quest/a1/a1_t_walk.test.ts` | 5.8 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `rendering/warlockArt.test.ts` | 5.7 | fast | verify | committed hero / monster art pixels |  |
| `rendering/beastmasterArt.test.ts` | 5.6 | fast | verify | committed hero / monster art pixels |  |
| `progression/questSpots.test.ts` | 5.5 | fast | verify | quest verifier on the real world or its own machinery |  |
| `rendering/monsterAnchors.test.ts` | 5.2 | fast | verify | committed hero / monster art pixels |  |
| `progression/travelMatrix.test.ts` | 5.1 | fast | verify | quest verifier on the real world or its own machinery |  |
| `progression/origTravel.test.ts` | 4.7 | fast | verify | quest verifier on the real world or its own machinery |  |
| `scenes/bestiary/bestiaryHabitats.test.ts` | 3.6 | fast | verify | habitat lines over every compiled map (content) | judgement |
| `rendering/dancerArt.test.ts` | 3.5 | fast | verify | committed hero / monster art pixels |  |
| `progression/origApproaches.test.ts` | 3.4 | fast | verify | quest verifier on the real world or its own machinery |  |
| `progression/macroGeography.test.ts` | 3.3 | fast | verify | quest verifier on the real world or its own machinery |  |
| `progression/resetStates.test.ts` | 3.2 | fast | verify | quest verifier on the real world or its own machinery |  |
| `sites/cs09_deepmine.test.ts` | 3.0 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/originality.test.ts` | 2.7 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/townStandard.test.ts` | 2.7 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `balance/zones.test.ts` | 2.5 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `helpers/rebuildCache.test.ts` | 2.3 | fast | verify | the --check rebuild cache (Python) |  |
| `sites/cs07_webwood.test.ts` | 2.3 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `progression/questMutateCache.test.ts` | 2.2 | fast | verify | quest verifier on the real world or its own machinery |  |
| `data/siteFlagsItems.test.ts` | 2.1 | fast | verify | site flags never gate the main quest (verifier scope) | judgement |
| `data/siteTreasure.test.ts` | 2.1 | fast | verify | Classic-site construction / design rule |  |
| `data/siteProps.test.ts` | 1.9 | fast | verify | Classic-site construction / design rule |  |
| `scenes/battle/tierHTravel.test.ts` | 1.9 | fast | verify | art geometry of tier-scale sheets | judgement |
| `data/kitSources.test.ts` | 1.8 | fast | verify | kit gear is buyable or found (balance) | judgement |
| `balance/chaos.test.ts` | 1.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `sites/cs26_hrimfell.test.ts` | 1.7 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `progression/siteScope.test.ts` | 1.6 | fast | verify | quest verifier on the real world or its own machinery |  |
| `scenes/battle/meleeContact.test.ts` | 1.6 | fast | verify | art geometry of every melee strike | judgement |
| `data/elfheimElves.test.ts` | 1.5 | fast | verify | story / hint content rule |  |
| `data/siteGraves.test.ts` | 1.5 | fast | verify | Classic-site construction / design rule |  |
| `data/siteOpenings.test.ts` | 1.5 | fast | verify | Classic-site construction / design rule |  |
| `progression/nonLoadBearingCells.test.ts` | 1.5 | fast | verify | quest verifier on the real world or its own machinery |  |
| `progression/questFlags.test.ts` | 1.5 | fast | verify | quest verifier on the real world or its own machinery |  |
| `quest/bossItems.test.ts` | 1.5 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `scenes/battle/enemyTravel.test.ts` | 1.5 | fast | verify | art geometry of every travel frame | judgement |
| `balance/garland.test.ts` | 1.4 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `rendering/heroFacing.test.ts` | 1.4 | fast | verify | committed hero / monster art pixels |  |
| `sites/cs21_lagoon.test.ts` | 1.4 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `balance/economy.test.ts` | 1.3 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `progression/questInputs.test.ts` | 1.3 | fast | verify | quest verifier on the real world or its own machinery |  |
| `data/classicPins.test.ts` | 1.2 | fast | verify | pinned cells did not move (design pins) | judgement |
| `sites/cs12_sandkeel.test.ts` | 1.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/ordeal/ord_o_sites.test.ts` | 1.2 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `balance/fieldPacing.test.ts` | 1.1 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `sites/cs08_gloam.test.ts` | 1.1 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs28_millrace.test.ts` | 1.1 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/a1/bridgePatch.test.ts` | 1.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/actOneBalance.test.ts` | 1.0 | fast | verify | act-1 prices and rewards (balance) | judgement |
| `data/dockTowns.test.ts` | 1.0 | fast | verify | world-generation geography property |  |
| `data/landmarkArt.test.ts` | 1.0 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `sites/cs03_beacon_cove.test.ts` | 1.0 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs20_oasis.test.ts` | 1.0 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `balance/w_pst.test.ts` | 0.9 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_ert_d.test.ts` | 0.8 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_wnd_d2.test.ts` | 0.8 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `data/cgChests.test.ts` | 0.8 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/siteFix1210.test.ts` | 0.8 | fast | verify | Classic-site construction / design rule |  |
| `data/siteTexturesClassic.test.ts` | 0.8 | fast | verify | Classic-site construction / design rule |  |
| `progression/wrapWorld.test.ts` | 0.8 | fast | verify | quest verifier on the real world or its own machinery |  |
| `sites/cs22_cairnmoor.test.ts` | 0.8 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `balance/w_elf_o.test.ts` | 0.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_fir_d2.test.ts` | 0.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_ord_o.test.ts` | 0.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_wat_d.test.ts` | 0.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_wat_o.test.ts` | 0.7 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `data/arProps.test.ts` | 0.7 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/overworldZoneCoverage.test.ts` | 0.7 | fast | verify | no walking cell falls to the act-1 table (balance) | judgement |
| `data/siteBosses.test.ts` | 0.7 | fast | verify | Classic-site construction / design rule |  |
| `data/siteWorld.test.ts` | 0.7 | fast | verify | Classic-site construction / design rule |  |
| `data/worldSpots.test.ts` | 0.7 | fast | verify | world-generation geography property |  |
| `progression/worldAnchors.test.ts` | 0.7 | fast | verify | quest verifier on the real world or its own machinery |  |
| `sites/cs14_ember.test.ts` | 0.7 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs23_windworks.test.ts` | 0.7 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `balance/w_a1_t.test.ts` | 0.6 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_elf_d.test.ts` | 0.6 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `balance/w_fir_d1.test.ts` | 0.6 | fast | verify | seeded balance sweep (bounds, curve) |  |
| `data/kneelData.test.ts` | 0.6 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/siteMaterials.test.ts` | 0.6 | fast | verify | Classic-site construction / design rule |  |
| `data/siteMechanicsVisible.test.ts` | 0.6 | fast | verify | Classic-site construction / design rule |  |
| `quest/playtestFxA.test.ts` | 0.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `sites/cs05_barrow.test.ts` | 0.6 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs06_moonwell.test.ts` | 0.6 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs17_eyrie.test.ts` | 0.6 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs19_galleon.test.ts` | 0.6 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/a1/a1_t_town.test.ts` | 0.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/elf/elf_t_town.test.ts` | 0.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/fire/fir_t_town.test.ts` | 0.6 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/dungeonNpcs.test.ts` | 0.5 | fast | verify | no NPC past a dungeon entry (design rule) | judgement |
| `data/origChests.test.ts` | 0.5 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/gearBands.test.ts` | 0.5 | fast | verify | gear stat bands (balance) | judgement |
| `data/mode7Atlas.test.ts` | 0.5 | fast | verify | a stale Mode 7 atlas draws an old world in flight (visual, not play) | judgement |
| `data/siteCraft2.test.ts` | 0.5 | fast | verify | Classic-site construction / design rule |  |
| `data/siteStatePairs.test.ts` | 0.5 | fast | verify | Classic-site construction / design rule |  |
| `data/wlArtFixes.test.ts` | 0.5 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `rendering/legionArt.test.ts` | 0.5 | fast | verify | committed hero / monster art pixels |  |
| `sites/cs01_crypt.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs11_mire.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs13_mistwood.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs15_frost.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs18_hermit.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs24_vaults.test.ts` | 0.5 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `data/classicPropsA.test.ts` | 0.4 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/piranha.test.ts` | 0.4 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/siteTexturesCs3.test.ts` | 0.4 | fast | verify | Classic-site construction / design rule |  |
| `data/siteTexturesCs4.test.ts` | 0.4 | fast | verify | Classic-site construction / design rule |  |
| `data/skyCastleDepth.test.ts` | 0.4 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/spellLearnLists.test.ts` | 0.4 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/worldBridges.test.ts` | 0.4 | fast | verify | world-generation geography property |  |
| `data/worldPatchBeacon.test.ts` | 0.4 | fast | verify | the beacon causeway patch (gameplay, but proved by sites) | judgement |
| `rendering/barbarianArt.test.ts` | 0.4 | fast | verify | committed hero / monster art pixels |  |
| `rendering/clericArt.test.ts` | 0.4 | fast | verify | committed hero / monster art pixels |  |
| `rendering/darkFighterArt.test.ts` | 0.4 | fast | verify | committed hero / monster art pixels |  |
| `rendering/hunterArt.test.ts` | 0.4 | fast | verify | committed hero / monster art pixels |  |
| `rendering/roninArt.test.ts` | 0.4 | fast | verify | committed hero / monster art pixels |  |
| `sites/cs04_hollow.test.ts` | 0.4 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs10_undercroft.test.ts` | 0.4 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/siteDistance.test.ts` | 0.4 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/a1/a1_o_sites.test.ts` | 0.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_t_melmond.test.ts` | 0.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/fire/fireWorld.test.ts` | 0.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/water/wat_t_onrac.test.ts` | 0.4 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/arNpcArt.test.ts` | 0.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/deepmineDepth.test.ts` | 0.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/longBeds.test.ts` | 0.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/siteTexturesIce.test.ts` | 0.3 | fast | verify | Classic-site construction / design rule |  |
| `data/textureSizes.test.ts` | 0.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/townThemes.test.ts` | 0.3 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `progression/nw2Hike.test.ts` | 0.3 | fast | verify | quest verifier on the real world or its own machinery |  |
| `sites/mainBoss.test.ts` | 0.3 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/a1/a1Sites.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/a1/a1Walks.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_o_world.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/elf/elf_o_world.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/ordeal/ord_o_world.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/water/wat_o_world.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_o_world.test.ts` | 0.3 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/canoeGorges.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/harbours.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/hwAtlas.test.ts` | 0.2 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/northHikes.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/siteEdges.test.ts` | 0.2 | fast | verify | Classic-site construction / design rule |  |
| `data/siteTexturesCs2Rebuild.test.ts` | 0.2 | fast | verify | Classic-site construction / design rule |  |
| `data/worldFords.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/worldGates.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/worldRanges.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `data/worldSource.test.ts` | 0.2 | fast | verify | world-generation geography property |  |
| `progression/exploreTour.test.ts` | 0.2 | fast | verify | quest verifier on the real world or its own machinery |  |
| `rendering/lanceAtlas.test.ts` | 0.2 | fast | verify | committed hero / monster art pixels |  |
| `sites/crackStep.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/cs02_rotting_row.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/ice.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/mirageDoors.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/rails.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/siteBoss.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/siteGates.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/siteSolver.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `sites/tideSolver.test.ts` | 0.2 | fast | verify | per-site solver proof (npm run sites stays in the gate) |  |
| `quest/a1/a1Pins.test.ts` | 0.2 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/past/pst_sites.test.ts` | 0.2 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/bedLong.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/chaosOrbit.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/classFieldSheets.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/dwNpcArt.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/efSmoothRule.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/origManifest.test.ts` | 0.1 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/origShops.test.ts` | 0.1 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/fxeHints.test.ts` | 0.1 | fast | verify | story / hint content rule |  |
| `data/herbChainHints.test.ts` | 0.1 | fast | verify | story / hint content rule |  |
| `data/heroProfiles.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/keepBats.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/msrSheets.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/npcSheets202612.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/rosterStats.test.ts` | 0.1 | fast | verify | Fidelity table (content matches the NES original) |  |
| `data/setPieces.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/townDress.test.ts` | 0.1 | fast | verify | committed art / sheet property (pixels, palettes, cuts, sizes) |  |
| `data/townLandmarks.test.ts` | 0.1 | fast | verify | story / hint content rule |  |
| `quest/designNotes.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/earth/ert_d_cavern.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/elf/hazardPath.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/fire/fir_d1_sites.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/fire/hazardPath.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_d1_tower.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_d2_sites.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_o_lufenia.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `quest/wind/wnd_t_gaia.test.ts` | 0.1 | fast | verify | region walk: a stage replays through the verifier (completability) |  |
| `data/passWAnchors.test.ts` | 0.0 | fast | verify | world-generation geography property |  |

## play (432 files)

| File | s (2 w) | Was | Suite | Why | Call |
|---|---|---|---|---|---|
| `data/sites.test.ts` | 30.6 | fast | play | sites.yaml valid; every site map compiled with its door, exit and transitions |  |
| `scenes/bestiary/BestiaryScene.test.ts` | 19.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiarySceneForms.test.ts` | 12.0 | fast | play | unit / scene / system test of game code |  |
| `data/assetCoverage.test.ts` | 7.9 | fast | play | every class, NPC sprite, enemy and sound has an asset |  |
| `scenes/Act1Blockers.test.ts` | 4.2 | fast | play | unit / scene / system test of game code |  |
| `data/walkBehind.test.ts` | 4.0 | fast | play | walk-behind collision on every tall prop (collision, but a design rule) | judgement |
| `data/chestText.test.ts` | 3.2 | fast | play | chest pickup lines resolve |  |
| `data/bestiaryData.test.ts` | 2.9 | fast | play | bestiary entries resolve |  |
| `data/crossFileValidation.test.ts` | 2.4 | fast | play | cross-file id references (a bad id crashes at runtime) |  |
| `data/heroSpriteNpcs.test.ts` | 2.2 | fast | play | NPC sprites exist in the atlas |  |
| `data/musicMap.test.ts` | 2.1 | fast | play | every place resolves a track |  |
| `scenes/bestiary/bestiaryCentre.test.ts` | 2.1 | fast | play | unit / scene / system test of game code |  |
| `systems/actOneEncounters.test.ts` | 1.9 | fast | play | unit / scene / system test of game code |  |
| `data/actOneDialog.test.ts` | 1.8 | fast | play | act-1 dialog resolves on its flags |  |
| `data/chaosForms.test.ts` | 1.7 | fast | play | Chaos form chain data valid |  |
| `data/roomStairs.test.ts` | 1.7 | fast | play | a stair in a room is never masked (unplayable room) |  |
| `scenes/ExplorationReentry.test.ts` | 1.7 | fast | play | unit / scene / system test of game code |  |
| `systems/worldRevalidate.test.ts` | 1.7 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/fieldRooms.test.ts` | 1.7 | fast | play | unit / scene / system test of game code |  |
| `core/mapValidators.test.ts` | 1.6 | fast | play | unit / scene / system test of game code |  |
| `data/mapVariants.test.ts` | 1.6 | fast | play | map variants load |  |
| `data/mapNames.test.ts` | 1.5 | fast | play | every map has its HUD / save name |  |
| `data/obtainability.test.ts` | 1.5 | fast | play | every item can be obtained |  |
| `systems/canoeWorldOnly.test.ts` | 1.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/BattleScene.test.ts` | 1.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/lanceScreenFit.test.ts` | 1.4 | fast | play | unit / scene / system test of game code |  |
| `systems/harbourRevalidate.test.ts` | 1.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/patchFlow.test.ts` | 1.1 | fast | play | unit / scene / system test of game code |  |
| `scenes/ShopScene.test.ts` | 1.1 | fast | play | unit / scene / system test of game code |  |
| `systems/EncounterStepFilter.test.ts` | 1.1 | fast | play | unit / scene / system test of game code |  |
| `data/corneliaLayout.test.ts` | 1.0 | fast | play | Cornelia connects |  |
| `data/deepmineRift.test.ts` | 1.0 | fast | play | the Rift crossing is walkable (a soft-lock if not, but solver-proved too) | judgement |
| `scenes/ExplorationScene.test.ts` | 1.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/TitleScene.test.ts` | 1.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/actionFx.test.ts` | 1.0 | fast | play | unit / scene / system test of game code |  |
| `data/rosterCoverage.test.ts` | 0.9 | fast | play | every enemy in a formation has a sheet |  |
| `ui/SpellSelectionUI.test.ts` | 0.9 | fast | play | unit / scene / system test of game code |  |
| `battle/Retarget.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `battle/helplessCommandSkip.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `battle/nextActorLosesTurn.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `data/overworldLayout.test.ts` | 0.8 | fast | play | world map loads, tomb and bridge reachable |  |
| `rendering/BakedMapRenderer.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/BattleAnimationController.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/retestFlow.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/water.test.ts` | 0.8 | fast | play | unit / scene / system test of game code |  |
| `battle/BlindSilence.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `battle/actionIds.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `battle/tickMessageOrder.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `rendering/bakedStreaming.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `scenes/EquipScene.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `scenes/TransitionEffect.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldRulesBerths.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/dataEnemyAi.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `scenes/debugSandbox/DebugSandboxScene.test.ts` | 0.7 | fast | play | unit / scene / system test of game code |  |
| `data/kitsYaml.test.ts` | 0.6 | fast | play | kits reference real items |  |
| `scenes/loadRevalidate.test.ts` | 0.6 | fast | play | unit / scene / system test of game code |  |
| `systems/DebugScenarioBattle.test.ts` | 0.6 | fast | play | unit / scene / system test of game code |  |
| `systems/debugSandboxBattle.test.ts` | 0.6 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldRules.test.ts` | 0.6 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/fxBigBoxes.test.ts` | 0.6 | fast | play | unit / scene / system test of game code |  |
| `battle/BossAITargeting.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `battle/BossPhase.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `battle/enemyAiPattern.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `battle/spellEffectsLate.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `battle/statusProtect.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `core/enemyRosterValidation.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `entities/partyTargets.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `data/aeronautClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/apothecaryClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/arquebusierClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/automatonClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/barbarianClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/bardClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/beastmasterClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/clericClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/clockmakerClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/dancerClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/darkFighterClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/diverClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/encounterChance.test.ts` | 0.5 | fast | play | every map has an encounter chance (the original's rates: balance, but a missing value breaks rolls) | judgement |
| `data/fencerClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/gravityClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/hunterClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/jesterClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/lanceClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/legionClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/roninClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/runeKnightClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/scholarClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/shamanClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/shieldmaidenClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/tinkerClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/warlockClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `data/witchHunterClass.test.ts` | 0.5 | fast | play | class data: copyOf, upgrades, gear lists (a bad entry breaks party creation) |  |
| `scenes/ItemMenuScene.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/SaveLoadSlots.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `systems/debugScenarioEnemyHp.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `systems/patches.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `systems/pickupText.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `systems/scenarioSpawns.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `systems/worldSteps.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/heavyGlint.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Activation.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Fallback.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Parity.test.ts` | 0.5 | fast | play | unit / scene / system test of game code |  |
| `battle/openingRound.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `data/act1Flow.test.ts` | 0.4 | fast | play | act-1 story flags in order |  |
| `data/castleLayout.test.ts` | 0.4 | fast | play | castle maps connect |  |
| `data/chaosScenarios.test.ts` | 0.4 | fast | play | Chaos scenarios load |  |
| `data/origItems.test.ts` | 0.4 | fast | play | item data valid |  |
| `data/rooms.test.ts` | 0.4 | fast | play | room tables match the compiled maps |  |
| `data/worldWrap.test.ts` | 0.4 | fast | play | the world map is wrapped (runtime reads it) |  |
| `integration/battle.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `rendering/colossusAssets.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/CutsceneConfirmHoldOff.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/EquipSlots.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/NpcWander.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/blockedRefusal.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/equipHands.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/wrapField.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `systems/FieldMusic.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `systems/houseItem.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `systems/retiredMaps.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `systems/worldReset.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/EnemyLayoutAi.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/glintVisible.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/runAwayScene.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/debugMenu/DebugMenuScene.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/debugSandbox/sandboxModel.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/npcPatchFade.test.ts` | 0.4 | fast | play | unit / scene / system test of game code |  |
| `battle/armourResist.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/attackStatus.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/boostsBattle.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/bossForms.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/cgGear.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/classicStatus.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/confusion.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/origBonus.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/itemCast.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `core/SceneManager.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `core/schemaValidationFx.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `entities/EquipmentRules.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `entities/SpellChargeRules.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `entities/chargeCaps.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `entities/fieldLeader.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `entities/handsSlot.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `data/interludes.test.ts` | 0.3 | fast | play | interlude scripts valid |  |
| `data/spellOrder.test.ts` | 0.3 | fast | play | spell data valid |  |
| `rendering/BattleArtPages.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `rendering/streamWindow.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/AirshipFirstConfirm.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/BattleFlash.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/BoostsScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldInspect.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldLeaderScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldMagic.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldMenuScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldOrderScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/MagicShopScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/NpcPresenceRefresh.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/PartyCreationNaming.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/PartyCreationScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/PartyCreationTyping.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/ShopComparison.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/ShopDetailPanel.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/StatusScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/boostsField.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/classCopyNote.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/closedShop.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/gateNoBounce.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/BattleTrigger.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/LevelUpNotification.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/SaveCompatT4.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/bestiarySeen.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldLeaderSave.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldPoison.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/pickScenario.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/saveStatusRule.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `systems/saveWorldReset.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `ui/PartyPanel.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryFit.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryForms.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryProduction.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryStill.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/AiEnemyView.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/ColossusView.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/activeHeroLateArt.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battleLayers.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusAnchors.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusContract.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusEntries.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusNumbers.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusOrbits.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusSlamMotion.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusStatusRow.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusTargetLabel.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusTextures.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/colossusWorld.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/drawOrder.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyAnimPreviewColossus.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/floatingNumberPlacement.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/formChangeView.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/formInterlude.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/kneelView.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/lineInterlude.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/presentedState.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/roundFormChange.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/skyDim.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/spawnOverlap.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/statusIntegration.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/turnListFit.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/cs3Mechanics.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/lava.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/wind.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Cold.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Heading.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Props.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Tilt.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7TiltScene.test.ts` | 0.3 | fast | play | unit / scene / system test of game code |  |
| `battle/BattleStateMachine.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/CombatStats.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/EnemyAI.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/MagicDamage.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/SpellExecutor.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/colossusSlam.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `battle/enemyHp.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `core/AssetLoader.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `core/diagnostics.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `core/schemaValidationRooms.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/Character.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/NPC.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/PlayerController.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/PlayerQuickTap.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/npcIdleAnim.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/playerForced.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `entities/playerWrap.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `data/debugSandbox.test.ts` | 0.2 | fast | play | the dev sandbox loads |  |
| `rendering/BattleArt.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/BattleArtRaise.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/Camera.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/CharacterAtlas.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/FadeOverlay.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/Performance.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/PlaceholderTextures.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/SpriteAnimation.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/TilemapRenderer.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/cameraShake.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/depthLayers.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/hiresSheets.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/kneelAtlas.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/sheetScale.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `rendering/wrapImages.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/ConfigScene.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/FieldMenuSaveEnabled.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/GameOverScene.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/InnScene.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/OpeningSequence.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/PartyCreationRestart.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/classPreviewAnchor.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/fieldVehicleArt.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/DialogManager.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/MapEntrances.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/MapLoader.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/NPCInteraction.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/battleTriggerForms.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/boostsSave.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/clinic.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/cutsceneStage.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldRulesCold.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldTravel.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/forcedPath.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/guardedChest.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/hazards.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/npcNoSprite.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/npcPlacements.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/npcTakeGold.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/npcTrade.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `systems/vehicles.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/ControlsHint.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/ControlsHintStorage.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/DialogBox.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/FieldHUD.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/HelpWindow.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/ItemSelectionUI.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/Menu.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/NESFont.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/NameEntryGrid.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/NameEntryTyping.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/QuantitySelector.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/TextRenderer.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `ui/Window.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `src/systems/__tests__/ItemEffects.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/BattleDisplayManager.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/BattleFieldTargeting.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/BattlePartyPanel.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/actorTint.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battleMessageUtils.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battlePacing.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battleStage.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battleTiming.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyAnimPreview.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyPoseFlow.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/heroBodyParity.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/lostTurnFlow.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/meleeEdge.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/partySpritePosition.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/poseCues.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/screenShake.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/statusFx.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/stoneTextures.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/debugMenu/debugMenuModel.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/FieldAmbient.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/FieldPlayer.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/cutsceneFight.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/fieldDark.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/fieldSites.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/fieldSitesTide.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/flame.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/flameFlag.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/parkedWrap.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/warp.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/flightBillboards.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Math.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Teardown.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Wrap.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/nearDetail.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/pilotCellPx.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/pilotPresets.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/propMath.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/worldAtlas.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/weapon/heroWeaponScene.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/weapon/hwPure.test.ts` | 0.2 | fast | play | unit / scene / system test of game code |  |
| `core/viteConfig.test.ts` | 0.1 | fast | play | unit / scene / system test of game code |  |
| `data/bossSpans.test.ts` | 0.1 | fast | play | boss spans drawn (art + collision) | judgement |
| `data/castleStairs.test.ts` | 0.1 | fast | play | castle stairs lead somewhere |  |
| `data/crystalExits.test.ts` | 0.1 | fast | play | every crystal altar has its exit pad (no soft-lock) |  |
| `data/descriptions.test.ts` | 0.1 | fast | play | every item has help text |  |
| `data/enemyAttack.test.ts` | 0.1 | fast | play | enemy attack data valid |  |
| `data/questCeilings.test.ts` | 0.1 | fast | play | file-size rule (hygiene) |  |
| `data/questData.test.ts` | 0.1 | fast | play | quest.yaml loads |  |
| `data/rosterData.test.ts` | 0.1 | fast | play | enemy stats derived |  |
| `data/spellEffects.test.ts` | 0.1 | fast | play | spell effects valid |  |
| `data/templeLayout.test.ts` | 0.1 | fast | play | temple map connects |  |
| `systems/safeSpawnModes.test.ts` | 0.1 | fast | play | unit / scene / system test of game code |  |
| `systems/worldWrap.test.ts` | 0.1 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryModel.test.ts` | 0.1 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/cloudMath.test.ts` | 0.1 | fast | play | unit / scene / system test of game code |  |
| `accessibility.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `tiers.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/BattleCommands.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/BattleOutcome.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/BossAI.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/BossBattle.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/DamageFormula.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/Elements.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/SpellEffects.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/StatusEffects.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `battle/TurnOrder.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/AudioManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/Boosts.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/DataLoader.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/EventBus.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/GameFlags.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/GameFlagsDelete.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/InputManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/InputManagerTyping.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/Settings.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/audioEvents.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/bestiaryValidation.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/schemaValidation.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/schemaValidationEq.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `core/schemaValidationT6.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `entities/CharacterBuffs.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `entities/Inventory.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `entities/MovementModes.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `entities/PartyManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `data/fileCeilings.test.ts` | 0.0 | fast | play | file-size rule (hygiene) |  |
| `data/mode7Ceilings.test.ts` | 0.0 | fast | play | file-size rule (hygiene) |  |
| `data/statusVisuals.test.ts` | 0.0 | fast | play | status icons exist |  |
| `rendering/BattleBackground.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `rendering/CollisionMap.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `rendering/MonsterPages.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/BattleBackdrop.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/airshipHeading.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/fieldMusic.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/shipHeading.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scripts/checkBounds.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/BattleRetry.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/ClassUpgradeSystem.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/CutsceneManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/CutsceneRegistry.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/EncounterStepMode.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/EncounterSystem.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/EncounterTable.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/ItemEffects.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/MapTransition.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/SaveManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/VehicleManager.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/battleRetryVehicles.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/chestGold.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/conditionalDialog.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/cutsceneMusic.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/endGame.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/fieldRulesTide.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/inspectOutcome.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/renamedFlags.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/sequenceStep.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `systems/spotVehicles.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `ui/labels.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `ui/uiSounds.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `src/data/__tests__/ItemRegistry.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `src/systems/__tests__/EncounterRng.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `src/ui/__tests__/textUtils.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryAnim.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/bestiary/bestiaryCeilings.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/EnemyPoseController.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/attackChoreography.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/battleDevClock.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyAttackTables.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyChoreography.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/enemyKneel.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/heroBodySites.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/kneelChoreography.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/kneelRise.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/partyPose.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/battle/runAwayChoreography.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/exploration/whiteout.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/flightStats.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `scenes/mode7/mode7Toggle.test.ts` | 0.0 | fast | play | unit / scene / system test of game code |  |
| `helpers/yamlParseCache.test.ts` | new | - | play | the yaml parse cache the play tier reads (TS2-1) | |
| `helpers/pngAlpha.test.ts` | new | - | play | the PNG reader's unfilter and memo (TS2-2) | |
| `data/wipDir.test.ts` | new | - | play | every output path goes through TF_WIP_DIR; no code names the old scratch folder (closeout) | |
