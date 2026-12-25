/**
 * Remix reference parties by gear stage (docs/REMIX_ATB_CORE_PLAN.md 4.3), for the balance harness.
 *
 * Party S (steel and spells) and party R (ranged and finesse), five heroes each, at the level of the stage, wearing the
 * best pieces a Remix shop of that stage or an earlier one sells (the best number in the hero's own hands, so the
 * class's weapon rules count; a gun or bow takes its stage's ammunition), promoted from G5. G8 has no shop: its
 * parties also take the G8 pieces (the chest uniques) their class may hold. Spells: up to three a level of those the
 * class learns and a magic shop of the stage sells, damage and healing first.
 */
import { classCanLearn } from '../../src/scenes/shop/spellLearners.js';
import { armourFactor, armourMet } from '../../src/battle/remix/remixDamage.js';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { slotOf } from '../../src/entities/EquipmentRules.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld, type RemixFiles } from '../../src/data/remix/RemixWorld.js';
import { partyAbsorb, partyAttack, partyCrit, partyHitPercent, partyHits } from '../../src/battle/CombatStats.js';
import type { EquipmentSlot, ItemData, ShopData, SpellData } from '../../src/types/index.js';
import { loadRealRegistries } from './realData.js';

const read = <T>(path: string): T => parse(readFileSync(`assets/data/${path}`, 'utf-8')) as T;

export type Stage = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;
/** The level a party has at each gear stage (the levels of the RE1 and placement measurements, filled in between). */
export const STAGE_LEVEL: Record<Stage, number> = { 1: 3, 2: 6, 3: 10, 4: 14, 5: 18, 6: 23, 7: 29, 8: 34 };
/** The gear stage of each town's shops (remix/shops.yaml's section comments). */
const TOWN_STAGE: Record<string, number> = { cornelia: 1, pravoka: 2, elfheim: 3, melmond: 4, crescent: 5, onrac: 6, gaia: 7, lufenia: 8 };
const PROMOTED: Record<string, string> = {
  warrior: 'knight', barbarian: 'berserker', monk: 'master', white_mage: 'white_wizard', black_mage: 'black_wizard',
  arquebusier: 'rifleman', hunter: 'ranger', thief: 'ninja',
};
export const PARTY_S = ['warrior', 'barbarian', 'monk', 'white_mage', 'black_mage'];
export const PARTY_R = ['warrior', 'arquebusier', 'hunter', 'thief', 'black_mage'];
/** Party N (the balance pass of 2026-12-24): party S with a second warrior in the white mage's place. Nobody heals. */
export const PARTY_N = ['warrior', 'barbarian', 'monk', 'warrior', 'black_mage'];
export type PartyKey = 'S' | 'R' | 'N';
const PARTIES: Record<PartyKey, string[]> = { S: PARTY_S, R: PARTY_R, N: PARTY_N };
/** Party R's ranged heroes keep to their own weapons (a ranger with the best dagger would measure nothing about bows). */
const HOME: Record<string, string[]> = { arquebusier: ['musket', 'pistol'], hunter: ['bow', 'crossbow'] };
const SPELLS = read<SpellData[]>('spells.yaml');

/** Load the real registries and put the Remix world on (call in `beforeAll`; pair with `RemixWorld.apply('classic')`). */
export async function installRemix(): Promise<void> {
  await loadRealRegistries();
  RemixWorld.install({
    items: read('remix/items.yaml'), access: read('remix/access.yaml'), shops: read('remix/shops.yaml'),
    treasure: read('remix/treasure.yaml'), drops: read('remix/drops.yaml'),
    enemies: read('remix/enemies.yaml'), atb: read('remix/atb.yaml'), abilities: read('remix/abilities.yaml'),
    brew: read('remix/brew.yaml'),
  } as RemixFiles);
  RemixWorld.apply('remix');
}

const townOf = (shopId: string): number | undefined => TOWN_STAGE[shopId.split('_')[0]];

/** Item ids a Remix shop of `stage` or earlier sells (a piece with its own later `stage` waits for it), plus G8's pieces at 8. */
function available(stage: Stage): ItemData[] {
  const shops = [...read<ShopData[]>('shops.yaml'), ...read<ShopData[]>('remix/shops.yaml')];
  const ids = new Set<string>();
  for (const s of shops) if ((townOf(s.id) ?? 99) <= stage) for (const id of s.inventory) ids.add(id);
  const gear = [...ItemRegistry.getAllByType('weapon'), ...ItemRegistry.getAllByType('armor')];
  return gear.filter((i) => !i.pending && (ids.has(i.id) ? (i.stage ?? 0) <= stage : stage === 8 && i.stage === 8));
}

/** The expected damage of one Fight against a plain foe (armour `armour`, evade `evade`) by the Remix formula (step B2). */
export function swing(c: Character, armour = 15, evade = 30): number {
  const a = partyAttack(c), land = Math.min(1, Math.max(0, (168 + partyHitPercent(c) - evade) / 200));
  const w = c.getEquipped('weapon');
  return partyHits(c) * land * 1.5 * a * (1 + partyCrit(c) / 200) * armourFactor(armourMet(armour, w?.piercePct, w?.pierce));
}

function best(c: Character, slot: EquipmentSlot, pool: ItemData[], score: () => number, must = false): void {
  let top = must ? -Infinity : score(), pick: ItemData | null = null;
  for (const item of pool) {
    if (slotOf(item) !== slot || !c.canEquip(item)) continue;
    const before = c.getEquipped(slot);
    if (c.equip(slot, item) === false) continue;
    const s = score();
    if (s > top) { top = s; pick = item; }
    if (before) c.equip(slot, before); else c.unequip(slot);
  }
  if (pick) c.equip(slot, pick);
}

/** `o.weapon`: this piece whatever the stage sells; `o.families`: the weapon is the best of these families (a line's own
 *  weapons are taken even when bare hands would score higher). */
export function remixMember(cls: string, stage: Stage, index = 0, o: { weapon?: string; families?: string[]; level?: number } = {}): Character {
  const id = stage >= 5 ? PROMOTED[cls] ?? cls : cls;
  const c = new Character({ name: `${id}${index}`, classData: ClassRegistry.getClass(id)!, level: o.level ?? STAGE_LEVEL[stage] });
  const pool = available(stage);
  const home = o.families ?? HOME[cls];
  const forced = o.weapon ? ItemRegistry.getItem(o.weapon) : undefined;
  // per action over the weapon's recovery: the choice a player makes by feel
  const worth = (): number => {
    const w = c.getEquipped('weapon');
    return swing(c) / (w?.reload ? 1 + (w.reload - 1) * 0.6 : w?.recovery ?? 1);
  };
  if (forced) c.equip('weapon', forced);
  else best(c, 'weapon', home ? pool.filter((i) => home.includes(i.family ?? '')) : pool, worth, !!home);
  for (const slot of ['armor', 'helmet', 'hands'] as EquipmentSlot[]) best(c, slot, pool, () => partyAbsorb(c));
  // the off hand: ammunition that suits the weapon if it raises the swing, else the best shield
  best(c, 'shield', pool, () => swing(c) * 1000 + partyAbsorb(c));
  // abilities step A2: the class as Remix has it decides (a knight or a ninja learns nothing there)
  const learns = SPELLS.filter((s) => (s.learnBy ?? []).includes(id) && classCanLearn(c.classData, s) && spellSold(s.id, stage));
  const rank = (s: SpellData): number => (s.effect === 'damage' ? 0 : s.effect.startsWith('heal') ? 1 : 2);
  for (let level = 1; level <= 8; level++) {
    const mine = learns.filter((s) => s.level === level).sort((a, b) => rank(a) - rank(b)).slice(0, 3);
    for (const s of mine) c.learnSpell(s.id, s.level);
  }
  c.restoreAllCharges();
  return c;
}

function spellSold(spellId: string, stage: Stage): boolean {
  return read<ShopData[]>('shops.yaml').some((s) => s.type === 'magic' && (townOf(s.id) ?? 99) <= stage && s.inventory.includes(spellId));
}

export function remixParty(which: PartyKey, stage: Stage, level?: number): Character[] {
  return PARTIES[which].map((cls, i) => remixMember(cls, stage, i, { level }));
}

/** One line per hero: class, level, the worn ids (for a test's report). */
export function describeParty(party: Character[]): string[] {
  return party.map((c) => `${c.classData.id} L${c.level}: ${(['weapon', 'shield', 'armor', 'helmet', 'hands'] as EquipmentSlot[])
    .map((s) => c.getEquipped(s)?.id ?? '-').join(' ')} | ${c.maxMp > 0 ? `MP ${c.maxMp} ` : ''}${c.getLearnedSpells().map((s) => s.spellId).join(' ')}`);
}
