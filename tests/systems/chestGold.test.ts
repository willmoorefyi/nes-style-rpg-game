/** Pass CS M1 (docs/CLASSIC_SITES_PLAN.md 3.1): gold chests in the field rules. */
import { describe, expect, it } from 'vitest';
import { npcOutcome, type FieldState } from '../../src/systems/fieldRules.js';
import { goldFoundText } from '../../src/systems/pickupText.js';
import type { MapNPC } from '../../src/types/index.js';

const state = (flags: string[] = []): FieldState => ({ flags: new Set(flags), items: new Set(), mode: 'walking', vehicles: [] });
const chest: MapNPC = { id: 'c', x: 1, y: 1, sprite: 'chest', dialog: [], chestGold: 120, chestFlag: 'CHEST_CS01_X' };

describe('gold chests (M1)', () => {
  it('give their gold once and set the chest flag', () => {
    const out = npcOutcome(chest, state(), []);
    expect(out.gold).toBe(120);
    expect(out.give).toBeUndefined();
    expect(out.setFlags).toEqual(['CHEST_CS01_X']);
  });

  it('say "Already opened." once the flag is set', () => {
    const out = npcOutcome(chest, state(['CHEST_CS01_X']), []);
    expect(out.gold).toBeUndefined();
    expect(out.dialog).toEqual(['Already opened.']);
  });

  it('RED: a gold chest without a flag gives nothing', () => {
    const { chestFlag: _f, ...noFlag } = chest;
    expect(npcOutcome(noFlag, state(), []).gold).toBeUndefined();
  });

  it('has its own found line', () => {
    expect(goldFoundText(120)).toBe('You found 120 G!');
  });
});
