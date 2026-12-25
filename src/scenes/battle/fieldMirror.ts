/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15, 16): the mirrored half of a battle field. A
 * Back Attack is drawn mirrored and a Surrounded fight has enemies on both sides, so some actors stand in a mirrored
 * group: a child of the actors layer flipped about the screen's middle. Inside it every actor keeps the coordinates of
 * a normal battle (its lunge, its travel, its row step run toward the enemies as ever) and is drawn facing the other
 * way. What is drawn for such an actor on another layer either goes to that layer's own mirrored group (`layerFor`: a
 * slash, a projectile, the run's dust) or is placed by the actor's box on screen (`screenRect`: a number, a cursor,
 * anything with text). A battle with no mirrored actor never makes a group and reads exactly what it read before.
 *
 * Two containers cannot interleave, so actors that overlap whatever they face (a Surrounded fight's party, in one
 * line) are not put in the group: each is turned in place (`turnInPlace`), in a mirrored wrapper of its own that holds
 * the actor's place among the layer's children. Everything above reads such a wrapper as it reads the group.
 */
import { Container } from 'pixi.js';
import { GAME_WIDTH } from '../../core/LayoutConstants.js';
import { heroBounds, heroRect, type HeroBox } from './heroBody.js';

const SUFFIX = '.mirror';
const TURN = `.turn${SUFFIX}`;

function mirrored(label: string): Container {
  const group = new Container();
  group.label = label;
  group.scale.x = -1;
  group.x = GAME_WIDTH;
  return group;
}

/** `layer`'s mirrored group (made on first use, as its last child). */
export function mirrorOf(layer: Container): Container {
  const label = `${layer.label}${SUFFIX}`;
  const found = layer.children.find((c) => c.label === label);
  if (found) return found;
  return layer.addChild(mirrored(label));
}

/** `sprite` stands in a mirrored group. */
export function isMirrored(sprite: Container | null | undefined): boolean {
  return !!sprite?.parent?.label?.endsWith(SUFFIX);
}

/** Where to draw, in `sprite`'s own coordinates, something of `layer`: the layer, or its mirrored group. */
export function layerFor(sprite: Container | null | undefined, layer: Container): Container {
  return isMirrored(sprite) ? mirrorOf(layer) : layer;
}

/** A box of `sprite`'s space as it is on screen. */
export function onScreen(sprite: Container | null | undefined, box: HeroBox): HeroBox {
  return isMirrored(sprite) ? { ...box, x: GAME_WIDTH - box.x - box.width } : box;
}

/** `heroRect` on screen: where a number, a cursor or an outline of `sprite` goes on an unmirrored layer. */
export function screenRect(sprite: Container): HeroBox {
  return onScreen(sprite, heroRect(sprite));
}

/** `heroBounds` (global) in `viewer`'s space: what a mirrored actor measures its reach to. */
export function boundsFor(viewer: Container | null | undefined, sprite: Container): HeroBox {
  return onScreen(viewer, heroBounds(sprite));
}

/** Put `sprite` in `layer` or its mirrored group, keeping its coordinates (it turns about the screen's middle). */
export function setMirrored(sprite: Container, layer: Container, mirrored: boolean): void {
  const want = mirrored ? mirrorOf(layer) : layer;
  if (sprite.parent !== want) want.addChild(sprite);
}

/**
 * Turn `sprite` (a child of `layer`, or of its own wrapper in `layer`) about the screen's middle without moving it in
 * the layer's draw order: mirrored, it stands in a wrapper of its own at the index it held; turned back, it and what
 * was drawn with it in the wrapper (a weapon, its fist) take the wrapper's index, in their order, and the wrapper goes.
 */
export function turnInPlace(sprite: Container, layer: Container, mirror: boolean): void {
  const held = sprite.parent;
  if (!held || isMirrored(sprite) === mirror) return;
  if (mirror) {
    if (held !== layer) return;
    const at = layer.getChildIndex(sprite);
    const wrap = mirrored(`${layer.label}${TURN}`);
    wrap.addChild(sprite);
    layer.addChildAt(wrap, at);
  } else if (held.parent === layer && held.label.endsWith(TURN)) {
    const at = layer.getChildIndex(held);
    [...held.children].forEach((c, k) => layer.addChildAt(c, at + k));
    layer.removeChild(held);
    held.destroy();
  } else {
    layer.addChild(sprite);   // from the layer's group: no place of its own to keep
  }
}
