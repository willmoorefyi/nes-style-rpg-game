/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): a debug scenario may open its Remix battle
 * in a formation; the Back Attack and Surrounded scenarios exist and name theirs.
 */
import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { DebugScenarioLoader, formationOf, type DebugScenario } from '../../src/systems/DebugScenarioLoader.js';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { EventBus } from '../../src/core/EventBus.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import type { Game } from '../../src/core/Game.js';
import { MAX_LAYOUT } from '../../src/rendering/EnemyLayoutAi.js';

const scenarios = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as DebugScenario[];
const byId = (id: string): DebugScenario | undefined => scenarios.find((s) => s.id === id);

function fakeGame() {
  return {
    party: { all: [] as unknown[], add: vi.fn(() => true), setGold: vi.fn(), distributeXp: vi.fn(), addGold: vi.fn() },
    inventory: { clear: vi.fn(), add: vi.fn() },
    scenes: { switchTo: vi.fn().mockResolvedValue(undefined), pop: vi.fn().mockResolvedValue(undefined), push: vi.fn() },
    events: new EventBus(), gameFlags: new GameFlags(), resetState: vi.fn(), battleRetry: null, currentMapId: '', playerPosition: { x: 0, y: 0 },
  };
}

describe('a debug scenario\'s formation', () => {
  afterEach(() => { vi.restoreAllMocks(); });

  it('the Back Attack and Surrounded scenarios are Remix battles in their formation, with the rows scenario\'s party', () => {
    const rows = byId('remix_rows_battle');
    expect(byId('remix_back_attack')).toMatchObject({ gameMode: 'remix', formation: 'back', enemies: rows?.enemies, party: rows?.party });
    expect(byId('remix_surrounded')).toMatchObject({ gameMode: 'remix', formation: 'surrounded', party: rows?.party });
    expect(byId('remix_surrounded_nine')).toMatchObject({ gameMode: 'remix', formation: 'surrounded' });
    expect(byId('remix_surrounded_nine')?.enemies).toHaveLength(MAX_LAYOUT);
    expect(rows?.formation).toBeUndefined();
    // the follow-up's pair: one party (a chakram, a harpoon, FIR2, a hero with statuses), no enemy that casts
    const [back, around] = [byId('remix_back_moves'), byId('remix_surrounded_moves')];
    expect(back).toMatchObject({ gameMode: 'remix', formation: 'back', party: around?.party });
    expect(around).toMatchObject({ gameMode: 'remix', formation: 'surrounded' });
    expect(back?.party.map((m) => m.equipment[0])).toEqual(['steel_chakram', 'fishing_harpoon', 'staff', 'small_knife']);
    expect(back?.party[3].spells.map((sp) => sp.id)).toContain('fir2');
    expect(back?.party[2].status).toEqual(['poison', 'blind', 'silence']);
    expect([...(back?.enemies ?? []), ...(around?.enemies ?? [])]).not.toContain('ogre_mage');
  });
  it('the FIR2 pair: one caster with FIR2 against five enemies, in a normal formation and Surrounded', () => {
    const [five, around] = [byId('remix_fir2_five'), byId('remix_fir2_surrounded')];
    expect(five).toMatchObject({ gameMode: 'remix', enemies: ['ogre', 'ogre', 'ogre', 'wolf', 'wolf'], party: around?.party });
    expect(five?.formation).toBeUndefined();
    expect(around).toMatchObject({ gameMode: 'remix', formation: 'surrounded', enemies: five?.enemies });
    expect(five?.party).toHaveLength(1);
    expect(five?.party[0].spells.map((sp) => sp.id)).toEqual(['fir2']);
  });
  it('a known formation is kept; an unknown one is logged and dropped', () => {
    expect(formationOf({ id: 'a', formation: 'back' })).toBe('back');
    expect(formationOf({ id: 'a' })).toBeUndefined();
    const error = vi.spyOn(console, 'error').mockImplementation(() => {});
    expect(formationOf({ id: 'a', formation: 'sideways' as never })).toBeUndefined();
    expect(error).toHaveBeenCalledWith('debug scenario a: unknown formation sideways');
  });
  it('the loader hands the formation to the battle trigger, and nothing when the scenario names none', async () => {
    const trigger = vi.spyOn(BattleTrigger.prototype, 'triggerBattle').mockResolvedValue(undefined);
    const base: DebugScenario = { id: 'b', name: 'b', party: [], items: {}, gold: 0, enemies: ['goblin'] };
    await new DebugScenarioLoader(fakeGame() as unknown as Game).run({ ...base, formation: 'surrounded' });
    await new DebugScenarioLoader(fakeGame() as unknown as Game).run(base);
    expect(trigger.mock.calls.map((c) => c[5])).toEqual([{ formation: 'surrounded' }, {}]);
  });
});
