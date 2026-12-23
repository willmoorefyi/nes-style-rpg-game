import { describe, it, expect, beforeAll, vi } from 'vitest';
import { FieldOrderScene } from '../../src/scenes/FieldOrderScene.js';
import type { Game } from '../../src/core/Game.js';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { loadRealRegistries, tapInput } from '../helpers/realData.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { installRemix } from '../helpers/remixKits.js';

beforeAll(loadRealRegistries);

function open() {
  const party = new PartyManager();
  for (const [name, cls] of [['A', 'warrior'], ['B', 'thief'], ['C', 'white_mage'], ['D', 'black_mage']]) {
    party.add(new Character({ name, classData: ClassRegistry.getClass(cls)! }));
  }
  const input = tapInput();
  const scene = new FieldOrderScene({ party, input, scenes: { pop: vi.fn() } } as unknown as Game);
  scene.enter();
  const tap = (a: Parameters<typeof input.tap>[0]): void => input.tap(a, () => scene.update(1));
  return { scene, tap, party };
}

describe('E10: the Order cursor stays where the player picked', () => {
  it('stays on the first pick, then on the second pick after the swap', () => {
    const { scene, tap, party } = open();
    tap('down');
    tap('down');
    tap('confirm'); // pick C
    expect(scene.cursorIndex).toBe(2);
    tap('down');
    tap('confirm'); // swap with D
    expect(party.all.map((c) => c.name)).toEqual(['A', 'B', 'D', 'C']);
    expect(scene.cursorIndex).toBe(3);
  });

  it('cancelling the second pick puts the cursor back on the first', () => {
    const { scene, tap } = open();
    tap('down');
    tap('down');
    tap('confirm');
    tap('up');
    tap('cancel');
    expect(scene.cursorIndex).toBe(2);
  });
});

describe('step B4: battle rows on the Order screen', () => {
  it('Classic: left and right do nothing, and no hero has a row', () => {
    const { tap, party } = open();
    tap('right');
    tap('left');
    expect(party.all.map((c) => c.row)).toEqual([undefined, undefined, undefined, undefined]);
  });
  it('Remix: left or right moves the hero under the cursor to the other row and keeps the cursor', async () => {
    await installRemix();
    try {
      const { scene, tap, party } = open();
      tap('right');                       // the warrior: front by its class, now the rear
      tap('down'); tap('down');
      tap('left');                        // the white mage: rear by its class, now the front
      expect(party.all.map((c) => c.row)).toEqual(['rear', undefined, 'front', undefined]);
      expect(scene.cursorIndex).toBe(2);
      tap('left');
      expect(party.all[2].row).toBe('rear');
    } finally { RemixWorld.apply('classic'); }
  });
});
