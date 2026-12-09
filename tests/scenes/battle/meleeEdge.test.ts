/** Pass MSR (docs/MONSTER_REGEN_PLAN.md L21): a monster sprite's melee edge is its home art's right edge (FW-A homeX). */
import { describe, it, expect, vi } from 'vitest';
import { Container, Texture, TextureSource } from 'pixi.js';
import { AiEnemyView, type MonsterArtSource } from '../../../src/scenes/battle/AiEnemyView.js';
import { meleeEdgeOf, setMeleeEdge } from '../../../src/scenes/battle/meleeEdge.js';
import { measureReach } from '../../../src/scenes/battle/actionHelpers.js';
import { BOSS_FRAMES, type MonsterFrame } from '../../../src/scenes/battle/enemyChoreography.js';
import type { MonsterFrames } from '../../../src/rendering/BattleArt.js';
import type { EnemyData } from '../../../src/types/index.js';

const frames = (homeX?: [number, number]): MonsterFrames => {
  const textures = Object.fromEntries(BOSS_FRAMES.map((n) => [n,
    new Texture({ source: new TextureSource({ width: 100, height: 80 }) })])) as Record<MonsterFrame, Texture>;
  return { textures, idle: textures.idle, attack: textures.attack, cast: textures.cast, hurt: textures.hurt, scale: 2,
    artScale: 2, cell: [100, 80], footRow: 76, floating: false, hasCast: false, hasRaise: false, lungePx: 24, anim: true,
    ...(homeX ? { homeX } : {}) };
};
const enemy = { id: 'goblin', name: 'Goblin', size: 'small' } as unknown as EnemyData;
const view = (f: MonsterFrames): Container => {
  const art: MonsterArtSource = { getMonsterFrames: () => f };
  return new AiEnemyView([enemy], art).build()[0];
};

describe('melee edge (pass MSR)', () => {
  it('AiEnemyView registers (homeX right + 1) / cell width; no homeX, no edge', () => {
    expect(meleeEdgeOf(view(frames([3, 67])))).toBeCloseTo(68 / 100);
    expect(meleeEdgeOf(view(frames()))).toBeUndefined();
  });

  it('measureReach runs to the edge, not the cell', () => {
    const target = new Container();
    const box = { x: 100, y: 0, width: 200, height: 160 };
    vi.spyOn(target, 'getBounds').mockReturnValue(box as ReturnType<Container['getBounds']>);
    const actor = new Container();
    actor.x = 800;
    vi.spyOn(actor, 'getBounds').mockReturnValue({ x: 800, y: 0, width: 160, height: 160 } as ReturnType<Container['getBounds']>);
    const cell = measureReach(actor, target).dx;
    setMeleeEdge(target, 0.5);
    expect(measureReach(actor, target).dx - cell).toBe(100);
  });

  it('a fraction outside (0, 1] is refused with an error and the cell edge kept', () => {
    const err = vi.spyOn(console, 'error').mockImplementation(() => {});
    const c = new Container();
    setMeleeEdge(c, 1.5);
    expect(meleeEdgeOf(c)).toBeUndefined();
    expect(err).toHaveBeenCalled();
    err.mockRestore();
  });
});
