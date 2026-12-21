import { describe, it, expect } from 'vitest';
import { enemyId, isEnemyId, isPartyId, partyId } from '../../src/battle/battleIds.js';

describe('battle ids', () => {
  it('builds the ids the battle has always used', () => {
    expect(partyId(0)).toBe('party_0');
    expect(partyId(3)).toBe('party_3');
    expect(enemyId(0)).toBe('enemy_0');
    expect(enemyId(8)).toBe('enemy_8');
  });

  it('recognises each side by its prefix', () => {
    expect(isPartyId(partyId(2))).toBe(true);
    expect(isPartyId(enemyId(2))).toBe(false);
    expect(isEnemyId(enemyId(2))).toBe(true);
    expect(isEnemyId(partyId(2))).toBe(false);
    expect(isEnemyId('')).toBe(false);
  });
});
