/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 4.2 items 1-2, 7.2 item 2): the TS twin of world.py's `sites` and
 * `sites_basins` lines on the compiled world, through the field rules. Every world door is on walkable land with its
 * spot; the doors without `reachNeeds` are reached from Cornelia with the bridge built and every site flag off (on
 * foot; CS-2: for a band that owns the ship, also by sea from Pravoka's dock to every dock of its water, then on foot;
 * CS-4: for a band that owns the canoe, on foot and by canoe; CS-5: an airship door, by a grass landing within 12 steps;
 * CS-6, CS-L100: for a band that owns the airship, on foot and by canoe from every grass cell, where it may set down),
 * at least one per site; with the site's own flags on all its doors share one walking component; and the beacon
 * causeway (the only site element so far) leaves every ship-reachable Water cell but its own reachable.
 */
import { describe, expect, it } from 'vitest';
import { canEnter, type FieldState } from '../../src/systems/fieldRules.js';
import { airshipTerrainLands } from '../../src/systems/fieldRulesVehicles.js';
import { stepTo } from '../../src/systems/worldWrap.js';
import type { FieldMode, MapData } from '../../src/types/index.js';
import { compiled, SITES } from '../helpers/sitesRepo.js';

const W: MapData = compiled('overworld');
const BASE = ['GARLAND_DEFEATED', 'PRINCESS_RESCUED', 'GOT_LUTE', 'INTRO_COMPLETE', 'BRIDGE_BUILT'];
const state = (flags: string[], mode: FieldMode = 'walking'): FieldState => ({ flags: new Set(flags), items: new Set(), mode, vehicles: [] });

/** CS-4: with `canoe`, a step may also be taken in canoe mode (rivers and lakes), as the field's canoe item allows. */
function reach(from: [number, number][], st: FieldState, canoe = false): Set<number> {
  const seen = new Set(from.map(([x, y]) => y * W.width + x));
  const q = [...seen];
  for (let i = 0; i < q.length; i++) {
    const c = { x: q[i] % W.width, y: Math.floor(q[i] / W.width) };
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const n = stepTo(W, c, dx, dy);
      if (!n || !(canEnter(W, n, st.mode, st) || (canoe && canEnter(W, n, 'canoe', st)))) continue;
      const k = n.y * W.width + n.x;
      if (!seen.has(k)) { seen.add(k); q.push(k); }
    }
  }
  return seen;
}
const at = (e: string): [number, number] => W.entrances![e];
const key = ([x, y]: [number, number]): number => y * W.width + x;

/** CS-2: the walkable cells beside every dock (and berth) the ship reaches from Pravoka's, Bikke beaten. */
function landfall(flags: string[] = [...BASE, 'BIKKE_DEFEATED']): [number, number][] {
  const docks = W.docks ?? [];
  const home = docks.find((d) => d.id === 'a1_pravoka')!;
  const sea = reach([[home.x, home.y]], state(flags, 'ship'));
  const out: [number, number][] = [];
  for (const d of docks) {
    for (const [bx, by] of [[d.x, d.y], ...(d.berths ?? [])] as [number, number][]) {
      if (!sea.has(key([bx, by]))) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        if (canEnter(W, { x: bx + dx, y: by + dy }, 'walking', state(flags))) out.push([bx + dx, by + dy]);
      }
    }
  }
  return out;
}
/** CS-3 (gates_sites.PASSES): the Giant's Tunnel joins its two world mouths (the way onto the cape, site 11). */
const PASSES: [string, string][] = [['ert_giant', 'ert_giant_west']];
function through(from: [number, number][], st: FieldState, canoe = false): Set<number> {
  const seeds = [...from];
  let seen = reach(seeds, st, canoe);
  for (;;) {
    const more = PASSES.flatMap(([a, b]) => [[a, b], [b, a]]).filter(([a, b]) => seen.has(key(at(a))) && !seen.has(key(at(b))))
      .map(([, b]) => at(b));
    if (!more.length) return seen;
    seeds.push(...more);
    seen = reach(seeds, st, canoe);
  }
}
const CANAL_BANDS = new Set(['B4', 'B5', 'B6', 'B7']);   // every band after S10 starts with the canal cut
const SHIP_BANDS = new Set(['B2', 'B3', 'B4', 'B5', 'B6', 'B7']);   // every band after B1 starts with the ship (S2)
const CANOE_BANDS = new Set(['B5', 'B6', 'B7']);   // CS-4 (gates_sites_canoe.canoe_bands): every band after S14 has the canoe
/** CS-5 (gates_sites_air): a door with `vehicle: airship` is reached by a grass landing spot within 12 steps of it on
 *  foot (its band owns the airship: B5 on, S17). */
const AIR_STEPS = 12;
function landingNear(door: [number, number], st: FieldState): boolean {
  const landings = new Set(Object.values(W.spots ?? {}).filter((s) => s.kind === 'landing').map((s) => key(s.at as [number, number])));
  let ring = [key(door)];
  const seen = new Set(ring);
  for (let d = 0; d <= AIR_STEPS; d++) {
    if (ring.some((k) => landings.has(k))) return true;
    const next: number[] = [];
    for (const k of ring) {
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const n = stepTo(W, { x: k % W.width, y: Math.floor(k / W.width) }, dx, dy);
        if (!n || !canEnter(W, n, 'walking', st)) continue;
        const nk = key([n.x, n.y]);
        if (!seen.has(nk)) { seen.add(nk); next.push(nk); }
      }
    }
    ring = next;
  }
  return false;
}
const AIR_BANDS = new Set(['B6', 'B7']);   // CS-6 (gates_sites_air.air_bands): every band after S17 has the airship

describe('the sites on the world (sites)', () => {
  const walked = through([at('cornelia')], state(BASE));
  const sailed = through([at('cornelia'), ...landfall()], state([...BASE, 'BIKKE_DEFEATED']));
  // CS-3 (gates_sites.canal_bands): a band after S10 has the canal cut, so the ship reaches the ocean's docks too
  const cut = [...BASE, 'BIKKE_DEFEATED', 'CANAL_OPEN'];
  const canal = through([at('cornelia'), ...landfall(cut)], state(cut));
  const canoe = through([at('cornelia'), ...landfall(cut)], { ...state([...cut, 'CANOE_GIVEN']), items: new Set(['canoe']) }, true);
  // CS-6: the airship sets down on any grass cell it can walk from (the canal cut, the canoe owned)
  const canoeState = { ...state([...cut, 'CANOE_GIVEN']), items: new Set(['canoe']) };
  const grass = (W.collision ?? []).flatMap((t, i): [number, number][] => {
    const c = { x: i % W.width, y: Math.floor(i / W.width) };
    return airshipTerrainLands(t) && canEnter(W, c, 'walking', canoeState) ? [[c.x, c.y]] : [];
  });
  const air = through([at('cornelia'), ...grass], canoeState, true);
  for (const s of SITES.sites) {
    const doors = s.doors.filter((d) => d.kind === 'world');
    if (!doors.length) continue;
    const off = AIR_BANDS.has(s.band) ? air : CANOE_BANDS.has(s.band) ? canoe : CANAL_BANDS.has(s.band) ? canal : SHIP_BANDS.has(s.band) ? sailed : walked;
    it(`${s.id}: doors on walkable land with their spots, reached in its band's mode, one component with its flags on`, () => {
      for (const d of doors) {
        expect(canEnter(W, { x: at(d.entrance)[0], y: at(d.entrance)[1] }, 'walking', state(BASE))).toBe(true);
        expect(W.spots![d.spot!].at).toEqual(at(d.entrance));
        const reached = d.vehicle === 'airship' ? landingNear(at(d.entrance), state(BASE)) : off.has(key(at(d.entrance)));
        expect(reached, `${d.entrance} with the site flags off`).toBe(!(d.reachNeeds ?? []).length);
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
