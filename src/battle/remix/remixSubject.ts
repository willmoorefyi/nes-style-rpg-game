/** A combatant as the classic status tick sees it (StatusTick.ts): a hero or an enemy of a Remix battle, or null for an unknown id. */
import type { Character } from '../../entities/Character.js';
import { setEnemyHp } from '../enemyHp.js';
import type { TickSubject } from '../StatusTick.js';
import type { EnemyInstance } from '../types.js';

export function tickSubject(partyById: ReadonlyMap<string, Character>, enemies: readonly EnemyInstance[], id: string, isEnemy: boolean): TickSubject | null {
  if (isEnemy) {
    const e = enemies.find((x) => x.id === id);
    return e ? { name: e.displayName, maxHp: e.data.stats.hp, tracker: e.status, fallText: 'defeated!', poisonCap: e.data.poisonCap,
      getHp: () => e.currentHp, setHp: (hp) => setEnemyHp(e, hp) } : null;
  }
  const c = partyById.get(id);
  return c ? { name: c.name, maxHp: c.maxHp, tracker: c.statusTracker, fallText: 'fell!', isParty: true,
    getHp: () => c.currentHp, setHp: (hp) => { c.currentHp = hp; } } : null;
}
