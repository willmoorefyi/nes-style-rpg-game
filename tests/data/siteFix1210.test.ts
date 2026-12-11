/**
 * Playtest fix 2 (cs-fix-1210a, docs/CLASSIC_SITES_PLAN.md "Playtest fix 2"):
 * - CS-L143 (rule 32): a chest standing in flood-toggled water is hidden while the water is up (the Millrace B2 barge's
 *   chest showed on top of the flooded lock; since CS-L147 Lock B is found HIGH, so the chest shows once B is drained); every site map, every flooding patch and every drained water patch.
 * - CS-L145 (rule 34): the Undercroft's gutter T and drains are built from its straights: the channel px of every
 *   join equal the straights' own, so the width and the water colour match exactly.
 * - CS-L146 (rule 35): every drain lies under its mist bank (hidden until the bank parts), and the gutter and its banks
 *   share one `flow` (the clean water runs from the font to the drains, the mist parting as it arrives).
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { readRgbaPng } from '../helpers/pngAlpha.js';
import type { MapData } from '../../src/types/index.js';

const SITES = parse(readFileSync('assets/data/sites.yaml', 'utf8')) as { sites: { maps: { id: string }[] }[] };
const IDS = SITES.sites.flatMap((s) => s.maps.map((m) => m.id));
const load = (id: string): MapData => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf8')) as MapData;
const WET = new Set([2, 7, 11]);   // Water, River, Lake

describe('CS-L143: a chest in flood-toggled water is hidden while it is flooded', () => {
  it.each(IDS)('%s', (id) => {
    const m = load(id);
    const bad: string[] = [];
    for (const n of m.npcs) {
      for (const p of m.patches ?? []) {
        if (WET.has(p.terrain) && p.cells.some(([x, y]) => x === n.x && y === n.y) && n.hideIf !== p.flag) {
          bad.push(`${n.id} in ${p.id}'s water without hideIf ${p.flag}`);
        }
      }
      for (const w of m.water?.patches ?? []) {
        const inside = w.rows.some(([y, x0, x1]) => y === n.y && n.x >= x0 && n.x <= x1);
        if (inside && (w.wet ? n.hideIf !== w.flag : n.showIf !== w.flag)) {
          bad.push(`${n.id} in ${w.flag}'s ${w.wet ? 'flood' : 'drained bed'} without ${w.wet ? 'hideIf' : 'showIf'}`);
        }
      }
    }
    expect(bad).toEqual([]);
  });

  it('pins the Millrace barge chest', () => {
    expect(load('ert-millrace-b2').npcs.find((n) => n.id === 'cs28_chest_barge')?.showIf).toBe('CS28_LOCK_B');
  });
});

const SHEET = JSON.parse(readFileSync('assets-src/gen/approved/town/cs3_sites.json', 'utf8')) as
  { pieces: Record<string, { at: [number, number] }> };
const IMG = readRgbaPng('assets-src/gen/approved/town/cs3_sites.png');
function px(piece: string, x: number, y: number): number[] {
  const [cx, cy] = SHEET.pieces[piece].at;
  const i = ((cy * 48 + y) * IMG.width + cx * 48 + x) * 4;
  return [IMG.data[i], IMG.data[i + 1], IMG.data[i + 2], IMG.data[i + 3]];
}

describe('CS-L145: the gutter joins match the straights exactly', () => {
  it.each(['dry', 'wet'])('%s: the T and the drains carry the straights\' own channel', (st) => {
    const bad: string[] = [];
    for (let y = 0; y < 23; y++) for (let x = 0; x < 48; x++) {     // the north arm of the T and of the south drain
      const want = px(`gutter_ns_${st}`, x, y).join();
      if (y < 17 && px(`gutter_t_${st}`, x, y).join() !== want) bad.push(`t ${x},${y}`);
      if (px(`gutter_end_s_${st}`, x, y).join() !== want && px(`gutter_ns_${st}`, x, y)[3]) bad.push(`end_s ${x},${y}`);
    }
    for (let y = 0; y < 48; y++) for (let x = 0; x < 20; x++) {     // the west arm of the east drain, mirrored for the west
      const want = px(`gutter_ew_${st}`, x, y);
      if (!want[3]) continue;
      if (px(`gutter_end_e_${st}`, x, y).join() !== want.join()) bad.push(`end_e ${x},${y}`);
      if (px(`gutter_end_w_${st}`, 47 - x, y).join() !== want.join()) bad.push(`end_w ${47 - x},${y}`);
    }
    for (let x = 0; x < 48; x++) for (const y of [24, 25]) {        // the T's cross channel is the straight's
      if (px(`gutter_t_${st}`, x, y).join() !== px(`gutter_ew_${st}`, x, y).join()) bad.push(`t cross ${x},${y}`);
    }
    expect(bad.slice(0, 10)).toEqual([]);
  });
});

describe('CS-L146: the drains lie under the mist, and the water flows to them', () => {
  it.each(['ert-undercroft-b1', 'ert-undercroft-b2'])('%s', (id) => {
    const m = load(id);
    const src = parse(readFileSync(`assets-src/maps/${id}.yaml`, 'utf8')) as
      { patches: { id: string; flag: string; objects?: { parts: string[][]; x: number; y: number }[]; flow?: unknown }[] };
    const drains = src.patches.flatMap((p) => (p.objects ?? []).filter((o) => /gutter_end/.test(o.parts[0][0]))
      .map((o) => ({ ...o, flag: p.flag, patch: p.id })));
    expect(drains.length).toBeGreaterThan(0);
    for (const d of drains) {
      expect(d.patch, `${d.parts[0][0]} at ${d.x},${d.y} is a bank's (under its mist)`).toMatch(/^cs10_bank_/);
      const mist = (m.mist ?? []).filter((b) => b.flag === d.flag);
      expect(mist.some((b) => b.rows.some(([y, x0, x1]) => y === d.y && d.x >= x0 && d.x <= x1))).toBe(true);
    }
    for (const p of m.patches ?? []) {
      if (!/^cs10_(gutter|bank)_/.test(p.id)) continue;
      const gutter = (m.patches ?? []).find((q) => q.id === `cs10_gutter_${p.id.split('_')[2]}`);
      expect(p.flow, p.id).toBeDefined();
      expect(p.flow).toEqual(gutter?.flow);
    }
  });
});
