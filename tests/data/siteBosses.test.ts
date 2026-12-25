/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md D-CS8, user ruling 2026-12-05): every site boss is a real boss. The boss fight
 * of each site leads with a named site-boss record (`baseEnemy` an ordinary enemy of the original, on a palette variant of its
 * sprite at about 1.2x and its size, `tuned`, a description, boss phases), the encounter is `isBoss` (boss music, no Run as the game's other
 * bosses) and its message names the boss. User ruling 2026-12-06: each site boss is its own top-level bestiary entry
 * numbered after Chaos (129 Grave Warden .. 140 Gravemaw), with its own deep link and SEEN flag. CS-L68 (CS-4): the
 * numbers follow the order the bosses were built (their records' order in enemies.yaml), which was site order up to
 * CS-3 (9, 10, 11, 28 built in that order); CS-4's bosses of sites 12-15 take 141-144 after Gravemaw's 140 (the
 * parent brief's numbering; a shipped bestiary number is never moved). CS-6 (CS-L104): WATER's four take 147-150,
 * 145-146 held for CS-5 (`tests/helpers/siteBossNums.ts`).
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import type { EnemyData } from '../../src/types/index.js';
import { validateBestiary } from '../../src/core/bestiaryValidation.js';
import { buildEntries } from '../../src/scenes/bestiary/bestiaryModel.js';
import { listedCount, withFormSubEntries } from '../../src/scenes/bestiary/bestiaryForms.js';
import { linkTarget } from '../../src/scenes/bestiary/bestiaryInfo.js';
import { compiled, SITES } from '../helpers/sitesRepo.js';
import { siteBossNumbers } from '../helpers/siteBossNums.js';

const ENEMIES = parse(readFileSync('assets/data/enemies.yaml', 'utf-8')) as EnemyData[];
const byId = new Map(ENEMIES.map((e) => [e.id, e]));
const SPECS = parse(readFileSync('assets-src/gen/monsters.yaml', 'utf-8')) as Array<{ id: string; variants?: Array<{ id: string }> }>;
const BUILT = ENEMIES.filter((e) => e.baseEnemy).map((e) => e.id);
// CS-L104: build order from 129, the numbers held for a parallel wave skipped while unbuilt
const NUMS = siteBossNumbers(BUILT.length, new Set(ENEMIES.filter((e) => e.baseEnemy).map((e) => e.num!)));
const DATA = validateBestiary(parse(readFileSync('assets/data/bestiary.yaml', 'utf-8')));

describe('site bosses (D-CS8)', () => {
  for (const s of SITES.sites.filter((x) => x.boss)) {   // CS-5: cs18, the Hermit's Hut, has no boss (CS-L77)
    it(`${s.id}: a named boss record leads the boss fight, and the message names it`, () => {
      const fights = s.maps.flatMap((m) => compiled(m.id).scriptedEncounters ?? []).filter((e) => e.flag === s.boss);
      expect(fights).toHaveLength(1);
      const [fight] = fights;
      expect(fight.isBoss).toBe(true);
      const boss = byId.get(fight.enemyIds[0])!;
      expect(boss.baseEnemy, boss.id).toBeDefined();
      const base = byId.get(boss.baseEnemy!)!;
      expect(base.num).toBeLessThanOrEqual(128);
      // option A+C (user ruling 2026-12-06): its own sheet, a palette variant of the base's sprite (siteBossLook.test.ts)
      const variants = SPECS.find((m) => m.id === base.sprite)?.variants?.map((v) => v.id) ?? [];
      expect(variants, `${boss.sprite} is a variant of ${base.sprite}`).toContain(boss.sprite);
      expect(boss.size).toBe(base.size);
      // numbered after Chaos in build order (CS-L68: the site-boss records' order in enemies.yaml)
      expect(boss.num).toBe(NUMS[BUILT.indexOf(boss.id)]);
      expect(boss.tuned).toBe(true);
      expect(boss.description?.length).toBeGreaterThan(20);
      expect(boss.bossPhases?.length).toBeGreaterThan(0);
      expect(boss.stats.hp).toBeGreaterThan(base.stats.hp * 4);
      expect(fight.message).toContain(boss.name);
      for (const id of fight.enemyIds.slice(1)) expect(byId.get(id)?.baseEnemy, `${id} is a plain escort`).toBeUndefined();
    });
  }

  it('the bestiary lists each site boss as its own entry after Chaos (129 on, build order); the total is 155', () => {
    const entries = withFormSubEntries(buildEntries(ENEMIES, DATA, new Map(), () => true), ENEMIES, DATA, () => true);
    const bosses = ENEMIES.filter((e) => e.baseEnemy);
    const chaos = entries.findIndex((e) => e.id === 'chaos');
    expect(entries.slice(chaos + 3).map((e) => e.id)).toEqual(bosses.map((e) => e.id));
    expect(entries.slice(chaos + 3).map((e) => e.label)).toEqual(['129 Grave Warden', '130 Fever Wight', '131 Deserter Mate', '132 Grey Alpha', '133 Barrow King', '134 Moon Sentinel', '135 Broodmother', '136 Gloam Gaoler', '137 Deep Delver', '138 Plague Magus', '139 Stonegaze', '140 Gravemaw', '141 Keelmaw', '142 Mistfang', '143 Cinderheart', '144 Rime Wyrm', '145 Tempest', '146 Old Talon', '147 Wreck Naga', '148 Mirage Sphinx', '149 Tide King', '150 Jarl Hrimgar', '151 Barrow Thane', '152 Gear Colossus', '153 Starseer', '154 Lord Nocturne', '155 Tusk King']);
    for (const boss of bosses) {
      const at = entries.findIndex((e) => e.id === boss.id);
      expect(entries[at].boss, boss.id).toBe(true);
      expect(entries[at].index, boss.id).toBe(128 + BUILT.indexOf(boss.id));   // its place in the list (CS-L104)
      expect(linkTarget(entries, boss.id, DATA), boss.id).toEqual({ index: at, page: 0 });   // ?bestiary=<id>
    }
    expect(listedCount(entries)).toBe(155);
  });

  it('mode: seen hides a site boss until its own SEEN flag, whatever its base enemy shows', () => {
    const seenData = { ...DATA, mode: 'seen' as const };
    const isSeen = (id: string): boolean => id === 'mummy';
    const entries = withFormSubEntries(buildEntries(ENEMIES, seenData, new Map(), isSeen), ENEMIES, seenData, isSeen);
    expect(entries.find((e) => e.id === 'grave_warden')).toMatchObject({ seen: false, boss: false, label: `129 ${DATA.labels.unknown}` });
    const later = buildEntries(ENEMIES, seenData, new Map(), (id) => id === 'grave_warden');
    expect(later.find((e) => e.id === 'grave_warden')).toMatchObject({ seen: true, boss: true, label: '129 Grave Warden' });
  });
});
