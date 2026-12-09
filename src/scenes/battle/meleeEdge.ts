import type { Container } from 'pixi.js';

/**
 * Pass MSR (docs/MONSTER_REGEN_PLAN.md L21): where a monster sprite's home art ends on its right, as a fraction of the
 * sprite's width. A redrawn sheet's cell is as wide as its widest key (the wind-up, the swing), so the idle art can sit
 * far inside it; a hero's melee advance runs to this edge (`measureReach`), not to the cell's. Set by `AiEnemyView`
 * from the atlas's FW-A `homeX`; a sprite without it keeps the cell edge.
 */
const edges = new WeakMap<Container, number>();

export function setMeleeEdge(sprite: Container, fraction: number): void {
  if (fraction > 0 && fraction <= 1) edges.set(sprite, fraction);
  else console.error(`meleeEdge: fraction ${fraction} outside (0, 1], the cell edge is kept`);
}

export function meleeEdgeOf(sprite: Container): number | undefined {
  return edges.get(sprite);
}
