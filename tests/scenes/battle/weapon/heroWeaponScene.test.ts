/**
 * Pass HW P1 (docs/HERO_WEAPON_PLAN.md 2.9 reader table): the weapon overlay on the party sprites, on fixtures of the
 * atlas contract. A warrior with a staff shows the staff, bare hands none; a sheet without grips is unchanged; stone,
 * the KO fade and a tint reach the weapon; the late-art swap keeps it; the slicing of a native `cols` sheet.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Graphics, Sprite, Texture } from 'pixi.js';
import { Character } from '../../../../src/entities/Character.js';
import { characterAtlas, BATTLE_POSES, type BattleFrames } from '../../../../src/rendering/CharacterAtlas.js';
import { WeaponArt } from '../../../../src/rendering/WeaponArt.js';
import { heroTexPx, setNativePages } from '../../../../src/rendering/heroSheet.js';
import { setWeaponOverlay } from '../../../../src/core/weaponOverlay.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { heroLead, heroMinY } from '../../../../src/scenes/battle/heroBody.js';
import { setTint } from '../../../../src/scenes/battle/actorTint.js';
import { stoneTextures } from '../../../../src/scenes/battle/fx/stoneTextures.js';
import { testClass } from '../../../helpers/testUtils.js';
import { HW_POSES, WEAPON_META, blankPage, hwMeta, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';
import { isRodClass } from '../../../helpers/hwRodClasses.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string): ItemData => items.find((i) => i.id === id)!;

function hwArt(): BattleFrames {
  const hero = hwSheet();
  return { frames: BATTLE_POSES.map((p) => hero.textures[Math.max(0, hero.poses.indexOf(p))]), scale: 2, cell: [80, 80], footRow: 76, hero };
}

function weaponArt(ok = true): WeaponArt {
  const wa = new WeaponArt();
  wa.setData(ok ? WEAPON_META : null, ok ? blankPage(1280, 64) : null, motion());
  return wa;
}

function setup(weapon: string | null, opts: { art?: BattleFrames | null; wa?: WeaponArt } = {}) {
  const char = new Character({ name: 'WARR', classData: testClass('warrior') });
  if (weapon) char.equip('weapon', item(weapon));
  vi.spyOn(characterAtlas, 'getBattleFrames').mockReturnValue(opts.art === undefined ? hwArt() : opts.art);
  const layer = new Container();
  const view = new PartySpriteView([char], opts.wa ?? weaponArt());
  view.create(layer);
  return { view, layer, body: view.sprites[0] as Sprite };
}

const render = (layer: Container): void => {
  for (const c of layer.children) c.onRender?.(undefined as never);
};

beforeEach(() => setWeaponOverlay(true));
afterEach(() => { setWeaponOverlay(null); vi.restoreAllMocks(); });

describe('pass HW: the weapon overlay on a party sprite', () => {
  // hw-weapons-v4 (H8, user 2026-12-13: the screen-left hand is behind the body, the screen-right hand in front): these
  // two tests pinned the layer of the fixture's recorded grips (READY front, defend back); the layer now follows the
  // animation's weapon hand (weapon-motion.yaml weaponHands: the warrior's idle in the lead hand, defend in the rear).
  it('a warrior with a staff shows the staff at the ready grip, behind the body (the lead hand, H8), no fist over it', () => {
    const { view, layer, body } = setup('staff');
    view.show(0, 'ready', false);
    const w = view.weaponView(0)!;
    expect(w.weapon.visible).toBe(true);
    const order = layer.children;
    expect(order.indexOf(w.weapon)).toBeLessThan(order.indexOf(body));
    expect(w.fist.visible).toBe(false);
    expect(w.weapon.texture.frame.y).toBe(16 * 2);                 // the staff's frame, page px x2
  });
  it('a rear-hand frame (defend) draws the weapon over the body (H8); a gripless frame (hurt) shows none', () => {
    const { view, layer, body } = setup('long_sword');
    view.frameOverride.set(0, 'defend');
    view.show(0, 'ready', false);
    const w = view.weaponView(0)!;
    // D-HW42b: a rod class holds the weapon in the lead hand on every frame (weaponHands: lead everywhere), so the
    // warrior's defend now draws it behind the body, as READY does; a solver class keeps the rear hand in front.
    if (isRodClass('warrior')) expect(layer.children.indexOf(w.weapon)).toBeLessThan(layer.children.indexOf(body));
    else expect(layer.children.indexOf(w.weapon)).toBeGreaterThan(layer.children.indexOf(body));
    view.frameOverride.delete(0);
    view.show(0, 'hurt', false);
    render(layer);
    expect(w.weapon.visible).toBe(false);
  });
  it('bare hands: no weapon; the attack plays the punch keys', () => {
    const { view, body } = setup(null);
    view.show(0, 'attack', false);
    expect(view.weaponView(0)!.weapon.visible).toBe(false);
    expect(view.frameName(0, 'attack')).toBe('punch_jab');
    const jab = HW_POSES.indexOf('punch_jab');
    expect([body.texture.frame.x, body.texture.frame.y]).toEqual([(jab % 24) * 160, Math.floor(jab / 24) * 160]);
  });
  it('the attack poses follow the weapon: a sword strikes with slash_strike, a great sword and a staff (D-HW43) on the heavy keys', () => {
    const { view } = setup('long_sword');
    expect(view.frameName(0, 'attack')).toBe('slash_strike');
    view.weaponOverride.set(0, item('giant_sword'));
    expect(view.frameName(0, 'atk_wind2')).toBe('heavy_raise');
    view.weaponOverride.set(0, item('staff'));
    expect(view.frameName(0, 'attack')).toBe('heavy_strike');
  });
  it('a sheet without grips (an old sheet) gets no weapon view and plays its core poses', () => {
    const tex = BATTLE_POSES.map(() => new Texture());
    const { view, body } = setup('long_sword', { art: { frames: tex, scale: 2, cell: [80, 80], footRow: 76 } });
    view.show(0, 'attack', false);
    expect(view.weaponView(0)).toBeNull();
    expect(body.texture).toBe(tex[1]);
  });
  it('the overlay off: no weapon view even on a redrawn sheet', () => {
    setWeaponOverlay(false);
    const { view } = setup('long_sword');
    expect(view.weaponView(0)).toBeNull();
  });
  it('stone: the weapon takes its stone frames; KO fade, tint and the mirror carry over on render', () => {
    const { view, layer, body } = setup('long_sword');
    view.show(0, 'ready', true);
    const w = view.weaponView(0)!;
    expect(w.weapon.texture.frame.y).toBe(8 * 2);                  // the stone row
    expect(stoneTextures.coloured(body.texture).frame.x).toBe(0);    // the ready column (no canvas here: the grey copy is itself)
    body.alpha = 0.3;
    setTint(body, 'status', 0x8080ff);
    body.scale.x = -1;
    render(layer);
    expect(w.weapon.alpha).toBe(0.3);
    expect(w.weapon.tint).toBe(body.tint);
    expect(w.weapon.scale.x).toBe(-1);
  });
  it('the weapon sits at the body point of its placement after a lunge', () => {
    const { view, layer, body } = setup('long_sword');
    view.frameOverride.set(0, 'slash_strike');
    view.show(0, 'ready', false);
    body.position.set(500, 300);
    render(layer);
    const w = view.weaponView(0)!;
    expect(w.weapon.x - w.weapon.pivot.x).toBe(500 + (20 - 26) * 2);
    expect(w.weapon.y - w.weapon.pivot.y).toBe(300 + (44 - 3) * 2);
  });
  it('the late-art swap keeps the weapon on the new body sprite', () => {
    const char = new Character({ name: 'WARR', classData: testClass('warrior') });
    char.equip('weapon', item('long_sword'));
    const spy = vi.spyOn(characterAtlas, 'getBattleFrames').mockReturnValue(null);
    const layer = new Container();
    const view = new PartySpriteView([char], weaponArt());
    view.create(layer);
    expect(view.sprites[0]).toBeInstanceOf(Graphics);
    spy.mockReturnValue(hwArt());
    view.upgrade((i, next) => { layer.addChild(next); layer.removeChild(view.sprites[i]); view.sprites[i] = next; });
    view.show(0, 'ready', false);
    expect(view.weaponView(0)!.weapon.visible).toBe(true);
    expect(view.weaponView(0)!.weapon.parent).toBe(layer);
  });
  it('a missing weapon atlas draws a placeholder bar; a weapon without art a family stand-in', () => {
    const err = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    const { view } = setup('short_sword');
    view.show(0, 'ready', false);
    expect(view.weaponView(0)!.weapon.visible).toBe(true);        // long_sword stands in
    expect(err).toHaveBeenCalledTimes(1);
    const off = setup('long_sword', { wa: weaponArt(false) });
    off.view.show(0, 'ready', false);
    expect(off.view.weaponView(0)!.weapon.visible).toBe(false);
    expect(off.view.weaponView(0)!.bar.visible).toBe(true);
  });
});

describe('pass HW: the lunge reach and the top clamp read the weapon box', () => {
  it('a sword reaching past the body leads the reach; a raised weapon lowers the top clamp', () => {
    const { view, body } = setup('long_sword');
    body.position.set(1000, 300);
    view.show(0, 'ready', false);
    expect(heroLead(body)).toBe(1000 + (20 - 26) * 2);            // the contact frame (slash_strike) box
    view.weaponOverride.set(0, item('giant_sword'));
    view.frameOverride.set(0, 'heavy_raise');
    view.show(0, 'ready', false);
    expect(heroMinY(body, 100)).toBeGreaterThan(100);
  });
  it('without the overlay, the reach is the body edge', () => {
    setWeaponOverlay(false);
    const { body } = setup('long_sword');
    body.position.set(1000, 300);
    expect(heroLead(body)).toBe(1000);
  });
});

describe('pass HW: native @hw sheets on the atlas', () => {
  it('slices frame i at column i % cols of band row row + i / cols, the fist on the fist rows', () => {
    const s = hwSheet();
    const i = 30;
    expect(s.textures[i].frame.x).toBe((i % 24) * 160);
    expect(s.textures[i].frame.y).toBe(Math.floor(i / 24) * 160);
    const fi = HW_POSES.indexOf('slash_strike');
    expect(s.fists[fi]?.frame.y).toBe((Math.ceil(HW_POSES.length / 24) + Math.floor(fi / 24)) * 160);
    expect(s.fists[HW_POSES.indexOf('defend')]).toBeNull();      // a back grip has no fist patch
    expect(s.fists[HW_POSES.indexOf('down')]).toBeNull();
  });
  it('a native page draws at the atlas scale; heroTexPx reads its page px', () => {
    const page = blankPage(1920, 960);
    setNativePages(hwMeta(), [null, page]);
    expect(page.source.resolution).toBe(0.5);
    expect(page.source.width).toBe(3840);
    expect(heroTexPx(page, 160)).toBe(80);
    expect(heroTexPx(new Texture(), 160)).toBe(160);
  });
});
