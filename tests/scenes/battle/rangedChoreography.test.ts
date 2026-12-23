import { describe, it, expect, vi } from 'vitest';
import { advanceAt, advanceFrames, returnAt, RETURN_FRAMES, ATTACK_STYLES } from '../../../src/scenes/battle/attackChoreography.js';
import { RANGED_BITE, RANGED_FRAMES, RANGED_STEP, RANGED_WIND } from '../../../src/scenes/battle/rangedChoreography.js';
import { bodyPoint } from '../../../src/scenes/battle/weapon/ThrownWeapon.js';
import { RemixGear } from '../../../src/data/RemixGear.js';
import { validateWeaponMotion } from '../../../src/core/schemaValidationWeaponMotion.js';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

const loadYamlFile = (p: string): unknown => parse(readFileSync(p, 'utf-8'));

const REACH = { dx: 420, dy: -60 };

describe('pass RG: the ranged attack (a thrown chakram)', () => {
  it('is not a melee style: never drawn at random or listed', () => {
    expect(ATTACK_STYLES as readonly string[]).not.toContain('ranged');
    expect(advanceFrames('ranged')).toBe(RANGED_FRAMES);
  });

  it('the hero stays at its place: never more than the step from the line, the weapon in the hand through the wind-up', () => {
    for (let t = 0; t <= RANGED_FRAMES; t++) {
      const f = advanceAt('ranged', t, REACH);
      expect(Math.abs(f.dx), `t ${t}`).toBeLessThanOrEqual(RANGED_STEP);
      expect(f.dy).toBe(0);
      expect(f.thrown === undefined, `t ${t}`).toBe(t < RANGED_WIND);
    }
  });

  it('the weapon flies leftwards without turning back and is at the target on the contact frame', () => {
    let last = 0;
    for (let t = RANGED_WIND; t <= RANGED_FRAMES; t++) {
      const x = advanceAt('ranged', t, REACH).thrown!.dx;
      expect(x).toBeLessThanOrEqual(last);
      last = x;
    }
    const end = advanceAt('ranged', RANGED_FRAMES, REACH);
    expect(end.pose).toBe('attack');
    expect(end.thrown!.dx).toBeCloseTo(-(REACH.dx + RANGED_BITE));
    expect(end.thrown!.dy).toBeCloseTo(REACH.dy);
  });

  it('the return brings the weapon back to the hand and the hero to the line, and ends with the hand full', () => {
    const from = advanceAt('ranged', RANGED_FRAMES, REACH);
    const mid = returnAt(from, RETURN_FRAMES / 2, 'ranged');
    expect(mid.thrown!.dx).toBeCloseTo(from.thrown!.dx / 2);
    expect(mid.thrown!.back).toBe(true);                    // a shot is not drawn on the way back
    expect(from.thrown!.back).toBeUndefined();
    const end = returnAt(from, RETURN_FRAMES, 'ranged');
    expect(end).toEqual({ dx: 0, dy: 0, pose: 'ready' });
  });

  it('a body point: local px through the pivot and the scale (the run-away mirror included)', () => {
    expect(bodyPoint({ x: 100, y: 50, pivot: { x: 10, y: 10 }, scale: { x: 2, y: 2 } }, 20, 30)).toEqual({ x: 120, y: 90 });
    expect(bodyPoint({ x: 100, y: 50, pivot: { x: 10, y: 10 }, scale: { x: -2, y: 2 } }, 20, 30)).toEqual({ x: 80, y: 90 });
  });

  it('weapon-motion.yaml: throw does not advance and its projectile is the weapon; a projectile on an advancing profile is refused', () => {
    const motion = validateWeaponMotion(loadYamlFile('assets/data/weapon-motion.yaml'));
    expect(motion.profiles.throw).toMatchObject({ advance: false, projectile: 'weapon' });
    for (const p of ['bow', 'gun', 'shoot'] as const) expect(motion.profiles[p]).toMatchObject({ advance: false, projectile: 'shot' });
    const bad = structuredClone(motion) as unknown as { profiles: Record<string, Record<string, unknown>> };
    bad.profiles.slash.projectile = 'weapon';
    expect(() => validateWeaponMotion(bad)).toThrow(/projectile/);
  });
});

describe('pass RG: the Remix gear drafts (previews only)', () => {
  it('loads every draft as an item and completes the draft fields; a record of an unknown family is left out and named', () => {
    RemixGear.reset();
    const out = RemixGear.install(loadYamlFile('assets/data/remix/items.yaml') as unknown[]);
    expect(RemixGear.get('javelin')).toMatchObject({ type: 'weapon', family: 'spear', price: 22, usableBy: [] });   // the price is in the file since pass RP (RP2: the G1 scale)
    expect(RemixGear.get('rising_sun')?.family).toBe('chakram');
    expect(RemixGear.get('bronze_sword')?.stats.attack).toBe(7);
    expect(RemixGear.get('pike')?.family).toBe('polearm');
    expect(RemixGear.get('motley')).toMatchObject({ type: 'armor', slot: 'armor' });
    expect(out).toEqual([]);                                   // every Remix family is an engine family now
    expect(RemixGear.install([{ id: 'x', name: 'X', type: 'weapon', family: 'trebuchet' }])).toEqual([expect.stringMatching(/^x \(.*family/)]);
    expect(RemixGear.get('x')).toBeUndefined();
    RemixGear.reset();
  });

  it('a failed load is logged, never thrown', async () => {
    RemixGear.reset();
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    await RemixGear.load({ loadYaml: async () => { throw new Error('404'); } });
    expect(err).toHaveBeenCalledOnce();
    expect(RemixGear.get('javelin')).toBeUndefined();
    err.mockRestore();
    RemixGear.reset();
  });
});
