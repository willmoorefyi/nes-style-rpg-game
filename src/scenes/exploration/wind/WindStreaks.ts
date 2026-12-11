/**
 * Playtest fix 4 (cs-r4-mech, CS-L180): the Stormspire's wind (M5 gusts) drawn in motion, windMotion.ts. One node per
 * gust cell in the world container, over the characters (the wind blows past the party), shown while its gust blows
 * (`gustBlows` on the live flags: a wheel that shuts a louvre stills its gust at once). Every bitmap is a
 * GraphicsContext built once per direction, variant, frame and scale and shared, so a frame swaps contexts and
 * allocates nothing. 15-bit colours, whole art px, binary alpha.
 */
import { Graphics, GraphicsContext, type Container } from 'pixi.js';
import type { GustDir, MapGust } from '../../../types/sites.js';
import { AMBIENT_CELL_PX } from '../../../types/ambient.js';
import { windCells, windFrame, windPixels, WIND_COLORS, WIND_FRAMES } from './windMotion.js';

const cache = new Map<string, GraphicsContext[]>();

function frames(dir: GustDir, v: number, px: number): GraphicsContext[] {
  const key = `${dir}|${v}|${px}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const out = Array.from({ length: WIND_FRAMES }, (_, f) => {
    const ctx = new GraphicsContext();
    for (const [x, y, c] of windPixels(dir, v, f)) ctx.rect(x * px, y * px, px, px).fill(WIND_COLORS[c]);
    return ctx;
  });
  cache.set(key, out);
  return out;
}

export class WindStreaks {
  private readonly cells: { node: Graphics; gust: MapGust; art: GraphicsContext[] }[] = [];
  private shown = -1;

  /** `z`: the nodes' zIndex (over the characters: the map's above layer + 1). */
  constructor(gusts: readonly MapGust[], tilePx: number, z: number) {
    const px = tilePx / AMBIENT_CELL_PX;
    for (const c of windCells(gusts)) {
      const gust = gusts[c.gust];
      const art = frames(gust.dir, c.v, px);
      const node = new Graphics(art[0]);
      node.position.set(c.x * tilePx, c.y * tilePx);
      node.zIndex = z;
      this.cells.push({ node, gust, art });
    }
  }

  get nodes(): Container[] {
    return this.cells.map((c) => c.node);
  }

  /** The cells blowing now (tests and probes). */
  get visibleCount(): number {
    return this.cells.filter((c) => c.node.visible).length;
  }

  /** A gust shows while it blows: its `requiredFlag` held (if any) and its `calmFlag` not. */
  follow(has: (flag: string) => boolean): void {
    for (const c of this.cells) {
      const g = c.gust;
      c.node.visible = (!g.requiredFlag || has(g.requiredFlag)) && !(g.calmFlag && has(g.calmFlag));
    }
  }

  draw(ms: number): void {
    const f = windFrame(ms);
    if (f === this.shown) return;
    this.shown = f;
    for (const c of this.cells) c.node.context = c.art[f];
  }

  destroy(): void {
    for (const c of this.cells) c.node.destroy();
  }
}
