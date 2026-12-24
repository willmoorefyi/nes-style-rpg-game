/**
 * Bead tf-iqn: the taut whole flail on a move's hit key never dips under the ground line. The recorded grip of the
 * pendulum's hit key (clockmaker, chronomancer) points down and forward at about y 54, so the 36 to 38 px taut sprite
 * ran 1 to 2 px under the soles, inside the 4 px a rigid weapon may dip (groundRule 'tolerance'). A taut chain takes
 * the rule with no tolerance (groundRule.ts `tautRule`): slid or turned toward level until it rests on the line.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { restOnGround, sinkOf, tautRule } from '../../../../src/scenes/battle/weapon/groundRule.js';
import { placeWeapon, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/remix/items.yaml', 'utf8')) as ItemData[];
const META = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const HEROES = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as { sheets: Record<string, { grips?: Record<string, Grip>; footRow?: number }> };
const M = motion();
/** Every flail with a head and a taut sprite in the atlas. */
const FLAILS = items.filter((i) => i.family === 'flail' && META.weapons[i.id]?.twoStick?.headLength && META.weapons[i.id]?.drawn);
const MOVES: [string, string][] = [['clockmaker', 'pendulum'], ['chronomancer', 'pendulum'], ['cleric', 'lash'], ['paladin', 'lash'],
  ['inquisitor', 'lash'], ['plague_doctor', 'censer_swing']];

function setup(cls: string, move: string, weapon: ItemData) {
  const art = new WeaponArt();
  art.setData(META, blankPage(META.page.w * 2, META.page.h * 2), M);
  const sheet = HEROES.sheets[`${cls}@hw`];
  const key = `mv_${move}_k2`;
  const base = hwSheet();
  const hero = { ...base, id: `${cls}@hw`, footRow: sheet.footRow!, poses: [...base.poses, key], grips: { ...base.grips, [key]: sheet.grips![key] } };
  const body = new Sprite(Texture.EMPTY);
  new Container().addChild(body);
  const view = new HeroWeaponView(body, hero, art);
  view.setWeapon(weapon, { group: M.attackMoves![cls].fallbackGroup!, only: false });
  view.show(key, false, `attack_mv_${move}`);
  return { view, wf: art.frames(weapon)!, floor: (sheet.footRow! + 1) * 2, grip: sheet.grips![key], foot: sheet.footRow! };
}

describe('tf-iqn: the taut flail on a hit key rests on the ground line', () => {
  it('the atlas has flails to test', () => {
    expect(FLAILS.length).toBeGreaterThanOrEqual(2);
  });

  it.each(MOVES)('%s %s k2: no part of any taut flail is below footRow + 1', (cls, move) => {
    for (const w of FLAILS) {
      const { view, wf, floor } = setup(cls, move, w);
      expect(view.sticks.layout, w.id).toBeNull();                           // the hit key: the whole taut sprite
      expect(wf.drawn!.textures, w.id).toContain(view.weapon.texture);
      const box = view.box!;
      expect(box.y + box.height, w.id).toBeLessThanOrEqual(floor);
      expect(view.boxAt(`mv_${move}_k2`, `attack_mv_${move}`), w.id).toEqual(box);   // the lunge's reach reads the same place
    }
  });

  it.each(MOVES.slice(0, 2))('%s pendulum k2: the recorded grip alone would dip (the defect), by less than the rigid tolerance', (cls) => {
    const { wf, grip, foot } = setup(cls, 'pendulum', FLAILS[0]);
    const frames = wf.drawn!.frames;
    const raw = placeWeapon(grip, frames, 2)!;
    const sink = sinkOf(raw.y / 2, frames[raw.index], foot);
    expect(sink).toBeGreaterThan(0);
    expect(sink).toBeLessThanOrEqual(M.groundRule!.tolerance);
    expect(restOnGround(raw, frames, 2, foot, M.groundRule)).toBe(raw);      // the rigid rule leaves it
    const rested = restOnGround(raw, frames, 2, foot, tautRule(M.groundRule));
    expect(sinkOf(rested.y / 2, frames[rested.index], foot)).toBeLessThanOrEqual(0);
    expect(Math.abs(rested.index - raw.index)).toBeLessThanOrEqual(1);       // one art step at most: the wrist is not broken
  });

  it('a rigid weapon keeps its 4 px: the taut rule is the flail\'s alone', () => {
    expect(tautRule(M.groundRule)).toEqual({ ...M.groundRule!, tolerance: 0 });
    expect(tautRule(undefined)).toBeUndefined();
    expect(M.groundRule!.tolerance).toBe(4);
  });
});
