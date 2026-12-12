/**
 * Looping field effects (LM-INT; types/ambient.ts): a map's `ambient` entries drawn in the world container over the
 * map art and the characters. `smoke`: the volcano's steam billows (smoke/smokeStyles.ts `VOLCANO_SMOKE`, the user's
 * pick of the SMOKE experiment), drawn in art px (48 per cell) scaled to the field tile, so they keep the field art's
 * pixel size; their motion is the pure `smokeState` (smoke/smokeMotion.ts, no PixiJS).
 * `flame` (AR-P2): a lit prop's light, flame/FlameLight.ts (the flicker of its flame pixels and a dithered glow; the
 * pure motion is flame/flameMotion.ts). CS-2 fix2 (L28): a site map's `water`, water/WaterShimmer.ts (drifting ripple
 * lines and glints over every water cell; the pure motion is water/waterMotion.ts). CS-L180: a site map's `gusts`,
 * wind/WindStreaks.ts (streaks and spray racing downwind while each gust blows; wind/windMotion.ts).
 */
import type { Container } from 'pixi.js';
import type { MapData } from '../../types/index.js';
import { AMBIENT_CELL_PX, type AmbientEffect } from '../../types/ambient.js';
import { aboveZIndex } from '../../rendering/BakedMapRenderer.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { VOLCANO_SMOKE, type SmokeStyle } from './smoke/smokeStyles.js';
import { SmokeColumn } from './smoke/SmokeColumn.js';
import { FlameLight } from './flame/FlameLight.js';
import { FLAME_LOOP_MS } from './flame/flameMotion.js';
import { WaterShimmer } from './water/WaterShimmer.js';
import { LAVA_FRAMES, LAVA_FRAME_MS, LAVA_MOTION } from './lava/lavaMotion.js';
import { MistDrift } from './mist/MistDrift.js';
import { MIST_FRAMES, MIST_FRAME_MS } from './mist/mistMotion.js';
import { WATER_FRAMES, WATER_FRAME_MS } from './water/waterMotion.js';
import { WindStreaks } from './wind/WindStreaks.js';
import { WIND_FRAMES, WIND_FRAME_MS } from './wind/windMotion.js';

const MS_PER_FRAME = 1000 / 60;

export class FieldAmbient {
  private columns: SmokeColumn[] = [];
  /** Each smoke column's cell (PT3-R1: FieldRooms hides the effects outside the hero's room). */
  private cells: { x: number; y: number }[] = [];
  private lights: FlameLight[] = [];
  private water: WaterShimmer | null = null;
  private lavaFx: WaterShimmer | null = null;   // T0 (CS-L207): the lava's veins and bubbles
  private mist: MistDrift | null = null;   // CS-3: the rot mist's drift
  private wind: WindStreaks | null = null;   // CS-L180: the gusts in motion
  private ms = 0;
  /** The cells PT3-R1's rooms hide (null: none), and the live flags a `requiredFlag` light reads (CS-1 fix). */
  private hidden: ((x: number, y: number) => boolean) | null = null;
  private hasFlag: (flag: string) => boolean = () => false;

  constructor(private readonly style: SmokeStyle = VOLCANO_SMOKE) {}

  /** Build the effects of `map` in `world` (call after the world container was emptied for the map). */
  setMap(map: MapData, world: Container, tilePx: number = TILE_SIZE): void {
    this.clear();
    const px = tilePx / AMBIENT_CELL_PX;
    if (map.water) {
      this.water = new WaterShimmer(map.water, tilePx);
      this.water.follow(this.hasFlag);
      for (const n of this.water.nodes) world.addChild(n);
    }
    if (map.lava) {
      this.lavaFx = new WaterShimmer(map.lava, tilePx, LAVA_MOTION);
      this.lavaFx.follow(this.hasFlag);
      for (const n of this.lavaFx.nodes) world.addChild(n);
    }
    if (map.mist?.length) {
      this.mist = new MistDrift(map.mist, tilePx, map.patches);   // CS-L146: it parts with its bank's flow
      this.mist.follow(this.hasFlag);
      for (const n of this.mist.nodes) world.addChild(n);
    }
    if (map.gusts?.length) {
      this.wind = new WindStreaks(map.gusts, tilePx, aboveZIndex(map) + 1);
      this.wind.follow(this.hasFlag);
      for (const n of this.wind.nodes) world.addChild(n);
    }
    for (const e of map.ambient ?? []) {
      if (e.kind === 'flame') {
        const light = new FlameLight(e, tilePx);
        for (const n of light.nodes) world.addChild(n);
        this.lights.push(light);
        continue;
      }
      if (e.kind !== 'smoke') {
        console.error(`FieldAmbient: unknown ambient kind ${String((e as AmbientEffect).kind)}`);
        continue;
      }
      const column = new SmokeColumn(this.style, px);
      column.root.position.set(e.x * tilePx + (e.ox ?? 24) * px, e.y * tilePx + (e.oy ?? 24) * px);
      column.root.zIndex = aboveZIndex(map) + 1;
      world.addChild(column.root);
      this.columns.push(column);
      this.cells.push({ x: e.x, y: e.y });
    }
    this.setHidden(null);
    this.draw();
  }

  /** CS-1 fix: the live flags, for the lights that burn only while their `requiredFlag` is set. */
  setFlagSource(hasFlag: (flag: string) => boolean): void {
    this.hasFlag = hasFlag;
  }

  /** `dt` in frames (the game ticker's deltaTime). */
  update(dt: number): void {
    if (!this.columns.length && !this.lights.length && !this.water && !this.lavaFx && !this.mist && !this.wind) return;
    if (this.lights.some((l) => l.effect.requiredFlag)) this.setHidden(this.hidden);   // a beacon lit this frame
    this.water?.follow(this.hasFlag);                                                   // CS-3: a basin drained
    this.lavaFx?.follow(this.hasFlag);                                                  // T0: a sluice turned
    this.mist?.follow(this.hasFlag);                                                    // CS-3: a font cleared a bank
    this.wind?.follow(this.hasFlag);                                                    // CS-L180: a louvre shut
    // a multiple of every loop (the smoke's, the flame's and the water's)
    this.ms = (this.ms + dt * MS_PER_FRAME) % (this.style.periodMs * FLAME_LOOP_MS * WATER_FRAMES * WATER_FRAME_MS * MIST_FRAMES * MIST_FRAME_MS * WIND_FRAMES * WIND_FRAME_MS * LAVA_FRAMES * LAVA_FRAME_MS);
    this.draw();
  }

  get count(): number {
    return this.columns.length + this.lights.length;
  }

  /** The water effect (null on a map without water; for tests and probes). */
  get shimmer(): WaterShimmer | null {
    return this.water;
  }

  /** T0: the lava effect (null on a map without lava; for tests and probes). */
  get lava(): WaterShimmer | null {
    return this.lavaFx;
  }

  /** The rot mist's drift (null on a map without mist; for tests and probes). */
  get drift(): MistDrift | null {
    return this.mist;
  }

  /** The gusts' wind (null on a map without gusts; for tests and probes). */
  get gusts(): WindStreaks | null {
    return this.wind;
  }

  /** The prop lights (read-only; for tests and probes). */
  get flames(): readonly FlameLight[] {
    return this.lights;
  }

  /** The smoke sources (read-only; for tests and probes). */
  get sources(): readonly SmokeColumn[] {
    return this.columns;
  }

  /** PT3-R1 (FieldRooms): hide the effects on the cells `hidden` names (a room's outside, or its inside from outside);
   *  null shows them all. */
  setHidden(hidden: ((x: number, y: number) => boolean) | null): void {
    this.hidden = hidden;
    this.columns.forEach((c, i) => { c.root.visible = !hidden?.(this.cells[i].x, this.cells[i].y); });
    for (const l of this.lights) {
      const lit = !l.effect.requiredFlag || this.hasFlag(l.effect.requiredFlag);
      const show = lit && !hidden?.(l.effect.x, l.effect.y);
      for (const n of l.nodes) n.visible = show;
    }
  }

  clear(): void {
    for (const c of this.columns) c.destroy();
    for (const l of this.lights) l.destroy();
    this.water?.destroy();
    this.water = null;
    this.lavaFx?.destroy();
    this.lavaFx = null;
    this.mist?.destroy();
    this.mist = null;
    this.wind?.destroy();
    this.wind = null;
    this.columns = [];
    this.cells = [];
    this.lights = [];
  }

  private draw(): void {
    for (const c of this.columns) c.draw(this.ms);
    for (const l of this.lights) l.draw(this.ms);
    this.water?.draw(this.ms);
    this.lavaFx?.draw(this.ms);
    this.mist?.draw(this.ms);
    this.wind?.draw(this.ms);
  }
}
