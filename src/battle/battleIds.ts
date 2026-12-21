/**
 * The battle's combatant ids (pass TD, docs/TECH_DEBT_PLAN.md W2): `party_<index>` for a hero, `enemy_<index>` for
 * an enemy. One place builds and recognises them. Reading the index back is left to the callers (they differ on a
 * malformed id).
 */
export const partyId = (index: number): string => `party_${index}`;
export const enemyId = (index: number): string => `enemy_${index}`;
export const isPartyId = (id: string): boolean => id.startsWith('party_');
export const isEnemyId = (id: string): boolean => id.startsWith('enemy_');
