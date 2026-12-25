/**
 * An `idleAnim` sheet (the Western Keep's bats, 2026-12-03: in the original a bat flaps even when it isn't moving) cycles its
 * walk frames while standing, wandering or not; a sheet without it shows its stand frame while standing.
 */
import { describe, it, expect } from 'vitest';
import { Texture } from 'pixi.js';
import { NPC, type NPCData } from '../../src/entities/NPC.js';

const frames = [0, 1, 2, 3].map((row) => [0, 1, 2, 3, 4, 5, 6].map((col) => ({ row, col }) as unknown as Texture));
const data: NPCData = { id: 'bat', x: 3, y: 3, sprite: 'bat', dialog: ['Eek!'] };
const art = { frames, frameHeight: 96, walkSequence: [0, 1, 2, 3, 4, 5, 6], walkPhases: 3 };
const seen = (npc: NPC, frames: number) => {
  const cols = new Set<number>();
  for (let i = 0; i < frames; i++) {
    npc.update(1, () => false);
    cols.add((npc.sprite.texture as unknown as { col: number }).col);
  }
  return cols;
};

describe('NPC idle animation', () => {
  it('an idleAnim sheet keeps flapping while it stands (not wandering)', () => {
    const bat = new NPC(data, Texture.WHITE, { ...art, idleAnim: true });
    expect(seen(bat, 120).size).toBeGreaterThan(1);
  });

  it('an idleAnim sheet keeps flapping between wander steps too', () => {
    const bat = new NPC({ ...data, wander: true }, Texture.WHITE, { ...art, idleAnim: true }, () => 0.5);
    expect(seen(bat, 60).size).toBeGreaterThan(1);
  });

  it('a sheet without idleAnim stands still on its stand frame', () => {
    const villager = new NPC(data, Texture.WHITE, art);
    const before = villager.sprite.texture;
    expect(seen(villager, 120).size).toBe(1);
    expect(villager.sprite.texture).toBe(before);
  });
});
