/**
 * Pass TD (docs/TECH_DEBT_PLAN.md W0): the direction rules of `src/` and the state measured when the pass began.
 * Both lists only shrink (architecture.test.ts fails on an entry that matches nothing). A key `file -> *` covers
 * every leak of a file that a live feature branch is changing, so that branch may add one without a conflict here;
 * it becomes a per-target entry when the branch has merged.
 */
import type { ImportEdge } from '../helpers/importGraph.js';
/** The top directory of a file of src (`main.ts` for the entry point); '' for a package. */
const area = (path: string): string => (path.startsWith('src/') ? path.split('/')[1] : '');
const TOOLING = new Set(['progression', 'sites']);

/** The direction rule an edge breaks (its text), or null. docs/agents/architecture.md lists them. */
export function brokenRule({ from, to }: ImportEdge): string | null {
  const a = area(from);
  const b = area(to);
  const into = (...dirs: string[]): boolean => dirs.includes(b);
  if (b === 'scenes' && a !== 'scenes' && a !== 'main.ts') return '1 only scenes/ and main.ts import scenes/';
  if (a === 'battle' && (into('rendering', 'ui') || to === 'pixi.js')) return '2 battle/ is rendering-free';
  if (a === 'types' && b !== 'types' && b !== '') return '3 types/ imports only types/ at run time';
  if (a === 'ui' && into('rendering')) return '4 ui/ imports no rendering/';
  if (a === 'core' && into('rendering')) return '5 core/ imports no rendering/';
  if (a === 'core' && from !== 'src/core/Game.ts' && into('systems', 'ui', 'entities', 'data')) {
    return '5 core/ (but Game.ts, the composition root) imports no systems/, ui/, entities/, data/';
  }
  if (a === 'data' && into('entities', 'rendering', 'ui')) return '6 data/ imports no entities/, rendering/, ui/';
  if (a === 'entities' && into('rendering', 'ui')) return '7 entities/ imports no rendering/, ui/';
  if (!TOOLING.has(a) && (TOOLING.has(b) || to.startsWith('node:') || to === 'esbuild')) {
    return '8 the game imports no Node module and no verifier code';
  }
  return null;
}

/** The runtime import cycles left, as member sets. W1 removes the validators, W3 the colossus pair. */
export const KNOWN_CYCLES: string[][] = [
  ['src/core/encounterValidation.ts', 'src/core/enemyRosterValidation.ts', 'src/core/mapValidators.ts',
    'src/core/schemaValidation.ts', 'src/core/schemaValidationAmbient.ts', 'src/core/schemaValidationDepth.ts',
    'src/core/schemaValidationFx.ts', 'src/core/schemaValidationItems.ts', 'src/core/schemaValidationQuest.ts',
    'src/core/schemaValidationRails.ts', 'src/core/schemaValidationRooms.ts', 'src/core/schemaValidationSites.ts',
    'src/core/schemaValidationTide.ts', 'src/core/schemaValidationWind.ts'],
  // the hero frame tables: all three files are on live branches
  ['src/rendering/CharacterAtlas.ts', 'src/rendering/heroSheet.ts', 'src/scenes/battle/weapon/heroFrames.ts'],
  ['src/scenes/battle/colossus/colossusEntries.ts', 'src/scenes/battle/colossus/colossusIndex.ts'],
];
/** The imports against the rules that are left: `from -> to` (or `from -> *`), and why each is still there. */
export const KNOWN_LEAKS = new Map<string, string>([
  ['src/core/DataLoader.ts -> *',
    "the loader validates the item detail labels with the registry's own check; on a live branch"],
  ['src/core/encounterValidation.ts -> src/systems/EncounterTable.ts',
    'W3 moves MAX_FORMATION to core/limits.ts'],
  ['src/core/schemaValidationRooms.ts -> src/systems/fieldRules.ts',
    'a validator that checks a field rule (terrainAllows)'],
  ['src/core/schemaValidationWind.ts -> src/systems/fieldRulesWind.ts',
    'W3 moves the cell limits to core/limits.ts'],
  ['src/data/InterludeRegistry.ts -> src/scenes/battle/formInterlude.ts',
    "interludeProblems compiles a script with the battle view's timing tables"],
  ['src/data/interludeScripts.ts -> src/scenes/battle/colossus/colossusChoreography.ts',
    'BREATH_PX belongs to the colossus choreography'],
  ['src/entities/NPC.ts -> src/rendering/SpriteAnimation.ts',
    'a view object: it owns its sprite animation'],
  ['src/entities/PlayerController.ts -> src/rendering/SpriteAnimation.ts',
    'a view object: it owns its sprite animation and collision map'],
  ['src/entities/PlayerController.ts -> src/rendering/CollisionMap.ts',
    'a view object: it owns its sprite animation and collision map'],
  ['src/rendering/BattleArt.ts -> src/scenes/battle/enemyChoreography.ts',
    'enemyChoreography pulls kneelChoreography with it'],
  ['src/rendering/ColossusArt.ts -> src/scenes/battle/colossus/colossusIndex.ts',
    'the colossus index reads the orbit and status-icon tables of the battle view'],
  ['src/rendering/ColossusArt.ts -> src/scenes/battle/colossus/colossusEntries.ts',
    'the colossus index reads the orbit and status-icon tables of the battle view'],
  ['src/rendering/battleAtlasSlice.ts -> src/scenes/battle/fx/texturePixels.ts',
    'setKnownHead shares the heads map with headOf'],
  ['src/rendering/heroSheet.ts -> *',
    'the hero frame tables live with the weapon view; on three live branches'],
  ['src/rendering/monsterAnchors.ts -> src/scenes/battle/EnemyLayoutAi.ts',
    'W3 moves EnemyLayoutAi.ts to rendering/'],
  ['src/systems/BattleTrigger.ts -> *',
    'it builds the battle and game-over scenes itself; on a live branch'],
  ['src/systems/DebugScenarioLoader.ts -> *',
    'the debug scenarios drive the hero motion preview; on three live branches'],
]);
