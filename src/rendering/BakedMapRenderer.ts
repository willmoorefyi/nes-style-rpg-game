import { Container, Rectangle, Sprite, Texture } from 'pixi.js';
import type { BakedMapArt, MapData } from '../types/index.js';
import type { Camera } from './Camera.js';
import type { MapRenderer } from './MapRenderer.js';
import type { RoomTextures } from '../scenes/exploration/FieldRooms.js';
import { TILE_SIZE } from '../core/LayoutConstants.js';
import { assetChunkSource, chunkRect, streams, type ChunkRect, type ChunkSource } from './chunkStreaming.js';
import { StreamedChunks } from './StreamedChunks.js';
import { nearestImage } from '../systems/worldWrap.js';
import { VIEWPORT_HEIGHT, VIEWPORT_WIDTH } from './Camera.js';
import { flowAlpha, flowDelays } from './patchFlow.js';
import { DepthLayers } from './DepthLayers.js';
import { PATCH_FADE_MS, leverFlags } from './patchCellFade.js';

export interface BakedTextures {
  /** Every chunk of a small map; all null on a streamed map (its chunks load as the view moves). */
  below: (Texture | null)[];
  above: (Texture | null)[];
  /** Patch overlay art by patch id (`art.patches`). */
  patches?: Record<string, Texture>;
  /** PT3-R1: the rooms' roof overlays (`art.roofs`) and door frames (`art.doors`). */
  rooms?: RoomTextures;
  /** CS-L150: the depth layers' images (`art.depth.layers`, in order; null where one failed to load). */
  depth?: (Texture | null)[];
}

/** Load a compiled map's art (nearest scaling) before the map is shown, so the first frame is complete: every chunk
 *  of a small map, only the patch overlays of a streamed one. A patch overlay that fails to load is logged and left out. */
export async function loadBakedTextures(art: BakedMapArt, source: ChunkSource = assetChunkSource): Promise<BakedTextures> {
  const stream = streams(art);
  const below = stream ? art.below.map(() => null) : await Promise.all(art.below.map((p) => source.load(p)));
  const above = stream ? art.above.map(() => null)
    : await Promise.all(art.above.map((p) => (p ? source.load(p) : Promise.resolve(null))));
  const patches: Record<string, Texture> = {};
  await Promise.all(Object.entries(art.patches ?? {}).map(([id, p]) => source.load(p).then((t) => { patches[id] = t; },
    (err: unknown) => console.error(`Map art: could not load the patch overlay ${p}`, err))));
  const rooms: RoomTextures = { roofs: {}, doors: {} };
  for (const key of ['roofs', 'doors'] as const) {
    await Promise.all(Object.entries(art[key] ?? {}).map(([id, p]) => source.load(p).then((t) => { rooms[key][id] = t; },
      (err: unknown) => console.error(`Map art: could not load the room art ${p}`, err))));
  }
  const depth = await Promise.all((art.depth?.layers ?? []).map((l) => source.load(l.image).then((t): Texture | null => t,
    (err: unknown) => { console.error(`Map art: could not load the depth layer ${l.image}`, err); return null; })));
  return { below, above, patches, rooms, depth };
}

/** WR (D-WR-10): on a wrapped map the layers take sentinels, so a character's image shifted by a period (about +-50,000)
 *  never sorts under the below layer or over the above one; the smoke (`aboveZIndex + 1`) and flying parts stay above. */
export const WRAP_BELOW_Z = -1_000_000;
export const WRAP_ABOVE_Z = 1_000_000;

/** z-order of the above layer: higher than any character's feet (`zIndex = y + frameHeight`) on this map. */
export function aboveZIndex(map: Pick<MapData, 'height' | 'wrap'>): number {
  return map.wrap ? WRAP_ABOVE_Z : (map.height + 2) * TILE_SIZE;
}

export interface BakedMapOptions {
  /** Live story flags: a patch overlay shows while its flag is set (none without it, like `CollisionMap`). */
  hasFlag?: (flag: string) => boolean;
  /** Chunk textures of a streamed map (default: `Assets.load` / `Assets.unload`). */
  source?: ChunkSource;
}

interface PatchSprite {
  id: string; sprite: Container; flag: string; x0: number; y0: number; x1: number; y1: number;
  /** CS-L146: a `flow` patch's cells, each its own sprite revealed from its delay (patchFlow.ts). */
  cells?: { sprite: Sprite; delay: number }[];
  /** CS-3 (index Q9): a lever's patch crossfades over `PATCH_FADE_MS` when its flag flips (the rules change at once). */
  fades: boolean; on: boolean; since: number;
}

/** CS-3: the crossfade of a lever-driven patch (the lock basins filling and draining, a mist bank clearing). */
export { PATCH_FADE_MS };
const clock = (): number => (typeof performance !== 'undefined' ? performance.now() : Date.now());

/** Draws a map baked by assets-src/tools/build_map.py: `below` chunks under the characters, `above` chunks over them,
 *  and each patch's overlay above the below layer while its flag is set. Chunks outside the camera view are hidden.
 *  A map of more than 64 chunks streams them (`StreamedChunks`, QUEST 4.3). */
export class BakedMapRenderer implements MapRenderer {
  readonly container = new Container();
  readonly aboveContainer = new Container();
  readonly roomTextures: RoomTextures;
  private readonly chunks: { sprite: Sprite; col: number; row: number }[] = [];
  private readonly patchSprites: PatchSprite[] = [];
  /** CS-L351: patches a cutscene keeps out of view while it plays (`patch_view`); drawing only, never saved. */
  readonly heldPatches = new Set<string>();
  private readonly streamed: StreamedChunks | null = null;
  private camera: Camera | null = null;
  private readonly chunkPx: number;
  private readonly chunkTiles: number;
  private readonly cols: number;
  private readonly rows: number;
  private readonly scale: number;
  private readonly hasFlag?: (flag: string) => boolean;
  private readonly depth: DepthLayers | null = null;

  constructor(private readonly mapData: MapData, textures: BakedTextures, options: BakedMapOptions = {}) {
    const art = mapData.art;
    if (!art) throw new Error(`map ${mapData.id} has no baked art`);
    this.hasFlag = options.hasFlag;
    this.roomTextures = textures.rooms ?? { roofs: {}, doors: {} };
    this.scale = TILE_SIZE / art.tile;
    this.chunkTiles = art.chunk;
    this.chunkPx = art.chunk * TILE_SIZE;
    this.cols = Math.ceil(mapData.width / art.chunk);
    this.rows = Math.ceil(mapData.height / art.chunk);
    this.container.zIndex = mapData.wrap ? WRAP_BELOW_Z : -1;
    this.aboveContainer.zIndex = aboveZIndex(mapData);
    if (art.depth && textures.depth?.some((t) => t)) {   // CS-L150: under every chunk (drawn first)
      this.depth = new DepthLayers(art.depth, textures.depth, TILE_SIZE, this.scale);
      this.depth.container.zIndex = -1;
      this.container.addChild(this.depth.container);
    }
    if (streams(art)) {
      this.container.sortableChildren = true;
      const streamed = new StreamedChunks(mapData, art, options.source ?? assetChunkSource, this.container,
        this.aboveContainer, (tex, i, parent) => this.chunkSprite(tex, i, parent));
      this.streamed = streamed;
      this.container.on('removed', () => streamed.dispose());   // the map was left: free its chunks
    } else {
      const add = (tex: Texture | null, i: number, parent: Container): void => {
        if (!tex) return;
        this.chunks.push({ sprite: this.chunkSprite(tex, i, parent), col: i % this.cols, row: Math.floor(i / this.cols) });
      };
      textures.below.forEach((t, i) => add(t, i, this.container));
      textures.above.forEach((t, i) => add(t, i, this.aboveContainer));
    }
    this.addPatches(textures.patches ?? {});
  }

  setCamera(camera: Camera): void {
    this.camera = camera;
  }

  markDirty(): void {
    // chunks are static; visibility is recomputed on every render
  }

  render(): void {
    if (!this.camera) return;
    const b = this.camera.getVisibleTileBounds();
    const inView = (x0: number, y0: number, x1: number, y1: number): boolean =>
      x0 < b.endX && x1 > b.startX && y0 < b.endY && y1 > b.startY;
    const wrap = this.mapData.wrap === true;
    if (wrap) this.placePatches();
    for (const c of this.chunks) {
      const x0 = c.col * this.chunkTiles;
      const y0 = c.row * this.chunkTiles;
      c.sprite.visible = inView(x0, y0, x0 + this.chunkTiles, y0 + this.chunkTiles);
    }
    this.depth?.update([this.camera.x, this.camera.y, VIEWPORT_WIDTH, VIEWPORT_HEIGHT]);
    const now = clock();
    for (const p of this.patchSprites) {
      const dx = p.sprite.x / TILE_SIZE - p.x0;
      const dy = p.sprite.y / TILE_SIZE - p.y0;
      const on = !this.heldPatches.has(p.id) && (this.hasFlag?.(p.flag) ?? false);
      if (on !== p.on) { p.on = on; p.since = p.fades ? now : -Infinity; }
      const t = Math.min(1, Math.max(0, (now - p.since) / PATCH_FADE_MS));
      p.sprite.alpha = on ? t : 1 - t;
      if (p.cells) {                     // CS-L146: drawn in along its channel; it fades out whole
        p.sprite.alpha = on ? 1 : 1 - t;
        let any = false;
        for (const c of p.cells) { c.sprite.alpha = on ? flowAlpha(c.delay, now - p.since) : 1; any ||= c.sprite.alpha > 0; }
        if (!any) p.sprite.alpha = 0;
      }
      p.sprite.visible = p.sprite.alpha > 0 && inView(p.x0 + dx, p.y0 + dy, p.x1 + dx, p.y1 + dy);
    }
    this.streamed?.update(chunkRect(b.startX, b.startY, b.endX, b.endY, this.chunkTiles, this.cols, this.rows, wrap),
      this.camera.x, this.camera.y);
  }

  /** WR: each patch overlay at its image nearest the camera's centre. */
  private placePatches(): void {
    const cam = this.camera;
    if (!cam) return;
    const cx = cam.x + VIEWPORT_WIDTH / 2;
    const cy = cam.y + VIEWPORT_HEIGHT / 2;
    const pw = this.mapData.width * TILE_SIZE;
    const ph = this.mapData.height * TILE_SIZE;
    for (const p of this.patchSprites) {
      p.sprite.position.set(nearestImage(p.x0 * TILE_SIZE, cx, pw), nearestImage(p.y0 * TILE_SIZE, cy, ph));
    }
  }

  /** A step onto tile (x, y) waits (true) while the view there is not loaded yet, for at most 6 frames per miss.
   *  Always false on a small map and before the first render. */
  stepHeld(x: number, y: number): boolean {
    return this.streamed?.stepHeld(x, y) ?? false;
  }

  /** Resolves once every chunk in view is loaded (at once on a small map). */
  ready(): Promise<void> {
    return this.streamed?.ready() ?? Promise.resolve();
  }

  /** The Mode 7 flight's stream window and cap (docs/MODE7_PLAN.md 3.3); no-ops on a small map. */
  setWindow(rect: ChunkRect | null, cap: number): void { this.streamed?.setWindow(rect, cap); }
  onChunkLoaded(cb: (i: number) => void): () => void { return this.streamed?.onChunkLoaded(cb) ?? (() => {}); }
  /** Chunk i's loaded textures (below, then above): a streamed map's, or a small map's own; null while missing. */
  textureOf(i: number): Texture[] | null {
    if (this.streamed) return this.streamed.textureOf(i);
    const own = this.chunks.filter((c) => c.col + c.row * this.cols === i).map((c) => c.sprite.texture);
    return own.length > 0 ? own : null;
  }

  /** Resident chunk textures (loaded or loading), both layers; 0 on a small map. */
  get residentTextures(): number { return this.streamed?.count ?? 0; }

  get width(): number { return this.mapData.width; }
  get height(): number { return this.mapData.height; }

  private chunkSprite(tex: Texture, i: number, parent: Container): Sprite {
    const sprite = new Sprite(tex);
    sprite.scale.set(this.scale);
    sprite.position.set((i % this.cols) * this.chunkPx, Math.floor(i / this.cols) * this.chunkPx);
    parent.addChild(sprite);
    return sprite;
  }

  /** The patch overlays: each PNG covers its cells' bounding box from the top-left cell (build_hooks.bake_patches).
   *  A `flow` patch (CS-L146) is one sprite per cell, cut from its overlay, in a container at the box's corner. */
  private addPatches(textures: Record<string, Texture>): void {
    const levers = leverFlags(this.mapData);
    const delays = flowDelays(this.mapData.patches ?? []);
    for (const p of this.mapData.patches ?? []) {
      const tex = textures[p.id];
      if (!tex || p.cells.length === 0) continue;
      const xs = p.cells.map((c) => c[0]);
      const ys = p.cells.map((c) => c[1]);
      const x0 = Math.min(...xs);
      const y0 = Math.min(...ys);
      const x1 = Math.max(...xs) + 1;
      const y1 = Math.max(...ys) + 1;
      const flow = delays.get(p.id);
      let sprite: Container;
      let cells: PatchSprite['cells'];
      if (flow) {
        sprite = new Container();
        const cw = tex.frame.width / (x1 - x0);
        const ch = tex.frame.height / (y1 - y0);
        cells = p.cells.map(([x, y]) => {
          const cut = new Texture({ source: tex.source,
            frame: new Rectangle(tex.frame.x + (x - x0) * cw, tex.frame.y + (y - y0) * ch, cw, ch) });
          const s = new Sprite(cut);
          s.scale.set(TILE_SIZE / cw, TILE_SIZE / ch);
          s.position.set((x - x0) * TILE_SIZE, (y - y0) * TILE_SIZE);
          sprite.addChild(s);
          return { sprite: s, delay: flow.get(`${x},${y}`) ?? 0 };
        });
      } else {
        sprite = new Sprite(tex);
        sprite.scale.set(this.scale);
      }
      sprite.position.set(x0 * TILE_SIZE, y0 * TILE_SIZE);
      sprite.zIndex = 1;   // over the below chunks (and their placeholders) of a streamed map
      sprite.visible = false;
      this.container.addChild(sprite);
      const on = this.hasFlag?.(p.flag) ?? false;
      this.patchSprites.push({ id: p.id, sprite, flag: p.flag, x0, y0, x1, y1, cells, fades: levers.has(p.flag), on, since: -Infinity });
    }
  }
}
