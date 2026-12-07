/**
 * Pass CS M13 (docs/CLASSIC_SITES_PLAN.md 3.1, 7.1 site 3): a world patch opened from inside a map. The lamp room's
 * brazier lever sets CS03_BEACON; on the world map the causeway patch `a1_cs03_causeway` turns three Water cells to
 * Bridge while it is set (art overlay baked), and the cove islet's door is reached on foot only then.
 */
import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { patchedTerrain, baseTerrain } from '../../src/systems/fieldRules.js';
import { inspectOutcome } from '../../src/systems/fieldRulesSites.js';
import { TerrainType } from '../../src/types/index.js';
import { compiled } from '../helpers/sitesRepo.js';

const W = compiled('overworld');
const patch = (W.patches ?? []).find((p) => p.id === 'a1_cs03_causeway')!;

describe('the beacon causeway (M13)', () => {
  it('is a Bridge patch on CS03_BEACON over Water, with its overlay art', () => {
    expect(patch.flag).toBe('CS03_BEACON');
    expect(patch.cells).toHaveLength(3);
    for (const [x, y] of patch.cells) {
      expect(baseTerrain(W, x, y)).toBe(TerrainType.Water);
      expect(patchedTerrain(W, x, y, new Set(['CS03_BEACON']))).toBe(TerrainType.Bridge);
    }
    expect(W.art?.patches?.a1_cs03_causeway).toBeDefined();
    expect(existsSync(`assets/maps/ai/overworld/patch_a1_cs03_causeway.png`)).toBe(true);
  });

  it('is set by the brazier lever in the lamp room, once', () => {
    const m = compiled('a1-lighthouse-3f');
    const lever = (m.inspect ?? []).find((c) => c.setFlag === 'CS03_BEACON')!;
    expect(lever.once).toBe(true);
    expect(inspectOutcome(m, lever, new Set())!.setFlags).toEqual(['CS03_BEACON']);
    expect(inspectOutcome(m, lever, new Set(['CS03_BEACON']))!.setFlags).toEqual([]);
  });

  it('is listed in the world\'s fords exemption only if it needs it (it does not: the fords gate reads the base ground)', () => {
    const ex = new Set((W.world?.fordExempt ?? []).map(([x, y]) => `${x},${y}`));
    for (const [x, y] of patch.cells) expect(ex.has(`${x},${y}`)).toBe(false);
  });
});
