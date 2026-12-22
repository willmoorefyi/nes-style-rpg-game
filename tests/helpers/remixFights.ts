/**
 * The Remix reference fights (docs/REMIX_ATB_CORE_PLAN.md 4.5): eight boss fights, with the turn-based win rate (%) and
 * median rounds of a win measured by tests/balance/remixReference.test.ts (its header has the re-baseline notes). The
 * ATB test (tests/balance/remixAtb.test.ts) runs the same fights and names these numbers beside its own.
 */
import type { Stage } from './remixKits.js';

export interface ReferenceFight { name: string; stage: Stage; enemies: string[]; win: { S: number; R: number }; rounds: { S: number; R: number } }
/** The fights, with the measured turn-based win rate (%) and median rounds of a win. */
export const REFERENCE_FIGHTS: ReferenceFight[] = [
  { name: 'Garland', stage: 1, enemies: ['garland'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
  { name: 'nine pirates', stage: 2, enemies: Array<string>(9).fill('pirate'), win: { S: 100, R: 100 }, rounds: { S: 2, R: 2 } },
  { name: 'Astos and three gargoyles', stage: 3, enemies: ['astos', 'gargoyle', 'gargoyle', 'gargoyle'], win: { S: 75.7, R: 45.3 }, rounds: { S: 4, R: 5 } },
  { name: 'the Vampire and three mummies', stage: 4, enemies: ['vampire', 'mummy', 'mummy', 'mummy'], win: { S: 99, R: 100 }, rounds: { S: 2, R: 3 } },
  { name: 'Lich and two earth elementals', stage: 4, enemies: ['lich', 'earth_elemental', 'earth_elemental'], win: { S: 56.7, R: 22.3 }, rounds: { S: 5, R: 7 } },
  { name: 'the Ashen Queen and a fire lizard', stage: 5, enemies: ['ashen_queen', 'fire_lizard'], win: { S: 99.7, R: 93.3 }, rounds: { S: 3, R: 4 } },
  { name: 'the Tusk King and two sabertooths', stage: 8, enemies: ['tusk_king', 'sabertooth', 'sabertooth'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
  { name: 'Lord Nocturne and two bloodbones', stage: 8, enemies: ['lord_nocturne', 'bloodbones', 'bloodbones'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
];
