/**
 * Factory task tf-1aa (task T1 of docs/REMIX_ATTACK_OPEN_ISSUES.md 8, its first part): the attack moves against the
 * Remix equip table. A move drawn for a family its class may not equip can never play with that family. The sky
 * captain's knife, the blade dancer's whip and the dancer line's knife are granted by access.yaml `families`; the
 * other differences wait for the user's choice of the winning table (T1) and are pinned here, so that the list only
 * shrinks: a new one fails, and a closed one must leave the list.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { classesOf } from '../../src/data/remix/remixAccess.js';
import { moveFamilies, resolveMove } from '../../src/data/attackMoves.js';
import { Character } from '../../src/entities/Character.js';
import type { RemixAccess } from '../../src/types/remix.js';
import { MOTION } from '../helpers/raIsolation.js';
import { installRemix } from '../helpers/remixKits.js';

const ACCESS = parse(readFileSync('assets/data/remix/access.yaml', 'utf-8')) as RemixAccess;

/** Whether class `cls` may equip weapons of `family` in Remix (access.yaml `families`). */
const mayEquip = (cls: string, family: string): boolean => classesOf(ACCESS.families[family], ACCESS).includes(cls);
/** The weapon families (those with an access row: a fan, a tool, a tome, an instrument are off-hand pieces) of
 *  `families` that `cls` may not equip, sorted. */
const refused = (cls: string, families: readonly string[]): string[] =>
  [...new Set(families.filter((f) => ACCESS.families[f] && !mayEquip(cls, f)))].sort();

/** T1's open differences (2026-12-24): class -> the families one of its moves lists that its line may not equip. */
const OPEN: Record<string, string[]> = {
  ranger: ['spear', 'sword'], beastmaster: ['claw', 'nunchaku'], summoner: ['claw', 'nunchaku'],
  gravity_adept: ['chakram', 'great_sword', 'hammer', 'mace', 'orb', 'sword'], void_walker: ['chakram', 'great_sword', 'hammer', 'mace', 'sword'],
  arquebusier: ['crossbow', 'pistol'], rifleman: ['crossbow'], ronin: ['great_sword'], samurai: ['great_sword', 'spear'],
  fencer: ['whip'], duelist: ['whip'], aeronaut: ['musket', 'pistol'], sky_captain: ['musket'],
  witch_hunter: ['knife', 'pistol', 'sword'], inquisitor: ['knife', 'pistol', 'sword'],
  diver: ['hammer'], abyssal_knight: ['claw', 'hammer'], shieldmaiden: ['mace'], valkyrie: ['mace'], machinist: ['pistol'],
  clockmaker: ['chakram', 'flail', 'rapier'], chronomancer: ['chakram', 'flail', 'rapier'], plague_doctor: ['flail'],
  shaman: ['knife', 'mace', 'spear'], druid: ['knife', 'mace', 'spear', 'whip'],
  rune_knight: ['katana', 'mace', 'spear'], mystic_warrior: ['katana', 'mace', 'spear'], warlock: ['orb'], scholar_hero: ['orb'],
  automaton: ['pistol', 'sword'], android: ['pistol', 'sword'], dark_fighter_hero: ['axe', 'scythe'], death_knight_hero: ['axe'],
};

describe('factory task tf-1aa: the attack moves against the Remix equip table', () => {
  it('no move lists a family its class may not equip, but for T1\'s pinned open differences', () => {
    const found: Record<string, string[]> = {};
    for (const [cls, row] of Object.entries(MOTION.attackMoves ?? {})) {
      const gaps = refused(cls, Object.values(row.moves).flatMap((m) => (m.families === 'any' ? [] : moveFamilies(m))));
      if (gaps.length) found[cls] = gaps;
    }
    expect(found).toEqual(OPEN);
  });

  it('`classFamilies` names no family a class may not equip beyond those of its moves', () => {
    for (const [cls, families] of Object.entries(MOTION.classFamilies ?? {})) {
      if (families === 'any') continue;
      for (const f of refused(cls, families)) expect(OPEN[cls] ?? [], `${cls} ${f}`).toContain(f);
    }
  });

  it('the aeronaut and dancer lines are clear of the knife and the whip in both tables', () => {
    for (const cls of ['aeronaut', 'sky_captain', 'dancer_hero', 'blade_dancer']) {
      expect(OPEN[cls] ?? [], cls).not.toContain('knife');
      expect(OPEN[cls] ?? [], cls).not.toContain('whip');
    }
  });
});

describe('factory task tf-1aa: the granted families are worn by the rule and play their own move', () => {
  beforeAll(installRemix);
  afterAll(() => { RemixWorld.apply('classic'); });

  const CASES: [string, string, string, string][] = [
    ['aeronaut', 'main_gauche', 'knife', 'swoop_cut'], ['sky_captain', 'main_gauche', 'knife', 'swoop_cut'],
    ['dancer_hero', 'main_gauche', 'knife', 'pirouette'], ['blade_dancer', 'main_gauche', 'knife', 'double_spin'],
    ['dancer_hero', 'leather_whip', 'whip', 'ribbon_lash'], ['blade_dancer', 'leather_whip', 'whip', 'ribbon_lash'],
    ['sky_captain', 'small_knife', 'knife', 'swoop_cut'],
  ];
  it.each(CASES)('%s wears %s (%s) and plays %s, not the fallback', (cls, id, family, moveId) => {
    const c = new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)!, level: 30 });
    const weapon = ItemRegistry.getItem(id)!;
    expect(weapon.family).toBe(family);
    expect(c.canEquipIn('weapon', weapon)).toBe(true);
    expect(c.equip('weapon', weapon)).not.toBe(false);
    expect(resolveMove(MOTION, cls, weapon.family ?? null)).toMatchObject({ id: moveId, fallback: false });
  });

  it('the whip stays out of the aeronaut line', () => {
    const sky = new Character({ name: 'SKY', classData: ClassRegistry.getClass('sky_captain')!, level: 30 });
    expect(sky.canEquipIn('weapon', ItemRegistry.getItem('leather_whip')!)).toBe(false);
  });
});
