/**
 * Plan E13's presentation (docs/agents/remix-world.md "The off hand's strike"): a two-weapon Fight on a move that
 * swings each hand on its own step (the barbarian's `cross`, the blade dancer's `double_spin`) shows the main hand's
 * number as its slash lands (the hit step) and the off hand's as its own lands (the `resolve` step); the panels and
 * the log line wait for the second. A one-weapon Fight, a miss and the sky captain's `point_fire` (one arrival) keep
 * one presentation frame. The real stage, numbers, effects and live move data; a made action.
 */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import { Container } from 'pixi.js';
import type { BattleView, DamageEvent } from '../../../../src/battle/types.js';
import type { StagedAction } from '../../../../src/battle/remix/remixTurn.js';
import { ClassRegistry } from '../../../../src/data/ClassRegistry.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { Character } from '../../../../src/entities/Character.js';
import type { WeaponArt } from '../../../../src/rendering/WeaponArt.js';
import { ActionNumbers } from '../../../../src/scenes/battle/actionNumbers.js';
import { BattleEffects } from '../../../../src/scenes/battle/BattleEffects.js';
import type { BattleDisplayManager } from '../../../../src/scenes/battle/BattleDisplayManager.js';
import { BattleLayers } from '../../../../src/scenes/battle/BattleLayers.js';
import { FLOAT_FONT } from '../../../../src/scenes/battle/BattleSceneTypes.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { RemixStage, type StageHost } from '../../../../src/scenes/battle/remix/remixStage.js';
import type { ItemData } from '../../../../src/types/index.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { CLASSES, ITEMS, MOTION } from '../../../helpers/raIsolation.js';

const item = (id: string): ItemData => ITEMS.find((i) => i.id === id)!;
const hit = (damage: number, hand?: 'main' | 'off'): DamageEvent => ({ targetId: 'enemy_0', damage, isHeal: false, isCrit: false, ...(hand ? { hand } : {}) });
const STAGE_SECONDS = 1.5;

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });

interface Frame { t: number; numbers: string[]; presented: boolean }

/** `cls` with `main` and `off` in its hands plays a Fight of `events` on the real stage. */
function fight(cls: string, main: string, off: string | null, events: DamageEvent[], o: { missed?: boolean; enemyHp?: number } = {}) {
  const root = new Container();
  const layers = BattleLayers.of(root);
  const actor = new Container(), foe = new Container();
  actor.position.set(1200, 400); foe.position.set(300, 400);
  const art = { motion: MOTION, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArt;
  const party = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)! })], art);
  party.weaponOverride.set(0, item(main));
  party.offhandOverride.set(0, off ? item(off) : null);
  const reactions: string[] = [];
  const poses = { playHurt: () => reactions.push('hurt'), freezeDying: () => reactions.push('dying') };
  const display = {
    partySprites: [actor], enemySprites: [foe], party, holds: [], enemyView: { poses },
    presented: { party: [{ hp: 1, statuses: [] }], enemies: [{ hp: o.enemyHp ?? 500, statuses: [] }] },
    rangedActor: () => false, isRising: () => false, setActorPose: vi.fn(), throwWeapon: vi.fn(), flashHurt: vi.fn(),
    updatePartyDisplay: vi.fn(), updateEnemySprites: vi.fn(), updatePartySprites: vi.fn(),
  };
  const battle = { allParty: [{ name: 'HERO', isAlive: true }], allEnemies: [{ displayName: 'Foe', currentHp: o.enemyHp ?? 500, isAlive: true }] } as unknown as BattleView;
  const effects = new BattleEffects(root, () => [foe]);
  const shown = display as unknown as BattleDisplayManager;
  const sounds: string[] = [];
  const onPresent = vi.fn();
  const host: StageHost = {
    battle, display: shown, effects, numbers: new ActionNumbers(battle, shown, effects), spells: [], layers, onPresent,
    fx: { play: () => 0 } as unknown as StageHost['fx'], statusFx: { sync: vi.fn() } as unknown as StageHost['statusFx'],
    emit: (e) => { sounds.push(e); }, rng: () => 0.5,
  };
  const stage = new RemixStage(host);
  const action: StagedAction = { actorId: 'party_0', isEnemy: false, kind: o.missed ? 'lost' : 'heroFight', seconds: STAGE_SECONDS,
    command: { type: 'fight', actorId: 'party_0', targetId: 'enemy_0' }, messages: [], damageEvents: events, missed: !!o.missed, phase: [] };
  const texts = (): Container[] => effects.floatingTexts.map((f) => f.text);
  const label = (c: Container): string => (c as unknown as { text: string }).text;
  const frames: Frame[] = [];
  const flashes: number[] = [];
  let seen = 0;
  stage.play(action, { added: [], removed: [] } as never);
  for (let t = 0; t < 200 && stage.playing; t++) {
    if (effects.spellFlashes.length > seen) flashes.push(stage.frame);
    seen = effects.spellFlashes.length;
    frames.push({ t: stage.frame, numbers: texts().map(label), presented: stage.presented });
    stage.update(1);
    layers.update(1);
  }
  expect(stage.playing).toBe(false);
  /** The stage frame number `n` was first on screen. */
  const firstAt = (n: number): number => frames.find((f) => f.numbers.includes(String(n)))?.t ?? -1;
  const presentedAt = frames.find((f) => f.presented)?.t ?? -1;
  return { frames, firstAt, presentedAt, sounds, reactions, onPresent, display, texts, flashes };
}

describe('plan E13: each hand\'s number on its own effect step', () => {
  for (const [cls, main, off] of [['barbarian', 'long_sword', 'hand_axe'], ['berserker', 'hand_axe', 'hand_axe'], ['blade_dancer', 'long_sword', 'long_sword']] as const) {
    it(`${cls}: the main hand's number lands with its slash, the off hand's a step later with the panels and the log line`, () => {
      const f = fight(cls, main, off, [hit(210, 'main'), hit(157, 'off')]);
      const first = f.firstAt(210), second = f.firstAt(157);
      expect(first).toBeGreaterThan(0);
      expect(second).toBeGreaterThan(first);
      // the two presentation frames: one number alone, the action not presented; then both, presented
      const early = f.frames.find((x) => x.t === first)!;
      expect([early.numbers, early.presented]).toEqual([['210'], false]);
      const late = f.frames.find((x) => x.t === second)!;
      expect([late.numbers, late.presented]).toEqual([['210', '157'], true]);
      expect(f.presentedAt).toBe(second);
      expect(f.onPresent).toHaveBeenCalledTimes(1);
      // the foe reacts to each strike and each makes its sound
      expect(f.reactions).toEqual(['hurt', 'hurt']);
      expect(f.sounds).toEqual(['battleHit', 'battleHit']);
      // each slash is drawn within a frame of its number (the off hand's on the layers' clock)
      expect(f.flashes).toHaveLength(2);
      expect(Math.abs(f.flashes[0] - first)).toBeLessThanOrEqual(1);
      expect(Math.abs(f.flashes[1] - second)).toBeLessThanOrEqual(1);
    });
  }

  it('a strike that fells the foe on the second swing: hurt on the first number, dying on the second', () => {
    const f = fight('barbarian', 'long_sword', 'hand_axe', [hit(210, 'main'), hit(157, 'off')], { enemyHp: 0 });
    expect(f.reactions).toEqual(['hurt', 'dying']);
  });

  it('the main hand hit and the off hand missed: the one number lands with the main hand\'s slash, one sound', () => {
    const f = fight('barbarian', 'long_sword', 'hand_axe', [hit(210, 'main')], { enemyHp: 0 });
    expect(f.firstAt(210)).toBeLessThan(f.presentedAt);
    expect(f.reactions).toEqual(['dying']);
    expect(f.sounds).toEqual(['battleHit']);
  });

  it('the main hand missed and the off hand hit: the one number lands on the off hand\'s step', () => {
    const f = fight('barbarian', 'long_sword', 'hand_axe', [hit(157, 'off')]);
    expect(f.firstAt(157)).toBe(f.presentedAt);
    expect(f.sounds).toEqual(['battleHit']);
  });

  it('unchanged: a one-weapon Fight shows its number as the action is presented', () => {
    const two = fight('barbarian', 'long_sword', 'hand_axe', [hit(210, 'main'), hit(157, 'off')]);
    const one = fight('barbarian', 'long_sword', null, [hit(210)]);
    expect(one.firstAt(210)).toBe(one.presentedAt);
    expect(one.presentedAt).toBe(two.presentedAt);          // the `resolve` step, as before
    expect([one.reactions, one.sounds]).toEqual([['hurt'], ['battleHit']]);
  });

  it('unchanged: a Fight whose every strike missed shows one Miss as the action is presented', () => {
    const f = fight('barbarian', 'long_sword', 'hand_axe', [], { missed: true });
    const first = f.frames.find((x) => x.numbers.length > 0)!;
    expect([first.numbers, first.presented, first.t]).toEqual([['Miss'], true, f.presentedAt]);
    expect(f.sounds).toEqual(['battleMiss']);
    expect(f.flashes).toEqual([]);
  });

  it('the sky captain\'s point_fire has one arrival: both numbers together', () => {
    const f = fight('sky_captain', 'long_sword', 'flintlock', [hit(210, 'main'), hit(157, 'off')]);
    expect(f.firstAt(210)).toBe(f.firstAt(157));
    expect(f.firstAt(210)).toBe(f.presentedAt);
    expect(f.reactions).toEqual(['hurt', 'hurt']);
  });
});

describe('plan E13: the numbers keep clear of each other', () => {
  it('the off hand\'s number is placed beside the main hand\'s where that floats now', () => {
    const root = new Container();
    const foe = new Container();
    foe.position.set(300, 400);
    const effects = new BattleEffects(root, () => [foe]);
    const display = { enemySprites: [foe], partySprites: [] } as unknown as BattleDisplayManager;
    const numbers = new ActionNumbers({ allEnemies: [{ currentHp: 9 }], allParty: [] } as unknown as BattleView, display, effects);
    const first = numbers.spawn([hit(210, 'main')], { final: false });
    for (let i = 0; i < 12; i++) effects.updateFloatingTexts(1);
    const second = numbers.spawn([hit(157, 'off')], { beside: first });
    const [a, b] = [first[0], second[0]];
    const apart = a.text.x + a.w <= b.text.x || b.text.x + b.w <= a.text.x || Math.abs(a.text.y - b.text.y) >= FLOAT_FONT;
    expect(apart).toBe(true);
    expect(b.text.x).not.toBe(a.text.x);
  });
});
