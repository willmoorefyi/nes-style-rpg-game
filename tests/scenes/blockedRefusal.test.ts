/**
 * Playtest fix 4 (CS-L172, rule 38: "a blocking hazard says why when you walk into it"; the user: "undercroft: you
 * should get a message if you attempt to walk into the plague mist informing you why you can't"). A step into a
 * blocked cell under a map refusal (`MapData.refusals`) is refused in place and says its lines once per press, like a
 * shut gate (FieldGateRefusal); its `unlessFlag` silences it; a plain wall says nothing. The Undercroft's mist banks
 * carry one each.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { ExplorationScene } from '../../src/scenes/ExplorationScene.js';
import { DialogManager } from '../../src/systems/DialogManager.js';
import { refusalAt } from '../../src/systems/fieldRefusals.js';
import { validateRailFields } from '../../src/core/schemaValidationRails.js';
import type { Game } from '../../src/core/Game.js';
import type { MapData } from '../../src/types/index.js';
import { createMockGame, createMapData } from '../helpers/testUtils.js';
import { CONTROLS_SEEN_KEY } from '../../src/core/storageKeys.js';

const store: Record<string, string> = { [CONTROLS_SEEN_KEY]: 'true' };
vi.stubGlobal('localStorage', {
  getItem: (k: string) => store[k] ?? null, setItem: (k: string, v: string) => { store[k] = v; },
  removeItem: (k: string) => { delete store[k]; }, clear: () => {},
});

const LINES = ['The mist chokes you back.', 'Clean water might drive it off.'];
function map(): MapData {
  const collision = Array(64).fill(0);
  collision[2 * 8 + 3] = 1;                           // the mist cell north of the hero
  collision[3 * 8 + 4] = 1;                           // a plain wall east of him
  return createMapData({ id: 'refusal-test', width: 8, height: 8, collision,
    refusals: [{ rects: [[2, 1, 3, 2]], text: LINES, unlessFlag: 'FONT' }] });
}

function makeGame() {
  const base = createMockGame(map());
  const held = new Set<string>();
  const game = { ...base, input: { ...base.input, isPressed: vi.fn((a: string) => held.has(a)) }, held };
  game.currentMapId = 'refusal-test';
  game.playerPosition = { x: 3, y: 3 };
  return game;
}

function hold(game: ReturnType<typeof makeGame>, s: ExplorationScene, dir: string, frames: number): Set<string> {
  const cells = new Set<string>();
  game.held.add(dir);
  for (let i = 0; i < frames; i++) { s.update(1); cells.add(`${game.playerPosition.x},${game.playerPosition.y}`); }
  game.held.delete(dir);
  return cells;
}

const spyStart = () => vi.spyOn(DialogManager.prototype, 'start').mockImplementation(() => {});
let start: ReturnType<typeof spyStart>;
beforeEach(() => { start = spyStart(); });
afterEach(() => { vi.restoreAllMocks(); });

async function scene() {
  const game = makeGame();
  const s = new ExplorationScene(game as unknown as Game);
  await s.enter();
  return { game, s };
}

describe('refusalAt (pure)', () => {
  it('returns the lines inside a rect, null outside it or with its unlessFlag held', () => {
    expect(refusalAt(map(), { x: 3, y: 2 }, new Set())).toEqual(LINES);
    expect(refusalAt(map(), { x: 2, y: 1 }, new Set())).toEqual(LINES);
    expect(refusalAt(map(), { x: 4, y: 3 }, new Set())).toBeNull();
    expect(refusalAt(map(), { x: 3, y: 2 }, new Set(['FONT']))).toBeNull();
    expect(refusalAt(createMapData(), { x: 3, y: 2 }, new Set())).toBeNull();
  });

  it('the validator refuses a rect off the map, an empty text, a non-string flag', () => {
    const ok = { refusals: [{ rects: [[0, 0, 7, 7]], text: ['x'] }] };
    expect(() => validateRailFields(ok, 8, 8)).not.toThrow();
    expect(() => validateRailFields({ refusals: [{ rects: [[0, 0, 8, 7]], text: ['x'] }] }, 8, 8)).toThrow(/rects/);
    expect(() => validateRailFields({ refusals: [{ rects: [[0, 0, 1, 1]], text: [] }] }, 8, 8)).toThrow(/text/);
    expect(() => validateRailFields({ refusals: [{ rects: [[0, 0, 1, 1]], text: ['x'], unlessFlag: 3 }] }, 8, 8))
      .toThrow(/unlessFlag/);
  });
});

describe('walking into a blocked cell under a refusal', () => {
  it('the hero stays, faces it, and the lines show once per press', async () => {
    const { game, s } = await scene();
    expect(hold(game, s, 'up', 30)).toEqual(new Set(['3,3']));
    expect(game.playerFacing).toBe('up');
    expect(start).toHaveBeenCalledTimes(1);
    expect(start).toHaveBeenCalledWith(LINES);
    s.update(1);                                       // released: the next press says it again
    hold(game, s, 'up', 5);
    expect(start).toHaveBeenCalledTimes(2);
  });

  it('a plain wall says nothing; the unlessFlag silences the refusal', async () => {
    const { game, s } = await scene();
    expect(hold(game, s, 'right', 20)).toEqual(new Set(['3,3']));
    expect(start).not.toHaveBeenCalled();
    game.gameFlags.set('FONT');
    hold(game, s, 'up', 20);
    expect(start).not.toHaveBeenCalled();
  });
});

describe('the Undercroft: every mist bank says why', () => {
  for (const id of ['ert-undercroft-b1', 'ert-undercroft-b2']) {
    it(`${id}: each mist bank is a refusal, silenced by its font's flag, over cells that block`, () => {
      const m = parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;
      const banks = (m.mist ?? []).map((b) => b.flag);
      expect(banks.length).toBeGreaterThan(0);
      for (const r of m.refusals ?? []) {
        expect(banks).toContain(r.unlessFlag);
        for (const [x0, y0, x1, y1] of r.rects) {
          for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) expect(m.collision[y * m.width + x]).toBe(1);
        }
      }
      expect((m.refusals ?? []).length).toBe(banks.length);
    });
  }
});
