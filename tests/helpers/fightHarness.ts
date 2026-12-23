/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 6): a BattleAnimationController about to play one party Fight against a mocked
 * state machine, for the tests of the path rule and of a move's timeline.
 */
import { vi } from 'vitest';
import { Container, Graphics } from 'pixi.js';
import { BattleAnimationController, ANNOUNCE_FRAMES } from '../../src/scenes/battle/BattleAnimationController.js';
import { holdFrames } from '../../src/scenes/battle/battleTiming.js';
import type { BattleDisplayManager } from '../../src/scenes/battle/BattleDisplayManager.js';
import type { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import type { InputManager } from '../../src/core/InputManager.js';
import type { Window } from '../../src/ui/Window.js';
import { BattleLayers } from '../../src/scenes/battle/BattleLayers.js';

const box = (x: number): Graphics => { const g = new Graphics(); g.rect(0, 0, 160, 160).fill(0xffffff); g.position.set(x, 300); return g; };

/** `rng` draws the path; `party` is the display's party view (none: as the older controller tests); `hit`: the
 *  Fight damages the enemy (default: it resolves with no damage event and no miss flag); `'miss'`: it misses. */
export function fightHarness(rng: () => number, party?: unknown, hit: boolean | 'miss' = false) {
  const hero = box(1380);
  const display = {
    enemySprites: [box(600)], partySprites: [hero], enemyView: null, ...(party ? { party } : {}),
    setActorPose: vi.fn(), isRising: () => false, rangedActor: () => false, throwWeapon: vi.fn(), flashHurt: vi.fn(), updatePartyDisplay: vi.fn(), updateEnemySprites: vi.fn(),
    updatePartySprites: vi.fn(),
  } as unknown as BattleDisplayManager;
  let queued = 1;
  let resolvedAt = -1;
  let frame = 0;
  const battle = {
    allEnemies: [{ displayName: 'Goblin', currentHp: 10 }], allParty: [{ name: 'Hero', currentHp: 30 }],
    livingEnemies: [{}], livingParty: [{}], isOver: false,
    get actionQueueLength() { return queued; },
    peekNextAction: () => (queued > 0 ? { actorId: 'party_0', actorName: 'Hero', actionType: 'fight', targetId: 'enemy_0', targetName: 'Goblin' } : null),
    isNextActorAlive: () => true, nextActorLosesTurn: () => false,
    executeNextAction: () => { queued = 0; resolvedAt = frame; return { done: true, damageEvents: hit === true ? [{ targetId: 'enemy_0', damage: 5, isHeal: false, isCrit: false }] : [], messages: [{ text: 'Hero hits!' }], missed: hit === 'miss' }; },
    skipRemainingActions: vi.fn(),
  } as unknown as BattleStateMachine;
  const win = { contentX: 0, contentY: 0, contentWidth: 292, contentHeight: 400, addChild: vi.fn(), removeChild: vi.fn() } as unknown as Window;
  const root = new Container();
  /** The message window's lines, in order (the announcement, then each result line). */
  const lines: string[] = [];
  const emit = vi.fn();
  const layers = BattleLayers.of(root);
  const ctrl = new BattleAnimationController(root, battle, display, { isJustPressed: () => false } as unknown as InputManager,
    win, new Container(), (text) => { lines.push(text); }, vi.fn(), emit);
  ctrl.attackOverride = null;
  ctrl.attackRng = rng;
  /** Play until the action resolves; the frames from the first advance frame to the resolving one. */
  const advance = (): number => {
    for (frame = 0; frame < 400 && resolvedAt < 0; frame++) tick();
    return resolvedAt + 1 - holdFrames(ANNOUNCE_FRAMES);
  };
  /** One frame as the battle scene runs it: the layers' clock (effects, a projectile), then the controller. */
  const tick = (): void => { layers.update(1); ctrl.updateSpellFlashes(1); ctrl.updateAnimating(1); };
  return { ctrl, hero, display, battle, lines, emit, advance, tick, layers, get resolved() { return resolvedAt >= 0; } };
}
