import { castLabel, poolLine } from '../../entities/magicPool.js';
import type { Character } from '../../entities/Character.js';
import type { EquipmentSlot } from '../../types/index.js';
import { slotLabel } from '../../ui/labels.js';
import { partyRowData } from '../../ui/PartyPanel.js';
import { SpellRegistry } from '../../data/SpellRegistry.js';
import { SPELL_LEVELS } from '../../entities/SpellCharges.js';
import {
  partyAbsorb, partyAttack, partyEvade, partyHitPercent, partyHits, partyMagicDefense,
} from '../../battle/CombatStats.js';

const EQUIPMENT_SLOTS: readonly EquipmentSlot[] = ['weapon', 'armor', 'shield', 'helmet', 'hands'];

/** The footer: how to move between members and leave (E8). */
export const STATUS_FOOTER = '←/→ Member   X Back';

/** `label` padded so the values line up. */
const row = (label: string, value: string | number, width = 6): string => `${label.padEnd(width)}${value}`;

/** Name, class, level, ailments and `← 1/4 →`. */
export function headerLine(c: Character, index: number, size: number): string {
  const ailments = c.statusTracker.getAll().map((s) => s.effect.toUpperCase());
  if (c.currentHp <= 0 && ailments.length === 0) ailments.push('FALLEN');
  const parts = [c.name, c.classData.name, `Lv ${c.level}`, ...ailments];
  return `${parts.join('  ')}    ← ${index + 1}/${size} →`;
}

/** HP, XP, the XP to the next level and the five base stats. */
export function baseLines(c: Character): string[] {
  const s = c.stats;
  return [
    row('HP', `${c.currentHp}/${c.maxHp}`),
    row('XP', c.xp),
    partyRowData(c).next,
    '',
    row('STR', s.strength),
    row('AGI', s.agility),
    row('INT', s.intelligence),
    row('VIT', s.vitality),
    row('LCK', s.luck),
  ];
}

/** What a percentage armour or ward takes off a hit: 100 is "-50%". */
export const cutPercent = (n: number): string => `-${Math.round(100 - 10000 / (100 + Math.max(0, n)))}%`;

/** The numbers battles use (CombatStats): attack x hits, hit %, absorb, evade and magic defence (E8). */
export function battleLines(c: Character, cuts?: { armourScale: number; wardScale: number }): string[] {
  // Remix (step B5): what the armour and the ward take off a hit, beside the number
  const cut = (n: number, scale: number | undefined): string => (scale === undefined ? `${n}` : `${n} ${cutPercent(n * scale)}`);
  return [
    row('ATK', `${partyAttack(c)} x${partyHits(c)}`, 7),
    row('Hit %', partyHitPercent(c), 7),
    row('DEF', cut(partyAbsorb(c), cuts?.armourScale), 7),
    row('Evade', partyEvade(c), 7),
    row('M.Def', cut(partyMagicDefense(c), cuts?.wardScale), 7),
  ];
}

/** One line per slot: `Weapon: Rapier`. */
export function equipmentLines(c: Character): string[] {
  return EQUIPMENT_SLOTS.map((slot) => `${`${slotLabel(c.classData, slot)}: `.padEnd(8)}${c.getEquipped(slot)?.name ?? 'None'}`);
}

/** MS-7: one line per spell level the member has charges or spells in: "L1 2/2  CURE, FIRE". */
export function spellLines(c: Character): string[] {
  const out: string[] = [];
  for (let lv = 1; lv <= SPELL_LEVELS; lv++) {
    const max = c.getMaxCharges(lv);
    const names = SpellRegistry.sortIds(c.getSpellsAtLevel(lv)).map((id) => SpellRegistry.getSpell(id)?.name ?? id);
    if (names.length === 0 && (max === 0 || c.classData.mp)) continue;   // a pool lists the levels it has spells in
    const left = c.classData.mp ? castLabel(c, lv) : `${c.getSpellCharges(lv)}/${max}`;   // a Remix mage: the level's cost
    out.push(` L${lv} ${left}  ${names.length > 0 ? names.join(', ') : '-'}`);
  }
  const pool = poolLine(c);
  return out.length > 0 || pool ? [pool ? `Spells:  ${pool}` : 'Spells:', ...out] : [];
}
