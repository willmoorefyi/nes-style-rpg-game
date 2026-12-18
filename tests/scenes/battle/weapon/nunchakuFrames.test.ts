/**
 * Pass HW P2 (docs/HERO_WEAPON_PLAN.md 2.5): the nunchaku is drawn per frame, never rotated. `rest` on every non-flail
 * gripping key and flail_b1 (it leaves READY), `wind` on flail_wind, `whirl_a` / `whirl_b` alternating every WHIRL_STEP render frames on
 * flail_whirl, `snap` on flail_snap / flail_b2 / flail_b3; each placed by its own grip point.
 * D-HW45: `rest` is what an atlas entry WITHOUT `twoStick` shows (this fixture); the committed nunchaku carry it and
 * draw two sticks and a chain on every non-flail frame (twoStick.test.ts), the flail keys as here.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { NUNCHAKU_FRAMES, WHIRL_STEP, namedFrame, placeNamed, type WeaponFrame } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { WEAPON_META, blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const nunchaku = items.find((i) => i.id === 'iron_nunchaku')!;

/** Named frame j: a (10 + j) x 12 box at (j * 40, 32), its grip at (2 + j, 6). */
const named = Object.fromEntries(NUNCHAKU_FRAMES.map((f, j) => [f, [j * 40, 32, 10 + j, 12, 2 + j, 6] as WeaponFrame]));
const META: WeaponAtlasMeta = {
  ...WEAPON_META,
  weapons: {
    ...WEAPON_META.weapons,
    iron_nunchaku: { shape: 'nunchaku', frames: Array(32).fill(named.rest), stone: Array(32).fill(named.rest), named, namedStone: named },
  },
};

function setup() {
  const art = new WeaponArt();
  art.setData(META, blankPage(1280, 64), motion());
  const base = hwSheet();
  const grip = { x: 30, y: 40, angle: 90, a: 8, z: 'front' as const, hand: 'n' as const };
  const hero = { ...base, grips: { ...base.grips, flail_wind: grip, flail_whirl: grip, flail_snap: grip, flail_b2: grip } };
  const layer = new Container();
  const body = new Sprite(Texture.EMPTY);
  layer.addChild(body);
  const view = new HeroWeaponView(body, hero, art);
  view.setWeapon(nunchaku);
  return { view, art, grip };
}

describe('pass HW P2: nunchaku named frames', () => {
  it('maps every hero frame onto its drawn frame', () => {
    expect(namedFrame('ready')).toBe('rest');
    expect(namedFrame('slash_strike')).toBe('rest');
    expect(namedFrame('flail_wind')).toBe('wind');
    expect(namedFrame('flail_b1')).toBe('rest');
    expect(namedFrame('flail_snap')).toBe('snap');
    expect(namedFrame('flail_b2')).toBe('snap');
    expect(namedFrame('flail_b3')).toBe('snap');
    expect(namedFrame('flail_whirl', 0)).toBe('whirl_a');
    expect(namedFrame('flail_whirl', WHIRL_STEP)).toBe('whirl_b');
    expect(namedFrame('flail_whirl', 2 * WHIRL_STEP)).toBe('whirl_a');
  });

  it('places a named frame by its own grip point, with no angle', () => {
    const p = placeNamed({ x: 30, y: 40, angle: 0, z: 'front' }, named.snap, 2);
    expect(p).toMatchObject({ index: -1, x: (30 - named.snap[4]) * 2, y: (40 - named.snap[5]) * 2, z: 'front' });
  });

  it('without two-stick art the ready key shows rest; the snap shows snap; the whirl alternates while it holds', () => {
    const { view, art, grip } = setup();
    const wf = art.frames(nunchaku)!;
    view.show('ready', false);
    expect(view.weapon.texture).toBe(wf.named!.textures.rest);
    view.show('flail_snap', false);
    expect(view.weapon.texture).toBe(wf.named!.textures.snap);
    expect(view.box).toMatchObject({ x: (grip.x - named.snap[4]) * 2, width: named.snap[2] * 2 });
    view.show('flail_whirl', false);
    const seen: Texture[] = [];
    for (let i = 0; i < 4 * WHIRL_STEP; i++) {
      seen.push(view.weapon.texture);
      view.weapon.onRender?.(undefined as never);
    }
    expect(new Set(seen)).toEqual(new Set([wf.named!.textures.whirl_a, wf.named!.textures.whirl_b]));
    view.show('flail_snap', false);
    view.weapon.onRender?.(undefined as never);
    view.weapon.onRender?.(undefined as never);
    view.weapon.onRender?.(undefined as never);
    expect(view.weapon.texture).toBe(wf.named!.textures.snap);
  });
});
