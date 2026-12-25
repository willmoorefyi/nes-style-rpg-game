/**
 * Factory bead tf-dzs (2026-12-24): the drawn projectiles. An arrow, a bolt and a shot are sprites of the battle-fx
 * atlas (assets-src/fx/glyphs_shots.py), named by weapon-motion.yaml `projectiles`; a weapon's family may name its
 * own sprite (a crossbow flies the bolt whichever sprite its move names); a musket's or pistol's shot leaves a
 * 3-frame flash at the muzzle. Without the atlas's art the two-colour bar is drawn and no flash (raStage.test.ts).
 */
import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { Container, Graphics, Sprite, Texture, TextureSource } from 'pixi.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { buildProjectile, projectileName } from '../../../../src/scenes/battle/weapon/projectileSprite.js';
import { MUZZLE_LABEL } from '../../../../src/scenes/battle/weapon/muzzleFlash.js';
import { FxAtlas, type FxAtlasMeta } from '../../../../src/scenes/battle/fx/fxAtlas.js';
import { fxSource } from '../../../../src/scenes/battle/fx/fxSource.js';
import type { WeaponArt } from '../../../../src/rendering/WeaponArt.js';
import { ClassRegistry } from '../../../../src/data/ClassRegistry.js';
import { Character } from '../../../../src/entities/Character.js';
import type { ItemData } from '../../../../src/types/index.js';
import type { WeaponFamily } from '../../../../src/types/weapons.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { fightHarness } from '../../../helpers/fightHarness.js';
import { CLASSES, MOTION, RAW_MOTION } from '../../../helpers/raIsolation.js';
import { PREVIEW, REMIX_WEAPONS } from '../../../helpers/raPreview.js';

const META = JSON.parse(readFileSync('assets/sprites/battle-fx.json', 'utf-8')) as FxAtlasMeta;
const P = MOTION.projectiles!;
const blank = (): Texture => new Texture({ source: new TextureSource({ width: 1024, height: 1024 }) });
const withArt = (): FxAtlas => { const a = new FxAtlas(); a.set(META, blank()); return a; };
const weaponOf = (family: WeaponFamily): ItemData => [...PREVIEW, ...REMIX_WEAPONS].find((w) => w.family === family)!;

function partyOf(cls: string, weapon: ItemData): PartySpriteView {
  const art = { motion: MOTION, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArt;
  const view = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)! })], art);
  view.weaponOverride.set(0, weapon);
  return view;
}

/** Play one Fight; per frame, the labels on the projectile layer and the flash's texture. */
function fire(cls: string, family: WeaponFamily): { labels: string[]; shot: Container | null; flash: Texture | null }[] {
  const h = fightHarness(() => 0.5, partyOf(cls, weaponOf(family)), true);
  const rows: { labels: string[]; shot: Container | null; flash: Texture | null }[] = [];
  for (let i = 0; i < 600 && h.ctrl.animPhase !== 'round_end'; i++) {
    h.tick();
    const kids = h.layers.fx.spell.children;
    const flash = kids.find((c) => c.label === MUZZLE_LABEL);
    rows.push({ labels: kids.map((c) => c.label), shot: h.ctrl.attack.stage!.projectile, flash: flash instanceof Sprite ? flash.texture : null });
  }
  expect(h.ctrl.animPhase).toBe('round_end');
  return rows;
}

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });
afterEach(() => { fxSource.atlas.set(null, null); });

describe('tf-dzs: the projectile data', () => {
  it('every drawn sprite and the flash name a glyph of battle-fx.json; the arrow is 14 px long, the flash 3 frames', () => {
    expect(Object.keys(P.sprites)).toEqual(['arrow', 'bolt', 'shot']);
    for (const [name, s] of Object.entries(P.sprites)) expect(META.glyphs[s.glyph ?? ''], name).toBeDefined();
    expect(META.glyphs[P.sprites.arrow.glyph!].cell[0] - 2).toBe(14);   // the cell less its clear 1-px border
    expect(META.glyphs[P.flash!.glyph].frames.length).toBe(3);
  });

  it('a family flies its own sprite whichever drawn sprite the move names; the weapon stays the weapon', () => {
    expect(['bow', 'crossbow', 'musket', 'pistol', 'knife'].map((f) => projectileName('arrow', P, f as WeaponFamily)))
      .toEqual(['arrow', 'bolt', 'shot', 'shot', 'arrow']);
    expect(projectileName('shot', P, 'crossbow')).toBe('bolt');
    expect(projectileName('weapon', P, 'crossbow')).toBe('weapon');
    expect(projectileName('arrow', P, null)).toBe('arrow');
  });

  it('the validator refuses an unknown family, sprite or a malformed flash', () => {
    const bad = (p: object, re: RegExp): void => { expect(() => validateWeaponMotion({ ...RAW_MOTION, projectiles: { ...(RAW_MOTION.projectiles as object), ...p } })).toThrow(re); };
    bad({ families: { blunderbuss: 'shot' } }, /projectiles\.families\.blunderbuss/);
    bad({ families: { crossbow: 'dart' } }, /projectiles\.families\.crossbow: expected one of arrow, bolt, shot/);
    bad({ flash: { glyph: 'muzzle', frames: 3, families: ['musket'] } }, /projectiles\.flash/);
    bad({ flash: { glyph: 'muzzle.shot', frames: 0, families: ['musket'] } }, /projectiles\.flash/);
    bad({ flash: { glyph: 'muzzle.shot', frames: 3, families: ['cannon'] } }, /projectiles\.flash\.families/);
  });
});

describe('tf-dzs: the drawn sprite', () => {
  it('with the atlas: a centred sprite of the glyph at the weapons\' scale; without: the bar', () => {
    const drawn = buildProjectile('arrow', P, null, withArt());
    expect(drawn).toBeInstanceOf(Sprite);
    expect(drawn.label).toBe('projectile.arrow');
    expect([(drawn as Sprite).anchor.x, (drawn as Sprite).anchor.y, drawn.scale.x]).toEqual([0.5, 0.5, 1]);
    expect([(drawn as Sprite).texture.frame.width, (drawn as Sprite).texture.frame.height]).toEqual([32, 14]);   // 16 x 7 native, x2
    expect(buildProjectile('arrow', P, null, new FxAtlas())).toBeInstanceOf(Graphics);
    expect(buildProjectile('arrow', P, null)).toBeInstanceOf(Graphics);
  });
});

describe('tf-dzs: in a Fight', () => {
  it('the ranger\'s arrow is the drawn sprite, with no flash', () => {
    fxSource.atlas.set(META, blank());
    const rows = fire('ranger', 'bow');
    const flying = rows.filter((r) => r.shot);
    expect(flying.length).toBeGreaterThan(0);
    expect(flying.every((r) => r.shot instanceof Sprite && r.shot.label === 'projectile.arrow')).toBe(true);
    expect(rows.some((r) => r.labels.includes(MUZZLE_LABEL))).toBe(false);
  });

  it('the rifleman\'s shot is the drawn ball; the flash shows as it leaves, 3 frames of 3, then is gone', () => {
    fxSource.atlas.set(META, blank());
    const rows = fire('rifleman', 'musket');
    const first = rows.findIndex((r) => r.shot);
    expect(rows[first].shot).toBeInstanceOf(Sprite);
    expect(rows[first].shot!.label).toBe('projectile.shot');
    const lit = rows.map((r, i) => (r.labels.includes(MUZZLE_LABEL) ? i : -1)).filter((i) => i >= 0);
    expect(lit).toEqual(Array.from({ length: 9 }, (_, i) => first + i));
    const frames = lit.map((i) => rows[i].flash);
    expect(new Set(frames).size).toBe(3);
    expect([frames[0] === frames[2], frames[3] === frames[5], frames[6] === frames[8], frames[2] === frames[3]]).toEqual([true, true, true, false]);
    expect(rows[rows.length - 1].labels).toEqual([]);
  });

  it('an arquebusier\'s crossbow flies the bolt with no flash; a pistol flashes', () => {
    fxSource.atlas.set(META, blank());
    const bow = fire('arquebusier', 'crossbow');
    expect(bow.find((r) => r.shot)!.shot!.label).toBe('projectile.bolt');
    expect(bow.some((r) => r.labels.includes(MUZZLE_LABEL))).toBe(false);
    expect(fire('arquebusier', 'pistol').some((r) => r.labels.includes(MUZZLE_LABEL))).toBe(true);
  });

  it('without the atlas\'s art: the bar, and no flash', () => {
    const rows = fire('rifleman', 'musket');
    expect(rows.find((r) => r.shot)!.shot).toBeInstanceOf(Graphics);
    expect(rows.some((r) => r.labels.includes(MUZZLE_LABEL))).toBe(false);
  });
});
