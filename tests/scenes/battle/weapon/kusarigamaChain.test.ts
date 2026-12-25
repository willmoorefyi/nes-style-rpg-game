/**
 * Factory bead tf-cmc: the kusarigama is handle (the sickle), chain and head (the weight), as the flails are since
 * pass RW. Its drawn chain loops back under the handle, so the cutter splits a box (weapons.yaml `chain.under`), and
 * the chain leaves the handle's butt, behind the fist: a negative `twoStick.reach`. At rest the weight hangs clear
 * of the fist, forward of it; a weapon with a head never tucks (a ninja has a nunchaku tuck row).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { chainSwingLayout } from '../../../../src/scenes/battle/weapon/chainSwing.js';
import { stickDir, twoStickLayout } from '../../../../src/scenes/battle/weapon/twoStick.js';
import type { Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/remix/items.yaml', 'utf8')) as ItemData[];
const META = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const HEROES = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as { sheets: Record<string, { grips?: Record<string, Grip>; footRow?: number }> };
const M = motion();
const cfg = M.twoStick!;
const KUSARIGAMA = items.filter((i) => i.family === 'kusarigama');
const KUSA = { reach: -7.2, length: 36, head: { length: 8 } };
const grip = (x: number, y: number, a: number, z: 'front' | 'back' = 'front'): Grip => ({ x, y, a, angle: a * 11.25, z });

function setup(cls: string, weapon: ItemData, frame = 'ready') {
  const art = new WeaponArt();
  art.setData(META, blankPage(META.page.w * 2, META.page.h * 2), M);
  const sheet = HEROES.sheets[`${cls}@hw`];
  const base = hwSheet();
  const hero = { ...base, id: `${cls}@hw`, footRow: sheet.footRow!, grips: { ...base.grips, [frame]: sheet.grips![frame] } };
  const layer = new Container();
  const body = new Sprite(Texture.EMPTY);
  layer.addChild(body);
  const view = new HeroWeaponView(body, hero, art);
  view.setWeapon(weapon);
  view.show(frame, false, 'idle');
  return { view, wf: art.frames(weapon)!, grip: sheet.grips![frame], layer };
}

describe('tf-cmc: the kusarigama\'s atlas rows', () => {
  it('the three kusarigama carry a head at 32 angles, a link, the whole sprite as the taut set, and a chain at the butt', () => {
    expect(KUSARIGAMA.map((i) => i.id)).toEqual(['kusarigama', 'shadow_chain', 'orochi']);
    for (const { id } of KUSARIGAMA) {
      const e = META.weapons[id];
      const t = e.twoStick!;
      expect([t.head?.length, t.headStone?.length, e.drawn?.length, e.drawnStone?.length], id).toEqual([32, 32, 32, 32]);
      expect(t.link.slice(2, 4), id).toEqual([3, 3]);
      expect(t.reach, id).toBeLessThan(0);                       // the butt lies behind the fist
      expect(t.reach, id).toBeGreaterThan(-12);
      expect(t.headLength, id).toBeGreaterThanOrEqual(6);
      // the handle (the sickle without its chain) is lower than the whole sprite, level: the loop is cut away
      expect(e.frames[0][3], id).toBeLessThan(e.drawn![0][3]);
      // the head is the weight alone: far smaller than the handle
      expect(t.head![0][2] * t.head![0][3], id).toBeLessThan(e.frames[0][2] * e.frames[0][3] / 4);
    }
  });
});

describe('tf-cmc: a chain at the butt (pure)', () => {
  it('the chain starts behind the fist and the weight hangs clear of the fist, forward of it and below the butt, on every hold angle', () => {
    for (let a = 0; a < 32; a++) {
      const g = grip(30, 30, a);
      const lay = twoStickLayout(cfg, 'barbarian', 'victory', g, KUSA, undefined);
      const [dx, dy] = stickDir(a);
      const butt = [g.x - dx * 7.2, g.y - dy * 7.2];
      expect(lay.second.end[0], `angle ${a}`).toBeLessThanOrEqual(g.x - cfg.hang.clear);
      expect(lay.second.end[1], `angle ${a}`).toBeCloseTo(butt[1] + cfg.hang.drop, 5);
      expect(lay.second.a, `angle ${a}`).toBe(8);                 // it hangs: its chain end up
      expect(lay.links.length, `angle ${a}`).toBeGreaterThanOrEqual(1);
    }
  });

  it('a positive reach is laid out as before (the flail: forward of the tip, or past it when the handle points back)', () => {
    const flail = { reach: 15.5, length: 22, head: { length: 9 } };
    expect(twoStickLayout(cfg, 'cleric', 'victory', grip(30, 30, 0), flail, undefined).second.end).toEqual([30 - 15.5 - cfg.hang.forward, 30 + cfg.hang.drop]);
    expect(twoStickLayout(cfg, 'cleric', 'victory', grip(30, 30, 16), flail, undefined).second.end[0]).toBeCloseTo(30 + 15.5 + cfg.hang.forward, 5);
  });

  it('on a move\'s key the weight trails the butt, not the blade: the other way from a flail\'s head', () => {
    const before = grip(30, 30, 8);
    const g = grip(30, 30, 0);                                   // the blade came down from up to level, forward
    const kusa = chainSwingLayout(cfg, g, before, KUSA, undefined)!;
    const flail = chainSwingLayout(cfg, g, before, { reach: 15.5, length: 22, head: { length: 9 } }, undefined)!;
    expect(kusa.links.length).toBeGreaterThanOrEqual(1);
    // the flail's head lies behind and above the tip's path (toward where the tip was); the weight on the butt's side
    expect(flail.second.end[0]).toBeLessThan(g.x);
    expect(kusa.second.end[0]).toBeGreaterThan(g.x);
  });
});

describe('tf-cmc: in the hero layer', () => {
  it.each(['ninja', 'barbarian', 'berserker'])('%s at READY: the sickle in the fist, links and the hanging weight; no tuck', (cls) => {
    for (const w of KUSARIGAMA) {
      const { view, wf, grip: g, layer } = setup(cls, w);
      const lay = view.sticks.layout;
      expect(lay, w.id).not.toBeNull();
      expect(lay!.tuck, w.id).toBe(false);
      expect(view.sticks.second.texture, w.id).toBe(wf.twoStick!.head!.textures[lay!.second.a]);
      expect(view.sticks.chain.children.length, w.id).toBeGreaterThanOrEqual(1);
      expect(lay!.second.end[0], w.id).toBeLessThanOrEqual(g.x - cfg.hang.clear);
      expect(layer.children, w.id).toContain(view.sticks.second);
    }
  });

  it('a strike frame shows the whole taut sprite and no chain', () => {
    const { view, wf } = setup('ninja', KUSARIGAMA[0], 'slash_strike');
    expect(view.sticks.layout).toBeNull();
    expect(wf.drawn!.textures).toContain(view.weapon.texture);
    expect(wf.textures).not.toContain(view.weapon.texture);
  });
});
