/**
 * Rooms with doors in the field (PT3-R1, docs/PLAYTEST_PT3_PLAN.md R1, as on the NES): each room's roof overlay (the
 * map's wall-top art over its interior, `art.roofs`, baked by build_hooks.bake_rooms) is drawn above the characters
 * and below the above layer, so it hides what is inside; when the hero stands in a room (its door cell counts) its
 * roof lifts and a black mask covers every cell the inside view does not show (roomState.shownCells), above the
 * characters and the above layer, below the HUD and the dialog. NPCs, wanderers, chests and ambient flames are shown
 * only in the hero's region (the same room, or outside every room). A door cell shows its closed art, and its open art
 * while the hero or an NPC stands in it. The state is the pure roomState.ts; it is recomputed from the hero's cell on
 * every update, so a save loaded inside a room shows the inside view at once.
 */
import { Container, Graphics, Sprite, type Texture } from 'pixi.js';
import type { MapData, RoomDef } from '../../types/index.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { aboveZIndex } from '../../rendering/BakedMapRenderer.js';
import { roomView, sameRegion, shownCells, withExits, type Cell } from './roomState.js';

/** The baked art of the rooms (BakedMapRenderer.roomTextures): roof overlays by room id, door frames by part name. */
export interface RoomTextures {
  roofs: Record<string, Texture>;
  doors: Record<string, Texture>;
}

/** What FieldRooms hides by cell: the ambient flames and smoke (FieldAmbient.setHidden). */
export interface RoomAmbient {
  setHidden(hidden: ((x: number, y: number) => boolean) | null): void;
}

/** An NPC as FieldRooms sees it (NPC.ts: its cell and its sprite). */
export interface RoomActor {
  tileX: number;
  tileY: number;
  sprite: { visible: boolean };
}

/** Black margin round the map, in cells, so a view past the map's edge stays dark too while inside. */
const MASK_MARGIN = 24;

interface DoorSprite { sprite: Sprite; closed: Texture | null; open: Texture | null; isOpen: boolean }

export class FieldRooms {
  private rooms: readonly RoomDef[] = [];
  private map: MapData | null = null;
  private world: Container | null = null;
  private walkable: (x: number, y: number) => boolean = () => true;
  private ambient: RoomAmbient | null = null;
  private readonly roofs = new Map<string, Sprite>();
  private readonly doors = new Map<string, DoorSprite>();
  private readonly masks = new Map<string, { g: Graphics; hidden: Set<number> }>();
  private current: string | null = null;
  private seen = false;

  /** Build the rooms of `map` in `world` (after the world container was emptied for the map). */
  setMap(map: MapData, world: Container, textures: RoomTextures | null, walkable: (x: number, y: number) => boolean,
    ambient: RoomAmbient | null = null): void {
    this.clear();
    this.map = map;
    this.world = world;
    this.walkable = walkable;
    this.ambient = ambient;
    this.rooms = withExits(map.rooms ?? [], map.transitions ?? []);   // CS-L350: stairs in a room's wall
    const scale = map.art ? TILE_SIZE / map.art.tile : 1;
    for (const r of this.rooms) {
      const tex = textures?.roofs[r.id];
      if (tex && r.roof) {
        const s = new Sprite(tex);
        s.scale.set(scale);
        s.position.set(r.roof[0] * TILE_SIZE, r.roof[1] * TILE_SIZE);
        s.zIndex = aboveZIndex(map) - 1;            // over every character's feet, under the above layer's art
        world.addChild(s);
        this.roofs.set(r.id, s);
      } else if (r.roof) {
        console.error(`FieldRooms: map ${map.id} has no roof art for room ${r.id}`);
      }
      for (const d of r.doors) {
        if (!d.doorArt) continue;
        const closed = textures?.doors[d.doorArt.closed] ?? null;
        const open = textures?.doors[d.doorArt.open] ?? null;
        if (!closed || !open) console.error(`FieldRooms: map ${map.id} has no door art ${d.doorArt.closed} / ${d.doorArt.open}`);
        const s = new Sprite(closed ?? undefined);
        s.scale.set(scale);
        s.position.set(d.x * TILE_SIZE, d.y * TILE_SIZE);
        s.zIndex = 0;                                // on the floor art, under every character
        s.visible = closed !== null;
        world.addChild(s);
        this.doors.set(`${d.x},${d.y}`, { sprite: s, closed, open, isOpen: false });
      }
    }
  }

  /** The hero on `here`; `occupied`: the cells the hero stands on or steps onto; `actors`: the map's NPCs. */
  update(here: Cell, occupied: readonly Cell[], actors: readonly RoomActor[]): void {
    if (!this.rooms.length || !this.map) return;
    const view = roomView(this.rooms, here, [...occupied, ...actors.map((a) => ({ x: a.tileX, y: a.tileY }))]);
    for (const [id, s] of this.roofs) s.visible = view.roofs[id] ?? true;
    for (const [key, d] of this.doors) {
      const open = view.openDoors.includes(key);
      if (open === d.isOpen) continue;
      d.isOpen = open;
      const tex = open ? d.open : d.closed;
      if (tex) d.sprite.texture = tex;
    }
    for (const a of actors) a.sprite.visible = sameRegion(this.rooms, { x: a.tileX, y: a.tileY }, here);
    if (this.seen && view.inside === this.current) return;
    this.seen = true;
    this.current = view.inside;
    for (const [id, m] of this.masks) m.g.visible = id === view.inside;
    if (view.inside !== null) this.mask(view.inside).g.visible = true;
    this.ambient?.setHidden((x, y) => !sameRegion(this.rooms, { x, y }, here));
  }

  /** The room the hero is in, or null. */
  get inside(): string | null { return this.current; }
  get maskVisible(): boolean { return this.current !== null && this.masks.get(this.current)?.g.visible === true; }
  get maskZIndex(): number { return this.map ? aboveZIndex(this.map) + 2 : 0; }
  roofVisible(id: string): boolean { return this.roofs.get(id)?.visible ?? false; }
  roofSprite(id: string): Sprite | undefined { return this.roofs.get(id); }
  doorSprite(x: number, y: number): Sprite | undefined { return this.doors.get(`${x},${y}`)?.sprite; }
  doorState(x: number, y: number): 'open' | 'closed' { return this.doors.get(`${x},${y}`)?.isOpen ? 'open' : 'closed'; }
  /** PT3-R3 (D-PT3R-26): the zIndex that lifts a character over the black mask while it stands in a door whose cell
   *  above is masked (a north door: the two-tile sprite's head would be cut off by the black), else null. */
  headZ(cells: readonly { x: number; y: number }[]): number | null {
    if (!this.maskVisible) return null;
    const lifted = cells.some((c) => this.doors.has(`${c.x},${c.y}`) && !this.masked(c.x, c.y) && this.masked(c.x, c.y - 1));
    return lifted ? this.maskZIndex + 1 : null;
  }
  /** Whether the cell is under the black mask now. */
  masked(x: number, y: number): boolean {
    if (this.current === null || !this.map) return false;
    return this.masks.get(this.current)?.hidden.has(y * this.map.width + x) ?? false;
  }

  clear(): void {
    for (const s of this.roofs.values()) s.destroy();
    for (const d of this.doors.values()) d.sprite.destroy();
    for (const m of this.masks.values()) m.g.destroy();
    this.roofs.clear();
    this.doors.clear();
    this.masks.clear();
    this.rooms = [];
    this.current = null;
    this.seen = false;
    this.ambient?.setHidden(null);
    this.ambient = null;
  }

  /** The room's black mask (built once): every cell its inside view does not show, plus a margin round the map. */
  private mask(id: string): { g: Graphics; hidden: Set<number> } {
    const have = this.masks.get(id);
    if (have) return have;
    const map = this.map!;
    const room = this.rooms.find((r) => r.id === id)!;
    const shown = shownCells(room, map.width, map.height, this.walkable);
    const hidden = new Set<number>();
    const g = new Graphics();
    const m = MASK_MARGIN;
    g.rect(-m * TILE_SIZE, -m * TILE_SIZE, (map.width + 2 * m) * TILE_SIZE, m * TILE_SIZE);
    g.rect(-m * TILE_SIZE, map.height * TILE_SIZE, (map.width + 2 * m) * TILE_SIZE, m * TILE_SIZE);
    g.rect(-m * TILE_SIZE, 0, m * TILE_SIZE, map.height * TILE_SIZE);
    g.rect(map.width * TILE_SIZE, 0, m * TILE_SIZE, map.height * TILE_SIZE);
    for (let y = 0; y < map.height; y++) {
      let run = -1;                                    // the row's hidden runs, one rect each
      for (let x = 0; x <= map.width; x++) {
        const hide = x < map.width && !shown.has(y * map.width + x);
        if (hide) hidden.add(y * map.width + x);
        if (hide && run < 0) run = x;
        if (!hide && run >= 0) { g.rect(run * TILE_SIZE, y * TILE_SIZE, (x - run) * TILE_SIZE, TILE_SIZE); run = -1; }
      }
    }
    g.fill(0x000000);
    g.zIndex = this.maskZIndex;
    g.visible = false;
    this.world?.addChild(g);
    const out = { g, hidden };
    this.masks.set(id, out);
    return out;
  }
}
