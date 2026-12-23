/**
 * A hero's attack move inside a Remix action's stage time (open issue RA-I-117): the move's keys in order within the
 * action's frames, the hit step taking the time to spare, a longer move played faster and never cut, the action
 * presented as the move's `resolve` step starts.
 */
import { describe, expect, it, vi } from 'vitest';
import { Container } from 'pixi.js';
import type { ResolvedMove } from '../../../../src/data/attackMoves.js';
import type { AttackMove } from '../../../../src/types/attackMoves.js';
import { advanceFrames, RETURN_FRAMES } from '../../../../src/scenes/battle/attackChoreography.js';
import { RemixMovePlayer } from '../../../../src/scenes/battle/remix/remixMovePlayer.js';

const k = (key: 1 | 2 | 3 | 4, frames: number, resolve = false) => ({ key, frames, ...(resolve ? { resolve } : {}) });
const resolved = (move: AttackMove): ResolvedMove =>
  ({ id: 'm', move, fallback: false, group: 'sword', groupOnly: false, overlay: true, projectile: null, rest: 'shown' });
const STAB = { families: ['sword'], path: 'lunge', place: 'held', sequence: [k(1, 8), k(2, 6), k(3, 8)], effects: [{ step: 2, effect: 'stab' }] } as unknown as AttackMove;
const LONG = { ...STAB, sequence: [k(1, 8), k(2, 12), k(3, 12), k(4, 12), k(3, 8)] } as AttackMove;

function start(move: AttackMove, total: number): RemixMovePlayer {
  const actor = new Container(), target = new Container();
  actor.position.set(200, 80); target.position.set(60, 80);
  const player = new RemixMovePlayer(null);
  expect(player.begin(actor, target, resolved(move), total)).toBe(true);
  return player;
}

/** The poses of every stage frame and the frame the strike came on. */
function run(player: RemixMovePlayer, total: number): { poses: string[]; struck: number; dx: number[] } {
  const poses: string[] = [], dx: number[] = [];
  let struck = -1;
  for (let t = 0; t <= total; t++) {
    const { frame } = player.at(t, {}, () => { struck = t; player.resolved([]); });
    poses.push(frame.pose); dx.push(frame.dx);
  }
  return { poses, struck, dx };
}
const order = (poses: string[]): string[] => poses.filter((p, i) => p !== poses[i - 1]);

describe('a move in a Remix action (RA-I-117)', () => {
  it('a move shorter than the stage plays at its own speed: the hit step holds the frames to spare, the hero is home at the end', () => {
    const lunge = advanceFrames('lunge');
    const length = lunge + 6 + 8 + RETURN_FRAMES;
    const total = length + 10;
    const player = start(STAB, total);
    expect(player.speed).toBe(1);
    const { poses, struck, dx } = run(player, total);
    expect(struck).toBe(lunge);
    expect(order(poses).slice(0, 4)).toEqual(['atk_wind1', 'atk_wind2', 'attack', 'atk_follow']);
    expect(poses.filter((p) => p === 'attack')).toHaveLength(6 + 10);
    expect(poses[total]).toBe('ready');
    expect(dx[total]).toBeCloseTo(0);
    expect(dx[struck]).toBeLessThan(0);
  });

  it('a move longer than the stage plays faster by the ratio: every key is still shown, the strike inside the action', () => {
    const total = 54;
    const player = start(LONG, total);
    expect(player.speed).toBeGreaterThan(1);
    const { poses, struck, dx } = run(player, total);
    expect(struck).toBeGreaterThan(0);
    expect(struck).toBeLessThan(total / 2);
    expect(order(poses)).toEqual(expect.arrayContaining(['atk_wind2', 'attack', 'atk_follow']));
    expect(dx[total]).toBeCloseTo(0);
  });

  it('a missed Fight (30 frames) still strikes once and comes home', () => {
    const player = start(STAB, 30);
    const strike = vi.fn();
    for (let t = 0; t <= 30; t++) player.at(t, {}, strike);
    expect(strike).toHaveBeenCalledTimes(1);
    expect(player.at(30, {}, strike).frame.dx).toBeCloseTo(0);
  });

  it('`end` leaves no move on stage', () => {
    const player = start(STAB, 54);
    expect(player.playing).toBe(true);
    player.end();
    expect(player.playing).toBe(false);
  });
});
