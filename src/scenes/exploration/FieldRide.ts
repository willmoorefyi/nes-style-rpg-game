/**
 * CS-3 (M5, index Q3): the riding cart drawn with the hero on a `ride: cart` line. The whole cart (its back layer) is
 * drawn just under the hero and its bottom rows (the near side and the wheels, the front layer) just over him, so he
 * sits in it; both follow the hero's sprite cell by cell. The frames are the art pack's parked carts cut by
 * `gen/cs3_art_cut.py` into `assets/sprites/cs3_cart_ride.{png,json}`; a missing sheet logs once and the hero rides
 * without the cart (the drawn rails still telegraph the line).
 */
import { Assets, Rectangle, Sprite, Texture, type Container } from 'pixi.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { fetchJson } from '../../rendering/CharacterAtlas.js';

export const RIDE_SHEET = 'assets/sprites/cs3_cart_ride.png';
export const RIDE_META = 'assets/sprites/cs3_cart_ride.json';

type Layer = 'ew_back' | 'ew_front' | 'ns_back' | 'ns_front';
interface RideMeta { cell: number; frames: Record<Layer, [number, number, number, number]> }

let loaded: Promise<Record<Layer, Texture> | null> | null = null;

function load(): Promise<Record<Layer, Texture> | null> {
  loaded ??= Promise.all([fetchJson<RideMeta>(RIDE_META), Assets.load<Texture>(RIDE_SHEET)]).then(([meta, tex]) => {
    const out = {} as Record<Layer, Texture>;
    for (const [k, [x, y, w, h]] of Object.entries(meta.frames) as [Layer, [number, number, number, number]][]) {
      out[k] = new Texture({ source: tex.source, frame: new Rectangle(x, y, w, h) });
    }
    return out;
  }, (e: unknown) => {
    console.error('FieldRide: the cart sheet did not load; rides show no cart', e);
    return null;
  });
  return loaded;
}

export class FieldRide {
  private back: Sprite | null = null;
  private front: Sprite | null = null;
  private frames: Record<Layer, Texture> | null = null;

  /** A map with cart lines: load the sheet (once) and add the two sprites, hidden, to `world`. */
  setMap(world: Container | null, carts: boolean): void {
    this.clear();
    if (!world || !carts) return;
    this.back = new Sprite();
    this.front = new Sprite();
    for (const s of [this.back, this.front]) { s.visible = false; world.addChild(s); }
    void load().then((f) => { this.frames = f; });
  }

  /** Each frame of a ride: the cart on the hero's cell (`x`, `y` the cell's top-left in world px, `z` the hero's
   *  zIndex), turned to the ride's axis; `null` hides it. */
  follow(at: { x: number; y: number; z: number; axis: 'ew' | 'ns' } | null): void {
    const b = this.back, f = this.front;
    if (!b || !f) return;
    const show = at !== null && this.frames !== null;
    b.visible = f.visible = show;
    if (!show || !at || !this.frames) return;
    b.texture = this.frames[`${at.axis}_back`];
    f.texture = this.frames[`${at.axis}_front`];
    for (const s of [b, f]) {
      s.scale.set(TILE_SIZE / s.texture.frame.width);
      s.position.set(at.x, at.y);
    }
    b.zIndex = at.z - 1;
    f.zIndex = at.z + 1;
  }

  get shown(): boolean {
    return this.back?.visible ?? false;
  }

  clear(): void {
    for (const s of [this.back, this.front]) s?.destroy();
    this.back = this.front = null;
  }
}
