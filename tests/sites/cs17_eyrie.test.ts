/**
 * Playtest fix 4 (cs-r4-mech, CS-L181; docs/CLASSIC_SITES_PLAN.md site 17): the Roc's Eyrie. The nest's rotten bridge is
 * a `once` crack the route must cross: it gives way at the first step (saved as `CS17_BRIDGE_BROKEN`, its cell drawn
 * as the gaping hole), the roost below is reached only through it, and the pit's only way out (the root ladder) is in the den
 * past Old Talon.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached, withCells } from '../helpers/siteStructure.js';

describe('site cs17', () => {
  const base = siteInput('cs17');
  const b1 = base.maps.get('ord-roc-eyrie-b1')!;
  const b2 = base.maps.get('ord-roc-eyrie-b2')!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    expect(solveSite(base).failures).toEqual([]);
  });

  it('the bridge is one once-crack whose hole is a patch on its broken flag', () => {
    expect(b1.cracks).toHaveLength(1);
    const k = b1.cracks![0];
    expect(k.once).toBe(true);
    expect(k.cells).toHaveLength(1);
    expect(k.drop).toEqual({ map: 'ord-roc-eyrie-b2', entrance: 'heap' });
    const hole = (b1.patches ?? []).find((p) => p.flag === k.brokenFlag);
    expect(hole?.cells).toEqual(k.cells);
  });

  it('without the bridge the roost, the boss and the den are out of reach', () => {
    const noCrack = { ...base, maps: new Map([...base.maps, ['ord-roc-eyrie-b1', { ...b1, cracks: [] }]]) };
    expect(stillReached(noCrack, ['boss:CS17_BOSS', 'anchor:cs17_anchor_beastmaster', 'chest:CHEST_CS17_DEN'])).toEqual([]);
    const k = b1.cracks![0].cells[0];
    expect(stillReached(withCells(base, 'ord-roc-eyrie-b1', [k]), ['boss:CS17_BOSS'])).toEqual([]);
  });

  it('the pit has no way out but past the boss: with its cell walled the fallen party is stranded (S2)', () => {
    const boss = (b2.scriptedEncounters ?? []).find((e) => e.flag === 'CS17_BOSS')!;
    const walled = withCells(base, 'ord-roc-eyrie-b2', [[boss.x, boss.y]]);
    expect(stillReached(walled, ['anchor:cs17_anchor_beastmaster', 'chest:CHEST_CS17_DEN', 'chest:CHEST_CS17_CLUTCH'])).toEqual([]);
    expect(solveSite(walled).checks.S2.length).toBeGreaterThan(0);
    expect(b2.transitions.filter((t) => t.targetMap === 'ord-roc-eyrie-b1' && t.targetEntrance === 'ledge')).toHaveLength(1);
  });
});
