/**
 * CS-2 fix2 (item 9, lesson L28): the water effect of a site map (`MapData.water`, written by the map compiler from the
 * water cells and the loaded water texture's own colours), drawn in the world container over the baked water and
 * under every character. Each water cell has a ripple node and a glint node; every bitmap (the 48 ripple frames of
 * each row parity, the 48 glint frames) is a GraphicsContext built once per colours and scale and shared, so a frame
 * only swaps contexts and allocates nothing. 15-bit colours (the compiler snaps them), whole art px, binary alpha.
 */
import { Graphics, GraphicsContext, type Container } from 'pixi.js';
import type { MapWater } from '../../../types/index.js';
import { AMBIENT_CELL_PX } from '../../../types/ambient.js';
import { everWetCells, glintOffset, glintRuns, rippleRuns, waterFrame, wetCells, WATER_FRAMES } from './waterMotion.js';

const cache = new Map<string, GraphicsContext[]>();

function frames(key: string, draw: (ctx: GraphicsContext, f: number) => void): GraphicsContext[] {
  const hit = cache.get(key);
  if (hit) return hit;
  const out = Array.from({ length: WATER_FRAMES }, (_, f) => {
    const ctx = new GraphicsContext();
    draw(ctx, f);
    return ctx;
  });
  cache.set(key, out);
  return out;
}

export class WaterShimmer {
  private readonly ripples: Graphics[] = [];
  private readonly glints: Graphics[] = [];
  private readonly rippleArt: GraphicsContext[][];
  private readonly glintArt: GraphicsContext[];
  private readonly parity: number[] = [];
  private readonly offset: number[] = [];
  private readonly keys: string[] = [];
  private shown = -1;
  /** CS-3: the patch flags last applied (the shimmer follows the water level). */
  private signature = '';

  constructor(readonly water: MapWater, tilePx: number) {
    const px = tilePx / AMBIENT_CELL_PX;
    this.rippleArt = [0, 1].map((v) => frames(`r|${v}|${water.ripple}|${px}`, (ctx, f) => {
      for (const [x, y, len] of rippleRuns(v, f)) ctx.rect(x * px, y * px, len * px, px).fill(water.ripple);
    }));
    this.glintArt = frames(`g|${water.glint}|${px}`, (ctx, f) => {
      for (const [x, y, w] of glintRuns(f)) ctx.rect(x * px, y * px, w * px, px).fill(water.glint);
    });
    for (const [x, y] of everWetCells(water)) {
      const r = new Graphics(this.rippleArt[y & 1][0]), g = new Graphics(this.glintArt[0]);
      for (const n of [r, g]) {
        n.position.set(x * tilePx, y * tilePx);
        n.zIndex = 0;
      }
      this.ripples.push(r);
      this.glints.push(g);
      this.parity.push(y & 1);
      this.offset.push(glintOffset(x, y));
      this.keys.push(`${x},${y}`);
    }
    this.follow(() => false);
  }

  /** CS-3 (M6): show the ripples only on the cells wet with `has` flags (a drained basin stops shimmering). */
  follow(has: (flag: string) => boolean): void {
    const sig = (this.water.patches ?? []).map((p) => (has(p.flag) ? '1' : '0')).join('');
    if (sig === this.signature && this.signature !== '') return;
    this.signature = sig || '-';
    const wet = wetCells(this.water, has);
    this.keys.forEach((k, i) => { this.ripples[i].visible = this.glints[i].visible = wet.has(k); });
  }

  /** The cells shimmering now (tests and probes). */
  get wetCount(): number {
    return this.ripples.filter((r) => r.visible).length;
  }

  /** Every node, to add to the world container. */
  get nodes(): Container[] {
    return [...this.ripples, ...this.glints];
  }

  get cells(): number {
    return this.ripples.length;
  }

  draw(ms: number): void {
    const f = waterFrame(ms);
    if (f === this.shown) return;
    this.shown = f;
    for (let i = 0; i < this.ripples.length; i++) {
      this.ripples[i].context = this.rippleArt[this.parity[i]][f];
      this.glints[i].context = this.glintArt[(f + this.offset[i]) % WATER_FRAMES];
    }
  }

  destroy(): void {
    for (const n of [...this.ripples, ...this.glints]) n.destroy();   // the shared contexts stay cached
  }
}
