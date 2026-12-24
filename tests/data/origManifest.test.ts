/**
 * Pass CG-0 (docs/CLASSIC_GAPS_PLAN.md 3): the canonical content of the NES original, `assets/data/orig-manifest.yaml`, checked
 * against this game's data. Every equippable, consumable, key item, spell, bestiary enemy and music track of the original must map
 * to a game id, or carry a `pending: CG-n` that names a tranche still allowed to be open. So absent content of the original fails a
 * test (the audit's structural finding: nothing could fail on the missing Ribbon).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { GEAR } from './origTables.js';
import { siteBossNumbers } from '../helpers/siteBossNums.js';

interface Row { game?: string | string[]; pending?: string; shared?: string; reason?: string }
interface GearRow extends Row { orig: string; nes: string; slot: string }
interface SpellRow extends Row { orig: string; level: number; school: 'white' | 'black'; learnBy: string[] }
interface EnemyRow extends Row { num: number; name: string }
interface MusicRow extends Row { nes: string; title: string; uses: string }
interface Manifest {
  gear: GearRow[]; consumables: Array<Row & { nes: string }>; keyItems: Array<Row & { nes: string }>;
  spells: SpellRow[]; enemies: EnemyRow[]; music: MusicRow[];
}

const read = <T>(f: string): T => parse(readFileSync(f, 'utf-8')) as T;
const M = read<Manifest>('assets/data/orig-manifest.yaml');
const ITEMS = read<Array<{ id: string; type: string; slot?: string }>>('assets/data/items.yaml');
const SPELLS = read<Array<{ id: string; level: number; type: string }>>('assets/data/spells.yaml');
const ENEMIES = read<Array<{ id: string; num?: number; formOf?: string; baseEnemy?: string }>>('assets/data/enemies.yaml');
/** The enemies without a bestiary number: Chaos's form records. */
const ADDED_ENEMIES = ['chaos_orrery', 'chaos_horizon', 'chaos_horizon_core'];
/** Pass CS's site bosses (D-CS8), numbered after the original's 128 (user ruling 2026-12-06; by build order since CS-4, CS-L68). */
const SITE_BOSSES = ['grave_warden', 'fever_wight', 'deserter_mate', 'grey_alpha', 'barrow_king', 'moon_sentinel', 'broodmother',
  'gloam_gaoler', 'deep_delver', 'plague_magus', 'stonegaze', 'gravemaw', 'keelmaw', 'mistfang', 'cinderheart', 'rime_wyrm', 'tempest', 'old_talon',
  'wreck_naga', 'mirage_sphinx', 'tide_king', 'jarl_hrimgar', 'barrow_thane', 'gear_colossus', 'starseer', 'lord_nocturne', 'tusk_king'];
const MUSIC = (JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, string> }).music;

/** The tranches whose content from the original may still be missing; each tranche removes its id (CG-11: none). */
const PENDING_ALLOWED = new Set<string>([]);

/** The game's gear without a counterpart in the original (EQ 3.3 retunes and the kept extras). */
const ADDED_GEAR = ['iron_sword', 'robe', 'rune_knife', 'dragon_claw'];

const ids = (r: Row): string[] => (r.game === undefined ? [] : Array.isArray(r.game) ? r.game : [r.game]);
const label = (r: Row & { orig?: string; nes?: string; num?: number; name?: string }): string =>
  String(r.orig ?? r.nes ?? `${r.num} ${r.name}`);

function present(rows: Row[], exists: (id: string) => boolean): void {
  for (const r of rows) {
    if (r.pending !== undefined) {
      expect(PENDING_ALLOWED.has(r.pending), `${label(r)}: pending ${r.pending} is not an open tranche`).toBe(true);
      expect(r.game, `${label(r)}: pending and game together`).toBeUndefined();
      continue;
    }
    if (r.shared !== undefined) {
      expect(r.reason, `${label(r)}: shared needs a reason`).toBeTruthy();
      continue;
    }
    expect(ids(r).length, `${label(r)} is absent from the game (no game id, no pending)`).toBeGreaterThan(0);
    for (const id of ids(r)) expect(exists(id), `${label(r)} -> ${id} does not exist`).toBe(true);
  }
}

describe('CG-0: every piece of the NES original\'s content exists in the game', () => {
  const itemIds = new Set(ITEMS.map((i) => i.id));

  it('the counts: 40 weapons, 40 armours, 64 spells, 128 bestiary enemies', () => {
    expect(M.gear.filter((g) => g.slot === 'weapon')).toHaveLength(40);
    expect(M.gear.filter((g) => g.slot !== 'weapon')).toHaveLength(40);
    expect(M.spells).toHaveLength(64);
    expect(M.enemies.map((e) => e.num)).toEqual(Array.from({ length: 128 }, (_, i) => i + 1));
    for (let lv = 1; lv <= 8; lv++) {
      for (const school of ['white', 'black']) {
        expect(M.spells.filter((s) => s.level === lv && s.school === school), `L${lv} ${school}`).toHaveLength(4);
      }
    }
  });

  it('every equippable of the original is an item (or a pending tranche)', () => present(M.gear, (id) => itemIds.has(id)));
  it('every consumable and key item of the original is an item', () => {
    present(M.consumables, (id) => itemIds.has(id));
    present(M.keyItems, (id) => ITEMS.find((i) => i.id === id)?.type === 'key');
  });
  it('every spell of the original is a spell of its level and school', () => present(M.spells, (id) => {
    const row = M.spells.find((s) => ids(s).includes(id))!;
    const s = SPELLS.find((x) => x.id === id);
    return !!s && s.level === row.level && s.type === row.school;
  }));
  it('every bestiary enemy of the original is an enemy at its number', () => present(M.enemies, (id) => {
    const row = M.enemies.find((e) => ids(e).includes(id))!;
    return ENEMIES.find((e) => e.id === id)?.num === row.num;
  }));
  it('every enemy without a number in the original is a listed record not in the original: a boss form (formOf) or a site boss (baseEnemy, 129 on) of an enemy of the original', () => {
    expect(ENEMIES.filter((e) => e.num === undefined).map((e) => e.id).sort()).toEqual([...ADDED_ENEMIES].sort());
    expect(ENEMIES.filter((e) => (e.num ?? 0) > 128).map((e) => [e.id, e.num])).toEqual(
      SITE_BOSSES.map((id, i) => [id, siteBossNumbers(SITE_BOSSES.length, new Set(ENEMIES.map((e) => e.num ?? 0)))[i]]));
    for (const e of ENEMIES.filter((x) => x.baseEnemy)) {
      expect(SITE_BOSSES, e.id).toContain(e.id);
      expect(ENEMIES.find((x) => x.id === e.baseEnemy)?.num, e.id).toBeLessThanOrEqual(128);
    }
  });
  it('every music track of the original is a track', () => present(M.music, (id) => id in MUSIC));

  it('the mapped gear agrees with the EQ tables (origTables GEAR names the same orig key)', () => {
    for (const g of M.gear) {
      for (const id of ids(g)) expect(GEAR.find((r) => r.id === id)?.orig, `${id}`).toBe(g.orig);
    }
  });

  it('every gear item of the game is the original\'s gear or a listed extra not in the original', () => {
    const mapped = new Set(M.gear.flatMap(ids));
    for (const it of ITEMS.filter((i) => i.type === 'weapon' || i.type === 'armor')) {
      expect(mapped.has(it.id) || ADDED_GEAR.includes(it.id), `${it.id}: map it in orig-manifest.yaml or list it in ADDED_GEAR`).toBe(true);
    }
  });

  it('the 64 spells are exactly spells.yaml', () => {
    expect(M.spells.flatMap(ids).sort()).toEqual(SPELLS.map((s) => s.id).sort());
  });
});
