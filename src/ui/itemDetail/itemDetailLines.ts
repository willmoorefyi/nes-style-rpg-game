/**
 * Pass ID (the item detail view, 2026-12-18): the item card's text, with no rendering. The shop's detail panel and
 * the Item menu draw these lines through `ItemDetailCard`; who in the party can equip the item is theirs to show.
 */
import type { ItemData } from '../../types/index.js';
import type { ItemDetailLabelData } from '../../data/ItemDetailLabels.js';
import { ItemDetailLabels } from '../../data/ItemDetailLabels.js';
import { ClassRegistry } from '../../data/ClassRegistry.js';
import { SpellRegistry } from '../../data/SpellRegistry.js';
import { WALL_RESISTS } from '../../battle/spellEffectsLate.js';
import { slotOf } from '../../entities/EquipmentRules.js';
import { wrapText } from '../textUtils.js';

/** The card's width in characters: the shop's panel, and the Item menu's party window one cursor width in. */
export const SHOP_CARD_CHARS = 46;
export const MENU_CARD_CHARS = 56;
/** A weapon's `element` or `bonusVsFamily` against a matching foe (ItemData, EQ 7.1). */
const BONUS = '+4 ATK, +40 HIT';

export interface DetailLookups {
  labels: ItemDetailLabelData;
  /** A spell's display name, or undefined when the id is unknown. */
  spellName(id: string): string | undefined;
  /** The classic classes `usableBy` names, in classes.yaml order. */
  classes: ReadonlyArray<{ id: string; abbr: string }>;
  /** Pass RP: every class with its base class, for an `ownClass` item (a Remix item names classes by their own ids). */
  allClasses?: ReadonlyArray<{ id: string; abbr: string; base?: string }>;
  /** Every resist category of the game. */
  allResists: readonly string[];
}

export interface ItemDetail {
  /** `<name>  <kind>`: the weapon family, the armour slot, or "Item". */
  title: string;
  /** `ATK n  HIT +n  CRIT n` or `DEF n  EVADE -n`; '' for an item that is not gear. */
  stats: string;
  /** What the item does beyond its numbers, wrapped. */
  effects: string[];
  /** `Classes: WAR KNT ...`, wrapped; [] for an item that is not gear. */
  classes: string[];
}

/** The lookups of the running game: the registries and the loaded labels. */
export function gameLookups(): DetailLookups {
  return {
    labels: ItemDetailLabels.get(),
    spellName: (id) => SpellRegistry.getSpell(id)?.name,
    classes: ClassRegistry.getAll().filter((c) => !c.copyOf).map((c) => ({ id: c.id, abbr: c.abbr ?? c.name })),
    allClasses: ClassRegistry.getAll().map((c) => ({ id: c.id, abbr: c.abbr ?? c.name, base: c.upgradeFrom })),
    allResists: WALL_RESISTS,
  };
}

const wrap = (text: string, chars: number): string[] => wrapText(text, chars).split('\n');

function resistLabel(id: string, labels: ItemDetailLabelData): string {
  return labels.elements[id] ?? labels.protections[id] ?? id;
}

function effectLines(item: ItemData, look: DetailLookups): string[] {
  const { labels } = look;
  const out: string[] = [];
  if (item.type === 'weapon' && item.element) {
    out.push(`${labels.elements[item.element] ?? item.element}: ${BONUS} vs foes weak to it`);
  }
  if (item.type === 'weapon' && item.bonusVsFamily) {
    const foe = item.bonusVsFamily === 'all' ? 'all foes' : labels.families[item.bonusVsFamily] ?? item.bonusVsFamily;
    out.push(`Strong vs ${foe}: ${BONUS}`);
  }
  if (item.battleSpell) out.push(`Use in battle: casts ${look.spellName(item.battleSpell) ?? item.battleSpell}`);
  const resist = item.resist ?? [];
  if (resist.length > 0) {
    const every = look.allResists.every((r) => resist.includes(r));
    out.push(every ? 'Resists every element and ailment' : `Resists ${resist.map((r) => resistLabel(r, labels)).join(', ')}`);
  }
  return out;
}

function classLine(item: ItemData, look: DetailLookups): string {
  if (item.ownClass && look.allClasses) {   // a line is named once: by its base class, or its promoted class alone
    const all = look.allClasses;
    const can = all.filter((c) => item.usableBy.includes(c.id));
    if (can.length === all.length) return 'Classes: all';
    const named = can.filter((c) => !(c.base && item.usableBy.includes(c.base)));
    return `Classes: ${named.length > 0 ? named.map((c) => c.abbr).join(' ') : 'none'}`;
  }
  const can = look.classes.filter((c) => item.usableBy.includes(c.id));
  if (look.classes.length > 0 && can.length === look.classes.length) return 'Classes: all';
  return `Classes: ${can.length > 0 ? can.map((c) => c.abbr).join(' ') : 'none'}`;
}

/** The card's text for `item`, each line at most `chars` characters. */
export function itemDetailLines(item: ItemData, look: DetailLookups, chars: number): ItemDetail {
  const { labels } = look;
  const slot = slotOf(item);
  if (!slot) return { title: `${item.name}  ${labels.item}`, stats: '', effects: [], classes: [] };
  const weapon = item.type === 'weapon';
  const kind = weapon ? labels.weaponFamilies[item.family ?? ''] ?? labels.slots[slot] ?? slot : labels.slots[slot] ?? slot;
  const stats = weapon
    ? `ATK ${item.stats.attack ?? 0}  HIT +${item.hit ?? 0}  CRIT ${item.crit ?? 0}`
    : `DEF ${item.stats.defense ?? 0}${item.weight ? `  EVADE -${item.weight}` : ''}`;
  return {
    // a weapon named after its kind ("Staff", "Hammer") is not said twice
    title: item.name.toLowerCase() === kind.toLowerCase() ? item.name : `${item.name}  ${kind}`,
    stats,
    effects: effectLines(item, look).flatMap((line) => wrap(line, chars)),
    classes: wrap(classLine(item, look), chars),
  };
}

/** The card's lines top to bottom. */
export function detailText(d: ItemDetail): string[] {
  return [d.title, ...(d.stats ? [d.stats] : []), ...d.effects, ...d.classes];
}
