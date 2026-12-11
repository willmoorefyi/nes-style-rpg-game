/**
 * CS-2 fix (lesson L4 in play, docs/CLASSIC_SITES_PLAN.md 18): the walkthrough's state-diff check. Before every route
 * step `sites:walk` grabs the screen; when the step sets a site flag, every flag-driven prop of that flag on the map
 * (`statePairs.pairs`: a lever's prop, a plate's prop, a placed object under a patch) is cut out of the screen before
 * and after, cell by cell (the hero's two cells left out), and must have changed. A prop off the screen in either
 * frame is "unseen" (reported, not a failure); a prop that is seen and unchanged fails the walk.
 */
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parse } from 'yaml';
import { pairs, type SourceMap, type SourceObject } from '../src/sites/statePairs.js';
import { readRgbaPng, type RgbaImage } from '../tests/helpers/pngAlpha.js';
import { FLOW_EDGE_MS } from '../src/rendering/patchFlow.js';
import { until, type Page } from './sitesWalkBrowser.js';

type Cell = [number, number];
export interface StateProp { map: string; flag: string; at: Cell; cells: Cell[] }

/** Every flag-driven prop of the given site maps, by flag. */
export function stateProps(mapIds: readonly string[], root = process.cwd()): Map<string, StateProp[]> {
  const out = new Map<string, StateProp[]>();
  for (const id of mapIds) {
    const src = parse(readFileSync(join(root, 'assets-src/maps', `${id}.yaml`), 'utf-8')) as SourceMap;
    for (const p of pairs(src)) {
      if (p.role === 'lamp' || !p.off) continue;
      const o = (src.objects ?? []).find((q: SourceObject) => q.x === p.at[0] && q.y === p.at[1])
        ?? (src.objects ?? []).find((q: SourceObject) => (q.parts ?? []).some((r, j) => r.some((c, i) => c && q.x + i === p.at[0] && q.y + j === p.at[1])));
      const cells: Cell[] = o ? (o.parts ?? []).flatMap((r, j) => r.flatMap((c, i) => (c ? [[o.x + i, o.y + j] as Cell] : []))) : [p.at];
      const list = out.get(p.flag) ?? [];
      list.push({ map: id, flag: p.flag, at: p.at, cells });
      out.set(p.flag, list);
    }
  }
  return out;
}

export interface Frame { img: RgbaImage; map: string; t: number[]; cw: number; ch: number; r: number[]; hero: Cell | null }

const dir = mkdtempSync(join(tmpdir(), 'sites-walk-'));

/** The screen and the world -> canvas -> page transform of the field. */
export async function frame(page: Page): Promise<Frame> {
  const f = await page.evaluate<Omit<Frame, 'img'>>(`(() => { const g = window.__game, sc = g.scenes.currentScene;
    const t = sc.worldContainer.worldTransform, c = document.querySelector('canvas'), r = c.getBoundingClientRect();
    return { map: g.currentMapId, t: [t.a, t.d, t.tx, t.ty], cw: c.width, ch: c.height, r: [r.left, r.top, r.width, r.height],
      hero: sc.player ? [sc.player.gridX, sc.player.gridY] : null }; })()`);
  const path = join(dir, 'frame.png');
  await page.screenshot({ path });
  return { ...f, img: readRgbaPng(path) };
}

const TILE = 96;

/** A cell's pixels in a frame (the cell inset by 4 canvas px), or null when it is not wholly on the screen. */
function cellPixels(f: Frame, [x, y]: Cell): number[] | null {
  const [a, d, tx, ty] = f.t;
  const sx = f.r[2] / f.cw, sy = f.r[3] / f.ch;
  const x0 = Math.round(f.r[0] + (x * TILE * a + tx + 4) * sx), y0 = Math.round(f.r[1] + (y * TILE * d + ty + 4) * sy);
  const x1 = Math.round(f.r[0] + ((x + 1) * TILE * a + tx - 4) * sx), y1 = Math.round(f.r[1] + ((y + 1) * TILE * d + ty - 4) * sy);
  if (x0 < f.r[0] || y0 < f.r[1] || x1 > f.r[0] + f.r[2] || y1 > f.r[1] + f.r[3] || x1 > f.img.width || y1 > f.img.height) return null;
  const out: number[] = [];
  for (let yy = y0; yy < y1; yy++) for (let xx = x0; xx < x1; xx++) {
    const i = (yy * f.img.width + xx) * 4;
    out.push(f.img.data[i], f.img.data[i + 1], f.img.data[i + 2]);
  }
  return out;
}

const heroCells = (f: Frame): Set<string> => new Set(f.hero ? [`${f.hero[0]},${f.hero[1]}`, `${f.hero[0]},${f.hero[1] - 1}`] : []);

/** Whether a prop's drawn cells changed between two frames: true, false, or null when it could not be compared. */
export function propChanged(before: Frame, after: Frame, p: StateProp): boolean | null {
  if (before.map !== p.map || after.map !== p.map) return null;
  const skip = new Set([...heroCells(before), ...heroCells(after)]);
  let seen = 0;
  for (const c of p.cells) {
    if (skip.has(`${c[0]},${c[1]}`)) continue;
    const a = cellPixels(before, c), b = cellPixels(after, c);
    if (!a || !b || a.length !== b.length) continue;
    seen++;
    if (differs(a, b)) return true;
  }
  return seen ? false : null;
}

/** Whether two cuts of a cell differ (over 1 % of its px by more than 24 in r + g + b). */
function differs(a: number[], b: number[]): boolean {
  let diff = 0;
  for (let i = 0; i < a.length; i += 3) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 24) diff++;
  return diff / (a.length / 3) > 0.01;
}

/** CS-5: a display prop drawn on the floor the hero stands on (a marked crack is lit under his feet) is checked once
 *  he is off it, against its cell as last seen uncovered before the flag was set. */
interface Pending { flag: string; map: string; cells: { c: Cell; ref: number[] }[] }

/**
 * The walk's tally: before each route step, a frame; after it, each prop of every flag the step set compared. The flags
 * are the game's own (CS-2 fix2, L26: the walk used to diff only the solver route's flags, so a display flag such as a
 * moon stone lit by its step, which no route carries, was never looked at). A display flag (a sequence's `stepFlags`)
 * must show: at least one of its props seen and changed on the screen, else the walk fails.
 */
export class StateDiff {
  private readonly props: Map<string, StateProp[]>;
  private held: Set<string>;
  changed = 0;
  readonly unseen: string[] = [];
  readonly same: string[] = [];
  /** The display flags checked step by step (the moon stones), and how many lit as stepped. */
  stepsLit = 0;

  /** CS-L146: the longest `flow` reveal of each flag's patches (ms), waited for before the after-frame is taken. */
  private readonly flowMs = new Map<string, number>();

  constructor(mapIds: readonly string[], start: readonly string[], private readonly display: ReadonlySet<string> = new Set()) {
    this.props = stateProps(mapIds);
    this.held = new Set(start);
    for (const id of mapIds) {
      const src = parse(readFileSync(join(process.cwd(), 'assets-src/maps', `${id}.yaml`), 'utf-8')) as
        { patches?: { flag: string; flow?: { ms: number } }[] };
      for (const q of src.patches ?? []) if (q.flow) this.flowMs.set(q.flag, Math.max(this.flowMs.get(q.flag) ?? 0, q.flow.ms));
    }
  }

  private pending: Pending[] = [];
  private readonly clear = new Map<string, number[]>();   // CS-5: a display prop's cell, as last seen uncovered

  private note(f: Frame): void {
    const hero = heroCells(f);
    for (const [flag, ps] of this.props) {
      if (!this.display.has(flag) || this.held.has(flag)) continue;
      for (const p of ps) for (const c of p.cells) {
        const px = p.map === f.map && !hero.has(`${c[0]},${c[1]}`) ? cellPixels(f, c) : null;
        if (px) this.clear.set(`${p.map}:${c[0]},${c[1]}`, px);
      }
    }
  }

  private settle(after: Frame, shown: string[]): void {
    const hero = heroCells(after);
    this.pending = this.pending.filter((q) => {
      if (q.map !== after.map) { this.unseen.push(`${q.flag} (left ${q.map} before it was seen)`); return false; }
      const now = q.cells.map(({ c, ref }) => ({ ref, px: hero.has(`${c[0]},${c[1]}`) ? null : cellPixels(after, c) }));
      if (now.every((n) => !n.px)) return true;               // still under the hero, or off the screen: wait
      if (now.some((n) => n.px && n.px.length === n.ref.length && differs(n.ref, n.px))) { this.stepsLit++; shown.push(q.flag); }
      else this.same.push(`${q.flag}: no prop of the step lit on the screen`);
      return false;
    });
  }

  /** Display flags still waiting for the hero to step off their props (reported at the end as failures). */
  get waiting(): string[] { return this.pending.map((q) => `${q.flag}: never seen once the hero stepped off it`); }

  async play(page: Page, flagsAfter: readonly string[], step: () => Promise<void>): Promise<string[]> {
    const before = await frame(page);
    this.note(before);
    await step();
    await until(page, () => false, 400);                        // the patch overlays follow the flags each frame
    const game = await page.evaluate<string[]>('Object.keys(window.__game.gameFlags.getAll())');
    const now = new Set([...flagsAfter, ...game]);
    const sets = [...now].filter((f) => !this.held.has(f) && this.props.has(f));
    this.held = now;
    if (!sets.length && !this.pending.length) return [];
    const flow = Math.max(0, ...sets.map((f) => this.flowMs.get(f) ?? 0));
    if (flow) await until(page, () => false, flow + FLOW_EDGE_MS);   // the water still running down its channel
    const shown: string[] = [];
    const after = await frame(page);
    this.settle(after, shown);
    for (const f of sets) {
      let lit = 0;
      for (const p of this.props.get(f)!) {
        const c = propChanged(before, after, p);
        const tag = `${f} ${p.map} (${p.at[0]},${p.at[1]})`;
        if (c === true) { this.changed++; lit++; } else if (c === null) this.unseen.push(tag); else this.same.push(tag);
      }
      if (this.display.has(f)) {
        const hero = heroCells(after);
        const under = this.props.get(f)!.filter((p) => p.map === after.map && p.cells.every((c) => hero.has(`${c[0]},${c[1]}`)));
        const refs = under.flatMap((p) => p.cells.flatMap((c) => {
          const ref = this.clear.get(`${p.map}:${c[0]},${c[1]}`);
          return ref ? [{ c, ref }] : [];
        }));
        const gone = this.props.get(f)!.every((p) => p.map !== after.map);   // CS-L181: a floor that gave way and dropped the party
        if (lit) { this.stepsLit++; shown.push(f); } else if (refs.length) this.pending.push({ flag: f, map: after.map, cells: refs });
        else if (gone) this.unseen.push(`${f} (left ${before.map} as it was set)`);
        else this.same.push(`${f}: no prop of the step lit on the screen`);
      }
    }
    for (const f of [...this.held]) if (!game.includes(f) && this.display.has(f)) this.held.delete(f);   // a reset
    return shown;
  }
}
