import { describe, it, expect, beforeAll, vi } from 'vitest';
import { FieldOrderScene } from '../../src/scenes/FieldOrderScene.js';
import type { Game } from '../../src/core/Game.js';
import { Character } from '../../src/entities/Character.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { loadRealRegistries, tapInput } from '../helpers/realData.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { installRemix } from '../helpers/remixKits.js';
import { FRONT_X, REAR_DX } from '../../src/scenes/fieldOrder/FormationPicture.js';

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
  it('Classic: the screen is the list alone, with no formation picture', () => {
    const { scene } = open();
    expect(scene.formation).toBeNull();
    expect(scene.container.children).toHaveLength(1);
  });
  it('Remix: the picture draws a front hero and a rear hero in different columns and follows a toggle and a swap', async () => {
    await installRemix();
    try {
      const { scene, tap } = open();
      const picture = scene.formation!;
      expect(scene.container.children).toContain(picture);
      expect(picture.shownRows).toEqual(['front', 'front', 'rear', 'rear']);
      expect(picture.heroX(0)).toBe(FRONT_X);
      expect(picture.heroX(2)).toBe(FRONT_X + REAR_DX);       // the rear is further from the enemies' side (the left)
      const drawnX = (): number[] => {
        const boxes = picture.getChildByLabel('formationSlots', true)!.children.filter((c) => c.label === 'hero');
        return boxes.map((c) => c.x);
      };
      expect(drawnX()).toEqual([FRONT_X, FRONT_X, FRONT_X + REAR_DX, FRONT_X + REAR_DX]);   // no battle art here: the boxes
      tap('right');                       // the warrior steps to the rear
      expect(picture.shownRows).toEqual(['rear', 'front', 'rear', 'rear']);
      expect(drawnX()[0]).toBe(FRONT_X + REAR_DX);
      tap('confirm'); tap('down'); tap('confirm');   // swap the warrior and the thief: each keeps its own row
      expect(picture.shownRows).toEqual(['front', 'rear', 'rear', 'rear']);
      expect(drawnX().slice(0, 2)).toEqual([FRONT_X, FRONT_X + REAR_DX]);
    } finally { RemixWorld.apply('classic'); }
  });
  it('Remix: the picture underline follows the cursor up and down, and through a pick', async () => {
    await installRemix();
    try {
      const { scene, tap } = open();
      const picture = scene.formation!;
      expect(picture.markedIndex).toBe(0);
      tap('down');
      expect(picture.markedIndex).toBe(1);
      tap('down');
      expect(picture.markedIndex).toBe(2);
      tap('up');
      expect(picture.markedIndex).toBe(1);
      tap('confirm');                     // the first pick: a rebuild, the underline stays
      tap('down');
      expect(picture.markedIndex).toBe(2);
      expect(picture.markedIndex).toBe(scene.cursorIndex);
      const marks = picture.getChildByLabel('marks', true)!;
      expect(marks.getLocalBounds().minY).toBeGreaterThan(92);   // the marks drawn: under hero 1 (picked) and hero 2, none under hero 0
    } finally { RemixWorld.apply('classic'); }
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
