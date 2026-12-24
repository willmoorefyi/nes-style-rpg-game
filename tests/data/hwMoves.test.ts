/**
 * RA-I-118 (docs/REMIX_ATTACK_OPEN_ISSUES.md): the review pages draw a move as the game plays it
 * (assets-src/gen/hero_hw_poses.py --moves: hero_hw_moves.py, hero_hw_moves_draw.py, hero_hw_chain.py). The twin's
 * selftest (each overlay state on a real move, the taut flail, the move's own times, the projectile's timing), and
 * its parity with the runtime on the committed weapon-motion.yaml: the frame a chain swings from (chainSwing.ts
 * `swingFrom`), the step a move resolves on (`hitStep`) and the swung head's layout (`chainSwingLayout`).
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { chainSwingLayout, headSet, swingFrom } from '../../src/scenes/battle/weapon/chainSwing.js';
import type { Grip } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { hitStep } from '../../src/data/attackMoves.js';
import { motion as loadMotion } from '../helpers/hwFixtures.js';

const motion = loadMotion();
const py = (...args: string[]): string => execFileSync('python3', ['-I', ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });

interface Layout { held: { a: number; x: number; y: number; z: string }; links: [number, number][]; linkZ: string; second: { a: number; end: [number, number]; z: string }; tuck: boolean }
interface Cases { swingFrom: Record<string, string | null>; hitStep: Record<string, number>; swing: (Layout | null)[]; headSet: Record<string, number | null>; swingSet: (Layout | null)[] }

// hero_hw_moves_selftest.py SWING_CASES, STICK, FLOOR
const SWING: [Grip, Pick<Grip, 'angle' | 'a'>][] = [
  [{ x: 30, y: 40, a: 0, angle: 0, z: 'front' }, { a: 8, angle: 90 }],
  [{ x: 30, y: 40, a: 12, angle: 135, z: 'back' }, { a: 4, angle: 45 }],
  [{ x: 28, y: 60, a: 28, angle: 315, z: 'front' }, { a: 0, angle: 0 }],
  [{ x: 28, y: 66, a: 24, angle: 270, z: 'front' }, { a: 30, angle: 337.5 }],
  [{ x: 30, y: 40, a: 5, angle: 56.25, z: 'front' }, { a: 4, angle: 45 }],
  [{ x: 30, y: 40, angle: 100, z: 'front' }, { angle: 20 }],
];
const STICK = { reach: 12.6, length: 20, head: { length: 8 } };
const FLOOR = 77;

describe('RA-I-118: the review pages play a move as the game does', () => {
  it('selftest: the states, the times and the projectile; one real move of each overlay state and the taut flail', () => {
    expect(py('assets-src/gen/hero_hw_moves.py', 'selftest')).toContain('selftest: OK');
  }, 60_000);

  it('parity: swingFrom of every move frame, hitStep of every move, the swung head', () => {
    const twin = JSON.parse(py('assets-src/gen/hero_hw_moves_selftest.py', 'cases')) as Cases;
    const frames = Object.keys(twin.swingFrom);
    expect(frames.length).toBeGreaterThan(300);
    for (const key of frames) {
      const [cls, frame] = key.split('/');
      expect(twin.swingFrom[key], key).toBe(swingFrom(motion, cls, frame));
    }
    for (const [key, n] of Object.entries(twin.hitStep)) {
      const [cls, id] = key.split('/');
      expect(n, key).toBe(hitStep(motion.attackMoves![cls].moves[id]));
    }
    const cfg = motion.twoStick!;
    // tf-yp5: the hand-set head directions (`swing.heads`), and a layout with one (24: straight down)
    for (const key of frames) {
      const [cls, frame] = key.split('/');
      expect(twin.headSet[key] ?? undefined, key).toBe(headSet(cfg, cls, frame));
    }
    expect(twin.headSet['plague_doctor/mv_censer_swing_k1']).toBe(24);
    let swung = 0;
    [...SWING.map((c, i) => [c, twin.swing[i], undefined] as const), ...SWING.map((c, i) => [c, twin.swingSet[i], 24] as const)].forEach(([[g, before], got, set], i) => {
      const want = chainSwingLayout(cfg, g, before, STICK, FLOOR, set);
      if (!want) { expect(got, `case ${i}`).toBeNull(); return; }
      swung++;
      expect(got, `case ${i}`).not.toBeNull();
      expect(got!.held.a, `case ${i}`).toBe(want.held.a);
      expect(got!.second.a, `case ${i}`).toBe(want.second.a);
      expect(got!.second.z).toBe(want.second.z);
      expect(got!.links.length, `case ${i}`).toBe(want.links.length);
      [...got!.links, got!.second.end].forEach(([x, y], k) => {
        const [wx, wy] = [...want.links, want.second.end][k];
        expect(x).toBeCloseTo(wx, 6);
        expect(y).toBeCloseTo(wy, 6);
      });
    });
    expect(swung).toBeGreaterThanOrEqual(10);   // the cases swing (one hardly turns: the head hangs)
  });
});
