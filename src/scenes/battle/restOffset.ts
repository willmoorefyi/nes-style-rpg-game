/**
 * How far an attack motion holds a battle sprite from its resting place right now (the sprite's parent space). The
 * enemy view records it while an enemy lunges or travels to its target and back; what is placed on a combatant's body
 * for longer than the motion lasts (a spell effect, fx/ActionFx.ts) reads it and draws at the resting place. The Remix
 * battle starts the next action while an enemy still runs home, so an effect measured on the sprite itself burned
 * where the enemy was on that frame, beside the hero it had just hit. A sprite that is not in an attack motion (idle,
 * hurt, dying, a hero) has no entry: it is measured where it stands, as before.
 */
import type { Container } from 'pixi.js';

export interface RestOffset { dx: number; dy: number }

const offsets = new WeakMap<Container, RestOffset>();

/** Record `sprite`'s displacement from rest (null or zero: it is at rest). */
export function setRestOffset(sprite: Container, offset: RestOffset | null): void {
  if (offset && (offset.dx || offset.dy)) offsets.set(sprite, offset); else offsets.delete(sprite);
}

/** The displacement in `space`'s local units (the parent's transform, a mirrored group's flip included); zero at rest. */
export function restOffsetIn(sprite: Container, space: Container): RestOffset {
  const o = offsets.get(sprite);
  if (!o) return { dx: 0, dy: 0 };
  const parent = sprite.parent;
  const at = (x: number, y: number): { x: number; y: number } => space.toLocal(parent ? parent.toGlobal({ x, y }) : { x, y });
  const a = at(0, 0), b = at(o.dx, o.dy);
  return { dx: b.x - a.x, dy: b.y - a.y };
}
