import type { Character } from '../entities/Character.js';
import type { ClassGrowth, EnemyData, EquipmentSlot, ItemData } from '../types/index.js';
import type { WeaponRule } from '../types/classic.js';
import type { EnemyInstance } from './BattleStateMachine.js';

/**
 * The original's combat numbers for party members and enemies (pure; no PixiJS). The battle formulas in
 * `DamageFormula` read these. Missing data fields default to 0, except enemy hits (1) and crit (1).
 */

const ARMOUR_SLOTS: EquipmentSlot[] = ['armor', 'shield', 'helmet', 'hands'];
const ALL_SLOTS: EquipmentSlot[] = ['weapon', ...ARMOUR_SLOTS];
/** The original's base evade before agility and armour weight. */
export const BASE_EVADE = 48;

function grown(g: ClassGrowth | undefined, level: number): number {
  return g ? g.base + g.growth * (level - 1) : 0;
}

/**
 * What the attack, hit and absorb numbers read from a party member: a `Character`, or a what-if view of one with
 * different equipment (`withEquipped`, for the shop comparison).
 */
export type MemberView = Pick<Character, 'baseStats' | 'level' | 'classData' | 'getEquipped' | 'getBuffAmount'>;

/** `c` with `item` in `slot` (null: the slot emptied); `c` itself is not changed. */
export function withEquipped(c: MemberView, slot: EquipmentSlot, item: ItemData | null): MemberView {
  return { ...viewOf(c), getEquipped: (s: EquipmentSlot) => (s === slot ? item : c.getEquipped(s)) };
}

/** A plain view of `c` (a `Character`'s accessors and methods read through, so a field can be replaced). */
function viewOf(c: MemberView): MemberView {
  return {
    baseStats: c.baseStats,
    level: c.level,
    classData: c.classData,
    getEquipped: (s: EquipmentSlot) => c.getEquipped(s),
    getBuffAmount: (stat: string) => c.getBuffAmount(stat),
  };
}

/**
 * Plan E13 of docs/REMIX_ATTACK_PLAN.md (D-RX36): what `get` returns for a member's off-hand strike, or null when it
 * has none. The two hands are swapped: the second weapon (the shield slot of a two-weapon class) is the `weapon`, so
 * its own attack, hit, crit, traits and the class's rule for its family apply (D-RG10), and the main-hand weapon is
 * still worn. None for a class without `offhandStrike` (every Classic record) or with no weapon in that slot (the fan).
 */
export function offhandEquipped(c: Pick<MemberView, 'classData' | 'getEquipped'>): ((slot: EquipmentSlot) => ItemData | null) | null {
  const second = c.getEquipped('shield');
  if (c.classData.offhandStrike === undefined || second?.type !== 'weapon') return null;
  return (slot) => (slot === 'weapon' ? second : slot === 'shield' ? c.getEquipped('weapon') : c.getEquipped(slot));
}

/** Plan E13: the attack of the off hand's strike under its factor (0: no second strike). */
export function offhandAttack(c: MemberView): number {
  const getEquipped = offhandEquipped(c);
  return getEquipped ? Math.floor(partyAttack({ ...viewOf(c), getEquipped }) * (c.classData.offhandStrike ?? 0)) : 0;
}

/** Both hands' attack, for a comparison outside battle (the Equip screen, the shop): the Fight's first strike plus
 *  the off hand's. Equal to `partyAttack` for a one-weapon member. `dual` false: the Fight's move is not a
 *  `place: dual` one (the caller's knowledge, `fightIsDual` of src/data/attackMoves.ts), so the off hand does not strike. */
export function fightAttack(c: MemberView, dual = true): number {
  return partyAttack(c) + (dual ? offhandAttack(c) : 0);
}

/** A class with `unarmedMartial: true` in classes.yaml (the original's Black Belt / Master). */
function isMartial(c: MemberView): boolean {
  return c.classData.unarmedMartial === true;
}

/** A Monk or Master with no weapon. */
export function isUnarmedMartial(c: MemberView): boolean {
  return isMartial(c) && !c.getEquipped('weapon');
}

type Wearer = Pick<MemberView, 'getEquipped'>;
type BonusKey = 'hp' | 'agility' | 'evade' | 'magicDefense' | 'hit' | 'crit' | 'attack';

/** The class's rule for the held weapon's family (pass RE1; Remix classes only), and a number under it. */
function ruleOf(c: MemberView): WeaponRule | undefined {
  const family = c.getEquipped('weapon')?.family ?? (isUnarmedMartial(c) ? 'unarmed' : undefined);   // step B2: bare hands have a row too
  return family ? c.classData.weaponRules?.[family] : undefined;
}
const under = (n: number, factor: number | undefined): number => (factor === undefined ? n : Math.floor(n * factor));

/** A worn piece that counts: ammunition (`ammoFor`) only with a weapon of its families. */
function active(c: Wearer, item: ItemData | null): item is ItemData {
  return !!item && (!item.ammoFor || item.ammoFor.includes(c.getEquipped('weapon')?.family ?? ''));
}

/** Pass RE1: the sum of a `bonus` over what is worn (0 for classic gear). */
export function gearBonus(c: Wearer, key: BonusKey): number {
  let sum = 0;
  for (const slot of ALL_SLOTS) {
    const item = c.getEquipped(slot);
    if (active(c, item)) sum += item.bonus?.[key] ?? 0;
  }
  return sum;
}

/** What the strike is strong against: the weapon's family bonus and element, else its ammunition's. */
export function strikeTraits(c: Wearer): Pick<ItemData, 'bonusVsFamily' | 'element'> | null {
  const weapon = c.getEquipped('weapon');
  const ammo = c.getEquipped('shield');
  if (!weapon || !ammo?.ammoFor || !active(c, ammo)) return weapon;
  return { bonusVsFamily: weapon.bonusVsFamily ?? ammo.bonusVsFamily, element: weapon.element ?? ammo.element };
}

/** Weapon attack + ⌊STR/2⌋ (Remix: by the weapon's `attackStat`) + the TMPR buff; an unarmed Monk/Master gets ⌊STR/2⌋ + 2 × level. */
export function partyAttack(c: MemberView): number {
  const halfStr = Math.floor(c.baseStats.strength / 2);
  const weapon = c.getEquipped('weapon');
  const own = under(weapon?.stats.attack ?? 0, ruleOf(c)?.attack);
  // step B2 (Remix records only): a finesse weapon adds the better of strength and agility; a gun's or crossbow's
  // number is its own, raised a little by the wielder's strength ("Accuracy")
  const stat = weapon?.attackStat;
  const armed = stat === 'fixed' ? Math.floor(own * (1 + c.baseStats.strength / (c.baseStats.strength + (weapon?.accuracyK ?? Infinity))))
    : stat === 'finesse' ? Math.floor(Math.max(c.baseStats.strength, c.baseStats.agility * (weapon?.finesseAgility ?? 1)) / 2) + own : halfStr + own;
  const base = isUnarmedMartial(c) ? under(halfStr + 2 * c.level, ruleOf(c)?.attack) : armed;
  return base + c.getBuffAmount('attack') + (weapon ? gearBonus(c, 'attack') : 0);
}

/** Class base + growth × (level − 1) + the weapon's `hit`. */
export function partyHitPercent(c: MemberView): number {
  const rule = ruleOf(c);
  return grown(rule?.hitPercent ?? c.classData.hitPercent, c.level) + under(c.getEquipped('weapon')?.hit ?? 0, rule?.hit)
    + gearBonus(c, 'hit');
}

/** 1 + ⌊hit% / 32⌋, doubled for an unarmed Monk/Master. */
export function partyHits(c: MemberView): number {
  const weapon = c.getEquipped('weapon');
  // step B2: a gun's or crossbow's hits come from the piece alone (S7)
  const hits = 1 + Math.floor(Math.max(0, weapon?.attackStat === 'fixed' ? weapon.hit ?? 0 : partyHitPercent(c)) / 32);
  return hitsUnder(isUnarmedMartial(c) ? hits * 2 : hits, c.getBuffAmount(HIT_MULT));
}

/** The battle buff FAST and SLOW write (the original's hit multiplier, facts "Buffs/debuffs"): +1 per FAST, -1 per SLOW. */
export const HIT_MULT = 'hitMult';

/** The original's hit multiplier on a hit count: 1 by default, 2 under FAST (never more), 0 under SLOW; always at least one hit. */
export function hitsUnder(hits: number, buff: number): number {
  return Math.max(1, hits * Math.min(2, Math.max(0, 1 + buff)));
}

function armourSum(c: MemberView, field: 'weight' | 'defense'): number {
  let sum = 0;
  for (const slot of ARMOUR_SLOTS) {
    const item = c.getEquipped(slot);
    if (!item) continue;
    sum += field === 'weight' ? item.weight ?? 0 : item.stats.defense ?? 0;
  }
  return sum;
}

/** 48 + AGI − Σ armour weight + the evade buff (RUSE / INVS). */
export function partyEvade(c: Character): number {
  return BASE_EVADE + c.stats.agility - armourSum(c, 'weight') + c.getBuffAmount('evade') + gearBonus(c, 'evade');
}

/** Σ armour defense + FOG; a Monk/Master without body armour gets at least their level. */
export function partyAbsorb(c: MemberView): number {
  const absorb = armourSum(c, 'defense') + c.getBuffAmount('defense');
  return isMartial(c) && !c.getEquipped('armor') ? Math.max(absorb, c.level) : absorb;
}

/** Class `magicDefense` base + growth × (level − 1). */
export function partyMagicDefense(c: Character): number {
  return grown(c.classData.magicDefense, c.level) + gearBonus(c, 'magicDefense');
}

/** The weapon's crit (out of 200), or 0 unarmed. */
export function partyCrit(c: MemberView): number {
  const weapon = c.getEquipped('weapon');
  return weapon ? under(weapon.crit ?? 0, ruleOf(c)?.crit) + gearBonus(c, 'crit') : 0;
}

/** Sleep or paralysis: the target loses its turn and is easier to hit. */
export function partyHelpless(c: Character): boolean {
  return c.statusTracker.isHelpless();
}

/** `evade` + the LOCK debuff, never below 0. */
export function enemyEvade(e: EnemyInstance): number {
  return Math.max(0, (e.data.stats.evade ?? 0) + (e.buffs.get('evade') ?? 0));
}

export function enemyAttack(e: EnemyInstance): number {
  return e.data.stats.attack + (e.buffs.get('attack') ?? 0);
}

export function enemyAbsorb(e: EnemyInstance): number {
  return e.data.stats.defense + (e.buffs.get('defense') ?? 0);
}

/** The data's hits plus the battle-only `hits` buff (a boss phase, B1). */
export function enemyHits(e: EnemyInstance): number {
  return hitsUnder((e.data.stats.hits ?? 1) + (e.buffs.get('hits') ?? 0), e.buffs.get(HIT_MULT) ?? 0);
}

export function enemyCrit(data: EnemyData): number {
  return data.stats.crit ?? 1;
}

export function enemyAccuracy(data: EnemyData): number {
  return data.stats.accuracy ?? 0;
}
