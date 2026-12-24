/**
 * Where an enemy's target label goes on a mirrored or two-sided field (ruling R5's follow-up, 2026-12-24). The label
 * sits above its enemy, beside the arrow. On a field with enemies packed on a side, that row can be the feet of the
 * enemy above it; the label then goes under its enemy's box instead. The other enemies are measured by their drawing
 * (the opaque pixels of the frame shown), not by their cell, so a neighbour's empty margin moves nothing; where the
 * pixels cannot be read (unit tests) the cell stands in.
 */
import { Sprite, type Container } from 'pixi.js';
import type { HeroBox } from './heroBody.js';
import { opaqueBox } from './fx/texturePixels.js';

/** Px a label keeps from another enemy's drawing. */
export const LABEL_CLEAR = 4;

const hits = (a: HeroBox, b: HeroBox, m: number): boolean =>
  a.x - m < b.x + b.width && b.x < a.x + a.width + m && a.y - m < b.y + b.height && b.y < a.y + a.height + m;

/** The first of `spots` that comes within `margin` px of none of `others`; the first when every one does. */
export function clearSpot(spots: readonly HeroBox[], others: readonly HeroBox[], margin = LABEL_CLEAR): HeroBox {
  return spots.find((s) => !others.some((o) => hits(s, o, margin))) ?? spots[0];
}

/** The box of `sprite`'s drawing in `space` (a mirrored actor's included: the corners are mapped, then ordered). */
export function artRect(sprite: Container, space: Container): HeroBox {
  const art = sprite instanceof Sprite ? opaqueBox(sprite.texture) : null;
  if (!art || !(sprite instanceof Sprite)) {
    const b = sprite.getBounds();
    return ordered(space.toLocal({ x: b.x, y: b.y }), space.toLocal({ x: b.x + b.width, y: b.y + b.height }));
  }
  const ox = sprite.anchor.x * sprite.texture.width, oy = sprite.anchor.y * sprite.texture.height;
  return ordered(space.toLocal(sprite.toGlobal({ x: art.x - ox, y: art.y - oy })),
    space.toLocal(sprite.toGlobal({ x: art.x + art.width - ox, y: art.y + art.height - oy })));
}

function ordered(a: { x: number; y: number }, b: { x: number; y: number }): HeroBox {
  return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), width: Math.abs(b.x - a.x), height: Math.abs(b.y - a.y) };
}
