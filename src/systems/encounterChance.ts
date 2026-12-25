import type { EncounterRate } from '../types/index.js';

/**
 * The per-step battle probability of a map or zone (pass S1, docs/STEPS_ORIG_PLAN.md 5.1, D-S1): the original's chance out of
 * 256 (`encounterChance`), else the legacy `encounterRate`'s 1 / mean steps (exactly the curve model's figure), else
 * the map's (for a zone) or the default rate's 1 / 25.
 */
export const DEFAULT_ENCOUNTER_RATE: EncounterRate = { min: 20, max: 30 };

export interface EncounterOdds {
  encounterChance?: number;
  encounterRate?: EncounterRate;
}

export function encounterProbability(own: EncounterOdds, fallback?: number): number {
  if (own.encounterChance !== undefined) return own.encounterChance / 256;
  if (own.encounterRate) return 1 / ((own.encounterRate.min + own.encounterRate.max) / 2);
  return fallback ?? 1 / ((DEFAULT_ENCOUNTER_RATE.min + DEFAULT_ENCOUNTER_RATE.max) / 2);
}
