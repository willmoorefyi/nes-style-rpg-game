/**
 * Pass F file-size ceilings (docs/FEEDBACK_PLAN_2026-11-14.md, "File-size ceilings"; F0 tests): the monitored battle
 * files stay under their ceilings, and F0's new source files under 250 lines.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';

const lines = (path: string): number => readFileSync(path, 'utf-8').split('\n').length - 1;

const CEILINGS: [string, number][] = [
  ['src/scenes/BattleScene.ts', 594],
  ['src/battle/BattleStateMachine.ts', 560],
  ['src/scenes/battle/BattleAnimationController.ts', 308],
  ['src/scenes/battle/BattleDisplayManager.ts', 249],
  ['src/scenes/battle/EnemyPoseController.ts', 249],
  // pass W (docs/WORLD_PLAN.md 5.1 W1-0a): the contract's growth, and ExplorationScene after the extraction of
  // FieldVehicles.ts and FieldNpcActions.ts (W1-A and W1-B never edit it)
  // pass TD W4: index.ts only re-exports; its declarations are in the domain files of NEW_FILES
  ['src/types/index.ts', 40],
  ['src/scenes/ExplorationScene.ts', 590],
  // PT3-B0: the castle layout script (its barracks and treasury dressing moved to layouts/castle_rooms.py)
  ['assets-src/tools/layouts/castle.py', 360],
];

const NEW_FILES = [
  'src/core/Settings.ts', 'src/core/schemaValidationFx.ts', 'src/types/fxData.ts',
  'src/scenes/battle/battleTiming.ts', 'src/scenes/battle/BattleLayers.ts', 'src/scenes/battle/BattleEnemyList.ts',
  'src/scenes/battle/actorTint.ts', 'src/scenes/battle/battleDevClock.ts', 'src/scenes/battle/presentedState.ts',
  'src/scenes/battle/fx/index.ts', 'src/scenes/ConfigScene.ts', 'src/scenes/debugSandbox/DebugSandboxScene.ts',
  // LM-INT: the ambient field effects and the landmark re-cut tool
  'src/scenes/exploration/FieldAmbient.ts', 'src/core/schemaValidationAmbient.ts', 'src/types/ambient.ts',
  'assets-src/gen/landmark_cut.py', 'assets-src/gen/landmark_pix.py',
  // SMOKE: the volcano smoke (option e of the experiment)
  'src/scenes/exploration/smoke/smokeShapes.ts', 'src/scenes/exploration/smoke/smokeStyles.ts',
  'src/scenes/exploration/smoke/smokeMotion.ts', 'src/scenes/exploration/smoke/SmokeColumn.ts',
  // WL: the boats' waterline blend
  'assets-src/tools/waterline.py',
  // AR-P2: the dungeon props (the re-cut tool, the kit, the placements) and the flame ambient
  'assets-src/gen/prop_cut.py', 'assets-src/gen/prop_spec.py', 'assets-src/tools/kit_props.py',
  'assets-src/tools/ambient_flame.py', 'assets-src/tools/layouts/props_ar.py', 'assets-src/tools/layouts/props_ar_maps.py',
  'src/scenes/exploration/flame/flameMotion.ts', 'src/scenes/exploration/flame/flameStyles.ts',
  'src/scenes/exploration/flame/FlameLight.ts',
  // AR-W2: the town-theme cutter and the towns' theme table
  'assets-src/gen/town_theme_cut.py', 'assets-src/gen/town_theme_pix.py', 'assets-src/gen/town_theme_spec.py',
  'assets-src/tools/layouts/town_theme.py',
  // WR: the world wrap (docs/WORLD_WRAP_PLAN.md 10)
  'src/systems/worldWrap.ts', 'src/rendering/wrapImages.ts', 'src/scenes/exploration/fieldProbe.ts',
  // EF-A: the hi-res monster textures (docs/ENEMY_FEEDBACK_PLAN.md A2-A4) and the atlas stage they extend
  'assets-src/gen/monster_hires.py', 'assets-src/gen/monster_hires_pages.py', 'assets-src/gen/selftest_hires.py',
  'assets-src/gen/monster_atlas.py',
  // int-ef2: the fine scales' crop and the exact texture px
  'assets-src/gen/monster_hires_crop.py', 'src/rendering/texPx.ts',
  // pass CG: the classic rules' modules and the new songs
  'src/battle/attackStatus.ts', 'src/battle/openingRound.ts', 'src/battle/confusion.ts', 'src/systems/fieldPoison.ts',
  'src/scenes/exploration/fieldMusic.ts', 'src/types/classic.ts', 'assets-src/audio/songs_travel.py',
  'assets-src/audio/songs_depths.py', 'assets-src/audio/songs_lairs.py', 'assets-src/audio/songs_heights.py',   // music tranche 6: the depths (songs_caves.py and songs_halls.py now hold only the old songs, unregistered)
  'assets-src/audio/songs_finale.py',      // music tranche 7: the ending (songs_story.py held it before)
  // PT3-B0: castle.py's barracks and treasury dressing
  'assets-src/tools/layouts/castle_rooms.py',
  // PT3-R1: rooms with doors and the no-bounce gate refusal
  'src/types/rooms.ts', 'src/core/schemaValidationRooms.ts', 'src/scenes/exploration/roomState.ts',
  'src/scenes/exploration/FieldRooms.ts', 'src/scenes/exploration/FieldGateRefusal.ts', 'assets-src/tools/rooms_bake.py',
  // pass CS (docs/CLASSIC_SITES_PLAN.md 3.2 G7): the Classic sites' new source files
  'src/types/sites.ts', 'src/core/schemaValidationSites.ts', 'src/systems/fieldRulesSites.ts',
  // CS-3-M: the rails, blinks, mist and the riding cart
  'src/systems/fieldRulesRails.ts', 'src/core/schemaValidationRails.ts', 'src/scenes/exploration/FieldRide.ts',
  'src/scenes/exploration/mist/mistMotion.ts', 'src/scenes/exploration/mist/MistDrift.ts',
  'src/scenes/exploration/FieldSites.ts', 'src/sites/siteSolver.ts', 'src/sites/siteLoad.ts', 'src/sites/siteChecks.ts',
  // CS-1L (docs/CLASSIC_SITES_PLAN.md 9.2a): the lessons' checks (L3 gates, L4 state pairs, L8 routes) and the graph
  'src/sites/siteGraph.ts', 'src/sites/siteGates.ts', 'src/sites/siteRoute.ts', 'src/sites/statePairs.ts',
  // CS-2: M7's dark overlay
  'src/scenes/exploration/FieldDark.ts',
  // playtest fix 2 (CS-L150): the depth layers under the Deepmine's Gap
  'src/types/depth.ts', 'src/core/schemaValidationDepth.ts', 'src/rendering/depthMath.ts', 'src/rendering/DepthLayers.ts',
  'assets-src/tools/depth_bake.py',
  // pass IA (docs/ITEM_ART_PLAN.md 3.5): the card pictures' tools, the loader and the Item menu's picture
  'assets-src/gen/portrait_cut.py', 'assets-src/gen/item_portrait.py', 'assets-src/gen/item_portrait_selftest.py',
  'src/rendering/ItemPortraits.ts', 'src/scenes/itemMenu/ItemMenuPicture.ts',
  // pass TD (docs/TECH_DEBT_PLAN.md): the validators' and limits' leaves, the battle leaves, the domain type files
  'src/core/validationPrimitives.ts', 'src/core/limits.ts', 'src/battle/types.ts', 'src/battle/battleIds.ts',
  'src/scenes/battle/colossus/colossusSpec.ts', 'src/types/scene.ts', 'src/types/content.ts', 'src/types/combat.ts',
  'src/types/npc.ts', 'src/types/map.ts', 'src/types/save.ts',
];

describe('file-size ceilings', () => {
  it.each(CEILINGS)('%s has at most %i lines', (path, max) => {
    expect(lines(path)).toBeLessThanOrEqual(max);
  });

  it.each(NEW_FILES)('%s is under 250 lines', (path) => {
    expect(lines(path)).toBeLessThan(250);
  });

  it('the dev clock stays under 80 lines', () => {
    expect(lines('src/scenes/battle/battleDevClock.ts')).toBeLessThan(80);
  });
});
