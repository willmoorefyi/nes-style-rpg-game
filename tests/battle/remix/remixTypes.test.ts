/**
 * Step B3b (docs/REMIX_BATTLE_PLAN.md 3 and 4): the enemy types on the Remix copies, the enchanted rule, the bow's aim
 * at a swift foe, a weapon's slay on the HP before the Remix factors, and what the player is shown: the type word,
 * the first-meeting hints, the log's marks, the bestiary lines and the item help lines. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateBestiary } from '../../../src/core/bestiaryValidation.js';
import { makeEnemyInstances } from '../../../src/battle/enemyInstances.js';
import { PASSES_THROUGH, RESISTED, WEAK, enchantedStrike, remixSpellOn, resolveRemixAttack, typeAim } from '../../../src/battle/remix/remixFight.js';
import { applyWeaponTraits } from '../../../src/battle/weaponTraits.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { atStage, newTypeHints, remixEnemy, typeMetFlag, typedEnemy } from '../../../src/data/remix/remixBattle.js';
import { infoLines } from '../../../src/scenes/bestiary/bestiaryInfo.js';
import { STAT_LINES, buildEntries, cutPercent, statLines } from '../../../src/scenes/bestiary/bestiaryModel.js';
import { logLine } from '../../../src/scenes/battle/remix/remixLog.js';
import type { EnemyData, ItemData } from '../../../src/types/index.js';
import type { EnemyType, RemixEnemyFile } from '../../../src/types/remix.js';
import { ENEMIES, SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { installRemix, remixMember } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const FILE = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
const TYPES: EnemyType[] = ['plain', 'armoured', 'beast', 'warded', 'bulwark', 'swift', 'spectral'];
const copy = (id: string): EnemyData => remixEnemy(enemyCopy(id), RemixWorld.rules);
const one = (id: string) => makeEnemyInstances([copy(id)])[0];
const item = (id: string): ItemData => ItemRegistry.getItem(id)!;
const rules = () => RemixWorld.rules!;

describe('the enemy file', () => {
  it('every enemy has a row with a stage and a known type; every type but plain has a word and a hint', () => {
    for (const e of ENEMIES) {
      const row = FILE.enemies[e.id];
      expect(row, e.id).toBeDefined();
      expect(TYPES, e.id).toContain(row.type ?? 'plain');
    }
    for (const t of TYPES.filter((x) => x !== 'plain')) {
      expect(rules().battle!.types[t].word).toBe(t);
      expect(rules().battle!.types[t].hint!.length).toBeGreaterThan(20);
    }
  });
  it('every stage from 3 has at least four types among its random enemies (the trade-offs are met everywhere)', () => {
    for (let s = 3; s <= 8; s++) {
      const types = new Set(Object.values(FILE.enemies).filter((r) => r.stage === s && !r.boss).map((r) => r.type ?? 'plain'));
      expect(types.size, `stage ${s}`).toBeGreaterThanOrEqual(4);
    }
  });
});

describe('a type on the copy', () => {
  it('a pair is linear from stage 1 to stage 8, rounded; a number is itself', () => {
    expect([atStage([40, 120], 1), atStage([40, 120], 8), atStage([40, 120], 4.5), atStage(15, 6), atStage(undefined, 3)]).toEqual([40, 120, 80, 15, 0]);
  });
  it('armoured: armour by stage and no ward; swift: more evade and less HP; warded: ward by stage; plain: 15 and 15', () => {
    const base = enemyCopy('goblin'), b = rules().battle!;
    const hp = (type: EnemyType, stage: number) => Math.ceil(base.stats.hp * b.enemyHp[stage] * b.types[type].hp);
    expect(typedEnemy(base, 'armoured', 8, false, rules())).toMatchObject({ armour: 120, ward: 0, remixType: 'armoured', typeWord: 'armoured', baseHp: base.stats.hp });
    expect(typedEnemy(base, 'armoured', 8, false, rules()).stats.hp).toBe(hp('armoured', 8));
    const swift = typedEnemy(base, 'swift', 1, false, rules());
    expect(swift.stats.evade).toBe((base.stats.evade ?? 0) + 30);
    expect(swift.stats.hp).toBe(hp('swift', 1));
    expect(typedEnemy(base, 'warded', 8, false, rules())).toMatchObject({ armour: 5, ward: 200 });
    const plain = typedEnemy(base, 'plain', 3, false, rules());
    expect(plain).toMatchObject({ armour: 15, ward: 15 });
    expect(plain.typeWord).toBeUndefined();
  });
  it('a boss keeps its own HP table whatever its type; a spectral copy carries the share of a strike it takes', () => {
    const queen = copy('ashen_queen');
    expect(queen.remixType).toBe('armoured');
    expect(queen.stats.hp).toBe(Math.ceil(enemyCopy('ashen_queen').stats.hp * rules().battle!.bossHp[5]));
    expect(copy('shadow')).toMatchObject({ remixType: 'spectral', physical: 0.25 });
    expect(copy('goblin').physical).toBeUndefined();
  });
});

describe('the enchanted strike and the spectral foe', () => {
  it('plain steel is not enchanted; mythril, a unique, an element, a matching family bonus and trained bare hands are', () => {
    const shadow = one('shadow'), goblin = one('goblin');
    const war = (weapon: string) => remixMember('warrior', 8, 0, { weapon });
    expect(enchantedStrike(war('short_sword'), shadow)).toBe(false);
    expect(enchantedStrike(war('mythril_sword'), shadow)).toBe(true);
    expect(enchantedStrike(war('ragnarok'), shadow)).toBe(true);
    expect(enchantedStrike(war('flame_sword'), shadow)).toBe(true);
    expect(item('were_sword').bonusVsFamily).toBe('were');
    expect(enchantedStrike(war('were_sword'), shadow)).toBe(false);     // the shadow is undead
    expect(enchantedStrike(war('were_sword'), one('werewolf'))).toBe(true);
    const monk = remixMember('monk', 2, 0), bare = remixMember('warrior', 2, 0);
    monk.unequip('weapon');
    bare.unequip('weapon');
    expect(enchantedStrike(monk, goblin)).toBe(true);
    expect(enchantedStrike(bare, goblin)).toBe(false);
  });
  it('an unenchanted strike on a spectral foe lands a quarter (at least 1) and is marked; an enchanted one lands whole', () => {
    const steel = remixMember('warrior', 3, 0, { weapon: 'short_sword' }), mythril = remixMember('warrior', 3, 0, { weapon: 'mythril_sword' });
    const shadow = one('shadow');
    const flesh = makeEnemyInstances([{ ...copy('shadow'), physical: undefined }])[0];
    const a = resolveRemixAttack(steel, shadow, mulberry32(3)), whole = resolveRemixAttack(steel, flesh, mulberry32(3));
    expect(a.through).toBe(true);
    expect(a.damage).toBe(Math.max(1, Math.floor(whole.damage * 0.25)));
    expect(resolveRemixAttack(mythril, shadow, mulberry32(3)).through).toBe(false);
    expect(resolveRemixAttack(steel, one('goblin'), mulberry32(3)).through).toBe(false);
  });
});

describe('aim and slay', () => {
  it('a bow\'s aim is +40 hit against a swift foe and nothing else; a sword has none', () => {
    const hunter = remixMember('hunter', 5, 0, { families: ['bow'] });
    expect(hunter.getEquipped('weapon')?.bonusVsType).toBe('swift');
    expect(typeAim(hunter, one('wyvern'))).toBe(40);
    expect(typeAim(hunter, one('goblin'))).toBe(0);
    expect(typeAim(remixMember('warrior', 5, 0), one('wyvern'))).toBe(0);
  });
  it('a weapon\'s slay reads the HP before the Remix factors', () => {
    const hero = remixMember('warrior', 8, 0);
    const blade = { ...hero.getEquipped('weapon')!, slay: { maxHp: 20, chance: 100 } };
    hero.equip('weapon', blade);
    const wolf = one('wolf');   // 20 HP in the data, more on the copy
    expect(wolf.data.stats.hp).toBeGreaterThan(20);
    const said: string[] = [];
    applyWeaponTraits({ rng: () => 0, say: (t) => said.push(t), damage: () => undefined }, hero, 'party_0', wolf, { damage: 1, hitsLanded: 1, critical: false, hit: true });
    expect(wolf.currentHp).toBe(0);
    expect(said).toContain(`${wolf.displayName} is slain!`);
  });
});

describe('what the player is shown', () => {
  it('a spell that meets an element says Weak! or Resisted. before its damage; none says nothing', () => {
    const mage = remixMember('black_mage', 3, 0), b = rules().battle!;
    const fire = SPELLS.find((s) => s.id === 'fire')!, ice = SPELLS.find((s) => s.id === 'ice')!;
    const said: string[] = [];
    const cast = (spell: typeof fire, id: string) => remixSpellOn(b, { type: 'magic', actorId: 'party_0', spellId: spell.id }, spell, mage, one(id), () => 0.5, (t) => said.push(t));
    expect(cast(fire, 'wolf')).toBeGreaterThan(cast(ice, 'wolf')! );   // weak to fire, resists ice (ICE's power is the larger)
    cast(fire, 'garland');
    expect(said).toEqual([WEAK, RESISTED]);
  });
  it('the log marks a strike that passed through, a weakness and a resistance after the result', () => {
    const info = { actorId: 'party_0', actorName: 'WAR', actionType: 'fight' as const, targetId: 'enemy_0', targetName: 'Shadow' };
    const line = (extra: string) => logLine(info, [{ text: 'WAR hits Shadow for 12 damage!' }, { text: extra }], 2000);
    expect(line(PASSES_THROUGH)).toMatch(/ thru$/);
    expect(line(WEAK)).toMatch(/ WEAK$/);
    expect(line(RESISTED)).toMatch(/ res$/);
    expect(line('nothing')).not.toMatch(/thru|WEAK|res$/);
  });
  it('a type\'s hint is given the first time the type is met, once, in formation order; a plain formation has none', () => {
    const set = new Set<string>();
    const flags = { has: (f: string) => set.has(f), set: (f: string) => { set.add(f); } };
    const b = rules().battle!;
    expect(newTypeHints([copy('goblin'), copy('black_knight'), copy('shadow'), copy('guardian')], rules(), flags)).toEqual([b.types.armoured.hint, b.types.spectral.hint]);
    expect(set.has(typeMetFlag('armoured'))).toBe(true);
    expect(newTypeHints([copy('black_knight'), copy('wyvern')], rules(), flags)).toEqual([b.types.swift.hint]);
    expect(newTypeHints([copy('goblin')], rules(), flags)).toEqual([]);
    expect(newTypeHints([enemyCopy('black_knight')], null, flags)).toEqual([]);
  });
  it('the bestiary shows a Remix copy\'s armour and ward as what they take off a hit, and its type; every page keeps its 17 lines', () => {
    const data = validateBestiary(parse(readFileSync('assets/data/bestiary.yaml', 'utf-8')));
    expect([cutPercent(100), cutPercent(0), cutPercent(15)]).toEqual(['-50%', '-0%', '-13%']);
    const entries = buildEntries(ENEMIES.map((e) => remixEnemy(e, RemixWorld.rules)), data, new Map(), () => true);
    const knight = entries.find((e) => e.id === 'black_knight')!;
    const text = statLines(knight, data).map((l) => `${l.left}|${l.right ?? ''}`).join('\n');
    expect(text).toMatch(/Armour\s+-\d+%\s*\|Ward\s+-0%/);
    expect(text).toMatch(/Type\s+armoured/);
    expect(text).not.toMatch(/Defense|Mag\.Def|Vitality/);
    expect(infoLines(knight, data).map((l) => l.left).join(' ')).toContain('Guns and spells pass.');
    for (const entry of entries) {
      expect(statLines(entry, data).length, entry.id).toBeLessThanOrEqual(STAT_LINES);
      expect(infoLines(entry, data).length, `${entry.id} info`).toBeLessThan(STAT_LINES);   // 17 would be a cut page
    }
    const classic = buildEntries(ENEMIES, data, new Map(), () => true).find((e) => e.id === 'black_knight')!;
    expect(statLines(classic, data).map((l) => l.left).join('\n')).toMatch(/Defense/);
  });
  it('an item\'s help line names the family rule and the marks', () => {
    expect(item('matchlock').description).toMatch(/Passes 80% of armour\. Reloads\./);
    expect(item('labrys').description).toMatch(/Passes 25% of armour/);
    expect(item('artemis_bow').description).toMatch(/Strong vs swift\. Enchanted\./);
    expect(item('threshing_flail').description).not.toMatch(/Enchanted|Reloads/);
  });
});
