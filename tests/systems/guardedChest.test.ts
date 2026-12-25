/**
 * pass CG-2: guarded chests (the original's monster-in-a-box). A chest with `guard` starts a fight when opened (run
 * allowed: the synthesized encounter is not a boss); the victory sets `<chestFlag>_GUARD` (BattleTrigger's boss-flag
 * path) and the loot is granted at once; an escape or a defeat leaves the chest closed; the guard never re-fights
 * once its flag is set. The verifier's npcOutcome ignores the guard (battles are assumed winnable).
 */
import { describe, expect, it } from 'vitest';
import type { MapNPC, ScriptedEncounter } from '../../src/types/index.js';
import { guardFlagOf, npcOutcome } from '../../src/systems/fieldRules.js';
import { npcHost } from '../helpers/npcActions.js';

const chest = (guard?: string[]): MapNPC => ({
  id: 'chest_box', x: 2, y: 2, sprite: 'chest', dialog: ['You found a Ribbon!'],
  chestItem: 'ribbon', chestFlag: 'CHEST_TEST_BOX', ...(guard ? { guard } : {}),
});
const FLAG = guardFlagOf('CHEST_TEST_BOX');

function host(guard: string[] | null = ['ghost', 'ghost']) {
  const h = npcHost([chest(guard ?? undefined)]);
  return { ...h, npc: h.entity('chest_box') };
}

const battleEnd = (victory: boolean, escaped = false) =>
  ({ victory, escaped, xpReward: 0, goldReward: 0 });

describe('guarded chests (monster-in-a-box)', () => {
  it('guardFlagOf suffixes the chest flag', () => {
    expect(FLAG).toBe('CHEST_TEST_BOX_GUARD');
  });

  it('opening a guarded chest starts the fight and grants nothing', () => {
    const h = host();
    expect(h.actions.talk(h.npc)).toBe(true);
    const started = (h.startEncounter.mock.calls[0]?.[0] ?? null) as ScriptedEncounter | null;
    expect(started).toMatchObject({ enemyIds: ['ghost', 'ghost'], flag: FLAG, isBoss: false });
    expect(started!.message).toBeTruthy();
    expect(h.game.inventory.has('ribbon')).toBe(false);
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(false);
  });

  it('victory opens the chest at once: the loot, the chest flag, the found line', () => {
    const h = host();
    h.actions.talk(h.npc);
    // the real flow: BattleTrigger's onBattleEnd (the exploration scene's battleEnd handler, registered
    // earlier) sets the encounter's flag, then the guard listener runs on the same battleEnd
    h.game.gameFlags.set(FLAG);
    h.game.events.emit('battleEnd', battleEnd(true));
    expect(h.game.inventory.has('ribbon')).toBe(true);
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(true);
    expect(h.lines[h.lines.length - 1]).toEqual(['You found a Ribbon!']);
    // the one-shot listener is gone: another battle's end grants nothing more
    h.game.events.emit('battleEnd', battleEnd(true));
    expect(h.game.inventory.getQuantity('ribbon')).toBe(1);
  });

  it('clear() stops the wait: a later battle end opens nothing, even with the guard flag set (pass TD W6)', () => {
    const h = host();
    h.actions.talk(h.npc);
    h.actions.clear();   // the field was reset before the fight ended (a load, a debug scenario)
    h.game.gameFlags.set(FLAG);
    h.game.events.emit('battleEnd', battleEnd(true));
    expect(h.game.inventory.has('ribbon')).toBe(false);
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(false);
  });

  it('an escape leaves the chest closed and the fight re-arms', () => {
    const h = host();
    h.actions.talk(h.npc);
    h.game.events.emit('battleEnd', battleEnd(false, true));
    expect(h.game.inventory.has('ribbon')).toBe(false);
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(false);
    h.actions.talk(h.npc);
    expect(h.startEncounter.mock.calls).toHaveLength(2);   // talking again starts the fight again
  });

  it('with the guard flag set the chest opens without a fight', () => {
    const h = host();
    h.game.gameFlags.set(FLAG);
    h.actions.talk(h.npc);
    expect(h.startEncounter).not.toHaveBeenCalled();
    expect(h.game.inventory.has('ribbon')).toBe(true);
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(true);
  });

  it('a full bag after the victory leaves the loot for later, with no re-fight (E1)', () => {
    const h = host();
    h.game.inventory.add('ribbon', 99);                    // the bag holds no more ribbons
    h.actions.talk(h.npc);
    h.game.gameFlags.set(FLAG);
    h.game.events.emit('battleEnd', battleEnd(true));
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(false);
    expect(h.lines[h.lines.length - 1].join(' ')).toContain('leave');   // the leftBehind line
    h.game.inventory.remove('ribbon', 1);                  // make room
    h.actions.talk(h.npc);
    expect(h.startEncounter).toHaveBeenCalledTimes(1);     // the guard flag holds: no second fight
    expect(h.game.gameFlags.has('CHEST_TEST_BOX')).toBe(true);
  });

  it('an unguarded chest still opens on the first talk', () => {
    const h = host(null);
    h.actions.talk(h.npc);
    expect(h.startEncounter).not.toHaveBeenCalled();
    expect(h.game.inventory.has('ribbon')).toBe(true);
  });

  it('npcOutcome ignores the guard (the verifier: battles are winnable)', () => {
    const out = npcOutcome(chest(['ghost']), { flags: new Set(), items: new Set(), mode: 'walking', vehicles: [] }, []);
    expect(out.give).toBe('ribbon');
    expect(out.setFlags).toEqual(['CHEST_TEST_BOX']);
  });
});
