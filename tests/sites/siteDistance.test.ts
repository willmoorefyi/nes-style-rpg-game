/**
 * CS-2 fix2 (the user's playtest round 3, item 1; lesson L29 of docs/CLASSIC_SITES_PLAN.md 18): a site's difficulty
 * matches its distance from the start. Howling Hollow's boss, tuned for a band-end party, stood 18 steps from Cornelia
 * (the Temple of Fiends is 67), so a party met it at Garland's level. For every act-1 site (on foot, band B1) the walk
 * from Cornelia to its door (a town door: its town's world entrance) is measured on the compiled world, all patches
 * on; the level a party has there is read off the story's own bosses on that walk: Garland at the temple (S0's band
 * top) and Bikke at Pravoka (S2's band top), linearly between them and held beyond; and the site's `bossLevel` (the
 * level a careful party beats its boss about 80 % of the time, the boss sim) may not exceed it, rounded up.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { MapData } from '../../src/types/index.js';
import { SITES, compiled } from '../helpers/sitesRepo.js';

const WORLD = compiled('overworld');
const QUEST = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as { stages: { id: string; band: [number, number] }[] };
const top = (id: string): number => QUEST.stages.find((s) => s.id === id)!.band[1];
const WALK = new Set([0, 4, 5, 6, 8, 9, 12, 13]);        // TerrainType on foot

function walkFrom(map: MapData, start: [number, number]): Map<string, number> {
  const W = map.width, H = map.height;
  const col = [...(map.collision as number[])];
  for (const p of map.patches ?? []) for (const [x, y] of p.cells) col[y * W + x] = p.terrain ?? col[y * W + x];
  const dist = new Map([[`${start[0]},${start[1]}`, 0]]);
  const q: [number, number][] = [start];
  for (let i = 0; i < q.length; i++) {
    const [x, y] = q[i];
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = (x + dx + W) % W, ny = (y + dy + H) % H, k = `${nx},${ny}`;
      if (dist.has(k) || !WALK.has(col[ny * W + nx])) continue;
      dist.set(k, dist.get(`${x},${y}`)! + 1);
      q.push([nx, ny]);
    }
  }
  return dist;
}

const spot = (id: string): [number, number] => (WORLD as unknown as { spots: Record<string, { at: [number, number] }> }).spots[id].at;
const DIST = walkFrom(WORLD, spot('a1_s_cornelia'));
const steps = (c: [number, number]): number => DIST.get(`${c[0]},${c[1]}`) ?? Infinity;
const TEMPLE = steps(spot('a1_s_temple')), PRAVOKA = steps(spot('a1_s_pravoka'));

/** The level a party has `d` steps from Cornelia (rounded up). */
export function levelAt(d: number): number {
  const [a, b] = [top('S0'), top('S2')];
  if (d <= TEMPLE) return a;
  return Math.ceil(a + (b - a) * Math.min(1, (d - TEMPLE) / (PRAVOKA - TEMPLE)));
}

const TOWN_SPOT: Record<string, string> = { pravoka: 'a1_s_pravoka' };
const doorSteps = (d: { kind: string; map: string; spot?: string }): number =>
  steps(spot(d.kind === 'world' ? d.spot! : TOWN_SPOT[d.map]));

describe('L29: an act-1 site is as hard as its distance from the start allows', () => {
  it('the story bosses anchor the curve: the temple, then Pravoka further', () => {
    expect(TEMPLE).toBeGreaterThan(40);
    expect(PRAVOKA).toBeGreaterThan(TEMPLE);
  });

  for (const s of SITES.sites.filter((x) => x.region === 'a1')) {
    it(`${s.id} ${s.name}: its boss level ${s.bossLevel} suits its nearest door`, () => {
      expect(s.bossLevel).toBeDefined();
      const d = Math.min(...s.doors.map(doorSteps));
      expect(d).toBeLessThan(Infinity);
      expect(s.bossLevel!, `${d} steps from Cornelia allow L${levelAt(d)}`).toBeLessThanOrEqual(levelAt(d));
    });
  }

  it('RED: the Hollow where it stood (18 steps, beside Cornelia\'s west road) with its L5 boss fails', () => {
    expect(levelAt(18)).toBeLessThan(5);
    expect(levelAt(PRAVOKA)).toBeGreaterThanOrEqual(5);
  });
});
