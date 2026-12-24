/**
 * Pass RP2 (docs/REMIX_PLACEMENT_REVIEW.md F1, F2): the Remix equip table over the classic gear and classes. In Remix
 * a classic weapon follows its family's row of access.yaml and a classic armour piece its `classic` row, by own class
 * id (RG 2, 6.3, 6.3a); only the `unarmed` lines keep the monk's unarmed rule. Built from the classic records as
 * copies; the classic records are never changed.
 */
import type { CharacterClassData, ItemData } from '../../types/index.js';
import type { WeaponRule } from '../../types/classic.js';
import type { RemixAccess, RemixAccessRow, RemixOffhandRow, RemixRetune } from '../../types/remix.js';
import { withFamily } from './remixFamilies.js';

/** The class ids a row of access.yaml names: both classes of its `lines`, the promoted class of its `promoted`. */
export function classesOf(row: RemixAccessRow | RemixOffhandRow | undefined, access: RemixAccess): string[] {
  if (!row) return [];
  const pair = (line: string): [string, string] => {
    const p = access.lines[line];
    if (!p) throw new Error(`remix/access.yaml: unknown line ${line}`);
    return p;
  };
  if ('all' in row && row.all) return Object.keys(access.lines).filter((l) => !row.except?.includes(l)).flatMap(pair);
  return [...(row.lines ?? []).flatMap(pair), ...(row.promoted ?? []).map((l) => pair(l)[1])];
}

/** Who holds a classic piece in Remix. RG 6.3a: a piece no base class holds in Classic is for promoted classes only. */
function classicUsers(item: ItemData, access: RemixAccess): string[] | null {
  const row = access.classic[item.id];
  if (row?.only) return row.only;
  const users = item.type === 'weapon' ? classesOf(access.families[item.family ?? ''], access)
    : row ? [...classesOf(access.armour[row.line], access), ...(row.also ?? []).flatMap((l) => access.lines[l] ?? [])] : null;
  if (!users) return null;
  const bases = new Set(Object.values(access.lines).map(([base]) => base));
  const promotedOnly = !item.usableBy.some((id) => bases.has(id));
  return [...new Set(promotedOnly ? users.filter((id) => !bases.has(id)) : users)];
}

/** A classic piece with its Remix numbers (pass RP3); the help line's ATK / hit / DEF follow them. */
function retuned(item: ItemData, r: RemixRetune | undefined): ItemData {
  if (!r) return item;
  const stats = { ...item.stats };
  if (r.attack !== undefined) stats.attack = r.attack;
  if (r.defense !== undefined) stats.defense = r.defense;
  const hit = r.hit ?? item.hit;
  const description = r.description ?? item.description
    ?.replace(/ATK \d+(, hit \+\d+)?/, `ATK ${stats.attack}${hit ? `, hit +${hit}` : ''}`)
    .replace(/DEF \d+/, `DEF ${stats.defense}`);
  return { ...item, stats, ...(r.hit !== undefined ? { hit: r.hit } : {}), ...(r.crit !== undefined ? { crit: r.crit } : {}), description };
}

/** The classic weapons and armour as Remix holds them: `usableBy` by own class id, and the retunes RG names. */
export function classicGear(items: readonly ItemData[], access: RemixAccess): Map<string, ItemData> {
  const out = new Map<string, ItemData>();
  for (const item of items) {
    if (item.type !== 'weapon' && item.type !== 'armor') continue;
    const usableBy = classicUsers(item, access);
    if (!usableBy) throw new Error(`remix/access.yaml: no family or classic row for ${item.id}`);
    out.set(item.id, withFamily({ ...retuned(item, access.retune?.[item.id]), usableBy, ownClass: true }, access.rules?.battle));
  }
  return out;
}

/** Step B5: the consumables `rules.battle.heroes.potions` lists, as copies that restore at least a share of max HP. */
export function remixPotions(items: readonly ItemData[], access: RemixAccess): Map<string, ItemData> {
  const shares = access.rules?.battle?.heroes?.potions ?? {};
  const out = new Map<string, ItemData>(items.filter((i) => shares[i.id] !== undefined).map((i) => [i.id, { ...i, hpShare: shares[i.id],
    description: `Restores ${i.stats.hp} HP, or ${Math.round(shares[i.id] * 100)}% of max HP if that is more.` }]));
  // abilities step A2: the Ether restores a share of a mage's MP
  const ether = items.find((i) => i.id === 'ether'), share = access.rules?.mp?.ether;
  if (ether && share) out.set(ether.id, { ...ether, mpShare: share, description: `Restores ${Math.round(share * 100)}% of one mage's MP.` });
  return out;
}

/** The class records Remix changes: a class outside the `unarmed` lines loses the monk's unarmed rule (F2), and a
 *  class of a `rules.weapons` row gains its weapon rules (pass RE1). */
export function remixClasses(classes: readonly CharacterClassData[], access: RemixAccess): Map<string, CharacterClassData> {
  const keep = new Set(access.unarmed.flatMap((l) => access.lines[l] ?? []));
  const rules = new Map<string, Record<string, WeaponRule>>();
  for (const { lines, families, ...rule } of access.rules?.weapons ?? []) {
    for (const id of lines.flatMap((l) => access.lines[l] ?? [])) {
      const own = rules.get(id) ?? {};
      for (const f of families) own[f] = rule;
      rules.set(id, own);
    }
  }
  const off = offhandFamilies(access);
  const strike = access.rules?.offhand?.strike;   // plan E13: the second weapon's strike
  const out = new Map<string, CharacterClassData>();
  for (const c of classes) {
    const unarm = c.unarmedMartial && !keep.has(c.id);
    const weaponRules = rules.get(c.id);
    const magic = remixMagic(c, access);
    const offhand = off.get(c.id);
    if (unarm || weaponRules || magic || offhand) {
      out.set(c.id, { ...c, ...(unarm ? { unarmedMartial: false } : {}), ...(weaponRules ? { weaponRules } : {}), ...magic,
        ...(offhand ? { offhandFamilies: offhand, ...(strike !== undefined ? { offhandStrike: strike } : {}) } : {}) });
    }
  }
  return out;
}

/** Task T2: class id -> the weapon families of its off-hand slot (access.yaml `offhand`; a later row adds to an earlier). */
export function offhandFamilies(access: RemixAccess): Map<string, readonly string[] | 'all'> {
  const out = new Map<string, readonly string[] | 'all'>();
  for (const row of access.offhand ?? []) {
    if (row.families !== 'all') {
      const unknown = row.families.find((f) => !access.families[f]);
      if (unknown) throw new Error(`remix/access.yaml offhand: unknown family ${unknown}`);
    }
    for (const id of classesOf(row, access)) {
      const had = out.get(id);
      out.set(id, row.families === 'all' || had === 'all' ? 'all' : [...new Set([...(had ?? []), ...row.families])]);
    }
  }
  return out;
}

/**
 * Abilities step A2 (docs/REMIX_ABILITIES_PLAN.md 4, 12.1): a mage class (one of `rules.mp.base`, or a copy of one)
 * casts from Magic Points; every other class that can learn spells in Classic learns and casts none in Remix.
 */
function remixMagic(c: CharacterClassData, access: RemixAccess): Partial<CharacterClassData> | null {
  const mp = access.rules?.mp;
  if (!mp) return null;
  const base = mp.base[c.copyOf ?? c.id];
  if (base !== undefined) return { mp: { base, perLevel: mp.perLevel, intDiv: mp.intDiv, costs: mp.costs } };
  const own = mp.pools?.[c.id];   // step A5b: a pool with its own name that pays for abilities (no spell costs)
  if (own) return { mp: { ...own, intDiv: 0, costs: [] }, spellLevels: { white: 0, black: 0 }, spellCharges: [] };
  if (c.spellLevels.white === 0 && c.spellLevels.black === 0) return null;
  return { spellLevels: { white: 0, black: 0 }, spellCharges: [] };
}

/** The line of a class (its `lines` key), or undefined. */
export function lineOf(classId: string, access: RemixAccess): string | undefined {
  return Object.keys(access.lines).find((l) => access.lines[l].includes(classId));
}

interface Wearer {
  name: string;
  canEquip(item: ItemData): boolean;
  getEquipped(slot: 'weapon' | 'armor' | 'shield' | 'helmet' | 'hands'): ItemData | null;
  unequip(slot: 'weapon' | 'armor' | 'shield' | 'helmet' | 'hands'): ItemData | null;
}

/** A loaded Remix save: a worn piece its wearer may no longer equip goes to the bag (a save from before the table). */
export function shedForbiddenGear(party: readonly Wearer[], bag: { add(id: string, n: number): unknown }): void {
  for (const m of party) {
    for (const slot of ['weapon', 'armor', 'shield', 'helmet', 'hands'] as const) {
      const item = m.getEquipped(slot);
      if (!item || m.canEquip(item)) continue;
      m.unequip(slot);
      bag.add(item.id, 1);
      console.info(`Remix: ${m.name} may not equip ${item.name}; it goes to the bag`);
    }
  }
}
