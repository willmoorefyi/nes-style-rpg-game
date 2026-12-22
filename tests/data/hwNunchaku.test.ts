/**
 * Pass HW, D-HW45: the two-stick nunchaku's Python twin (assets-src/gen/hero_hw_nunchaku.py, which draws the review
 * page) places every frame of every class with a nunchaku hold group exactly as the runtime does (twoStick.ts), on
 * the committed atlases and weapon-motion.yaml; and the cutter's and the twin's selftests pass.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { bladeHoldFor, holdGrip, type BladeHold } from '../../src/scenes/battle/weapon/bladeHold.js';
import { twoStickApplies, twoStickLayout, type TwoStickLayout } from '../../src/scenes/battle/weapon/twoStick.js';
import type { WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import { motion } from '../helpers/hwFixtures.js';
import { equipClass } from '../helpers/hwClasses.js';   // also registers the classes' `copyOf` (D-HW48)

const py = (...args: string[]): string => execFileSync('python3', ['-I', ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });

interface Sheet { poses: string[]; footRow?: number; page?: number; bladeHold?: BladeHold }
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as { footRow: number; sheets: Record<string, Sheet> };
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;

describe('D-HW45: the two-stick nunchaku, Python twin', () => {
  it('selftests: the twin and the weapon cutter', () => {
    expect(py('assets-src/gen/hero_hw_nunchaku.py', 'selftest')).toContain('selftest: OK');
    expect(py('assets-src/gen/weapon_cut.py', 'selftest')).toContain('selftest: OK');
  });

  it('parity: every frame of every class with a nunchaku group (monk, master, ninja and their copies) is laid out as the runtime lays it out', () => {
    const twin = JSON.parse(py('assets-src/gen/hero_hw_nunchaku.py', 'layouts')) as Record<string, {
      held: { a: number; x: number; y: number; z: string }; links: [number, number][]; linkZ: string;
      second: { a: number; end: [number, number]; z: string }; tuck: boolean }>;
    const cfg = motion().twoStick!;
    const stick = weapons.weapons.wooden_nunchaku.twoStick!;
    const mine: Record<string, TwoStickLayout> = {};
    for (const [id, e] of Object.entries(atlas.sheets)) {
      if (!id.endsWith('@hw')) continue;
      for (const frame of e.poses) {
        const row = bladeHoldFor(e.bladeHold, 'nunchaku', frame);
        if (!row || !twoStickApplies(cfg, 'nunchaku', frame)) continue;
        const foot = e.page && e.footRow !== undefined ? e.footRow : atlas.footRow;
        mine[`${id.slice(0, -3)}/${frame}`] = twoStickLayout(cfg, id.slice(0, -3), frame, holdGrip(row), stick, foot + 1);
      }
    }
    expect(Object.keys(mine).sort()).toEqual(Object.keys(twin).sort());
    // D-HW48: the classes come from the built atlas; a new class's sheet with a nunchaku group is a copy of one of
    // the three classic nunchaku classes, all three of which are there
    const laid = new Set(Object.keys(mine).map((k) => k.split('/')[0]));
    // RA4: the fencer's nunchaku group is a whip's handle (its copyOf, the thief, holds no nunchaku: never equipped);
    // the same for the flail classes of the fourth shared-rod round (white mage and white wizard copies)
    const whipOnly = (c: string): boolean => ['fencer', 'cleric', 'paladin', 'clockmaker', 'chronomancer', 'plague_doctor', 'druid'].includes(c);
    expect(new Set([...laid].filter((c) => !whipOnly(c)).map(equipClass))).toEqual(new Set(['monk', 'master', 'ninja']));
    for (const c of ['monk', 'master', 'ninja']) expect(laid, c).toContain(c);
    for (const [k, t] of Object.entries(twin)) {
      const m = mine[k];
      expect({ a: m.held.a, x: m.held.x, y: m.held.y, z: m.held.z }, k).toEqual(t.held);
      expect([m.linkZ, m.tuck, m.second.a, m.second.z], k).toEqual([t.linkZ, t.tuck, t.second.a, t.second.z]);
      expect(m.links.length, k).toBe(t.links.length);
      [m.second.end, ...m.links].forEach((p, i) => {
        const q = [t.second.end, ...t.links][i];
        expect(p[0], k).toBeCloseTo(q[0], 6);
        expect(p[1], k).toBeCloseTo(q[1], 6);
      });
    }
  });
});
