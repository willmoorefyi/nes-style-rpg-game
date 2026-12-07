/**
 * CS-1 fix (docs/CLASSIC_SITES_PLAN.md, CS-L27): a flame light with a `requiredFlag` (the beacon) burns only while the
 * flag is set: hidden on the map's load, shown on the first frame after the lever sets it, and the validator accepts
 * the key.
 */
import { describe, expect, it } from 'vitest';
import { Container } from 'pixi.js';
import { FieldAmbient } from '../../../src/scenes/exploration/FieldAmbient.js';
import { validateAmbient } from '../../../src/core/schemaValidationAmbient.js';
import { createMapData } from '../../helpers/testUtils.js';

describe('a flag-lit flame', () => {
  it('stays dark until its flag is set, then burns', () => {
    const flags = new Set<string>();
    const fx = new FieldAmbient();
    fx.setFlagSource((f) => flags.has(f));
    const beacon = { kind: 'flame' as const, x: 2, y: 2, style: 'fire' as const, glow: 40, foot: 2, requiredFlag: 'CS03_BEACON' };
    const always = { kind: 'flame' as const, x: 4, y: 2, style: 'fire' as const, glow: 30, foot: 2 };
    fx.setMap(createMapData({ width: 6, height: 6, ambient: [beacon, always] }), new Container(), 96);
    const shown = () => fx.flames.map((l) => l.nodes.every((n) => n.visible));
    expect(shown()).toEqual([false, true]);
    flags.add('CS03_BEACON');
    fx.update(1);
    expect(shown()).toEqual([true, true]);
  });

  it('validates the key', () => {
    expect(() => validateAmbient([{ kind: 'flame', x: 0, y: 0, style: 'fire', glow: 30, foot: 0, requiredFlag: 'CS03_BEACON' }], 2, 2)).not.toThrow();
    expect(() => validateAmbient([{ kind: 'flame', x: 0, y: 0, style: 'fire', glow: 30, foot: 0, requiredFlag: 3 }], 2, 2)).toThrow(/requiredFlag/);
  });
});
