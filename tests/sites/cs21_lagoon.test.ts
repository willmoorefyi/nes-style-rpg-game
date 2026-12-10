/**
 * Pass CS-6 (docs/CLASSIC_SITES_PLAN.md 7.1 site 21; design sheet site_21.md): the Hidden Lagoon. The step-count tide
 * (M11: low 12 steps, high 12, `CS21_HIGH`) drowns and bares the reef fords; S2 and S2' hold in both tide states (every
 * ford has land at both ends), and the stair down is reached only over the fords.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

const DEEP = ['boss:CS21_BOSS', 'chest:CHEST_CS21_ALTAR', 'chest:CHEST_CS21_COURT', 'anchor:cs21_anchor_dancer'];

describe('site cs21', () => {
  const base = siteInput('cs21');

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
    expect(r.states).toBeGreaterThan(1000);
  });

  it('the lagoon breathes every twelve steps, low first', () => {
    expect(base.maps.get('wat-lagoon')!.tide).toEqual({ period: 12, highFlag: 'CS21_HIGH' });
  });

  it('RED: a tide that never goes out (high held) keeps the party on the beach', () => {
    const drowned = { ...base, flags: [...base.flags, 'CS21_HIGH'],
      maps: new Map([...base.maps].map(([id, m]) => [id, { ...m, tide: undefined }])) };
    expect(stillReached(drowned, DEEP)).toEqual([]);
  });
});
