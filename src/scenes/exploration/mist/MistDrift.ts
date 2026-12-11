/**
 * CS-3 (site 10): the rot mist's drift (`MapData.mist`, mistMotion.ts), drawn in the world container over the baked
 * mist and under every character while its bank's flag is unset (a font running clears it). Every bitmap is a
 * GraphicsContext built once per colours, row parity and scale and shared, so a frame swaps contexts and allocates
 * nothing. 15-bit colours (the validator checks them), whole art px, binary alpha.
 */
import { Graphics, GraphicsContext, type Container } from 'pixi.js';
import type { MapMist } from '../../../types/index.js';
import type { MapPatch } from '../../../types/quest.js';
import { FLOW_EDGE_MS, flagCellDelay, flowDelays } from '../../../rendering/patchFlow.js';
import { AMBIENT_CELL_PX } from '../../../types/ambient.js';
import { waterCells } from '../water/waterMotion.js';
import { mistFrame, mistPixels, MIST_FRAMES } from './mistMotion.js';

const cache = new Map<string, GraphicsContext[]>();
const clock = (): number => (typeof performance !== 'undefined' ? performance.now() : Date.now());

function frames(colors: readonly [number, number], v: number, px: number): GraphicsContext[] {
  const key = `${colors[0]}|${colors[1]}|${v}|${px}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const out = Array.from({ length: MIST_FRAMES }, (_, f) => {
    const ctx = new GraphicsContext();
    for (const [x, y, c] of mistPixels(v, f)) ctx.rect(x * px, y * px, px, px).fill(colors[c]);
    return ctx;
  });
  cache.set(key, out);
  return out;
}

export class MistDrift {
  private readonly banks: { flag: string; nodes: Graphics[]; parity: number[]; art: GraphicsContext[][];
    /** CS-L146: each node's delay in its bank patch's flow (undefined: it clears at once), and the flag's flip. */
    delay: (number | undefined)[]; set?: boolean; since: number }[] = [];
  private shown = -1;

  /** `patches`: the map's patches; a mist cell in a `flow` patch of its flag parts when the flow reaches it. */
  constructor(mist: readonly MapMist[], tilePx: number, patches: readonly MapPatch[] = []) {
    const px = tilePx / AMBIENT_CELL_PX;
    const delays = flowDelays(patches);
    for (const m of mist) {
      const art = [0, 1].map((v) => frames(m.colors, v, px));
      const nodes: Graphics[] = [];
      const parity: number[] = [];
      const delay: (number | undefined)[] = [];
      for (const [x, y] of waterCells(m.rows)) {
        const g = new Graphics(art[y & 1][0]);
        g.position.set(x * tilePx, y * tilePx);
        g.zIndex = 0;
        nodes.push(g);
        parity.push(y & 1);
        delay.push(flagCellDelay(patches, delays, m.flag, x, y));
      }
      this.banks.push({ flag: m.flag, nodes, parity, art, delay, since: -Infinity });
    }
  }

  get nodes(): Container[] {
    return this.banks.flatMap((b) => b.nodes);
  }

  /** The cells drifting now (tests and probes). */
  get visibleCount(): number {
    return this.banks.reduce((n, b) => n + b.nodes.filter((g) => g.visible).length, 0);
  }

  /** A bank drifts while its flag is unset; once it is set (not at the map's load), each cell in a flow patch drifts
   *  on until the flow's front is half over it (CS-L146). `now`: ms (performance.now by default). */
  follow(has: (flag: string) => boolean, now: number = clock()): void {
    for (const b of this.banks) {
      const set = has(b.flag);
      if (b.set !== undefined && set && !b.set) b.since = now;
      b.set = set;
      b.nodes.forEach((g, i) => {
        const d = b.delay[i];
        g.visible = !set || (d !== undefined && now - b.since < d + FLOW_EDGE_MS / 2);
      });
    }
  }

  draw(ms: number): void {
    const f = mistFrame(ms);
    if (f === this.shown) return;
    this.shown = f;
    for (const b of this.banks) b.nodes.forEach((g, i) => { g.context = b.art[b.parity[i]][f]; });
  }

  destroy(): void {
    for (const b of this.banks) for (const g of b.nodes) g.destroy();
  }
}
