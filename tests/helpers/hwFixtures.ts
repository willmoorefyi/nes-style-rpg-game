/**
 * Pass HW fixtures: a `warrior@hw` atlas entry and a weapon atlas in the contract shapes (docs/HERO_WEAPON_PLAN.md
 * 2.5, 2.8), with blank page textures, and the real weapon-motion.yaml.
 */
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Texture, TextureSource } from 'pixi.js';
import type { PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HeroSheetFrames, type HwSheetEntry } from '../../src/rendering/heroSheet.js';
import { BATTLE_POSES } from '../../src/rendering/CharacterAtlas.js';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import type { WeaponMotionData } from '../../src/types/weapons.js';
import type { WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import type { WeaponFrame } from '../../src/scenes/battle/weapon/gripPlacement.js';

export const motion = (): WeaponMotionData => validateWeaponMotion(parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')));

const PROFILE_FRAMES = ['slash', 'heavy', 'thrust', 'punch'].flatMap((p) => {
  const k = { slash: ['wind', 'strike', 'follow'], heavy: ['raise', 'strike', 'follow'], thrust: ['draw', 'lunge', 'recover'],
    punch: ['chamber', 'jab', 'recover'] }[p]!;
  return [...k.map((x) => `${p}_${x}`), `${p}_b1`, `${p}_b2`, `${p}_b3`];
});
export const HW_POSES = [...BATTLE_POSES.filter((p) => !p.startsWith('atk_')), 'ready_gauge', 'defend', ...PROFILE_FRAMES];

/** Grips: ready holds low in front, the slash strike points left in front, defend holds behind, down drops, hurt none. */
export const HW_GRIPS: HwSheetEntry['grips'] = {
  ready: { x: 30, y: 50, angle: 270, a: 24, z: 'front', hand: 'n' },
  slash_strike: { x: 20, y: 44, angle: 0, a: 0, z: 'front', hand: 'n' },
  heavy_raise: { x: 40, y: 1, angle: 90, a: 8, z: 'front', hand: 'n', twoHand: true, second: [40, 14] },
  defend: { x: 50, y: 50, angle: 180, a: 16, z: 'back', hand: 'n' },
  down: { drop: true, x: 20, y: 74, angle: 0, a: 0, z: 'back' },
  punch_jab: { x: 18, y: 40, angle: 0, a: 0, z: 'front', guided: true },
};

export function hwMeta(cols = 24): PagedBattleMeta {
  const entry: HwSheetEntry = { row: 0, page: 1, cell: [80, 80], footRow: 76, texScale: 1, poses: HW_POSES, cols,
    fistRow: Math.ceil(HW_POSES.length / cols), grips: HW_GRIPS };
  return { cell: [80, 80], scale: 2, poses: [...BATTLE_POSES], footRow: 76, sheets: { warrior: { row: 0 }, 'warrior@hw': entry } };
}

export const blankPage = (w: number, h: number): Texture => new Texture({ source: new TextureSource({ width: w, height: h }) });

export function hwSheet(): HeroSheetFrames {
  const meta = hwMeta();
  return sliceHeroSheet(meta, blankPage(24 * 80 * 2, 6 * 80 * 2), 'warrior@hw')!;
}

/** A 32-angle weapon whose frame i is a w x h box at (i * 40, y), the grip in its middle-right. */
function frames(y: number, w = 30, h = 6): WeaponFrame[] {
  return Array.from({ length: 32 }, (_, i) => [i * 40, y, w, h, w - 4, 3] as WeaponFrame);
}

export const WEAPON_META: WeaponAtlasMeta = {
  version: 1, texScale: 1, page: { file: 'weapons-ai.png', w: 1280, h: 64 }, angles: 32,
  weapons: {
    long_sword: { shape: 'long_sword', frames: frames(0), stone: frames(8) },
    staff: { shape: 'staff', frames: frames(16, 50, 4), stone: frames(24, 50, 4) },
  },
};
