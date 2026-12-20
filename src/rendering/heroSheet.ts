/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.8): a redrawn `<class>@hw` sheet of the party battle atlas. It sits on a
 * native page (`texScale: 1`) drawn at the atlas scale: the page's texture source gets resolution texScale / scale, so
 * its frames measure in screen px like every other sheet (`heroTexPx` turns them back into page px). It carries its
 * own `poses` (one column each), a `fistRow` (each frame's fist patch) and `grips`.
 * Pass HW-S: it may also carry `bladeHold` (the blade hold table, scenes/battle/weapon/bladeHold.ts) with its over
 * band (`bladeHold.overRow`): the fist's own px of each frame whose hold draws the fist over the hilt.
 * Pass RA-F (the off hand of a `place: dual` class): `offOverRow` is one more band of the same shape, the OFF hand's
 * fist px of each frame whose off grip says `over` (`grips.<frame>.off.over`), drawn over the off-hand weapon.
 */
import { Rectangle, Texture } from 'pixi.js';
import { BATTLE_POSES } from './CharacterAtlas.js';
import { footRowOf, type BattleSheetEntry, type PagedBattleMeta } from './battleAtlasPages.js';
import type { Grip } from '../scenes/battle/weapon/gripPlacement.js';
import { frameIndex } from '../scenes/battle/weapon/heroFrames.js';
import { overFrames, type BladeHold } from '../scenes/battle/weapon/bladeHold.js';

export interface HwSheetEntry extends BattleSheetEntry {
  texScale?: number;
  poses?: string[];
  fistRow?: number;
  /** Columns per band row: frame i sits at column i % cols of row `row + floor(i / cols)` (fists: `fistRow + ...`). */
  cols?: number;
  grips?: Record<string, Grip>;
  /** HW-S: the family-scoped, frame-keyed hold of the blades; its `overRow` is the over band's first row (the same
   *  columns as the body band: frame i at column i % cols of row `overRow + floor(i / cols)`).
   *  HW-F: its `groups` are the hold tables of the other weapon families (one a hold group). */
  bladeHold?: BladeHold;
  /** Pass RA-F: the first band row of the off hand's over band (the same columns as the body band: frame i at column
   *  i % cols of row `offOverRow + floor(i / cols)`, a whole cell, the fist's px where they are in the body cell).
   *  A frame has a cell there when its `grips.<frame>.off.over` is true. Missing: no off-hand patch on the sheet. */
  offOverRow?: number;
  /** Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, 6): a new class's sheet. The ids of the attack moves it carries (frames
   *  `mv_<id>_k1..k<n>`, `mv_<id>_b1..b<n>`, n 3 to 6); such a sheet has no profile keys, its core attack frames are its first move's. */
  moves?: string[];
  /** Pass RA: set while the import is partial: the sheets (A, W, C, D, E) and group copies not rendered yet. */
  partial?: { sheets: string[]; copies: Record<string, string[]> };
}

/** The redrawn sheet's frames: every column by name, the fist patches, the grips. */
export interface HeroSheetFrames {
  id: string;
  poses: string[];
  textures: Texture[];
  fists: (Texture | null)[];
  /** HW-S: each frame's over texture (its cell of the over band), null where the blade hold draws none. */
  overs: (Texture | null)[];
  /** Pass RA-F: each frame's off-hand over texture (its cell of the `offOverRow` band), null where the frame has none. */
  offOvers: (Texture | null)[];
  grips: Record<string, Grip>;
  /** HW-S: the sheet's blade hold table, when it has one. */
  bladeHold?: BladeHold;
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
  // HW-S: sliced like the fists; only a frame whose hold row says `over` has a cell in the over band
  // HW-F: in any of the sheet's hold tables (the sword table or a hold group's; bladeHold.ts `overFrames`)
  const hold = s.bladeHold;
  const overRow = hold?.overRow;
  const over = overFrames(hold);
  const overs = poses.map((p, i) => (overRow !== undefined && over.has(p) ? at(overRow, i) : null));
  const offRow = s.offOverRow;
  const offOvers = poses.map((p, i) => (offRow !== undefined && s.grips?.[p]?.off?.over === true ? at(offRow, i) : null));
  return { id, poses, textures, fists, overs, offOvers, grips: s.grips ?? {}, footRow: footRowOf(meta, id),
    ...(hold ? { bladeHold: hold } : {}) };
}
