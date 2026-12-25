/**
 * NW-3 (docs/NATURAL_WORLD_PLAN.md 3.6.2, 3.6.3, 3.10): act 1's pins and promises on the NW world source. The pins
 * (`layouts/a1/world_a1_pins.py`, derived by NW-3 from pass W's world, the source since NW-5) keep every act-1
 * entrance, door, gate, patch cell, spot and placed object at pass W's cell + (54, 44) ("today" below is pass W's
 * world, frozen at NW-5 in `tests/fixtures/passW/overworld.yaml`); each pin cell has its material; the
 * bridge is the only way off the peninsula; the tomb is reached only over the east footbridge; the temple before the
 * bridge, Matoya and Pravoka after it; Pravoka's channel keeps 6 Water cells per row; exactly 2 key-item gates; the
 * land beyond the bridge is larger than the peninsula (OW-15); the boulders stand on grass; and the roads are one
 * network whose every dead end is a gate, door, entrance, bridge or TOMB_END cell itself (3.10: no stub).
 * Replaces `tests/quest/a1/frozenCore.test.ts` for the NW world (moved into `tests/quest/a1/` at NW-5).
 */
import { describe, it, expect } from 'vitest';
import {
  ACT1, act1Cell, inAct1, key, nw, pin, reach, size, steps, today, withBridge, walkable, grid, type XY,
} from './nwA1.js';

const g = grid(nw);
const tg = grid(today);
const E = nw.entrances;
const off = withBridge(nw, false);
const on = withBridge(nw, true);
const at = ([x, y]: XY): string => g[y][x];
const patch = nw.patches.find((p) => p.id === 'north_bridge')!;
const todayPatch = today.patches.find((p) => p.id === 'north_bridge')!;
/** today's bridge cells (`=`) of the east river box (x 100-118, y 99-122): the east footbridge */
const footbridge: XY[] = [];
for (let y = 99; y <= 122; y++) for (let x = 100; x <= 118; x++) if (tg[y][x] === '=') footbridge.push(pin([x, y]));
const tombEnd = nw.road_check!.ends[0];
/** Pass S1 (docs/STEPS_ORIG_PLAN.md 5.3.3, D-S3: the original's figures replace pass W's): the temple, Matoya and Pravoka moved to
 * the original's offsets, each with its kept block (rel deltas from pass W's pins); everything else of act 1 stays. */
const S1_MOVED: Record<string, XY> = { temple: [-9, -31], a1_matoya: [34, -10], a1_pravoka: [19, 0] };
const DOOR_MAP: Record<string, string> = { 'temple-of-fiends': 'temple', 'matoya-cave': 'a1_matoya', pravoka: 'a1_pravoka' };
const SPOT_OF: Record<string, string> = { a1_s_temple: 'temple', a1_s_temple_road: 'temple', a1_s_matoya: 'a1_matoya',
  a1_s_pravoka: 'a1_pravoka', a1_s_pravoka_ship: 'a1_pravoka' };
const OBJ_OF: Record<string, XY> = { temple: [-9, -31], matoya_cave: [34, -10], pravoka: [19, 0], cairn: [19, 0] };
const mv = (c: XY, d: XY = [0, 0]): XY => [c[0] + d[0], c[1] + d[1]];
/** PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7): Pravoka's canonical berth (the dock, the brig's spawn and its spot)
 * moved one west into the harbour's bay, under the town's gate; `a1_s_pravoka_berth` is a new spot (a bay berth). */
const PT3_BERTH: XY = [-1, 0];
/** Pass CS-1 (docs/CLASSIC_SITES_PLAN.md 7.2 item 1): act 1's Classic sites are placed by `a1/world_a1_sites.py`, not
 * the pins: their spots, their icons (`cs*` names) and the beacon tower's inspect cell are not pass W's. */
const CS_SPOTS = ['a1_s_crypt', 'a1_s_lighthouse', 'a1_s_cove', 'a1_s_hollow'];
const isSite = (o: { name?: string; text?: unknown }): boolean => (o.name ?? '').startsWith('cs')
  || ['A squat signal tower', 'PRAVOKA LIGHT'].some((t) => JSON.stringify(o.text ?? '').includes(t));
const NEW_SPOTS = new Set(['a1_s_pravoka_berth', ...CS_SPOTS]);

describe('act 1 pins (NW-3, 3.6.2)', () => {

  it('every act-1 entrance, door, gate, patch cell, dock and spot is today\'s cell + (54, 44), or moved by S1 to the original', () => {
    for (const e of ACT1) expect(E[e], e).toEqual(mv(pin(today.entrances[e]), S1_MOVED[e]));
    const maps = new Set(['cornelia', 'temple-of-fiends', 'matoya-cave', 'pravoka']);
    const doors = (s: typeof nw) => s.transitions.filter((t) => maps.has(t.targetMap));
    expect(doors(nw)).toHaveLength(7);
    expect(doors(nw)).toEqual(doors(today).map((t) => {
      const d = S1_MOVED[DOOR_MAP[t.targetMap]] ?? [0, 0];
      return { ...t, x: t.x + 54 + d[0], y: t.y + 44 + d[1] };
    }));
    expect((nw.keyItemGates ?? []).map((k) => [k.x, k.y])).toEqual((today.keyItemGates ?? []).map((k) => pin([k.x, k.y])));
    expect(patch.cells).toEqual(todayPatch.cells.map(pin));
    const dock = (s: typeof nw) => s.docks.find((d) => d.id === 'a1_pravoka')!;
    expect([dock(nw).x, dock(nw).y]).toEqual(mv(mv(pin([dock(today).x, dock(today).y]), S1_MOVED.a1_pravoka), PT3_BERTH));
    expect(nw.world.basins.aldi).toEqual(pin(today.world.basins.aldi));
    // a landing spot may be resolved to the nearest grass cell (spots.resolve): the temple's moves 1 off the road
    const spots = (s: typeof nw) => Object.entries(s.spots).filter(([k]) => k.startsWith('a1_s_') && !NEW_SPOTS.has(k));
    expect(spots(nw).map(([k]) => k)).toEqual(spots(today).map(([k]) => k));
    for (const [k, v] of spots(today)) {
      const [x, y] = mv(mv(pin(v.at), S1_MOVED[SPOT_OF[k]]), k === 'a1_s_pravoka_ship' ? PT3_BERTH : [0, 0]);
      const [nx, ny] = nw.spots[k].at;
      const d = Math.abs(nx - x) + Math.abs(ny - y);
      if (k === 'a1_s_temple_airship') expect(Math.abs(nx - E.temple[0]) + Math.abs(ny - E.temple[1])).toBeLessThan(16);
      else if (v.kind === 'landing') expect(d, k).toBeLessThanOrEqual(2);
      else expect([nx, ny], k).toEqual([x, y]);
      if (v.kind === 'landing') expect(at([nx, ny]), k).toBe('.');
    }
  });

  it('every placed act-1 object, inspect cell and NPC is today\'s, moved by (54, 44) (and by S1 for the moved sites)', () => {
    const was = (list: { x: number; y: number; name?: string; type?: string }[] | undefined) => new Set((list ?? [])
      .filter((o) => inAct1([o.x, o.y]))
      .map((o) => key(mv(pin([o.x, o.y]), OBJ_OF[o.name ?? ''] ?? (o.type === 'ship' ? mv(S1_MOVED.a1_pravoka, PT3_BERTH)
        : (o as { text?: string[] }).text?.[0]?.startsWith('Travellers') ? OBJ_OF.cairn : [0, 0])))));
    for (const [name, now, then] of [['objects', nw.objects, today.objects], ['inspect', nw.inspect, today.inspect],
      ['npcs', nw.npcs, today.npcs], ['vehicles', nw.vehicles, today.vehicles]] as const) {
      // (the lighthouse is placed anew, NW-RINT: its own test below)
      // (and PT-4's mooring posts at Pravoka's dock, docs/PLAYTEST_ELFHEIM_PLAN.md)
      const mine = (now ?? []).filter((o) => act1Cell([o.x, o.y])
        && !['lighthouse', 'pravoka_mooring'].includes((o as { name?: string }).name ?? '')
        && !((o as { name?: string }).name ?? '').startsWith('harbour_')   // PT3 R4: the harbours' dressing
        && !isSite(o as { name?: string; text?: unknown }));                 // pass CS-1: the sites' icons
      expect(mine.length, name).toBeGreaterThan(0);
      for (const o of mine) expect(was(then).has(key([o.x, o.y])), `${name} at (${o.x}, ${o.y})`).toBe(true);
    }
    expect((nw.npcs ?? []).filter((n) => act1Cell([n.x, n.y])).map((n) => n.id).sort())
      .toEqual(['bridge_worker_e', 'bridge_worker_w', 'chest_tomb']);
  });

  it("Pravoka's lighthouse (NW-RINT) stands on coastal rock across the channel from Pravoka's icon", () => {
    const lh = (nw.objects ?? []).filter((o) => (o as { name?: string }).name === 'lighthouse');
    expect(lh).toHaveLength(1);
    const { x, y } = lh[0];
    const pv = (nw.objects ?? []).find((o) => (o as { name?: string }).name === 'pravoka')!;
    for (let j = 0; j < 3; j++) {
      for (let i = 0; i < 2; i++) expect(at([x + i, y + j]), `rock (${x + i}, ${y + j})`).toBe('m');
      expect(at([x - 1, y + j]), `the channel at (${x - 1}, ${y + j})`).toBe('o');
    }
    expect(Math.hypot(x - pv.x, y - pv.y)).toBeLessThanOrEqual(12);
  });

  it('every pin cell has its material', () => {
    for (const e of ACT1) expect(walkable(at(E[e])), e).toBe(true);
    patch.cells.forEach((c, i) => expect(at(c), `patch ${key(c)}`).toBe(i < 4 ? 'o' : '='));
    expect(footbridge).toHaveLength(2);
    for (const c of footbridge) expect(at(c), `footbridge ${key(c)}`).toBe('=');
    const [sx, sy] = nw.world.basins.aldi;
    for (let y = sy - 3; y < sy; y++) expect(at([sx, y]), `jetty (${sx}, ${y})`).toBe('=');
    expect(at([sx, sy])).toBe('o');
    const dock = nw.docks.find((d) => d.id === 'a1_pravoka')!;
    expect(at([dock.x, dock.y])).toBe('o');
    const boulders = (nw.objects ?? []).filter((o) => JSON.stringify(o).includes('"boulder"') && o.name !== 'cairn'
      && act1Cell([o.x, o.y]) && !isSite(o));             // act 1's (NW-R: the other regions' dressing has boulders too)
    expect(boulders).toHaveLength(3);
    for (const b of boulders) expect(at([b.x, b.y]), `boulder (${b.x}, ${b.y})`).toBe('.');
    // the city's moat ponds and its stream under the town are today's cells
    for (let y = 107; y <= 110; y++) for (let x = 90; x <= 94; x++) {
      if ('≈r'.includes(tg[y][x])) expect(at(pin([x, y])), `city (${x}, ${y})`).toBe(tg[y][x]);
    }
  });
});

describe("act 1's promises (NW-3, 3.6.3)", () => {
  it('the bridge is the only way off the peninsula (barrier spine): closed with the patch off, open with it on', () => {
    expect(reach(off, E.cornelia, E.north_shore)).toBe(false);
    expect(reach(off, E.cornelia, E.a1_pravoka)).toBe(false);
    expect(reach(on, E.cornelia, E.north_shore)).toBe(true);
  });

  it('the tomb is reachable on foot before the bridge, only over the east footbridge', () => {
    expect(reach(off, E.cornelia, tombEnd)).toBe(true);
    const cut = off.map((r) => [...r]);
    for (const [x, y] of footbridge) cut[y][x] = 'r';
    expect(reach(cut, E.cornelia, tombEnd)).toBe(false);
    expect((nw.inspect ?? []).filter((i) => JSON.stringify(i.text).includes('Here lies Erdrick'))).toHaveLength(2);
  });

  it('the temple before BRIDGE_BUILT; Matoya and Pravoka after it', () => {
    expect(reach(off, E.cornelia, E.temple)).toBe(true);
    expect(reach(on, E.cornelia, E.a1_matoya)).toBe(true);
    expect(reach(on, E.cornelia, E.a1_pravoka)).toBe(true);
  });

  it("Pravoka's channel keeps at least 6 Water cells on every row rel y -16..-1, east of rel x 59 (pass S1's channel)", () => {
    const short: string[] = [];
    for (let y = -16; y <= -1; y++) {
      const [x0, yy] = [146 + 59, 155 + y];
      let n = 0;
      while (on[yy][x0 + n] === 'o') n++;
      if (n < 6) short.push(`row ${yy}: ${n}`);
    }
    expect(short).toEqual([]);
  });

  it('exactly 2 key-item gates, the bridge\'s, on the patch\'s gate cells', () => {
    const gates = nw.keyItemGates ?? [];
    expect(gates.map((k) => k.requiredFlag)).toEqual(['BRIDGE_BUILT', 'BRIDGE_BUILT']);
    expect(gates.map((k) => [k.x, k.y])).toEqual(patch.cells.slice(4));
  });

  it('OW-15: the land walkable from the north shore is larger than the peninsula', () => {
    expect(size(off, E.north_shore)).toBeGreaterThan(size(off, E.cornelia));
  });
});

describe("act 1's roads (NW-3, 3.10: Cornelia's stubs fixed)", () => {
  const road = (c: string) => c === ',' || c === ':' || c === '=';
  const marks = new Set([
    ...nw.transitions.map((t) => key([t.x, t.y])), ...Object.values(E).map(key),
    ...(nw.keyItemGates ?? []).map((k) => key([k.x, k.y])), key(tombEnd),
  ]);

  it('road_check is on with no_stubs and ends at TOMB_END (a road cell)', () => {
    expect(nw.road_check).toMatchObject({ materials: ['dirt'], no_stubs: true });
    expect(',:'.includes(at(tombEnd))).toBe(true);
  });

  it('every road tip of act 1 is a gate, door, entrance, bridge or TOMB_END cell itself', () => {
    const bad: string[] = [];
    for (let y = 100; y < 200; y++) for (let x = 110; x < 200; x++) {
      if (!road(g[y][x]) || g[y][x] === '=') continue;
      const n = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => road(g[y + dy][x + dx])).length;
      if (n <= 1 && !marks.has(key([x, y]))) bad.push(key([x, y]));
    }
    expect(bad).toEqual([]);
  });

  it("Cornelia's four gates, the bridge foot, the temple door, the jetty and the tomb share one road network", () => {
    const s = new Set<string>();
    steps(g, E.cornelia, road).forEach((r, y) => r.forEach((v, x) => { if (v !== Infinity) s.add(key([x, y])); }));
    const doors = nw.transitions.filter((t) => t.targetMap === 'cornelia' || t.targetMap === 'temple-of-fiends');
    for (const t of doors) expect(s.has(key([t.x, t.y])) || s.has(key([t.x, t.y + 1])), `${t.targetMap} (${t.x}, ${t.y})`).toBe(true);
    expect(s.has(key(pin([93, 97]))), 'the bridge foot').toBe(true);
    expect(s.has(key(tombEnd)), 'TOMB_END').toBe(true);
    const [sx, sy] = nw.world.basins.aldi;
    expect(s.has(key([sx, sy - 1])), 'the jetty').toBe(true);
  });
});
