/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md D-CS8, user ruling 2026-12-05): every site boss is a real boss. The boss fight
 * of each site leads with a named site-boss record (`bossOf` an ordinary FF1 enemy, on its sprite and size, `tuned`,
 * no num, a description, boss phases), the encounter is `isBoss` (boss music, no Run as the game's other bosses) and
 * its message names the boss; the bestiary lists the boss right under its enemy with that enemy's number, and the
 * title total still counts the 128 top-level entries.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import type { EnemyData } from '../../src/types/index.js';
import { validateBestiary } from '../../src/core/bestiaryValidation.js';
import { buildEntries } from '../../src/scenes/bestiary/bestiaryModel.js';
import { listedCount, withFormSubEntries } from '../../src/scenes/bestiary/bestiaryForms.js';
import { compiled, SITES } from '../helpers/sitesRepo.js';

const ENEMIES = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as EnemyData[];
const byId = new Map(ENEMIES.map((e) => [e.id, e]));
const DATA = validateBestiary(parse(readFileSync('assets/data/bestiary.yaml', 'utf-8')));

describe('site bosses (D-CS8)', () => {
  for (const s of SITES.sites) {
    it(`${s.id}: a named boss record leads the boss fight, and the message names it`, () => {
      const fights = s.maps.flatMap((m) => compiled(m.id).scriptedEncounters ?? []).filter((e) => e.flag === s.boss);
      expect(fights).toHaveLength(1);
      const [fight] = fights;
      expect(fight.isBoss).toBe(true);
      const boss = byId.get(fight.enemyIds[0])!;
      expect(boss.bossOf, boss.id).toBeDefined();
      const base = byId.get(boss.bossOf!)!;
      expect(base.num).toBeDefined();
      expect([boss.sprite, boss.size]).toEqual([base.sprite, base.size]);
      expect(boss.num).toBeUndefined();
      expect(boss.tuned).toBe(true);
      expect(boss.description?.length).toBeGreaterThan(20);
      expect(boss.bossPhases?.length).toBeGreaterThan(0);
      expect(boss.stats.hp).toBeGreaterThan(base.stats.hp * 4);
      expect(fight.message).toContain(boss.name);
      for (const id of fight.enemyIds.slice(1)) expect(byId.get(id)?.bossOf, `${id} is a plain escort`).toBeUndefined();
    });
  }

  it('the bestiary lists each site boss under its enemy with that number; the total stays 128', () => {
    const entries = withFormSubEntries(buildEntries(ENEMIES, DATA, new Map(), () => true), ENEMIES, DATA, () => true);
    for (const boss of ENEMIES.filter((e) => e.bossOf)) {
      const at = entries.findIndex((e) => e.id === boss.id);
      const root = entries.findIndex((e) => e.id === boss.bossOf);
      expect(at).toBeGreaterThan(root);
      expect(entries.slice(root + 1, at).every((e) => byId.get(e.id)?.bossOf === boss.bossOf)).toBe(true);
      expect(entries[at].label.split(' ')[0]).toBe(entries[root].label.split(' ')[0]);
      expect(entries[at].boss).toBe(true);
    }
    expect(listedCount(entries)).toBe(128);
  });
});
