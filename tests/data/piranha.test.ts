/**
 * Pass CG-10 (docs/CLASSIC_GAPS_PLAN.md 11; the NES original, facts §11): bestiary slot 51, the Piranha (NES CARIBE), at NES
 * stats, met only on the rivers by canoe: the compiled overworld's canoe zones hold it in groups of 2-4 (D-CG19).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { EnemyData, MapData } from '../../src/types/index.js';

const ENEMIES = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as EnemyData[];
const WORLD = parse(readFileSync('assets/maps/ai/overworld.yaml', 'utf-8')) as MapData;

describe('CG-10: the Piranha', () => {
  it('is enemy 51 at NES CARIBE stats', () => {
    const p = ENEMIES.find((e) => e.id === 'piranha')!;
    expect(p.num).toBe(51);
    expect([p.stats.hp, p.stats.attack, p.stats.defense, p.stats.accuracy, p.stats.evade, p.stats.magicDefense])
      .toEqual([92, 22, 0, 23, 72, 68]);
    expect([p.xpReward, p.goldReward, p.surprise]).toEqual([240, 20, 30]);
  });

  it('has its own user-rendered sheet (EF-H, 2026-12-02), not the red piranha\'s palette swap', () => {
    const atlas = JSON.parse(readFileSync('assets/sprites/monsters-ai.json', 'utf-8')) as
      { sheets: Record<string, { cell: number[]; floating?: boolean; variantOf?: string; source?: string }> };
    const meta = JSON.parse(readFileSync('assets-src/gen/approved/piranha/monster_small.json', 'utf-8')) as
      { backend: string; floating: boolean; size: string };
    expect([meta.backend, meta.floating, meta.size]).toEqual(['user', true, 'small']);
    expect(atlas.sheets.piranha, 'atlas sheet').toBeTruthy();
    expect(atlas.sheets.piranha.cell).toEqual([100, 80]);
    expect(atlas.sheets.piranha.cell).not.toEqual(atlas.sheets.red_piranha.cell);
  });

  it('the compiled world\'s river zones roll it, 2-4 at a time', () => {
    const zones = (WORLD.encounterZones ?? []).filter((z) => ['wat_streams', 'fir_rivers', 'wnd_tarns'].includes(z.id));
    expect(zones.map((z) => z.id).sort()).toEqual(['fir_rivers', 'wat_streams']);   // the world has no wnd_tarns zone since pass S1
    for (const z of zones) {
      const g = z.encounters.flatMap((e) => ('groups' in e ? e.groups : [])).find((x) => x?.id === 'piranha');
      expect(g, z.id).toMatchObject({ id: 'piranha', min: 2, max: 4 });
    }
  });
});
