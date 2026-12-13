/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): a redrawn `<class>@hw` sheet of the party battle atlas. It sits on a
 * native page (`texScale: 1`) drawn at the atlas scale: the page's texture source gets resolution texScale / scale, so
 * its frames measure in screen px like every other sheet (`heroTexPx` turns them back into page px). It carries its
 * own `poses` (one column each), a `fistRow` (each frame's fist patch) and `grips`.
 */
import { Rectangle, Texture } from 'pixi.js';
import { BATTLE_POSES } from './CharacterAtlas.js';
import { footRowOf, type BattleSheetEntry, type PagedBattleMeta } from './battleAtlasPages.js';
import type { Grip } from '../scenes/battle/weapon/gripPlacement.js';
import { frameIndex } from '../scenes/battle/weapon/heroFrames.js';

export interface HwSheetEntry extends BattleSheetEntry {
  texScale?: number;
  poses?: string[];
  fistRow?: number;
  /** Columns per band row: frame i sits at column i % cols of row `row + floor(i / cols)` (fists: `fistRow + ...`). */
  cols?: number;
  grips?: Record<string, Grip>;
}

/** The redrawn sheet's frames: every column by name, the fist patches, the grips. */
export interface HeroSheetFrames {
  id: string;
  poses: string[];
  textures: Texture[];
  fists: (Texture | null)[];
  grips: Record<string, Grip>;
  /** The soles' row (the last drawn row of the cell): the ground line of the idle hold (D-HW34). */
  footRow?: number;
}

export const HW_SUFFIX = '@hw';

/** A texture px (screen-scale points) as a px of its page image: the one conversion for pixel reads. */
export function heroTexPx(tex: Pick<Texture, 'source'>, px: number): number {
  return px * (tex.source?.resolution ?? 1);
}

/** Pages that hold a native sheet get their resolution set (texScale / atlas scale). */
export function setNativePages(meta: PagedBattleMeta, pages: (Texture | null)[]): void {
  for (const s of Object.values(meta.sheets) as HwSheetEntry[]) {
    const t = s.page ? pages[s.page] : null;
    if (t && s.texScale && s.texScale !== meta.scale) t.source.resolution = s.texScale / meta.scale;
  }
}

function cell(meta: PagedBattleMeta, s: HwSheetEntry, row: number, col: number, tex: Texture): Texture {
  const [w, h] = s.cell ?? meta.cell;
  const k = meta.scale;
  return new Texture({ source: tex.source, frame: new Rectangle(col * w * k, row * h * k, w * k, h * k) });
}

/** The core BATTLE_POSES textures of a named-pose sheet (a missing pose: its fallback, else ready). */
export function corePoses(all: HeroSheetFrames): Texture[] {
  return BATTLE_POSES.map((p) => all.textures[frameIndex(all.poses, p)]);
}

/** Slice a `poses` sheet; null when the entry has no poses (an old sheet). */
export function sliceHeroSheet(meta: PagedBattleMeta, tex: Texture, id: string): HeroSheetFrames | null {
  const s = meta.sheets[id] as HwSheetEntry | undefined;
  if (!s?.poses?.length) return null;
  const poses = s.poses;
  const cols = s.cols ?? poses.length;
  const at = (row: number, i: number) => cell(meta, s, row + Math.floor(i / cols), i % cols, tex);
  const textures = poses.map((_, i) => at(s.row, i));
  const fists = poses.map((p, i) => (s.fistRow !== undefined && s.grips?.[p] && !s.grips[p].drop
    && s.grips[p].z === 'front' ? at(s.fistRow, i) : null));
  return { id, poses, textures, fists, grips: s.grips ?? {}, footRow: footRowOf(meta, id) };
}
