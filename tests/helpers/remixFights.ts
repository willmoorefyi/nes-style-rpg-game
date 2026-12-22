/**
 * The Remix reference fights (docs/REMIX_ATB_CORE_PLAN.md 4.5): eight boss fights, with the turn-based win rate (%) and
 * median rounds of a win measured by tests/balance/remixReference.test.ts (its header has the re-baseline notes). The
 * ATB test (tests/balance/remixAtb.test.ts) runs the same fights and names these numbers beside its own.
 */
import type { Stage } from './remixKits.js';

export interface ReferenceFight { name: string; stage: Stage; enemies: string[]; win: { S: number; R: number }; rounds: { S: number; R: number } }
/** The fights, with the measured turn-based win rate (%) and median rounds of a win. */
export const REFERENCE_FIGHTS: ReferenceFight[] = [
  { name: 'Garland', stage: 1, enemies: ['garland'], win: { S: 100, R: 100 }, rounds: { S: 6, R: 6 } },
  { name: 'nine pirates', stage: 2, enemies: Array<string>(9).fill('pirate'), win: { S: 100, R: 100 }, rounds: { S: 2, R: 2 } },
  { name: 'Astos and three gargoyles', stage: 3, enemies: ['astos', 'gargoyle', 'gargoyle', 'gargoyle'], win: { S: 52.7, R: 62.3 }, rounds: { S: 6, R: 4 } },
  { name: 'the Vampire and three mummies', stage: 4, enemies: ['vampire', 'mummy', 'mummy', 'mummy'], win: { S: 97, R: 100 }, rounds: { S: 3, R: 2 } },
  { name: 'Lich and two earth elementals', stage: 4, enemies: ['lich', 'earth_elemental', 'earth_elemental'], win: { S: 28.3, R: 35.7 }, rounds: { S: 7, R: 6 } },
  { name: 'the Ashen Queen and a fire lizard', stage: 5, enemies: ['ashen_queen', 'fire_lizard'], win: { S: 89, R: 96.7 }, rounds: { S: 4, R: 4 } },
  { name: 'the Tusk King and two sabertooths', stage: 8, enemies: ['tusk_king', 'sabertooth', 'sabertooth'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 5 } },
  { name: 'Lord Nocturne and two bloodbones', stage: 8, enemies: ['lord_nocturne', 'bloodbones', 'bloodbones'], win: { S: 100, R: 100 }, rounds: { S: 5, R: 6 } },
];
