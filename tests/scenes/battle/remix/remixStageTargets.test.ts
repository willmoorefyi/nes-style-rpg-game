/**
 * The Remix presenter's target set (the FIR2 report of 2026-12-24): the machine resolves an action before it takes
 * the stage, so the live state already has the action's dead. The effect's targets are who the screen shows alive:
 * an enemy an all-target spell kills gets its flames like one that survives, and the outcome is presented only once
 * the last target's effect has reached its impact frame.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture, TextureSource } from 'pixi.js';
import { RemixStage } from '../../../../src/scenes/battle/remix/remixStage.js';
import { ActionNumbers } from '../../../../src/scenes/battle/actionNumbers.js';
import { CAST_FRAMES } from '../../../../src/scenes/battle/attackChoreography.js';
import { BattleDisplayManager } from '../../../../src/scenes/battle/BattleDisplayManager.js';
import { BattleEffects } from '../../../../src/scenes/battle/BattleEffects.js';
import { ENEMY_WINDOW, STRIP_HEIGHT, STRIP_Y } from '../../../../src/scenes/battle/BattleSceneTypes.js';
import { BattleActionFx, FX_STAGGER } from '../../../../src/scenes/battle/fx/ActionFx.js';
import { noopStatusFx } from '../../../../src/scenes/battle/fx/index.js';
import type { FxAtlasMeta } from '../../../../src/scenes/battle/fx/fxAtlas.js';
import { toFxData } from '../../../../src/scenes/battle/fx/fxDefs.js';
import { FxSource } from '../../../../src/scenes/battle/fx/fxSource.js';
import { validateSpellEffects } from '../../../../src/core/schemaValidationFx.js';
import { StatusTracker } from '../../../../src/battle/StatusEffects.js';
import type { BattleView } from '../../../../src/battle/types.js';
import type { StagedAction } from '../../../../src/battle/remix/remixTurn.js';
import { Character } from '../../../../src/entities/Character.js';
import { battleArt } from '../../../../src/rendering/BattleArt.js';
import { characterAtlas } from '../../../../src/rendering/CharacterAtlas.js';
import { Window } from '../../../../src/ui/Window.js';
import type { EnemyData, SpellData } from '../../../../src/types/index.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { testEnemy, testMageClass } from '../../../helpers/testUtils.js';

afterEach(() => { vi.restoreAllMocks(); });
beforeAll(async () => { await loadRealRegistries(); });

const yaml = <T>(file: string): T => parse(readFileSync(`assets/data/${file}`, 'utf-8')) as T;
const SPELLS = yaml<SpellData[]>('spells.yaml');
const FX = toFxData(validateSpellEffects(yaml('spell-effects.yaml')));
const IMPACT = FX.effects.fire_all.impact;
/** An all-target spell's stage time (assets/data/remix/atb.yaml `stage.all`). */
const ALL_FRAMES = 84;

function source(): FxSource {
  const s = new FxSource();
  s.setData(FX, yaml<EnemyData[]>('enemies.yaml'));
  s.atlas.set(JSON.parse(readFileSync('assets/sprites/battle-fx.json', 'utf-8')) as FxAtlasMeta,
    new Texture({ source: new TextureSource({ width: 1024, height: 1024 }) }));
  return s;
}

/** A black mage's FIR2 on `count` enemies; the action is already resolved and has killed the enemies of `killed`. */
function castFir2(count: number, killed: number[]) {
  vi.spyOn(battleArt, 'isLoaded', 'get').mockReturnValue(true);
  vi.spyOn(battleArt, 'getMonsterFrames').mockReturnValue(null);
  vi.spyOn(characterAtlas, 'hasBattleArt', 'get').mockReturnValue(true);
  const datas = Array.from({ length: count }, () => testEnemy());
  const enemies = datas.map((data, i) => ({ id: `enemy_${i}`, data, currentHp: 8, status: new StatusTracker(), displayName: `Goblin ${i}` }));
  const party = [new Character({ name: 'BLM', classData: testMageClass() })];
  const battle = {
    allEnemies: enemies, allParty: party,
    get livingEnemies() { return enemies.filter((e) => e.currentHp > 0); },
    peekNextAction: () => null,
  } as unknown as BattleView;
  const main = new Container();
  const display = new BattleDisplayManager(main, battle as never, { party, enemies: datas },
    new Window({ x: ENEMY_WINDOW.x, y: STRIP_Y, width: ENEMY_WINDOW.width, height: STRIP_HEIGHT }));
  display.createEnemySprites();
  display.createPartySprites();
  display.updatePartyDisplay();
  const effects = new BattleEffects(main, () => display.enemySprites);
  const fx = new BattleActionFx(display.layers, source());
  const stage = new RemixStage({ battle, display, effects, numbers: new ActionNumbers(battle, display, effects), fx,
    statusFx: noopStatusFx, spells: SPELLS, emit: () => {}, onPresent: () => {} });

  for (const i of killed) enemies[i].currentHp = 0;   // the machine resolved the action as it took the stage
  const action: StagedAction = {
    actorId: 'party_0', isEnemy: false, kind: 'all', seconds: ALL_FRAMES / 60,
    command: { type: 'magic', actorId: 'party_0', spellId: 'fir2' },
    messages: [], missed: false, phase: [],
    damageEvents: enemies.map((e) => ({ targetId: e.id, damage: 8, isHeal: false, isCrit: false })),
  };
  stage.play(action, []);
  /** The frame each target's effect first drew on (fx.spell holds one container a target, in target order). */
  let boxes: Container[] = [];
  const started: number[] = [];
  let presentedAt = -1;
  for (let t = 1; t <= ALL_FRAMES && stage.playing; t++) {
    display.layers.update(1);
    display.update(1);
    stage.update(1);
    if (boxes.length === 0) boxes = [...display.layers.fx.spell.children];
    boxes.forEach((c, k) => {
      if (started[k] === undefined && !c.destroyed && c.children.some((s) => s instanceof Sprite && s.visible)) started[k] = t;
    });
    if (presentedAt < 0 && stage.presented) presentedAt = t;
  }
  return { started, presentedAt, effects: boxes.length };
}

describe('the Remix presenter: an all-target spell\'s effect plays on every target the screen shows alive', () => {
  it('FIR2 on five enemies that kills the last two: all five get the effect, the last has reached its impact when the outcome is presented', () => {
    const r = castFir2(5, [3, 4]);
    expect(r.effects).toBe(5);
    const first = r.started[0];
    expect(first).toBeLessThanOrEqual(CAST_FRAMES + 1);
    expect(r.started).toEqual([0, 1, 2, 3, 4].map((k) => first + k * FX_STAGGER));
    expect(r.presentedAt - r.started[4]).toBeGreaterThanOrEqual(IMPACT - 1);
    expect(r.presentedAt).toBeLessThan(ALL_FRAMES);   // inside the stage's time
  });

  it('FIR2 that kills every enemy still plays on each of them', () => {
    const r = castFir2(5, [0, 1, 2, 3, 4]);
    expect(r.effects).toBe(5);
    expect(r.started.filter((t) => t !== undefined)).toHaveLength(5);
    expect(r.presentedAt - r.started[4]).toBeGreaterThanOrEqual(IMPACT - 1);
  });

  it('three targets play as before: effects 4 frames apart from the end of the cast, the outcome at the last one\'s impact', () => {
    const alive = castFir2(3, []), dying = castFir2(3, [2]);
    expect(alive.effects).toBe(3);
    expect(alive.started).toEqual([0, 1, 2].map((k) => alive.started[0] + k * FX_STAGGER));
    expect(alive.presentedAt).toBe(CAST_FRAMES + IMPACT + 2 * FX_STAGGER);
    expect(dying).toEqual(alive);
  });
});
