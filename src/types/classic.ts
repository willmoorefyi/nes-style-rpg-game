/**
 * Pass CG (docs/CLASSIC_GAPS_PLAN.md 1): the NES original's fields the classic pass adds to existing interfaces of
 * `types/index.ts`, which extend these (the file is at its ceiling).
 */

/** Extra `MapNPC` fields. */
export interface ClassicNpcFields {
  /** Monster-in-a-box (CG-2, D-CG6): opening the chest starts this fight (run allowed); it opens after the victory. */
  guard?: string[];
}

/** Extra `SpellData` fields. */
export interface ClassicSpellFields {
  /** CG-7: the classic classes that may learn it (the NES original; copy classes derive through `copyOf`). Missing: any class. */
  learnBy?: string[];
}

/** Extra `CharacterClassData` fields. */
export interface ClassicClassFields {
  /** CG-8: the most charges per spell level (the NES original: 4 for the Knight and Ninja; default 9). */
  maxCharges?: number;
  /** Pass RE1 (Remix only, set by the class overlay): how this class handles a weapon family. `attack`, `hit`, `crit`
   *  multiply the weapon's own numbers (rounded down); `hitPercent` replaces the class's hit curve with that family. */
  weaponRules?: Record<string, WeaponRule>;
  /** Task T2 (Remix records only; access.yaml `offhand`): the weapon families this class may hold as a second weapon
   *  in the shield slot (`all`: every family). Absent: the slot takes no weapon. */
  offhandFamilies?: readonly string[] | 'all';
  /** Plan E13 (Remix records with `offhandFamilies` only; access.yaml `rules.offhand.strike`): the factor on the
   *  damage of the second weapon's strike. Absent: the off hand never strikes. */
  offhandStrike?: number;
}
export interface WeaponRule { attack?: number; hit?: number; crit?: number; hitPercent?: { base: number; growth: number } }
