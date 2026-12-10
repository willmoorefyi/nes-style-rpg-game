/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 27; design sheet site_27.md): the Tusk Barrens. The mammoth herd (M10)
 * stands on one of its grazing cells each entry, never on a way in, and the solver blocks every grazing cell at once;
 * the thin ice (M9) drops the party into the caves, and the rope thrown up the crevasse (`CS27_ROPE`, once) is the way
 * back to the shore.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { entranceCells } from '../../src/systems/fieldRulesHerd.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

describe('site cs27', () => {
  const base = siteInput('cs27');
  const top = base.maps.get('wnd-tusk-barrens')!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('the herd: four mammoths, each with grazing cells, none on an entrance', () => {
    const herd = (top.npcs ?? []).filter((n) => n.sprite === 'mammoth');
    expect(new Set(herd.map((n) => n.id.split('@')[0])).size).toBe(4);
    const ins = new Set(entranceCells(top).map((c) => `${c.x},${c.y}`));
    for (const n of herd) expect(ins.has(`${n.x},${n.y}`)).toBe(false);
  });

  it('the thin ice is at most six cells and drops into B1; the rope is the only way back up', () => {
    const c = top.cracks![0];
    expect(c.cells.length).toBeLessThanOrEqual(6);
    expect(c.drop).toEqual({ map: 'wnd-tusk-cave-b1', entrance: 'from_ice' });
    const b1 = base.maps.get('wnd-tusk-cave-b1')!;
    const up = b1.transitions.filter((t) => t.targetMap === 'wnd-tusk-barrens');
    expect(up.length).toBe(1);
    expect(up[0].requiredFlag).toBe('CS27_ROPE');
  });

  it('without the thin ice the caves and the boss are out of reach', () => {
    const noCrack = { ...base, maps: new Map([...base.maps].map(([id, m]) => [id, id === 'wnd-tusk-barrens' ? { ...m, cracks: [] } : m])) };
    expect(stillReached(noCrack, ['anchor:cs27_anchor_druid', 'boss:CS27_BOSS'])).toEqual([]);
  });
});
