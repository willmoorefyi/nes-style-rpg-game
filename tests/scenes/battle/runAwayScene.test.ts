/**
 * The original's escape in the battle scene: a successful Run plays the run-away (the living, non-stone heroes turn and leave
 * by the right edge), then the end prompt, and confirm ends the battle as an escape (BattleTrigger pops to the field).
 * A failed Run plays nothing. Confirm skips the run.
 */
import { describe, it, expect, vi } from 'vitest';
import { BattleScene } from '../../../src/scenes/BattleScene.js';
import { BattleTrigger } from '../../../src/systems/BattleTrigger.js';
import { Character } from '../../../src/entities/Character.js';
import type { Game } from '../../../src/core/Game.js';
import { createMockBattleSceneDeps, createMockGame } from '../../helpers/testUtils.js';
import type { CharacterClassData, EnemyData } from '../../../src/types/index.js';
import { GAME_WIDTH } from '../../../src/core/LayoutConstants.js';

const fighter: CharacterClassData = {
  id: 'warrior', name: 'Warrior',
  baseStats: { hp: 50, strength: 10, agility: 5, intelligence: 1, vitality: 8, luck: 5 },
  statGrowth: { hp: 5, strength: 2, agility: 1, intelligence: 0, vitality: 1, luck: 1 },
  usableEquipment: [], spellLevels: { white: 0, black: 0 },
};
const goblin: EnemyData = {
  id: 'goblin', name: 'Goblin',
  stats: { hp: 200, strength: 1, agility: 1, intelligence: 1, vitality: 1, luck: 1, attack: 1, defense: 50, magicDefense: 1 },
  xpReward: 1, goldReward: 1, sprite: 'goblin',
};

/** A scene whose input presses `down` x3 then `confirm` (Run) at every command menu, and confirm in `end`. */
function setup(opts: { escape: boolean; skip?: boolean; stoneIndex?: number; downIndex?: number; speed?: 1 | 2 | 4 }) {
  let pressed: string | null = null;
  const input = { isPressed: vi.fn(() => false), isJustPressed: vi.fn((a: string) => a === pressed) };
  const deps = createMockBattleSceneDeps(input as never);
  const party = [0, 1, 2, 3].map(i => new Character({ name: `H${i}`, classData: fighter }));
  if (opts.downIndex !== undefined) party[opts.downIndex].currentHp = 0;
  if (opts.stoneIndex !== undefined) party[opts.stoneIndex].statusTracker.apply('stone');
  const scene = new BattleScene(deps, { party, enemies: [goblin], rng: () => 0.99,
    boosts: { gold: 1, xp: 1, alwaysEscape: opts.escape, speed: opts.speed ?? 1 } });
  scene.enter();
  const phases = new Set<string>();
  let wait = 0; let seq = 0; let frames = 0; let ranFrames = 0;
  const step = () => {
    pressed = null;
    const phase = scene.uiPhase;
    phases.add(phase);
    if (phase === 'command') {
      if (++wait > 12) { pressed = ['down', 'down', 'down', 'confirm'][seq++ % 4]; wait = seq % 4 === 0 ? 0 : 12; }
    } else { wait = 0; seq = 0; }
    if (phase === 'escaping') { ranFrames++; if (opts.skip && ranFrames === 3) pressed = 'confirm'; }
    if (phase === 'end' && ++frames > 2) pressed = 'confirm';
    scene.update(1);
  };
  return { scene, deps, party, phases, step, get ranFrames() { return ranFrames; } };
}

const ended = (deps: ReturnType<typeof createMockBattleSceneDeps>) =>
  (deps.events.emit as ReturnType<typeof vi.fn>).mock.calls.find(c => c[0] === 'battleEnd');

describe('the run-away on a successful escape', () => {
  it('the living heroes turn (mirrored) and leave by the right edge, then the battle ends and returns to the field', () => {
    const t = setup({ escape: true });
    let sawTurned = false;
    for (let i = 0; i < 3000 && !ended(t.deps); i++) {
      t.step();
      if (t.scene.uiPhase === 'escaping' && t.scene.partySprites.some(s => s.scale.x < 0)) sawTurned = true;
    }
    expect(t.phases.has('escaping')).toBe(true);
    expect(sawTurned).toBe(true);
    expect(t.ranFrames).toBeGreaterThan(15);
    for (const s of t.scene.partySprites) expect(!s.visible || s.x > GAME_WIDTH).toBe(true);
    const call = ended(t.deps);
    expect(call?.[1]).toMatchObject({ victory: false, escaped: true });
    // the trigger takes the escape back to the field
    const game = createMockGame();
    new BattleTrigger(game as unknown as Game).onBattleEnd(call![1]);
    expect(game.scenes.pop).toHaveBeenCalledTimes(1);
    t.scene.exit();
  });

  it('the fallen and the stone stay where they stand', () => {
    const t = setup({ escape: true, downIndex: 1, stoneIndex: 2 });
    const start = t.scene.partySprites.map(s => s.x);
    for (let i = 0; i < 3000 && !ended(t.deps); i++) t.step();
    const sprites = t.scene.partySprites;
    expect([1, 2].map(i => [sprites[i].visible, sprites[i].x, sprites[i].scale.x > 0])).toEqual([[true, start[1], true], [true, start[2], true]]);
    expect([0, 3].map(i => sprites[i].visible)).toEqual([false, false]);
    expect(ended(t.deps)?.[1]).toMatchObject({ escaped: true });
  });

  it('the Battle speed boost scales the run: x2 takes half the frames, x4 a quarter', () => {
    const frames = (speed: 1 | 2 | 4) => {
      const t = setup({ escape: true, speed });
      for (let i = 0; i < 3000 && !ended(t.deps); i++) t.step();
      expect(ended(t.deps)?.[1]).toMatchObject({ escaped: true });
      return t.ranFrames;
    };
    const base = frames(1);
    expect(Math.abs(frames(2) - base / 2)).toBeLessThanOrEqual(1);
    expect(Math.abs(frames(4) - base / 4)).toBeLessThanOrEqual(1);
  });

  it('confirm skips the run at once; the end prompt still follows', () => {
    const t = setup({ escape: true, skip: true });
    for (let i = 0; i < 3000 && !ended(t.deps); i++) t.step();
    expect(t.ranFrames).toBe(3);
    expect(t.scene.partySprites.every(s => !s.visible)).toBe(true);
    expect(ended(t.deps)?.[1]).toMatchObject({ escaped: true });
  });
});

describe('a failed escape', () => {
  it('plays no run-away: the heroes stay facing the enemies and the battle goes on', () => {
    const t = setup({ escape: false });
    let commands = 0; let last = '';
    for (let i = 0; i < 3000 && commands < 2; i++) {
      t.step();
      if (t.scene.uiPhase === 'command' && last !== 'command') commands++;
      last = t.scene.uiPhase;
    }
    expect(commands).toBe(2);              // the second round's menu: the escape failed
    expect(t.phases.has('escaping')).toBe(false);
    expect(t.scene.partySprites.every(s => s.visible && s.scale.x > 0)).toBe(true);
    expect(ended(t.deps)).toBeUndefined();
  });
});
