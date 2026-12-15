/**
 * The test tiers (AGENTS.md "Testing"; pass TST, the play / verify split of TS2, docs/TEST_SPEED_PLAN_2.md 6).
 * `vitest.workspace.ts` builds three projects from these lists:
 * - `play`: every test file not matched below (`npm run test:play`, part of `npm run play`, the per-merge gate): the
 *   tests that catch broken play (a crash, a bad reference, a missing asset, a map that does not load or connect, a
 *   broken save);
 * - `verify`: the files matched by VERIFY_DIRS or listed in VERIFY_GROUPS (design properties: completability, balance,
 *   geography, site rules, art pixels, FF1 fidelity), run by `npm run verify` (scripts/verify.sh, nightly);
 * - `world`: the heavy files of HEAVY_TESTS (also in `npm run verify`).
 * `npm run test:fast` = play + verify (the old fast tier); `npm run test:full` (and `npm test`) runs all three.
 * A file that is not matched is `play`; the timing reporter (tests/timingReporter.ts) fails a run in which a play file
 * takes longer than FAST_FILE_BUDGET_S.
 */

/** Repository-relative paths of the heavy test files, each with the reason it is heavy. */
export const HEAVY_TESTS: ReadonlyArray<{ file: string; why: string }> = [
  {
    file: 'tests/progression/questMutateWorld.test.ts',
    why: 'the real-world mutation suite (`npm run quest -- --mutate`), plain and --strict, through the mutation cache '
      + '(docs/TEST_SPEED_PLAN.md 4): a cache hit takes about 3 min (the live audit), a miss runs the parallel suite live '
      + '(about 13 min at 6 workers, 20 at the 4 workers of vitest)',
  },
  {
    file: 'tests/progression/questGraph.test.ts',
    why: 'the real world\'s proofs (a)-(c) at collect time: 35 s on pass W\'s 192x192 world (311,272 states), 170 s on '
      + 'the 256x256 NW world (1,291,102 states; NW-5), over the fast budget',
  },
];

export const HEAVY_FILES: readonly string[] = HEAVY_TESTS.map((t) => t.file);

/**
 * The slowest a play-tier file may be, in seconds of collect + setup + run. Measured at TST under 2 workers: the
 * slowest fast file is questGraph.test.ts at 35 s (the real world's proofs (a)-(c)), the next questLate.test.ts at
 * 10 s. Override with TEST_FILE_BUDGET_S (0 turns the guard off, e.g. on a heavily loaded host).
 */
export const FAST_FILE_BUDGET_S = 90;

/** Whole directories of verify tests (vitest globs). */
export const VERIFY_DIRS: readonly string[] = [
  'tests/progression/**', // the quest verifier on the real world, and its own machinery
  'tests/quest/**', // the region walks: each stage replays through the verifier (completability)
  'tests/balance/**', // the seeded balance sweeps
  'tests/sites/**', // the per-site solver proofs (`npm run sites` stays in `npm run play`)
];

/** The verify files outside VERIFY_DIRS, grouped by why they prove design rather than playability. */
export const VERIFY_GROUPS: ReadonlyArray<{ why: string; files: readonly string[] }> = [
  {
    why: 'committed hero / monster art pixels',
    files: [
      'tests/rendering/aeronautArt.test.ts', 'tests/rendering/apothecaryArt.test.ts',
      'tests/rendering/arquebusierArt.test.ts', 'tests/rendering/automatonArt.test.ts',
      'tests/rendering/barbarianArt.test.ts', 'tests/rendering/bardArt.test.ts',
      'tests/rendering/beastmasterArt.test.ts', 'tests/rendering/clericArt.test.ts',
      'tests/rendering/clockmakerArt.test.ts', 'tests/rendering/dancerArt.test.ts',
      'tests/rendering/darkFighterArt.test.ts', 'tests/rendering/diverArt.test.ts',
      'tests/rendering/fencerArt.test.ts', 'tests/rendering/gravityArt.test.ts', 'tests/rendering/heroFacing.test.ts',
      'tests/rendering/hunterArt.test.ts', 'tests/rendering/jesterArt.test.ts', 'tests/rendering/lanceAtlas.test.ts',
      'tests/rendering/legionArt.test.ts', 'tests/rendering/monsterAnchors.test.ts',
      'tests/rendering/overflowPage.test.ts', 'tests/rendering/roninArt.test.ts',
      'tests/rendering/runeKnightArt.test.ts', 'tests/rendering/scholarArt.test.ts',
      'tests/rendering/shamanArt.test.ts', 'tests/rendering/shieldmaidenArt.test.ts',
      'tests/rendering/tinkerArt.test.ts', 'tests/rendering/warlockArt.test.ts',
      'tests/rendering/witchHunterArt.test.ts',
    ],
  },
  {
    why: 'committed art / sheet property (pixels, palettes, cuts, sizes)',
    files: [
      'tests/data/arNpcArt.test.ts', 'tests/data/arProps.test.ts', 'tests/data/bedLong.test.ts',
      'tests/data/chaosOrbit.test.ts', 'tests/data/classFieldSheets.test.ts', 'tests/data/classicPropsA.test.ts',
      'tests/data/deepmineDepth.test.ts', 'tests/data/dwNpcArt.test.ts', 'tests/data/efSmoothRule.test.ts',
      'tests/data/heroProfiles.test.ts', 'tests/data/hwAtlas.test.ts',
      // pass HW P2 repairs D and E: the hand redraws' rebuild / frame manifest and the bridge-row / summary-crop
      // selftests over the committed @hw sheets (art pipeline checks, like hwAtlas and bedLong)
      'tests/data/hwBatchD.test.ts', 'tests/data/hwBridgeRows.test.ts', 'tests/data/keepBats.test.ts',
      // D-HW36: the review twin (hero_hw_poses / hero_hw_ground, Python) places weapons as HeroWeaponView does
      'tests/data/hwGroundParity.test.ts',
      // HW-S (the sword hold): the same twins agree on a blade hold, on a fixture sheet built off the tree by the
      // real atlas build (hero_hw_atlas / hero_hw_blade, Python)
      'tests/data/hwBladeHoldParity.test.ts',
      // HW-F (the weapon families): the same twins agree on several hold tables a sheet (a hold group's planted,
      // mid-grip and `<frame>@<animation>` rows), on a fixture sheet built off the tree by the real atlas build
      'tests/data/hwHoldGroupParity.test.ts',
      // H9 (hw-weapons-v4): the weapon visibility check V1 over the committed @hw sheets and its missed-case selftest
      'tests/data/hwVisible.test.ts',
      'tests/data/kneelData.test.ts', 'tests/data/landmarkArt.test.ts', 'tests/data/longBeds.test.ts',
      'tests/data/msrSheets.test.ts', 'tests/data/npcSheets202612.test.ts', 'tests/data/piranha.test.ts',
      'tests/data/ptNpcArt.test.ts', 'tests/data/setPieces.test.ts', 'tests/data/skyCastleDepth.test.ts',
      'tests/data/textureSizes.test.ts', 'tests/data/townDress.test.ts', 'tests/data/townThemes.test.ts',
      'tests/data/wlArtFixes.test.ts',
    ],
  },
  {
    why: 'Classic-site construction / design rule',
    files: [
      'tests/data/siteBossLook.test.ts', 'tests/data/siteBosses.test.ts', 'tests/data/siteClues.test.ts',
      'tests/data/siteCraft.test.ts', 'tests/data/siteCraft2.test.ts', 'tests/data/siteEdges.test.ts',
      'tests/data/siteFix1210.test.ts', 'tests/data/siteGraves.test.ts', 'tests/data/siteMaterials.test.ts',
      'tests/data/siteMechanicsVisible.test.ts', 'tests/data/siteOpenings.test.ts', 'tests/data/siteProps.test.ts',
      'tests/data/siteStatePairs.test.ts', 'tests/data/siteTables.test.ts', 'tests/data/siteTextures.test.ts',
      'tests/data/siteTexturesClassic.test.ts', 'tests/data/siteTexturesCs2Rebuild.test.ts',
      'tests/data/siteTexturesCs3.test.ts', 'tests/data/siteTexturesCs4.test.ts',
      'tests/data/siteTexturesIce.test.ts', 'tests/data/siteTreasure.test.ts', 'tests/data/siteWorld.test.ts',
    ],
  },
  {
    why: 'world-generation geography property',
    files: [
      'tests/data/canoeGorges.test.ts', 'tests/data/dockTowns.test.ts', 'tests/data/ff1LegsAgree.test.ts',
      'tests/data/harbours.test.ts', 'tests/data/northHikes.test.ts', 'tests/data/passWAnchors.test.ts',
      'tests/data/worldBridges.test.ts', 'tests/data/worldFords.test.ts', 'tests/data/worldGates.test.ts',
      'tests/data/worldRanges.test.ts', 'tests/data/worldSource.test.ts', 'tests/data/worldSpots.test.ts',
    ],
  },
  {
    why: 'FF1 fidelity table (content matches NES FF1)',
    files: [
      'tests/data/cgChests.test.ts', 'tests/data/ff1Chests.test.ts', 'tests/data/ff1Manifest.test.ts',
      'tests/data/ff1Shops.test.ts', 'tests/data/rosterStats.test.ts', 'tests/data/spellLearnLists.test.ts',
    ],
  },
  {
    why: 'story / hint content rule',
    files: [
      'tests/data/elfheimElves.test.ts', 'tests/data/fxeHints.test.ts', 'tests/data/herbChainHints.test.ts',
      'tests/data/townLandmarks.test.ts',
    ],
  },
  {
    why: 'a stale Mode 7 atlas draws an old world in flight (visual, not play)',
    files: [
      'tests/data/mode7Atlas.test.ts',
    ],
  },
  {
    why: 'act-1 prices and rewards (balance)',
    files: [
      'tests/data/actOneBalance.test.ts',
    ],
  },
  {
    why: 'art geometry of every melee strike',
    files: [
      'tests/scenes/battle/meleeContact.test.ts',
    ],
  },
  {
    why: 'art geometry of every travel frame',
    files: [
      'tests/scenes/battle/enemyTravel.test.ts',
    ],
  },
  {
    why: 'art geometry of tier-scale sheets',
    files: [
      'tests/scenes/battle/tierHTravel.test.ts',
    ],
  },
  {
    why: 'every atlas sheet x every frame under the message window (art geometry)',
    files: [
      'tests/scenes/battle/lungeClearance.test.ts',
    ],
  },
  {
    why: 'every bestiary enemy is met somewhere (content)',
    files: [
      'tests/scenes/bestiary/bestiaryReach.test.ts',
    ],
  },
  {
    why: 'every debug scenario starts on a free cell (dev tool, not the game)',
    files: [
      'tests/systems/DebugScenarioField.test.ts',
    ],
  },
  {
    why: 'gear stat bands (balance)',
    files: [
      'tests/data/gearBands.test.ts',
    ],
  },
  {
    why: 'habitat lines over every compiled map (content)',
    files: [
      'tests/scenes/bestiary/bestiaryHabitats.test.ts',
    ],
  },
  {
    why: 'kit gear is buyable or found (balance)',
    files: [
      'tests/data/kitSources.test.ts',
    ],
  },
  {
    why: 'monster display sizes (art)',
    files: [
      'tests/data/efSizes.test.ts',
    ],
  },
  {
    why: 'no NPC past a dungeon entry (design rule)',
    files: [
      'tests/data/dungeonNpcs.test.ts',
    ],
  },
  {
    why: 'no walking cell falls to the act-1 table (balance)',
    files: [
      'tests/data/overworldZoneCoverage.test.ts',
    ],
  },
  {
    why: 'pinned cells did not move (design pins)',
    files: [
      'tests/data/classicPins.test.ts',
    ],
  },
  {
    why: 'site flags never gate the main quest (verifier scope)',
    files: [
      'tests/data/siteFlagsItems.test.ts',
    ],
  },
  {
    why: 'the --check rebuild cache (Python)',
    files: [
      'tests/helpers/rebuildCache.test.ts',
    ],
  },
  {
    why: 'the beacon causeway patch (gameplay, but proved by sites)',
    files: [
      'tests/data/worldPatchBeacon.test.ts',
    ],
  },
];

export const VERIFY_FILES: readonly string[] = VERIFY_GROUPS.flatMap((g) => g.files);
/** Everything that is not `play`: the verify globs, the verify files and the heavy files. */
export const NOT_PLAY: readonly string[] = [...VERIFY_DIRS, ...VERIFY_FILES, ...HEAVY_FILES];
