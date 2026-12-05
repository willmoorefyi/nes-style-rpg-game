/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 4.2 items 1-2, 7.2 item 2): the TS twin of world.py's `sites` and
 * `sites_basins` lines on the compiled world, through the field rules. Every world door is on walkable land with its
 * spot; the doors without `reachNeeds` are reached on foot from Cornelia with the bridge built and every site flag
 * off, at least one per site; with the site's own flags on all its doors share one walking component; and the beacon
 * causeway (the only site element so far) leaves every ship-reachable Water cell but its own reachable.
 */
import { describe, expect, it } from 'vitest';
import { canEnter, type FieldState } from '../../src/systems/fieldRules.js';
import { stepTo } from '../../src/systems/worldWrap.js';
import type { FieldMode, MapData } from '../../src/types/index.js';
import { compiled, SITES } from '../helpers/sitesRepo.js';

const W: MapData = compiled('overworld');
const BASE = ['GARLAND_DEFEATED', 'PRINCESS_RESCUED', 'GOT_LUTE', 'INTRO_COMPLETE', 'BRIDGE_BUILT'];
const state = (flags: string[], mode: FieldMode = 'walking'): FieldState => ({ flags: new Set(flags), items: new Set(), mode, vehicles: [] });

function reach(from: [number, number][], st: FieldState): Set<number> {
  const seen = new Set(from.map(([x, y]) => y * W.width + x));
  const q = [...seen];
  for (let i = 0; i < q.length; i++) {
    const c = { x: q[i] % W.width, y: Math.floor(q[i] / W.width) };
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const n = stepTo(W, c, dx, dy);
      if (!n || !canEnter(W, n, st.mode, st)) continue;
      const k = n.y * W.width + n.x;
      if (!seen.has(k)) { seen.add(k); q.push(k); }
    }
  }
  return seen;
}
const at = (e: string): [number, number] => W.entrances![e];
const key = ([x, y]: [number, number]): number => y * W.width + x;

describe('the sites on the world (sites)', () => {
  const off = reach([at('cornelia')], state(BASE));
  for (const s of SITES.sites) {
    const doors = s.doors.filter((d) => d.kind === 'world');
    if (!doors.length) continue;
    it(`${s.id}: doors on walkable land with their spots, reached on foot, one component with its flags on`, () => {
      for (const d of doors) {
        expect(canEnter(W, { x: at(d.entrance)[0], y: at(d.entrance)[1] }, 'walking', state(BASE))).toBe(true);
        expect(W.spots![d.spot!].at).toEqual(at(d.entrance));
        expect(off.has(key(at(d.entrance))), `${d.entrance} with the site flags off`).toBe(!(d.reachNeeds ?? []).length);
      }
      const flags = [...BASE, ...(s.worldElements ?? []).map((e) => e.flag)];
      const comp = reach([at(doors[0].entrance)], state(flags));
      for (const d of doors) expect(comp.has(key(at(d.entrance))), d.entrance).toBe(true);
    });
  }
});

describe('the site elements and the ship (sites_basins)', () => {
  it('the causeway takes only its own cells from the ship\'s water', () => {
    const docks = (W.docks ?? []).map((d): [number, number] => [d.x, d.y]);
    const ship = (flags: string[]) => reach(docks, state(flags, 'ship'));
    const before = ship(BASE);
    const after = ship([...BASE, 'CS03_BEACON']);
    const cells = new Set((W.patches ?? []).find((p) => p.id === 'a1_cs03_causeway')!.cells.map(([x, y]) => y * W.width + x));
    expect([...before].filter((c) => !after.has(c) && !cells.has(c))).toEqual([]);
    expect([...after].filter((c) => !before.has(c))).toEqual([]);
  });
});
