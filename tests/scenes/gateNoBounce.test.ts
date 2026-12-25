/**
 * PT3-R1 (docs/PLAYTEST_PT3_PLAN.md R1, Rev 2.1 "no-bounce API"): a shut gate refuses the step in place. The hero turns
 * to face it, never moves (no step in and back), the gate's message shows exactly once per press, and passing an open
 * gate still sets its flags. Every gate behaves so: a locked door (mystic_key) and the bridge's flag gate alike.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { ExplorationScene } from '../../src/scenes/ExplorationScene.js';
import { DialogManager } from '../../src/systems/DialogManager.js';
import { gateRefusal } from '../../src/systems/fieldRules.js';
import type { Game } from '../../src/core/Game.js';
import type { KeyItemGate, MapData } from '../../src/types/index.js';
import { createMockGame, createMapData } from '../helpers/testUtils.js';
import { CONTROLS_SEEN_KEY } from '../../src/core/storageKeys.js';

const store: Record<string, string> = { [CONTROLS_SEEN_KEY]: 'true' };
vi.stubGlobal('localStorage', {
  getItem: (k: string) => store[k] ?? null, setItem: (k: string, v: string) => { store[k] = v; },
  removeItem: (k: string) => { delete store[k]; }, clear: () => {},
});

const door: KeyItemGate = { x: 3, y: 2, requiredItem: 'mystic_key', permanent: false, message: 'Locked.' };
const bridge: KeyItemGate = { x: 3, y: 4, requiredFlag: 'BRIDGE_BUILT', permanent: true, flag: 'CROSSED',
  message: 'The bridge is out.' };
const map = (): MapData => createMapData({ id: 'gate-test', width: 8, height: 8, keyItemGates: [door, bridge] });

function makeGame(m: MapData = map()) {
  const base = createMockGame(m);
  const held = new Set<string>();
  const game = { ...base, input: { ...base.input, isPressed: vi.fn((a: string) => held.has(a)) }, held };
  game.currentMapId = 'gate-test';
  game.playerPosition = { x: 3, y: 3 };
  return game;
}

const spyStart = () => vi.spyOn(DialogManager.prototype, 'start').mockImplementation(() => {});
let start: ReturnType<typeof spyStart>;
beforeEach(() => { start = spyStart(); });
afterEach(() => { vi.restoreAllMocks(); });

async function scene(m?: MapData) {
  const game = makeGame(m);
  const s = new ExplorationScene(game as unknown as Game);
  await s.enter();
  return { game, s };
}

/** Hold `dir` for `frames` updates, recording the hero's cell after each. */
function hold(game: ReturnType<typeof makeGame>, s: ExplorationScene, dir: string, frames: number) {
  const cells: string[] = [];
  game.held.add(dir);
  for (let i = 0; i < frames; i++) { s.update(1); cells.push(`${game.playerPosition.x},${game.playerPosition.y}`); }
  game.held.delete(dir);
  return cells;
}

describe('gateRefusal (the one rule path)', () => {
  const state = (items: string[] = [], flags: string[] = []) => ({ flags: new Set(flags), items: new Set(items),
    mode: 'walking' as const, vehicles: [] });

  it('returns the shut gate of the step, null when it is open, not a step, or flying', () => {
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 3, y: 2 }, 'walking', state())).toBe(door);
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 3, y: 2 }, 'walking', state(['mystic_key']))).toBeNull();
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 3, y: 4 }, 'walking', state())).toBe(bridge);
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 3, y: 4 }, 'walking', state([], ['BRIDGE_BUILT']))).toBeNull();
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 2, y: 3 }, 'walking', state())).toBeNull();
    expect(gateRefusal(map(), { x: 1, y: 2 }, { x: 3, y: 2 }, 'walking', state())).toBeNull();   // not a 4-step
    expect(gateRefusal(map(), { x: 3, y: 3 }, { x: 3, y: 2 }, 'airship', { ...state(), mode: 'airship' })).toBeNull();
  });
});

describe('a shut gate refuses the step in place', () => {
  it('a locked door: the hero never leaves the cell, faces it, and the message shows once', async () => {
    const { game, s } = await scene();
    const cells = hold(game, s, 'up', 30);
    expect(new Set(cells)).toEqual(new Set(['3,3']));
    expect(game.playerFacing).toBe('up');
    expect(start).toHaveBeenCalledTimes(1);
    expect(start).toHaveBeenCalledWith(['Locked.']);
    expect(game.gameFlags.has('CROSSED')).toBe(false);
  });

  it('the bridge gate too; a second press shows the message again', async () => {
    const { game, s } = await scene();
    expect(new Set(hold(game, s, 'down', 20))).toEqual(new Set(['3,3']));
    s.update(1);                                                     // released
    hold(game, s, 'down', 5);
    expect(start).toHaveBeenCalledTimes(2);
    expect(start).toHaveBeenLastCalledWith(['The bridge is out.']);
    expect(game.gameFlags.has('CROSSED')).toBe(false);
  });

  it('an open gate lets the hero through and sets its flag', async () => {
    const { game, s } = await scene();
    game.gameFlags.set('BRIDGE_BUILT');
    const cells = hold(game, s, 'down', 40);
    expect(cells).toContain('3,4');
    expect(game.gameFlags.has('CROSSED')).toBe(true);
    expect(start).not.toHaveBeenCalled();
  });

  it('CS-7: a gate whose message resolves empty refuses in place and says nothing (a lever on its own cell)', async () => {
    const quiet: KeyItemGate = { x: 4, y: 3, requiredFlag: 'CS22_CAPSTONE', permanent: false,
      message: [{ condition: 'CS22_CAPSTONE', text: ['The capstone lies aside.'] }] };   // empty while shut
    const { game, s } = await scene(createMapData({ id: 'gate-test', width: 8, height: 8, keyItemGates: [door, bridge, quiet] }));
    expect(new Set(hold(game, s, 'right', 20))).toEqual(new Set(['3,3']));
    expect(game.playerFacing).toBe('right');
    expect(start).not.toHaveBeenCalled();
  });

  it('with the key, the locked door opens', async () => {
    const { game, s } = await scene();
    game.inventory.add('mystic_key', 1);
    expect(hold(game, s, 'up', 40)).toContain('3,2');
    expect(start).not.toHaveBeenCalled();
  });
});
