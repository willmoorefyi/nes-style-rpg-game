/**
 * Pass CG (docs/CLASSIC_GAPS_PLAN.md 1): the NES FF1 fields the classic pass adds to existing interfaces of
 * `types/index.ts`, which extend these (the file is at its ceiling).
 */

/** Extra `MapNPC` fields. */
export interface ClassicNpcFields {
  /** Monster-in-a-box (CG-2, D-CG6): opening the chest starts this fight (run allowed); it opens after the victory. */
  guard?: string[];
}

/** Extra `SpellData` fields. */
export interface ClassicSpellFields {
  /** CG-7: the classic classes that may learn it (NES FF1; copy classes derive through `copyOf`). Missing: any class. */
  learnBy?: string[];
}

/** Extra `CharacterClassData` fields. */
export interface ClassicClassFields {
  /** CG-8: the most charges per spell level (NES FF1: 4 for the Knight and Ninja; default 9). */
  maxCharges?: number;
}
