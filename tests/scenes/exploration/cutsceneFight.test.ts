/**
 * Classic playtest fix (CS-L340, rule 48): an NPC cutscene's `fight` starts its encounter as soon as the cutscene
 * ends, with no second talk (the Western Keep's false king takes the crown and is unmasked as Astos). Without `fight`,
 * or with the encounter no longer due, nothing starts; the compiled keep wires the false king to Astos's fight.
 */
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { Game } from '../../../src/core/Game.js';
import type { MapData, MapNPC } from '../../../src/types/index.js';
import { FieldNpcActions } from '../../../src/scenes/exploration/FieldNpcActions.js';
import { npcHost } from '../../helpers/npcActions.js';

const KING: MapNPC = { id: 'king', x: 2, y: 2, sprite: 'king', dialog: ['My crown!'], hideIf: 'GIVEN',
  cutscene: { id: 'taken', onceFlag: 'GIVEN', fight: 'astos' } };
const ASTOS: MapNPC = { id: 'astos', x: 2, y: 2, sprite: 'king', dialog: ['Kneel.'], showIf: 'GIVEN', hideIf: 'BEATEN' };

function setup(king: MapNPC, flags: string[] = []) {
  const h = npcHost([king, ASTOS]);
  h.map.scriptedEncounters = [{ x: 2, y: 2, npc: 'astos', enemyIds: ['astos'], flag: 'BEATEN', isBoss: true,
    requiredFlags: ['GIVEN'] }];
  for (const f of flags) h.game.gameFlags.set(f);
  const played: string[] = [];
  const startEncounter = vi.fn();
  const actions = new FieldNpcActions({
    game: h.game as unknown as Game, dialog: h.dialog as never, map: () => h.map,
    playCutscene: async (id: string) => { played.push(id); h.game.gameFlags.set('GIVEN'); },   // the script sets onceFlag
    startEncounter,
  });
  return { ...h, actions, played, startEncounter };
}

const settle = (): Promise<void> => new Promise((r) => setTimeout(r, 0));

describe('CS-L340: a cutscene ending in its fight', () => {
  it('talk, dialog closes, the cutscene plays, then the fight starts at once', async () => {
    const s = setup(KING);
    expect(s.actions.talk(s.entity('king'))).toBe(true);
    expect(s.actions.runPending()).toBe(true);
    await settle();
    expect(s.played).toEqual(['taken']);
    expect(s.startEncounter).toHaveBeenCalledTimes(1);
    expect(s.startEncounter.mock.calls[0][0]).toMatchObject({ npc: 'astos', flag: 'BEATEN' });
  });

  it('RED: without `fight` the cutscene plays and no battle starts (the old two-talk flow)', async () => {
    const s = setup({ ...KING, cutscene: { id: 'taken', onceFlag: 'GIVEN' } });
    s.actions.talk(s.entity('king'));
    s.actions.runPending();
    await settle();
    expect(s.played).toEqual(['taken']);
    expect(s.startEncounter).not.toHaveBeenCalled();
  });

  it('a fight already won does not start again', async () => {
    const s = setup(KING, ['BEATEN']);
    s.actions.talk(s.entity('king'));
    s.actions.runPending();
    await settle();
    expect(s.startEncounter).not.toHaveBeenCalled();
  });

  it('the compiled Western Keep: the false king\'s cutscene fights Astos, the boss encounter of his cell', () => {
    const map = parse(readFileSync('assets/maps/ai/western-keep-2f.yaml', 'utf-8')) as MapData;
    const king = map.npcs.find((n) => n.id === 'false_king')!;
    expect(king.cutscene).toMatchObject({ id: 'elf_o_crown_taken', onceFlag: 'ELF_O_CROWN_GIVEN', fight: 'astos' });
    const enc = (map.scriptedEncounters ?? []).find((e) => e.npc === king.cutscene!.fight)!;
    expect([enc.x, enc.y, enc.flag, enc.isBoss]).toEqual([king.x, king.y, 'ASTOS_DEFEATED', true]);
    expect(enc.requiredFlags).toContain('ELF_O_CROWN_GIVEN');
  });
});
