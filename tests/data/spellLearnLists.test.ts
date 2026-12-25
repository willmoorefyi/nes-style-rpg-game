/**
 * Pass CG-7 (docs/CLASSIC_GAPS_PLAN.md 10; the NES original, facts §4): every spell carries the original's learn list over the 12 classic
 * classes (`learnBy`), the magic shop's `canLearn` honours it as well as the level cap, copy classes derive through
 * `copyOf`, and every kit row's spells are learnable by its class.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { canLearn } from '../../src/scenes/shop/spellLearners.js';
import type { SpellData } from '../../src/types/index.js';
import { loadRealRegistries } from '../helpers/realData.js';

const SPELLS = parse(readFileSync('assets/data/spells.yaml', 'utf-8')) as SpellData[];
const MANIFEST = parse(readFileSync('assets/data/orig-manifest.yaml', 'utf-8')) as { spells: Array<{ game: string; learnBy: string[] }> };
const KITS = parse(readFileSync('assets/data/kits.yaml', 'utf-8')) as Record<string, Record<string, { spells: string[] }>>;
const spell = (id: string): SpellData => SPELLS.find((s) => s.id === id)!;
const who = (cls: string, level = 50): Character => new Character({ name: 'X', classData: ClassRegistry.getClass(cls)!, level });

describe('CG-7: the original\'s learn lists', () => {
  beforeAll(loadRealRegistries);

  it('every spell has the manifest\'s learn list', () => {
    for (const m of MANIFEST.spells) expect(spell(m.game).learnBy, m.game).toEqual(m.learnBy);
  });

  it.each([
    ['red_wizard', 'cur4', false], ['white_wizard', 'cur4', true], ['white_mage', 'cur4', false],
    ['black_mage', 'warp', false], ['black_wizard', 'warp', true], ['red_mage', 'slo2', true],
    ['white_mage', 'exit', false], ['knight', 'cure', true], ['knight', 'harm', false], ['ninja', 'fire', true],
    ['red_mage', 'harm', false], ['red_wizard', 'life', true],
  ] as const)('%s learns %s: %s', (cls, id, ok) => {
    expect(canLearn(who(cls), spell(id))).toBe(ok);
  });

  it('a copy class learns exactly what its copyOf source learns', () => {
    for (const c of ClassRegistry.getAll().filter((x) => x.copyOf)) {
      for (const s of SPELLS) expect(canLearn(who(c.id), s), `${c.id} ${s.id}`).toBe(canLearn(who(c.copyOf!), s));
    }
  });

  it('every kit row\'s spells are learnable by its class', () => {
    for (const [kit, rows] of Object.entries(KITS)) {
      for (const [cls, row] of Object.entries(rows)) {
        for (const id of row.spells) expect(canLearn(who(cls), spell(id)), `${kit}.${cls}: ${id}`).toBe(true);
      }
    }
  });
});
