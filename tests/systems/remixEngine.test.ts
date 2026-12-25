/**
 * Pass RE1 (docs/REMIX_ENGINE_PLAN.md): the Remix engine's first part on the real data: a party of five with one hero
 * per class line, the multipliers, the per-class weapon rules and the wired item traits; Classic reads none of it.
 */
import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { loadRealRegistries } from '../helpers/realData.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { remixEnemy, remixRewards } from '../../src/data/remix/remixBattle.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { FIVE_WEIGHTS, FRONT_WEIGHTS, selectTarget } from '../../src/battle/EnemyAI.js';
import { gearBonus, partyAttack, partyCrit, partyEvade, partyHitPercent, partyHits, partyMagicDefense, strikeTraits } from '../../src/battle/CombatStats.js';
import { resolveEnemyAttack, resolvePartyAttack, strongAgainst } from '../../src/battle/PhysicalAttack.js';
import { applyWeaponTraits } from '../../src/battle/weaponTraits.js';
import { StatusTracker } from '../../src/battle/StatusEffects.js';
import { startTurn } from '../../src/battle/StatusTick.js';
import type { EnemyInstance } from '../../src/battle/BattleStateMachine.js';
import { PARTY5_FEET_Y, PARTY5_X, PARTY_FEET_Y, PARTY_X, partySpritePosition } from '../../src/scenes/battle/partySprites.js';
import { creationHeader } from '../../src/scenes/partyCreation/PartyCreationViews.js';
import { mulberry32 } from '../helpers/battlePolicies.js';
import { enemyCopy } from '../helpers/balanceData.js';
import type { EnemyData, ItemData } from '../../src/types/index.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const files = (): RemixFiles => ({
  items: read('assets/data/remix/items.yaml'), access: read('assets/data/remix/access.yaml'),
  shops: read('assets/data/remix/shops.yaml'), treasure: read('assets/data/remix/treasure.yaml'),
  drops: read('assets/data/remix/drops.yaml'),
});
const hero = (classId: string, level = 1, gear: string[] = []): Character => {
  const c = new Character({ name: classId, classData: ClassRegistry.getClass(classId)!, level });
  for (const id of gear) { const it = ItemRegistry.getItem(id)!; c.equip(it.slot ?? 'weapon', it); }
  return c;
};
const foe = (data: EnemyData): EnemyInstance =>
  ({ id: 'enemy_0', data, currentHp: data.stats.hp, status: new StatusTracker(), buffs: new Map(), displayName: data.name });
/** The plan's expected swing (REMIX_PLACEMENT_PLAN 13: absorb 20, evade 60). */
const swing = (c: Character): number => {
  const a = partyAttack(c), land = Math.min(1, (168 + partyHitPercent(c) - 60) / 200);
  return partyHits(c) * land * (1.5 * a - 20 + (partyCrit(c) / 200) * 1.5 * a);
};

beforeAll(async () => {
  await loadRealRegistries();
  RemixWorld.install(files());
});
afterEach(() => { RemixWorld.apply('classic'); });

describe('pass RE1: a party of five, one hero per class line', () => {
  it('the party holds five in Remix and four in Classic; a loaded party keeps its members', () => {
    expect(RemixWorld.partySize).toBe(4);
    expect(RemixWorld.rules).toBeNull();
    RemixWorld.apply('remix');
    expect(RemixWorld.partySize).toBe(5);
    const five = new PartyManager(RemixWorld.partySize);
    for (const id of ['warrior', 'thief', 'monk', 'white_mage', 'black_mage']) expect(five.add(hero(id))).toBe(true);
    expect(five.add(hero('red_mage'))).toBe(false);
    expect(PartyManager.fromJSON(five.toJSON() as Parameters<typeof PartyManager.fromJSON>[0]).size).toBe(5);
    const four = new PartyManager();
    for (const id of ['warrior', 'thief', 'monk', 'white_mage']) four.add(hero(id));
    expect(four.add(hero('black_mage'))).toBe(false);
  });

  it('a class line joins once in Remix (base or promoted); Classic has no such rule (D-RX45)', () => {
    expect(RemixWorld.lineTaken('warrior', ['warrior'])).toBe(false);   // Classic
    RemixWorld.apply('remix');
    expect(RemixWorld.lineTaken('warrior', ['warrior'])).toBe(true);
    expect(RemixWorld.lineTaken('knight', ['thief', 'warrior'])).toBe(true);
    expect(RemixWorld.lineTaken('monk', ['thief', 'warrior'])).toBe(false);
    expect(creationHeader(1, 5, null, true)).toBe('Choose class for slot 2/5 (one hero of each class)');
    expect(creationHeader(1, 4, null)).toBe('Choose class for slot 2/4');
    expect(creationHeader(5, 5, null, true)).toBe('Confirm your party');
    expect(RemixWorld.reword('"When the world is in darkness, four Warriors of Light will come."')).not.toContain('four');
  });

  it('targeting: five heroes are picked 25 / 25 / 25 / 12.5 / 12.5 %, four keep 50 / 25 / 12.5 / 12.5 % (invariant weights)', () => {
    expect(FRONT_WEIGHTS).toEqual([4, 2, 1, 1]);
    expect(FIVE_WEIGHTS).toEqual([2, 2, 2, 1, 1]);
    const rng = mulberry32(11);
    const count = (n: number) => {
      const got = Array<number>(n).fill(0);
      const targets = Array.from({ length: n }, (_, i) => ({ id: `party_${i}`, isAlive: true }));
      for (let i = 0; i < 8000; i++) got[Number(selectTarget(targets, rng)!.id.slice(6))]++;
      return got.map((g) => g / 8000);
    };
    const five = count(5), four = count(4);
    [0.25, 0.25, 0.25, 0.125, 0.125].forEach((p, i) => expect(Math.abs(five[i] - p), `slot ${i}`).toBeLessThan(0.02));
    [0.5, 0.25, 0.125, 0.125].forEach((p, i) => expect(Math.abs(four[i] - p), `slot ${i}`).toBeLessThan(0.02));
  });

  it('battle places: five slots on the four-slot band, clear of the enemy area and the message line; four unchanged', () => {
    expect(PARTY_X).toEqual([1380, 1425, 1470, 1515]);
    expect(PARTY_FEET_Y).toEqual([425, 530, 635, 740]);
    expect(PARTY5_X).toHaveLength(5);
    for (let i = 0; i < 5; i++) {
      expect(PARTY5_X[i]).toBeGreaterThanOrEqual(1380);   // the enemy area ends at x 1340
      expect(PARTY5_FEET_Y[i]).toBeGreaterThanOrEqual(360);
      expect(PARTY5_FEET_Y[i]).toBeLessThanOrEqual(745);
      // the tallest hero art (the lance classes: foot row 140 at scale 2, 1 px of top margin) stays under the message line
      expect(partySpritePosition(i, { footRow: 140, scale: 2 }, 5).y + 2).toBeGreaterThan(120);
    }
    expect(partySpritePosition(3, { footRow: 76, scale: 2 })).toEqual(partySpritePosition(3, { footRow: 76, scale: 2 }, 4));
  });
});

describe('pass RE1: the multipliers (D-RX46)', () => {
  it('a Remix enemy is a copy with HP x1.5 (rounded up) and a damage scale; rewards are one product; Classic gets the record itself', () => {
    const imp = enemyCopy('goblin');
    expect(remixEnemy(imp, null)).toBe(imp);
    RemixWorld.apply('remix');
    const rules = RemixWorld.rules!;
    expect([rules.xp, rules.gold, rules.enemyHp, rules.enemyDamage]).toEqual([1.25, 1.25, 1.5, 1.15]);
    const hard = remixEnemy(imp, rules);
    expect(hard).not.toBe(imp);
    expect(hard.stats.hp).toBe(Math.ceil(imp.stats.hp * 1.5));
    expect(imp.damageScale).toBeUndefined();
    expect(imp.poisonCap).toBeUndefined();
    expect(remixRewards({ xp: 2, gold: 1, alwaysEscape: false }, rules)).toEqual({ xp: 2.5, gold: 1.25, alwaysEscape: false });
  });

  it('an enemy hit on a hero deals x1.15, rounded down, on the same rolls', () => {
    const ogre = enemyCopy('ogre');
    const target = hero('warrior', 10);
    for (let s = 1; s <= 40; s++) {
      const plain = resolveEnemyAttack(foe(ogre), target, mulberry32(s));
      const hard = resolveEnemyAttack(foe({ ...ogre, damageScale: 1.15 }), target, mulberry32(s));
      expect(hard.hit).toBe(plain.hit);
      if (plain.hit) expect(hard.damage).toBe(Math.max(1, Math.floor(plain.damage * 1.15)));
    }
  });
});

describe('pass RE1 follow-up: enemy poison is capped in Remix', () => {
  it('a poisoned Remix enemy loses the lesser of 5 % and 25 a turn; a Classic enemy and a hero keep 5 %', () => {
    RemixWorld.apply('remix');
    const owed = (data: EnemyData): number => {
      const f = foe(data);
      f.status.apply('poison', Infinity);
      return startTurn({ name: 'x', maxHp: data.stats.hp, tracker: f.status, fallText: '', poisonCap: data.poisonCap,
        getHp: () => f.currentHp, setHp: () => undefined }, () => 0.5, () => undefined).poison;
    };
    const king = enemyCopy('tusk_king'), imp = enemyCopy('goblin');
    expect(owed(remixEnemy(king, RemixWorld.rules))).toBe(25);
    expect(owed(king)).toBe(Math.floor(king.stats.hp * 0.05));
    expect(owed(remixEnemy(imp, RemixWorld.rules))).toBe(Math.floor(Math.ceil(imp.stats.hp * 1.5) * 0.05));
  });
});

describe('pass RE1: per-class weapon rules', () => {
  it('Classic classes carry no rule; in Remix the barbarian line and the arquebusier line do', () => {
    expect(ClassRegistry.getClass('berserker')!.weaponRules).toBeUndefined();
    RemixWorld.apply('remix');
    expect(ClassRegistry.getClass('berserker')!.weaponRules!.katana).toEqual({ attack: 0.75, hit: 0, crit: 0.5 });
    expect(ClassRegistry.getClass('barbarian')!.weaponRules!.axe).toBeUndefined();
    expect(ClassRegistry.getClass('rifleman')!.weaponRules!.musket.hitPercent).toEqual({ base: 10, growth: 3 });
    expect(ClassRegistry.getClass('knight')!.weaponRules).toBeUndefined();
  });

  it('the berserker (D-RG10): the Masamune at 37 / hit 0 / crit 50; no weapon out-swings his Labrys (1,249 at level 34 by the formula of step B2)', () => {
    RemixWorld.apply('remix');
    const b = hero('berserker', 34, ['masamune']);
    const bare = hero('berserker', 34);
    expect(partyAttack(b) - partyAttack(bare)).toBe(37);
    expect(partyHitPercent(b)).toBe(partyHitPercent(bare));
    expect(partyCrit(b)).toBe(50);
    const best = ItemRegistry.getAllByType('weapon').filter((w) => bare.canEquip(w))
      .map((w) => ({ id: w.id, s: swing(hero('berserker', 34, [w.id])) })).sort((x, y) => y.s - x.s)[0];
    expect(best.id).toBe('labrys');
    expect(Math.round(best.s)).toBe(1249);
    expect(partyCrit(hero('berserker', 34, ['long_rifle']))).toBe(0);   // he clubs with a gun
  });

  it('the marksman: a rifleman with the Long Rifle has three hits at level 34, from the piece\'s hit alone (step B2: a gun sets its own hits)', () => {
    RemixWorld.apply('remix');
    expect(partyHits(hero('rifleman', 34, ['long_rifle']))).toBe(3);
    expect(partyHitPercent(hero('rifleman', 34, ['long_rifle']))).toBe(179);   // the piece's hit is 70 since B2
    expect(partyHitPercent(hero('rifleman', 34))).toBe(71);
    RemixWorld.apply('classic');
    expect(ClassRegistry.getClass('rifleman')!.weaponRules).toBeUndefined();
  });
});

describe('pass RE1: the wired traits', () => {
  const remix = (): Array<ItemData & { trait?: string }> => (read<Array<{ id: string }>>('assets/data/remix/items.yaml')).map((r) => ItemRegistry.getItem(r.id)!);

  it('worn bonuses: evade, magic defence, max HP, agility, an armour piece\'s hit and crit', () => {
    RemixWorld.apply('remix');
    const plain = hero('ninja', 30);
    const garb = hero('ninja', 30, ['tempest_hakama']);
    expect(partyEvade(garb) - partyEvade(plain)).toBe(16 + 10);   // evade +16, agility +10
    expect(garb.stats.agility - plain.stats.agility).toBe(10);
    expect(partyMagicDefense(hero('black_wizard', 30, ['sages_hat'])) - partyMagicDefense(hero('black_wizard', 30))).toBe(15);
    const brb = hero('berserker', 30, ['behemoth_hide']);
    expect(brb.maxHp - hero('berserker', 30).maxHp).toBe(80);
    brb.currentHp = brb.maxHp;
    brb.unequip('armor');
    expect(brb.currentHp).toBe(brb.maxHp);   // the HP that came with the hide goes with it
    expect(gearBonus(hero('ranger', 30, ['archers_bracers']), 'hit')).toBe(10);
    expect(gearBonus(hero('knight', 30, ['dragon_armor']), 'hp')).toBe(0);   // classic gear
  });

  it('ammunition counts only with its weapon: arrows with a bow, powder with a gun', () => {
    RemixWorld.apply('remix');
    const withBow = hero('hunter', 20, ['mythril_bow', 'barbed_arrows']);
    expect(partyCrit(withBow) - partyCrit(hero('hunter', 20, ['mythril_bow']))).toBe(10);
    expect(gearBonus(hero('hunter', 20, ['barbed_arrows']), 'crit')).toBe(0);   // no bow
    expect(strikeTraits(hero('hunter', 20, ['mythril_bow', 'flame_arrows']))!.element).toBe('fire');
    expect(strikeTraits(hero('hunter', 20, ['mythril_bow']))!.element).toBeUndefined();
    const undead = foe({ ...enemyCopy('goblin'), family: 'undead' });
    expect(strongAgainst(strikeTraits(hero('witch_hunter', 20, ['mythril_crossbow', 'silver_bolts'])), undead)).toBe(true);
    expect(partyAttack(hero('arquebusier', 20, ['mythril_musket', 'mythril_shot'])) - partyAttack(hero('arquebusier', 20, ['mythril_musket']))).toBe(4);
  });

  it('pierce: the Estoc takes 20 off the absorb on the same rolls', () => {
    RemixWorld.apply('remix');
    const wall = { ...enemyCopy('ogre'), stats: { ...enemyCopy('ogre').stats, defense: 60, evade: 0 } };
    const estoc = hero('duelist', 30, ['estoc']);
    const blunt = hero('duelist', 30, ['estoc']);
    blunt.equip('weapon', { ...ItemRegistry.getItem('estoc')!, pierce: undefined });
    const a = resolvePartyAttack(estoc, foe(wall), mulberry32(5)), b = resolvePartyAttack(blunt, foe(wall), mulberry32(5));
    expect(a.hitsLanded).toBe(b.hitsLanded);
    expect(a.damage).toBeGreaterThan(b.damage);
  });

  it('after a hit: the Soul Scythe heals a quarter, a touch poisons unless the foe is proof, the Reaper slays only the weak', () => {
    RemixWorld.apply('remix');
    const said: string[] = [];
    const deps = (roll: number) => ({ rng: () => roll, say: (t: string) => said.push(t), damage: () => undefined });
    const result = { damage: 100, hitsLanded: 1, critical: false, hit: true };
    const dk = hero('death_knight_hero', 30, ['soul_scythe']);
    dk.currentHp = 50;
    applyWeaponTraits(deps(0.99), dk, 'party_0', foe(enemyCopy('ogre')), result);
    expect(dk.currentHp).toBe(75);
    const whip = hero('beastmaster', 20, ['thorn_whip']);
    const ogre = foe(enemyCopy('ogre'));
    applyWeaponTraits(deps(0.5), whip, 'party_0', ogre, result);   // 50 of 100: over the 30
    expect(ogre.status.has('poison')).toBe(false);
    applyWeaponTraits(deps(0.1), whip, 'party_0', ogre, result);
    expect(ogre.status.has('poison')).toBe(true);
    const proof = foe({ ...enemyCopy('ogre'), protect: ['poison_stone'] });
    applyWeaponTraits(deps(0.1), whip, 'party_0', proof, result);
    expect(proof.status.has('poison')).toBe(false);
    const reaper = hero('death_knight_hero', 30, ['reapers_scythe']);
    const weak = foe(enemyCopy('ogre')), big = foe({ ...enemyCopy('ogre'), stats: { ...enemyCopy('ogre').stats, hp: 601 } });
    const deathless = foe({ ...enemyCopy('ogre'), protect: ['death'] });
    for (const f of [weak, big, deathless]) applyWeaponTraits(deps(0.05), reaper, 'party_0', f, result);
    expect([weak.currentHp, big.currentHp > 0, deathless.currentHp > 0]).toEqual([0, true, true]);
    const classic = hero('knight', 30, ['excalibur']);
    let rolls = 0;
    applyWeaponTraits({ ...deps(0), rng: () => { rolls++; return 0; } }, classic, 'party_0', foe(enemyCopy('ogre')), result);
    expect(rolls).toBe(0);   // a classic weapon draws nothing
  });

  it('the Remix debug scenarios: every listed piece exists in the Remix world and fits its member, one per slot (a two-weapon class: a second weapon in its off hand)', () => {
    RemixWorld.apply('remix');
    type Scenario = { id: string; gameMode?: string; party: Array<{ class: string; name: string; level?: number; equipment?: string[] }> };
    const scenarios = (read<Scenario[] | { scenarios: Scenario[] }>('assets/data/debug-scenarios.yaml'));
    const list = (Array.isArray(scenarios) ? scenarios : scenarios.scenarios).filter((s) => s.gameMode === 'remix');
    expect(list.map((s) => s.id)).toContain('remix_five_battle');
    for (const s of list) for (const m of s.party) {
      const c = hero(m.class, m.level ?? 1);
      const slots = new Set<string>();
      for (const id of m.equipment ?? []) {
        const item = ItemRegistry.getItem(id);
        expect(item, `${s.id}: ${id}`).toBeDefined();
        expect(c.canEquip(item!), `${s.id}: ${m.name} (${m.class}) can't use ${id}`).toBe(true);
        const own = item!.slot ?? (item!.type === 'weapon' ? 'weapon' : 'armor');
        // task T2: a two-weapon class's second weapon is worn in its off-hand (shield) slot
        const slot = own === 'weapon' && slots.has('weapon') && c.canEquipIn('shield', item!) ? 'shield' : own;
        expect(slots.has(slot), `${s.id}: ${m.name} has two items for ${slot}`).toBe(false);
        slots.add(slot);
      }
    }
  });

  it('every Remix trait is wired, plain description, or waits: a help line names only what is wired (invariant)', () => {
    RemixWorld.apply('remix');
    const descriptive = /^(High crit|Very high crit|Low hit, high crit|A crushing blow)$/;
    const later = /Bind|restores|Potency|Cast time|Costs|Intelligence|A stat up|Songs|Devices|Stronger, and/;
    for (const i of remix()) {
      if (!i.trait) continue;
      const wired = !!(i.bonus || i.bonusVsFamily || i.element || i.battleSpell || i.resist?.length || i.onHit || i.drain || i.pierce || i.slay);
      expect(wired || descriptive.test(i.trait) || later.test(i.trait), `${i.id}: "${i.trait}"`).toBe(true);
      if (i.bonusVsFamily) expect(i.description, i.id).toContain(`Strong vs ${i.bonusVsFamily}`);
      if (i.bonus?.evade) expect(i.description, i.id).toContain(`Evade +${i.bonus.evade}`);
    }
    expect(ItemRegistry.getItem('trident')!.description).toBe('Spear. ATK 22, hit +50, crit 18. Strong vs aquatic.');
    expect(ItemRegistry.getItem('barbed_arrows')!.description).toBe('Ammunition. Crit +10. With a bow.');
    expect(ItemRegistry.getItem('seraphs_mace')!.battleSpell).toBe('hel2');
  });
});
