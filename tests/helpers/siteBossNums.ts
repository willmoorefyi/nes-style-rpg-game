/**
 * Pass CS (D-CS8, CS-L68; CS-6 CS-L104): the bestiary numbers of the site bosses. They follow the order the bosses were
 * built (their records' order in enemies.yaml), from 129. A wave built beside another holds its numbers apart: CS-5
 * (ORDEAL, sites 16-18 and 27) holds 145-146 and CS-6 (WATER) numbers on from 147. A held number that no record has
 * yet is skipped, so a branch with either wave alone still checks, and the merged batch checks with no gap.
 */
export const HELD_BOSS_NUMS: readonly number[] = [145, 146];

/** The numbers `count` site bosses take in build order, given the numbers the records already have. */
export function siteBossNumbers(count: number, taken: ReadonlySet<number>): number[] {
  const out: number[] = [];
  for (let n = 129; out.length < count; n++) if (!HELD_BOSS_NUMS.includes(n) || taken.has(n)) out.push(n);
  return out;
}
