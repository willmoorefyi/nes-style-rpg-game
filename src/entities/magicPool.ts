/**
 * A character's pool of points (docs/REMIX_ABILITIES_PLAN.md 4, 12.2, 12.3, 12.9): Magic Points for a Remix mage. A
 * class record with `mp` (a Remix copy; no Classic record has one) gives its characters a pool in place of the original's
 * charges: a spell of level L costs `costs[L - 1]`. Pure arithmetic; `Character` holds the points.
 */
import type { MagicPoolRule } from '../types/index.js';

/** The pool's size at `level` with `intelligence` (`intDiv` 0: no intelligence term). */
export function poolMax(rule: MagicPoolRule, level: number, intelligence: number): number {
  return Math.floor(rule.base + rule.perLevel * (level - 1) + (rule.intDiv > 0 ? Math.floor(intelligence / rule.intDiv) : 0));
}

/** What a spell of `spellLevel` (1 to 8) costs, or undefined when the pool pays for no such spell. */
export function poolCost(rule: MagicPoolRule, spellLevel: number): number | undefined {
  const cost = rule.costs[spellLevel - 1];
  return cost !== undefined && cost > 0 ? cost : undefined;
}

/** Casts of `spellLevel` that `points` pay for (0 when the pool pays for none). */
export function poolCasts(rule: MagicPoolRule, spellLevel: number, points: number): number {
  const cost = poolCost(rule, spellLevel);
  return cost ? Math.floor(points / cost) : 0;
}

interface Caster { classData: { mp?: MagicPoolRule }; mp: number; maxMp: number; getSpellCharges(level: number): number }

/** What a list shows beside a spell level: the cost for a pool ("7MP"), else the charges left ("3"). */
export function castLabel(c: Caster, spellLevel: number): string {
  const pool = c.classData.mp;
  return pool ? `${poolCost(pool, spellLevel) ?? '-'}${pool.name ?? 'MP'}` : String(c.getSpellCharges(spellLevel));
}

/** "MP 41/96" for a character with a pool, else null. */
export function poolLine(c: Caster): string | null {
  const pool = c.classData.mp;
  return pool ? `${pool.name ?? 'MP'} ${c.mp}/${c.maxMp}` : null;
}
