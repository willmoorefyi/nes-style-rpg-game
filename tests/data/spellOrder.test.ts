/**
 * QOL 2026-12-03: every spell list is in level order (then the original's order, as in spells.yaml, within a level), so a spell maps to
 * its level's charges at a glance: SpellRegistry.compare / sortIds, used by the field Magic list, the battle spell
 * menu and the Status screen.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { SpellRegistry } from '../../src/data/SpellRegistry.js';
import { loadRealRegistries } from '../helpers/realData.js';

beforeAll(async () => { await loadRealRegistries(); });

describe('spell list order', () => {
  it('sorts by level first, then by spells.yaml order within a level', () => {
    const lv = (id: string) => SpellRegistry.getSpell(id)!.level;
    const l1 = SpellRegistry.getByLevel(1).map((s) => s.id);
    const l3 = SpellRegistry.getByLevel(3).map((s) => s.id);
    const mixed = [l3[1], l1[2], l3[0], l1[0]];
    const sorted = SpellRegistry.sortIds(mixed);
    expect(sorted.map(lv)).toEqual([1, 1, 3, 3]);
    expect(sorted).toEqual([l1[0], l1[2], l3[0], l3[1]]);
  });

  it('an unknown id sorts last and the input is not mutated', () => {
    const ids = ['nope', SpellRegistry.getByLevel(2)[0].id];
    expect(SpellRegistry.sortIds(ids)[1]).toBe('nope');
    expect(ids[0]).toBe('nope');
  });
});
