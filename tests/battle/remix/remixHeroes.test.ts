/**
 * Step B5 (docs/REMIX_HEROES_SIDE_PLAN.md 2): the heroes' side. An enemy's strike under a hero's percentage armour with
 * the land floor, an enemy's spell under a hero's ward with no connect roll, heals on the caster's intelligence, potions
 * as a share of max HP, and the stage tables on the enemy copy. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { partyAbsorb, partyMagicDefense } from '../../../src/battle/CombatStats.js';
import { makeEnemyInstances } from '../../../src/battle/enemyInstances.js';
import { resolveEnemyAttack } from '../../../src/battle/PhysicalAttack.js';
import { remixHeal } from '../../../src/battle/remix/remixDamage.js';
import { remixHealOf, remixSpellOnHero, resolveRemixEnemyAttack } from '../../../src/battle/remix/remixFight.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import { castFieldSpell } from '../../../src/systems/FieldSpellEffects.js';
import { ItemEffects } from '../../../src/systems/ItemEffects.js';
import { battleLines } from '../../../src/scenes/status/statusLines.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { installRemix, remixMember } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const battle = () => RemixWorld.rules!.battle!;
const heroes = () => battle().heroes!;
const one = (id: string) => makeEnemyInstances([remixEnemy(enemyCopy(id), RemixWorld.rules)])[0];
const spell = (id: string) => SPELLS.find((s) => s.id === id)!;
/** A fixed draw for every roll (0.5: a land roll passes, a damage roll is the middle, no critical). */
const mid = () => 0.5;

describe('the stage tables on the copy', () => {
  it('a random enemy carries its stage\'s attack and spell factors, a boss the boss tables; the classic record has none', () => {
    const h = heroes();
    expect(one('ogre').data).toMatchObject({ attackScale: h.enemyAttack[3], spellScale: h.enemySpell[3] });
    expect(one('lich').data).toMatchObject({ attackScale: h.bossAttack![4], spellScale: h.bossSpell![4] });
    expect(enemyCopy('ogre').attackScale).toBeUndefined();
    expect(one('ogre').data.damageScale).toBe(RemixWorld.rules!.enemyDamage);   // kept for the turn-based path (only when atb.yaml fails to load, since B6)
  });
});

describe('an enemy\'s strike on a hero', () => {
  it('per hit: the roll of the attack times the stage factor, under absorb x armourScale, floored', () => {
    const ogre = one('ogre'), war = remixMember('warrior', 3);
    const a = Math.floor(ogre.data.stats.attack * ogre.data.attackScale!);
    const r = resolveRemixEnemyAttack(ogre, war, heroes(), mid);
    const perHit = Math.max(1, Math.floor((a + Math.floor(0.5 * (a + 1))) * 100 / (100 + partyAbsorb(war) * heroes().armourScale)));
    expect(r.hit).toBe(true);
    expect(r.damage).toBe(perHit * r.hitsLanded);
  });
  it('armour never takes a landed hit under 1, and a robe takes more than plate', () => {
    const goblin = one('goblin'), knight = remixMember('warrior', 8), mage = remixMember('black_mage', 8);
    const low = resolveRemixEnemyAttack(goblin, knight, heroes(), () => 0.1);
    expect([low.hit, low.damage >= low.hitsLanded]).toEqual([true, true]);
    const ogre = one('ogre');
    const low2 = () => 0.1;
    expect(resolveRemixEnemyAttack(ogre, mage, heroes(), low2).damage).toBeGreaterThan(resolveRemixEnemyAttack(ogre, knight, heroes(), low2).damage);
  });
  it('the land floor: a stage-8 thief is hit about half the time by a stage-8 enemy, where Classic nearly never lands (invariant: at least the floor)', () => {
    const foe = one('ghost'), ninja = remixMember('thief', 8);
    const rng = mulberry32(3), rng2 = mulberry32(3);
    let remix = 0, classic = 0, hits = 0;
    const n = 4000, per = foe.data.stats.hits ?? 1;
    for (let i = 0; i < n; i++) { const r = resolveRemixEnemyAttack(foe, ninja, heroes(), rng); remix += r.hitsLanded; hits += per; classic += resolveEnemyAttack(foe, ninja, rng2).hitsLanded; }
    expect(remix / hits).toBeGreaterThanOrEqual(heroes().landFloor - 0.03);
    expect(remix / hits).toBeLessThan(heroes().landFloor + 0.1);
    expect(classic / hits).toBeLessThan(0.2);
  });
  it('a helpless hero is hit more often (the classic +40), above the floor', () => {
    const foe = one('ghost'), ninja = remixMember('thief', 8), asleep = remixMember('thief', 8);
    asleep.statusTracker.apply('sleep');
    const rng = mulberry32(9);
    let awake = 0, helpless = 0;
    for (let i = 0; i < 3000; i++) { awake += resolveRemixEnemyAttack(foe, ninja, heroes(), rng).hitsLanded; helpless += resolveRemixEnemyAttack(foe, asleep, heroes(), rng).hitsLanded; }
    expect(helpless).toBeGreaterThanOrEqual(awake * 0.97);
  });
});

describe('an enemy\'s spell on a hero', () => {
  it('the power times the stage factor under the ward, no connect roll, a resistance halves; a classic enemy keeps the classic formula', () => {
    const mage = one('ogre_mage'), hero = remixMember('warrior', 4), ice2 = spell('ice2');
    const e = Math.max(0, ice2.power! * mage.data.spellScale!);
    const raw = (Math.floor(e) + Math.floor(0.5 * (2 * Math.floor(e) - Math.floor(e) + 1)));
    const got = remixSpellOnHero(battle(), ice2, mage, hero, false, mid)!;
    expect(Math.abs(got - raw * 100 / (100 + partyMagicDefense(hero) * heroes().wardScale))).toBeLessThanOrEqual(2);
    const half = remixSpellOnHero(battle(), ice2, mage, hero, true, mid)!;
    expect(Math.abs(half - got / 2)).toBeLessThanOrEqual(1);
    // no doubling: over many rolls nothing exceeds the top of the range
    const rng = mulberry32(5), top = 2 * e * 100 / (100 + partyMagicDefense(hero) * heroes().wardScale);
    for (let i = 0; i < 500; i++) expect(remixSpellOnHero(battle(), ice2, mage, hero, false, rng)!).toBeLessThanOrEqual(Math.ceil(top));
    const [classic] = makeEnemyInstances([enemyCopy('ogre_mage')]);
    expect(remixSpellOnHero(battle(), ice2, classic, hero, false, mid)).toBeUndefined();
  });
});

describe('heals', () => {
  it('a heal grows with intelligence, from the Remix power table; a cast from an item uses itemInt', () => {
    const wm = remixMember('white_mage', 5), cure3 = spell('cure3');
    const power = heroes().healPower!.cure3;
    expect(remixHealOf(battle(), cure3, wm.stats.intelligence, mid)).toBe(remixHeal(power, wm.stats.intelligence, battle().intScale, mid));
    expect(remixHeal(40, 100, 100, () => 0)).toBe(80);
    expect(remixHeal(40, 0, 100, () => 0.999)).toBe(80);
    expect(remixHealOf(battle(), cure3, battle().itemInt, mid)).toBeLessThan(remixHealOf(battle(), cure3, wm.stats.intelligence, mid)!);
    expect(remixHealOf(battle(), spell('cure'), 0, () => 0)).toBe(spell('cure').power);   // no table row: the spell's own power
    expect(remixHealOf(battle(), cure3, undefined, mid)).toBeUndefined();
  });
  it('a field heal is the battle\'s amount for the same caster and roll; in Classic the field keeps the classic amount', () => {
    const wm = remixMember('white_mage', 5), hurt = remixMember('warrior', 5), cure3 = spell('cure3');
    hurt.currentHp = 1;
    castFieldSpell(cure3, wm, [hurt], mid, RemixWorld.fieldHeal);
    expect(hurt.currentHp - 1).toBe(Math.min(hurt.maxHp - 1, remixHealOf(battle(), cure3, wm.stats.intelligence, mid)!));
    hurt.currentHp = 1;
    castFieldSpell(cure3, wm, [hurt], mid);
    expect(hurt.currentHp - 1).toBe(cure3.power! + Math.floor(0.5 * (cure3.power! + 1)));
  });
});

describe('potions', () => {
  it('in Remix a Potion restores 30 % of max HP when that is more than 30, a Hi-Potion 60 %; the classic records have no share', () => {
    const knight = remixMember('warrior', 8), inventory = new Inventory();
    inventory.add('potion', 2); inventory.add('hi_potion', 1);
    knight.currentHp = 1;
    ItemEffects.applyItemEffect('potion', knight, inventory);
    expect(knight.currentHp).toBe(1 + Math.floor(0.3 * knight.maxHp));
    knight.currentHp = 1;
    ItemEffects.applyItemEffect('hi_potion', knight, inventory);
    expect(knight.currentHp).toBe(1 + Math.floor(0.6 * knight.maxHp));
    const small = remixMember('black_mage', 1);
    small.currentHp = 1;
    ItemEffects.applyItemEffect('potion', small, inventory);
    expect(small.currentHp).toBe(Math.min(small.maxHp, 31));   // never under the classic 30
    expect(ItemRegistry.classicItems().find((i) => i.id === 'potion')?.hpShare).toBeUndefined();
    expect(ItemRegistry.getItem('potion')?.hpShare).toBe(0.3);
  });
});

describe('the player\'s view', () => {
  it('the Status screen shows what the armour and the ward take off a hit in Remix, and the bare numbers in Classic', () => {
    const knight = remixMember('warrior', 8);
    const remix = battleLines(knight, heroes()), classic = battleLines(knight);
    expect(remix[2]).toMatch(/^DEF\s+\d+ -\d+%$/);
    expect(remix[4]).toMatch(/^M\.Def\s+\d+ -\d+%$/);
    expect(classic[2]).toMatch(/^DEF\s+\d+$/);
  });
});
