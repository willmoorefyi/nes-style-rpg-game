/**
 * The user's ruling R5 of 2026-12-24 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 15): the mirrored half of a battle field. A
 * Back Attack is drawn mirrored and a Surrounded fight has enemies on both sides, so some actors stand in a mirrored
 * group: a child of the actors layer flipped about the screen's middle. Inside it every actor keeps the coordinates of
 * a normal battle (its lunge, its travel, its row step run toward the enemies as ever) and is drawn facing the other
 * way. What is drawn for such an actor on another layer either goes to that layer's own mirrored group (`layerFor`: a
 * slash, a projectile, the run's dust) or is placed by the actor's box on screen (`screenRect`: a number, a cursor,
 * anything with text). A battle with no mirrored actor never makes a group and reads exactly what it read before.
 */
import { Container } from 'pixi.js';
import { GAME_WIDTH } from '../../core/LayoutConstants.js';
import { heroBounds, heroRect, type HeroBox } from './heroBody.js';

const SUFFIX = '.mirror';

/** `layer`'s mirrored group (made on first use, as its last child). */
export function mirrorOf(layer: Container): Container {
  const label = `${layer.label}${SUFFIX}`;
  const found = layer.children.find((c) => c.label === label);
  if (found) return found;
  const group = new Container();
  group.label = label;
  group.scale.x = -1;
  group.x = GAME_WIDTH;
  return layer.addChild(group);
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
