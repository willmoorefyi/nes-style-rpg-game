/**
 * Pass CS-7 (docs/CLASSIC_SITES_PLAN.md 7.1 site 24; design sheet site_24.md): the Star Vaults under Lufenia. The star
 * floor's plates stepped in the chart's order (M3: lantern, wheel, crown; `CS24_STARS`) open the vault seal; the lens
 * (`CS24_LENS`, once) lights the dark gallery (M7) and its stair down. The steles read in Lufenian until
 * LUFENIAN_LEARNED, and gate nothing.
 */
import { describe, expect, it } from 'vitest';
import { solveSite } from '../../src/sites/siteSolver.js';
import { siteInput, stillReached } from '../helpers/siteStructure.js';

describe('site cs24', () => {
  const base = siteInput('cs24');
  const b1 = base.maps.get('wnd-star-vaults-b1')!;

  it('the solver finds every chest, the boss and the anchors, and a way out from every state', () => {
    const r = solveSite(base);
    expect(r.failures).toEqual([]);
  });

  it('the star walk is the three charted signs in order, each lighting as it is stepped', () => {
    const s = b1.sequences!.find((q) => q.flag === 'CS24_STARS')!;
    expect(s.cells.length).toBe(3);
    expect(s.stepFlags?.length).toBe(3);
    // each step's display flag lights its own plate (a patch on that plate's cell)
    const lit = s.cells.map(([x, y], k) => (b1.patches ?? []).find((p) => p.flag === s.stepFlags![k]
      && p.cells.some(([px, py]) => px === x && py === y))?.id);
    expect(lit).toEqual(['cs24_lantern_cs24_star_0', 'cs24_wheel_cs24_star_1', 'cs24_crown_cs24_star_2']);
  });

  it('the stars and the lens each keep the party out of what lies past them', () => {
    expect(stillReached({ ...base, forbid: new Set(['CS24_STARS']) }, ['anchor:cs24_anchor_books', 'boss:CS24_BOSS'])).toEqual([]);
    expect(stillReached({ ...base, forbid: new Set(['CS24_LENS']) }, ['boss:CS24_BOSS', 'chest:CHEST_CS24_ORRERY'])).toEqual([]);
  });

  it('the Lufenian steles change their words on LUFENIAN_LEARNED and gate nothing', () => {
    const conds = (b1.inspect ?? []).flatMap((c) => c.text.flatMap((t) => (typeof t === 'string' ? [] : t.condition ? [t.condition] : [])));
    expect(conds).toContain('LUFENIAN_LEARNED');
    const gates = [...base.maps.values()].flatMap((m) => [...(m.keyItemGates ?? []), ...m.transitions]);
    expect(gates.some((g) => (g as { requiredFlag?: string }).requiredFlag === 'LUFENIAN_LEARNED')).toBe(false);
  });
});
