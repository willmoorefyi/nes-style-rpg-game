/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.5, 2.9): the weapon atlas (assets/sprites/weapons-ai.{png,json}, native scale,
 * drawn x2) and weapon-motion.yaml, loaded once. A weapon missing from the atlas takes a family stand-in (logged once);
 * an atlas that fails to load logs one console.error and `frames` answers null (the view draws a placeholder bar).
 */
import { Assets, Rectangle, Texture } from 'pixi.js';
import { AssetLoader } from '../core/AssetLoader.js';
import { DataLoader } from '../core/DataLoader.js';
import type { ItemData } from '../types/index.js';
import type { WeaponMotionData } from '../types/weapons.js';
import type { WeaponFrame } from '../scenes/battle/weapon/gripPlacement.js';
import { fetchJson } from './fetchJson.js';
import { forcedWeapon } from '../core/weaponOverlay.js';
import { ItemRegistry } from '../data/ItemRegistry.js';
import { RemixGear } from '../data/RemixGear.js';

const META = 'assets/sprites/weapons-ai.json';
const DIR = 'assets/sprites';
const MOTION = 'assets/data/weapon-motion.yaml';
/** Every battle sprite is drawn at 2 screen px per native px. */
export const WEAPON_SCALE = 2;

export interface WeaponAtlasEntry {
  shape: string; standIn?: boolean; frames: WeaponFrame[]; stone: WeaponFrame[];
  /** A weapon drawn per frame instead of rotated (the nunchaku, plan 2.5). */
  named?: Record<string, WeaponFrame>; namedStone?: Record<string, WeaponFrame>;
  /** D-HW45: `frames` hold ONE stick at 32 angles; the chain link, the fist-to-chain-end reach, the stick's length. */
  twoStick?: { link: WeaponFrame; linkStone: WeaponFrame; reach: number; length: number } & ChainHead;
  /** Pass RA E6: the item's second sprite at the 32 angles (a bow at full draw), shown on an `overlay: drawn` step. */
  drawn?: WeaponFrame[]; drawnStone?: WeaponFrame[];
}
/** Pass RA E8: a chain weapon whose far piece is not a second handle (a flail's ball, a kusarigama's sickle): the
 *  head at the 32 angles (the way its chain end points), its chain end `headReach` px from its grip point and its
 *  whole length. Without these the far piece is the handle's own frames (the nunchaku's second stick). */
export interface ChainHead { head?: WeaponFrame[]; headStone?: WeaponFrame[]; headReach?: number; headLength?: number }
export interface WeaponAtlasMeta {
  version: number; texScale: number; page: { file: string; w: number; h: number }; angles: number;
  weapons: Record<string, WeaponAtlasEntry>;
}

export interface NamedFrames { frames: Record<string, WeaponFrame>; textures: Record<string, Texture>; stone: Record<string, Texture> }
export interface TwoStickArt {
  link: WeaponFrame; texture: Texture; stone: Texture; reach: number; length: number;
  /** Pass RA E8: the far piece when it is not the handle's own frames (`ChainHead`). */
  head?: { frames: WeaponFrame[]; textures: Texture[]; stone: Texture[]; reach: number; length: number };
}
export interface WeaponFrames {
  frames: WeaponFrame[]; textures: Texture[]; stone: Texture[]; standIn: boolean; named?: NamedFrames; twoStick?: TwoStickArt;
  /** Pass RA E6: the `drawn` set of an entry that carries one (undefined: the weapon has the one sprite). */
  drawn?: WeaponFrames;
}

export class WeaponArt {
  meta: WeaponAtlasMeta | null = null;
  motion: WeaponMotionData | null = null;
  private page: Texture | null = null;
  private failed = false;
  private loading: Promise<void> | null = null;
  private cache = new Map<string, WeaponFrames>();
  private logged = new Set<string>();

  get isLoaded(): boolean { return !!this.motion && (!!this.page || this.failed); }
  get atlasFailed(): boolean { return this.failed; }

  load(): Promise<void> {
    if (this.isLoaded) return Promise.resolve();
    this.loading ??= this.fetchAll().finally(() => { this.loading = null; });
    return this.loading;
  }

  /** Tests: install data directly. */
  setData(meta: WeaponAtlasMeta | null, page: Texture | null, motion: WeaponMotionData): void {
    this.meta = meta;
    this.page = page;
    this.failed = !meta || !page;
    this.motion = motion;
    this.cache.clear();
  }

  private async fetchAll(): Promise<void> {
    const want = forcedWeapon();                     // pass RG: `&weapon=<a Remix draft>` previews it
    if (want && !ItemRegistry.getItem(want)) await RemixGear.load();
    try {
      this.motion = await new DataLoader(new AssetLoader()).loadWeaponMotion(MOTION);
    } catch (err) {
      console.error('Weapon overlay: weapon-motion.yaml failed to load; heroes play their core attack', err);
    }
    try {
      const meta = await fetchJson<WeaponAtlasMeta>(META);
      const page = await Assets.load<Texture>(`${DIR}/${meta.page.file}`);
      page.source.scaleMode = 'nearest';
      page.source.resolution = (meta.texScale ?? 1) / WEAPON_SCALE;   // native px drawn x2 (heroTexPx)
      this.meta = meta;
      this.page = page;
    } catch (err) {
      this.failed = true;
      console.error('Weapon overlay: weapons-ai.json failed to load; weapons are drawn as placeholder bars', err);
    }
  }

  /** The frames of weapon `item` (its own, else a stand-in of its family, else any weapon), or null (no atlas). */
  frames(item: ItemData): WeaponFrames | null {
    const meta = this.meta;
    if (!meta || !this.page) return null;
    let id = item.id;
    if (!meta.weapons[id]) {
      id = standInFor(item, meta) ?? '';
      if (!this.logged.has(item.id)) {
        this.logged.add(item.id);
        console.warn(`Weapon overlay: no art for ${item.id}; drawn as ${id || 'nothing'} (family stand-in)`);
      }
      if (!id) return null;
    }
    const hit = this.cache.get(id);
    if (hit) return hit;
    const e = meta.weapons[id];
    const k = WEAPON_SCALE;
    const tex = (f: WeaponFrame) => new Texture({ source: this.page!.source, frame: new Rectangle(f[0] * k, f[1] * k, f[2] * k, f[3] * k) });
    const out: WeaponFrames = { frames: e.frames, textures: e.frames.map(tex), stone: (e.stone ?? e.frames).map(tex), standIn: id !== item.id || !!e.standIn };
    if (e.named) {
      const map = (r: Record<string, WeaponFrame>) => Object.fromEntries(Object.entries(r).map(([k, f]) => [k, tex(f)]));
      out.named = { frames: e.named, textures: map(e.named), stone: map(e.namedStone ?? e.named) };
    }
    if (e.twoStick) {
      const t = e.twoStick;
      out.twoStick = { link: t.link, texture: tex(t.link), stone: tex(t.linkStone), reach: t.reach, length: t.length };
      if (t.head) out.twoStick.head = { frames: t.head, textures: t.head.map(tex), stone: (t.headStone ?? t.head).map(tex), reach: t.headReach ?? t.reach, length: t.headLength ?? t.length };
    }
    if (e.drawn) out.drawn = { frames: e.drawn, textures: e.drawn.map(tex), stone: (e.drawnStone ?? e.drawn).map(tex), standIn: out.standIn };
    this.cache.set(id, out);
    return out;
  }
}

/** Stand-in families: the atlas shape names a family draws with when its own weapon has no art. */
const FAMILY_SHAPES: Record<string, string[]> = {
  sword: ['long_sword', 'short_sword'], katana: ['katana', 'long_sword'], great_sword: ['great_sword', 'long_sword'],
  rapier: ['rapier', 'short_sword'], knife: ['knife', 'dagger'], axe: ['axe', 'great_axe'], hammer: ['hammer'],
  staff: ['staff', 'rod'], nunchaku: ['nunchaku', 'staff'], claw: ['claw'],
  // pass RA: the pole families until each has its own drawn shape
  spear: ['staff', 'rod'], polearm: ['staff', 'rod'], harpoon: ['staff', 'rod'], bow: ['staff', 'rod'], crossbow: ['rod', 'staff'],
  whip: ['nunchaku', 'staff'], orb: ['rod', 'staff'], mace: ['hammer'], chakram: ['knife', 'dagger'],
};

export function standInFor(item: Pick<ItemData, 'family'>, meta: Pick<WeaponAtlasMeta, 'weapons'>): string | null {
  const ids = Object.keys(meta.weapons);
  for (const shape of FAMILY_SHAPES[item.family ?? ''] ?? []) {
    const hit = ids.find((id) => meta.weapons[id].shape === shape);
    if (hit) return hit;
  }
  return ids[0] ?? null;
}

export const weaponArt = new WeaponArt();
