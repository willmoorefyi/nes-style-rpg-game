/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): the mirrored group of a layer, and the
 * cursor's order on a two-sided field.
 */
import { describe, expect, it, vi } from 'vitest';
import { Container, Graphics } from 'pixi.js';
import { GAME_WIDTH } from '../../../src/core/LayoutConstants.js';
import { measureReach } from '../../../src/scenes/battle/actionHelpers.js';
import { REACH_OVERLAP } from '../../../src/scenes/battle/attackChoreography.js';
import { BattleEffects } from '../../../src/scenes/battle/BattleEffects.js';
import { BattleLayers } from '../../../src/scenes/battle/BattleLayers.js';
import { boundsFor, isMirrored, layerFor, mirrorOf, onScreen, screenRect, setMirrored, turnInPlace } from '../../../src/scenes/battle/fieldMirror.js';
import { acrossIndex, bySide, type TargetSides } from '../../../src/scenes/battle/targetSides.js';

const boxAt = (x: number, y: number, w: number, h: number): Graphics => {
  const g = new Graphics();
  g.rect(0, 0, w, h).fill(0xffffff);
  g.position.set(x, y);
  return g;
};
const layer = (label = 'actors'): Container => { const c = new Container(); c.label = label; return c; };

describe('the mirrored group', () => {
  it('is made once, flipped about the middle of the screen, as the layer\'s child', () => {
    const actors = layer();
    const group = mirrorOf(actors);
    expect(mirrorOf(actors)).toBe(group);
    expect([group.parent, group.scale.x, group.x, group.label]).toEqual([actors, -1, GAME_WIDTH, 'actors.mirror']);
  });
  it('a sprite put in it keeps its coordinates and is on screen at the mirrored place', () => {
    const actors = layer();
    const s = boxAt(100, 300, 160, 200);
    actors.addChild(s);
    expect([isMirrored(s), screenRect(s).x]).toEqual([false, 100]);
    setMirrored(s, actors, true);
    expect([s.x, isMirrored(s), s.parent]).toEqual([100, true, mirrorOf(actors)]);
    expect(screenRect(s)).toMatchObject({ x: GAME_WIDTH - 260, y: 300, width: 160, height: 200 });
    const b = s.getBounds();
    expect([b.x, b.width]).toEqual([GAME_WIDTH - 260, 160]);
    setMirrored(s, actors, false);
    expect([isMirrored(s), s.parent, s.x]).toEqual([false, actors, 100]);
  });
  it('a sprite turned in place keeps its place on screen and in the layer\'s draw order, both ways', () => {
    const actors = layer(), fx = layer('fx.flash');
    const [a, b, c] = [boxAt(880, 100, 160, 160), boxAt(880, 180, 160, 160), boxAt(880, 260, 160, 160)];
    actors.addChild(a, b, c);
    const group = mirrorOf(actors);
    turnInPlace(b, actors, true);
    const wrap = b.parent!;
    expect(actors.children).toEqual([a, wrap, c, group]);
    expect([wrap.label, wrap.scale.x, wrap.x, isMirrored(b), b.x]).toEqual(['actors.turn.mirror', -1, GAME_WIDTH, true, 880]);
    expect(screenRect(b).x).toBe(GAME_WIDTH - 880 - 160);
    expect(layerFor(b, fx)).toBe(mirrorOf(fx));          // its effects go to the layer's one group
    expect(mirrorOf(actors)).toBe(group);                // a wrapper is never taken for the group
    turnInPlace(b, actors, true);                        // already turned: nothing moves
    expect(actors.children).toEqual([a, wrap, c, group]);
    const weapon = boxAt(880, 180, 40, 40), fist = boxAt(880, 180, 8, 8);
    wrap.addChildAt(weapon, 0);                          // what is drawn with it joined it in the wrapper
    wrap.addChild(fist);
    turnInPlace(b, actors, false);
    expect(actors.children).toEqual([a, weapon, b, fist, c, group]);
    expect([isMirrored(b), b.x, wrap.parent]).toEqual([false, 880, null]);
  });
  it('an unmirrored sprite reads exactly what it read before; a layer with no mirrored actor gets no group', () => {
    const actors = layer(), fx = layer('fx.flash');
    const s = boxAt(100, 300, 160, 200);
    actors.addChild(s);
    const box = { x: 5, y: 6, width: 7, height: 8 };
    expect(onScreen(s, box)).toBe(box);
    expect(layerFor(s, fx)).toBe(fx);
    expect(fx.children).toHaveLength(0);
    expect(boundsFor(s, s)).toMatchObject({ x: 100, width: 160 });
    setMirrored(s, actors, true);
    expect(layerFor(s, fx)).toBe(mirrorOf(fx));
  });
  it('a mirrored hero measures its reach to a mirrored enemy as in a normal battle', () => {
    const plain = layer(), flipped = layer();
    const reach = (actors: Container, mirrored: boolean) => {
      const hero = boxAt(1380, 400, 160, 160), enemy = boxAt(600, 380, 256, 256);
      actors.addChild(hero, enemy);
      for (const s of [hero, enemy]) setMirrored(s, actors, mirrored);
      return measureReach(hero, enemy);
    };
    const normal = reach(plain, false);
    expect(normal.dx).toBe(1380 - (600 + 256) + REACH_OVERLAP);
    expect(reach(flipped, true)).toEqual(normal);
  });
  it('a number over a mirrored actor is placed on screen, unflipped; its flash goes to the mirrored flash layer', () => {
    const root = new Container();
    const layers = BattleLayers.of(root);
    const effects = new BattleEffects(root, () => []);
    const plain = boxAt(100, 300, 160, 200), flipped = boxAt(100, 300, 160, 200);
    layers.actors.addChild(plain);
    setMirrored(flipped, layers.actors, true);
    effects.addFloating('12', 'hit', plain);
    effects.addFloating('12', 'hit', flipped);
    const [a, b] = effects.floatingTexts.map((f) => f.text);
    expect([a.parent, b.parent]).toEqual([layers.fx.numbers, layers.fx.numbers]);
    expect(b.x - a.x).toBe(GAME_WIDTH - 260 - 100);
    expect(b.y).toBe(a.y);
    effects.elementFlash(plain, 'fire');
    effects.elementFlash(flipped, 'fire');
    expect(effects.spellFlashes.map((f) => f.overlay.parent)).toEqual([layers.fx.flash, mirrorOf(layers.fx.flash)]);
    expect(effects.spellFlashes[1].overlay.x).toBe(100);
  });
});

describe('the cursor on a two-sided field', () => {
  const targets = [0, 1, 2, 3, 4].map((i) => ({ id: `enemy_${i}`, spriteIndex: i }));
  const sides: TargetSides = (i) => (i === 1 || i === 3 ? 'right' : 'left');
  const y = (i: number) => [100, 120, 300, 320, 500][i];
  it('runs down the left side, then the right; with one side the order is the enemies\'', () => {
    expect(bySide(targets, sides).map((t) => t.spriteIndex)).toEqual([0, 2, 4, 1, 3]);
    expect(bySide(targets, null)).toBe(targets);
  });
  it('left and right cross to the nearest in height; a press toward the side it is on moves nothing', () => {
    const order = bySide(targets, sides);   // 0, 2, 4 | 1, 3
    const at = (i: number) => order.findIndex((t) => t.spriteIndex === i);
    expect(order[acrossIndex(order, at(0), 'right', sides, y)].spriteIndex).toBe(1);
    expect(order[acrossIndex(order, at(4), 'right', sides, y)].spriteIndex).toBe(3);
    expect(order[acrossIndex(order, at(3), 'left', sides, y)].spriteIndex).toBe(2);
    expect(acrossIndex(order, at(0), 'left', sides, y)).toBe(at(0));
    const leftOnly = order.filter((t) => sides(t.spriteIndex) === 'left');
    expect(acrossIndex(leftOnly, 1, 'right', sides, y)).toBe(1);
  });
  it('the y of a target is asked only of the targets given', () => {
    const seen = vi.fn(y);
    acrossIndex(bySide(targets, sides), 0, 'right', sides, seen);
    expect(seen.mock.calls.every(([i]) => i >= 0 && i < 5)).toBe(true);
  });
});
