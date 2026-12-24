/**
 * The tomes' traits (docs/REMIX_GEAR_PLAN.md 15): `potency` makes the wearer's own damage and heal spells stronger,
 * and the Lufenian Codex resists the status category. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { applyAttackStatus } from '../../../src/battle/attackStatus.js';
import { isProtected } from '../../../src/battle/SpellStatus.js';
import { remixHealOf, remixSpellOn } from '../../../src/battle/remix/remixFight.js';
import { spellPotency, underPotency } from '../../../src/battle/remix/remixPotency.js';
import { ClassRegistry } from '../../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { Character } from '../../../src/entities/Character.js';
import { SPELLS } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { abilityBattle, tame, turnOf } from '../../helpers/remixAbilityBattle.js';
import { installRemix } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const hero = (cls: string, tome?: string): Character => {
  const c = new Character({ name: cls, classData: ClassRegistry.getClass(cls)!, level: 20 });
  if (tome) expect(c.equip('shield', ItemRegistry.getItem(tome)!), `${cls} wears ${tome}`).not.toBe(false);
  return c;
};
const spell = (id: string) => SPELLS.find((s) => s.id === id)!;
const TOMES: Array<[string, number]> = [['primer', 10], ['grimoire', 15], ['lufenian_codex', 20]];

describe('the tomes: Potency up', () => {
  it.each(TOMES)('%s: the record is wired (potency %i, no pending mark) and its help line names the trait', (id, pct) => {
    const item = ItemRegistry.getItem(id)!;
    expect(item.potency).toBe(pct);
    expect(item.pending).toBeUndefined();
    expect(item.description).toContain(`Spells +${pct}%`);
    expect(item.description).not.toContain('DEF');
    expect(spellPotency(hero('black_mage', id))).toBeCloseTo(1 + pct / 100);
  });

  it('no tome: the factor is 1 and the amount is untouched; a cast from a worn item gains nothing (invariant)', () => {
    expect(spellPotency(hero('black_mage'))).toBe(1);
    expect(spellPotency(undefined)).toBe(1);
    expect(spellPotency(hero('black_mage', 'grimoire'), 'mage_staff')).toBe(1);
    expect(underPotency(37, 1)).toBe(37);
    expect(underPotency(0, 1.2)).toBe(0);   // an immune target stays at 0
    expect(underPotency(1, 1.1)).toBe(1);
    expect(underPotency(100, 1.15)).toBe(115);
  });

  it.each(TOMES)('%s: a damage spell on a Remix enemy is the same roll times the potency (invariant)', (id, pct) => {
    const battle = RemixWorld.rules!.battle!;
    const m = abilityBattle(5, [tame('ogre')]);
    const enemy = m.allEnemies[0];
    const cmd = { type: 'magic' as const, actorId: 'party_0', spellId: 'fire', targetId: enemy.id };
    for (let seed = 1; seed <= 20; seed++) {
      const plain = remixSpellOn(battle, cmd, spell('fire'), hero('black_mage'), enemy, mulberry32(seed))!;
      const worn = remixSpellOn(battle, cmd, spell('fire'), hero('black_mage', id), enemy, mulberry32(seed))!;
      expect(worn).toBe(Math.max(1, Math.floor(plain * (100 + pct) / 100)));
      expect(remixSpellOn(battle, { ...cmd, viaItem: 'mage_staff' }, spell('fire'), hero('black_mage', id), enemy, mulberry32(seed)))
        .toBe(remixSpellOn(battle, { ...cmd, viaItem: 'mage_staff' }, spell('fire'), hero('black_mage'), enemy, mulberry32(seed)));
    }
  });

  it.each(TOMES)('%s: a heal is the same roll times the potency, in battle and on the field (invariant)', (id, pct) => {
    const battle = RemixWorld.rules!.battle!;
    const plain = hero('white_mage'), worn = hero('white_mage', id);
    for (let seed = 1; seed <= 20; seed++) {
      const base = remixHealOf(battle, spell('cure'), plain.stats.intelligence, mulberry32(seed))!;
      expect(remixHealOf(battle, spell('cure'), worn.stats.intelligence, mulberry32(seed), spellPotency(worn))).toBe(Math.floor(base * (100 + pct) / 100));
      expect(RemixWorld.fieldHeal(spell('cure'), worn, mulberry32(seed))).toBe(Math.floor(base * (100 + pct) / 100));
      expect(RemixWorld.fieldHeal(spell('cure'), plain, mulberry32(seed))).toBe(base);
    }
  });

  it('in a battle: the black mage of party S with a Grimoire deals x1.15 of the same seeded cast without it', () => {
    const cast = (tome: boolean): number => {
      const m = abilityBattle(5, [tame('ogre')], 9);
      const idx = m.allParty.findIndex((c) => c.classData.id.startsWith('black_'));
      const mage = m.allParty[idx], id = `party_${idx}`;
      if (tome) expect(mage.equip('shield', ItemRegistry.getItem('grimoire')!)).not.toBe(false);
      else mage.unequip('shield');
      const a = turnOf(m, id, (h) => (h === id ? { type: 'magic', actorId: id, spellId: 'fire', targetId: m.allEnemies[0].id } : null));
      return a.damageEvents.reduce((n, e) => n + e.damage, 0);
    };
    const plain = cast(false), worn = cast(true);
    expect(plain).toBeGreaterThan(0);
    expect(worn).toBe(Math.floor(plain * 115 / 100));
  });
});

describe('the Lufenian Codex: resists status', () => {
  it('the wearer is protected from the status spells (sleep, hold, mute, dark, slow), not from poison, stone or death (invariant)', () => {
    const worn = hero('black_mage', 'lufenian_codex'), plain = hero('black_mage', 'grimoire');
    expect(ItemRegistry.getItem('lufenian_codex')!.resist).toEqual(['status']);
    expect(ItemRegistry.getItem('lufenian_codex')!.description).toContain('Resists status');
    for (const id of ['slep', 'hold', 'mute', 'dark', 'slow']) {
      expect(isProtected(worn, spell(id)), id).toBe(true);
      expect(isProtected(plain, spell(id)), id).toBe(false);
    }
    expect(worn.hasTempResist('poison_stone')).toBe(false);
    expect(worn.hasTempResist('death')).toBe(false);
  });

  it('an enemy touch of sleep, paralysis or blindness never lands on the wearer; it lands on a hero without the Codex', () => {
    const touch = (c: Character): string[] => {
      const m = abilityBattle(5, [tame('ogre', { attackStatus: ['sleep', 'stun', 'blind'] })]);
      return applyAttackStatus(m.allEnemies[0], c, 8, () => 0, () => undefined);
    };
    expect(touch(hero('black_mage', 'grimoire'))).toEqual(['sleep', 'stun', 'blind']);
    expect(touch(hero('black_mage', 'lufenian_codex'))).toEqual([]);
  });
});
