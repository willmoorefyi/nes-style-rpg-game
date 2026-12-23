/**
 * What an enemy record says of its colossus art (pass TD, docs/TECH_DEBT_PLAN.md W3): a leaf, read by both
 * colossusIndex.ts (which re-exports it) and colossusEntries.ts, which used to import each other for it.
 */
import type { EnemyData } from '../../../types/index.js';

/** The colossus form a record draws (`colossus:`, plan 3.6), or null for an atlas enemy. */
export function colossusOf(data: EnemyData | object | null | undefined): string | null {
  const c = data && 'colossus' in data ? data.colossus : undefined;
  return typeof c === 'string' && c.length > 0 ? c : null;
}

/** The record's `colossusVariant` (F4's `{core: open}`), or none. */
export function variantOf(data: EnemyData | object | null | undefined): Record<string, string> {
  const v = data && 'colossusVariant' in data ? data.colossusVariant : undefined;
  if (!v || typeof v !== 'object') return {};
  return Object.fromEntries(Object.entries(v).filter((e): e is [string, string] => typeof e[1] === 'string'));
}
