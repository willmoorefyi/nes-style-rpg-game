/**
 * Pass HW, D-HW45 (docs/HERO_WEAPON_PLAN.md): the two-stick nunchaku. On every frame but the flail keys the weapon
 * is a held stick, a chain and a second stick that hangs (never beside the held one); on READY the second stick is
 * tucked behind the body. The placement maths (twoStick.ts), the data (weapon-motion.yaml `twoStick`, the committed
 * weapon atlas) and the layering in the hero's layer (HeroWeaponView + TwoStickSprites).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { HANG_UP, hangAngle, stickDir, stickTopLeft, twoStickApplies, twoStickLayout } from '../../../../src/scenes/battle/weapon/twoStick.js';
import type { Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const item = (id: string) => items.find((i) => i.id === id)!;
const META = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const cfg = motion().twoStick!;
const STICK = { reach: 11.5, length: 16 };
const grip = (x: number, y: number, a: number, z: 'front' | 'back' = 'front'): Grip => ({ x, y, a, angle: a * 11.25, z });

describe('D-HW45: the two-stick placement (pure)', () => {
  it('applies to the nunchaku on every frame but the flail keys', () => {
    expect(twoStickApplies(cfg, 'nunchaku', 'ready')).toBe(true);
    expect(twoStickApplies(cfg, 'nunchaku', 'walk_a')).toBe(true);
    expect(twoStickApplies(cfg, 'nunchaku', 'flail_b1')).toBe(true);        // it leaves READY: no drawn frame
    for (const f of ['flail_wind', 'flail_whirl', 'flail_snap', 'flail_b2', 'flail_b3']) expect(twoStickApplies(cfg, 'nunchaku', f), f).toBe(false);
    expect(twoStickApplies(cfg, 'sword', 'ready')).toBe(false);
    expect(twoStickApplies(undefined, 'nunchaku', 'ready')).toBe(false);
  });

  it('a stick points left at 0, up at 8, right at 16, down at 24', () => {
    for (const [a, x, y] of [[0, -1, 0], [8, 0, -1], [16, 1, 0], [24, 0, 1]]) {
      expect(stickDir(a)[0]).toBeCloseTo(x);
      expect(stickDir(a)[1]).toBeCloseTo(y);
    }
  });

  it('the second stick hangs straight down from the chain, forward of and below the held tip', () => {
    const lay = twoStickLayout(cfg, 'monk', 'walk_a', grip(30, 40, 0), STICK, 77);
    expect(lay.tuck).toBe(false);
    expect(lay.held).toMatchObject({ x: 30, y: 40, a: 0, z: 'front' });
    expect(lay.second).toEqual({ a: HANG_UP, end: [30 - 11.5 - cfg.hang.forward, 40 + cfg.hang.drop], z: 'front' });
    expect(lay.linkZ).toBe('front');
    expect(lay.links.length).toBeGreaterThanOrEqual(1);
    for (const [x, y] of lay.links) {            // every link strictly between the held tip and the second stick's top
      expect(x).toBeLessThan(18.5);
      expect(x).toBeGreaterThan(lay.second.end[0]);
      expect(y).toBeGreaterThan(40);
    }
  });

  it('invariant: the hanging stick never lies beside the held one (no sandwich), on every hold angle', () => {
    for (let a = 0; a < 32; a++) {
      const g = grip(40, 40, a);
      const lay = twoStickLayout(cfg, 'thief', 'victory', g, STICK, undefined);
      const [dx, dy] = stickDir(a);
      const tipX = 40 + dx * STICK.reach;
      // the second stick is a vertical line at end.x from end.y down; the held one runs fist -> tip
      const sx = lay.second.end[0];
      expect(lay.second.a, `angle ${a}`).toBe(HANG_UP);
      // outside the held stick's whole x span by at least 4 px (two outlines and a gap), or wholly below its tip
      const clear = Math.max(Math.min(40, tipX) - sx, sx - Math.max(40, tipX));
      const below = dy > 0 && lay.second.end[1] > 40 + dy * STICK.reach;
      expect(clear >= 4 || below, `angle ${a}: clear ${clear}`).toBe(true);
    }
  });

  it('a hanging stick that would pass the floor leans forward until its butt rests on it', () => {
    expect(hangAngle(40, 16, 77)).toBe(HANG_UP);
    expect(hangAngle(40, 16, undefined)).toBe(HANG_UP);
    const a = hangAngle(66, 16, 77);
    expect(a).toBeLessThan(HANG_UP);
    expect(66 + 16 * -stickDir(a)[1]).toBeLessThanOrEqual(77);
    expect(66 + 16 * -stickDir(a + 1)[1]).toBeGreaterThan(77);            // the smallest lean that fits
    const lay = twoStickLayout(cfg, 'monk', 'kneel', grip(10, 50, 24), STICK, 77);
    expect(lay.second.a).toBeLessThan(HANG_UP);
  });

  it('places a stick frame so that its chain end is on the point', () => {
    const frames = META.weapons.wooden_nunchaku.frames;
    for (const a of [0, 5, 8, 24, 30]) {
      const [x, y] = stickTopLeft(frames, a, [50, 20], STICK.reach);
      const [dx, dy] = stickDir(a);
      expect(x + frames[a][4] + dx * STICK.reach).toBeCloseTo(50);
      expect(y + frames[a][5] + dy * STICK.reach).toBeCloseTo(20);
    }
  });

  it('READY tucks: held upright in front, the chain to the pit, the second stick behind the body', () => {
    for (const cls of ['monk', 'master', 'ninja']) {
      const row = cfg.tuck!.classes[cls];
      for (const frame of ['ready', 'idle_b']) {
        const lay = twoStickLayout(cfg, cls, frame, grip(22, 45, 5, 'back'), STICK, 77);
        expect(lay.tuck, `${cls} ${frame}`).toBe(true);
        expect(lay.held).toMatchObject({ a: row.hold, angle: 90, z: 'front' });
        expect(lay.linkZ).toBe('front');
        expect(lay.second).toEqual({ a: row.a, end: row.stick, z: 'back' });
        expect(lay.links[lay.links.length - 1]).toEqual(row.pit);       // the chain ends on the pit
        expect(lay.links[0][1]).toBeLessThan(45 - 9);                    // and starts by the upright stick's tip
      }
      expect(twoStickLayout(cfg, cls, 'ready_gauge', grip(10, 19, 11), STICK, 77).tuck).toBe(false);
    }
    expect(twoStickLayout(cfg, 'thief', 'ready', grip(22, 45, 5), STICK, 77).tuck).toBe(false);   // no row: it hangs
  });
});

describe('D-HW45: the data', () => {
  it('both nunchaku carry one stick at 32 angles, a link and the stick measures', () => {
    for (const id of ['wooden_nunchaku', 'iron_nunchaku']) {
      const e = META.weapons[id];
      expect(e.frames).toHaveLength(32);
      expect(new Set(e.frames.map((f) => f.join())).size, id).toBe(32);     // 32 turned frames, not `rest` 32 times
      expect(e.twoStick).toMatchObject(STICK);
      expect(e.twoStick!.link.slice(2)).toEqual([3, 3, 1.5, 1.5]);
      expect(Object.keys(e.named!).sort()).toEqual(['rest', 'snap', 'whirl_a', 'whirl_b', 'wind']);
    }
  });

  it('the tucked stick passes the back of each class by a few px (read on the committed READY frame)', () => {
    // the back edge of the READY body at the stick's row, read at 6x when the points were chosen (D-HW45)
    const back: Record<string, number> = { monk: 51, master: 59, ninja: 55, ranger: 57, beastmaster: 54, summoner: 57, rifleman: 58, samurai: 58, duelist: 54, sky_captain: 67, witch_hunter: 50, inquisitor: 56, dancer_hero: 51, blade_dancer: 56, tinker: 54, machinist: 53 };   // pass RA: the ranger's and the beastmaster pair's own sheets
    for (const [cls, row] of Object.entries(cfg.tuck!.classes)) {
      const [dx] = stickDir(row.a);
      const butt = row.stick[0] - dx * STICK.length;
      expect(butt - back[cls], cls).toBeGreaterThanOrEqual(3);
      expect(row.stick[0], cls).toBeLessThan(back[cls]);                   // its chain end is hidden behind the body
    }
  });

  it('the validator refuses a bad twoStick block', () => {
    const raw = () => parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8'));
    const bad = (edit: (t: Record<string, unknown>) => void) => () => {
      const d = raw();
      edit(d.twoStick);
      validateWeaponMotion(d);
    };
    expect(bad((t) => { t.families = ['nunchuck']; })).toThrow(/twoStick.families/);
    expect(bad((t) => { t.step = 0; })).toThrow(/twoStick.step/);
    expect(bad((t) => { t.hang = { forward: 6 }; })).toThrow(/twoStick.hang/);
    expect(bad((t) => { (t.tuck as { classes: Record<string, unknown> }).classes.monk = { hold: 40, a: 0, pit: [1, 1], stick: [1, 1] }; }))
      .toThrow(/twoStick.tuck.classes.monk/);
    expect(bad((t) => { t.sway = 1; })).toThrow(/unknown key/);
  });
});

function setup(cls: string, z: 'front' | 'back' = 'front') {
  const art = new WeaponArt();
  art.setData(META, blankPage(META.page.w * 2, META.page.h * 2), motion());
  const base = hwSheet();
  const g = { x: 22, y: 45, angle: 56.25, a: 5, z, hand: 'n' as const };
  const hero = { ...base, id: `${cls}@hw`, grips: { ...base.grips, ready: g, victory: g, flail_snap: g } };
  const layer = new Container();
  const under = new Sprite(Texture.EMPTY);
  const body = new Sprite(Texture.EMPTY);
  layer.addChild(under, body);
  const view = new HeroWeaponView(body, hero, art);
  return { view, art, layer, body, under };
}

describe('D-HW45: the layers in the hero layer', () => {
  it('READY: the tucked stick under the body, the held stick over it, the chain over the stick, the fist on top', () => {
    const { view, art, layer, body, under } = setup('monk');
    view.setWeapon(item('wooden_nunchaku'));
    view.show('ready', false);
    const wf = art.frames(item('wooden_nunchaku'))!;
    const at = (c: Container) => layer.children.indexOf(c);
    expect(view.weapon.texture).toBe(wf.textures[8]);                       // held upright
    expect(view.sticks.second.texture).toBe(wf.textures[cfg.tuck!.classes.monk.a]);
    expect(at(under)).toBeLessThan(at(view.sticks.second));
    expect(at(view.sticks.second)).toBeLessThan(at(body));
    expect(at(body)).toBeLessThan(at(view.weapon));
    expect(at(view.weapon)).toBeLessThan(at(view.sticks.chain));
    expect(at(view.sticks.chain)).toBeLessThan(at(view.fist));
    expect(view.sticks.chain.children.length).toBeGreaterThanOrEqual(3);
    expect(view.sticks.chain.children.every((c) => (c as Sprite).texture === wf.twoStick!.texture)).toBe(true);
  });

  it('any other frame: the held stick at the grip angle, the chain and the hanging stick over it, under the fist', () => {
    for (const z of ['front', 'back'] as const) {
      const { view, art, layer, body } = setup('monk', z);
      view.setWeapon(item('iron_nunchaku'));
      view.show('victory', false);
      const wf = art.frames(item('iron_nunchaku'))!;
      const at = (c: Container) => layer.children.indexOf(c);
      expect(view.weapon.texture).toBe(wf.textures[5]);
      expect(view.sticks.second.texture).toBe(wf.textures[HANG_UP]);
      expect(at(view.weapon)).toBeLessThan(at(view.sticks.chain));
      expect(at(view.sticks.chain)).toBeLessThan(at(view.sticks.second));
      expect(at(view.sticks.second)).toBeLessThan(at(view.fist));
      // the hand rules may move the grip's layer (weaponHands): the sticks sit on the held stick's layer either way
      if (view.z === 'front') expect(at(body)).toBeLessThan(at(view.weapon));
      else expect(at(view.fist)).toBeLessThan(at(body));
      expect(view.sticks.layout!.second.z).toBe(view.z);
    }
  });

  it('a class without a tuck row hangs the stick on READY; stone uses the stone art', () => {
    const { view, art } = setup('warrior');
    view.setWeapon(item('wooden_nunchaku'));
    view.show('ready', true);
    const wf = art.frames(item('wooden_nunchaku'))!;
    expect(view.weapon.texture).toBe(wf.stone[5]);
    expect(view.sticks.second.texture).toBe(wf.stone[HANG_UP]);
    expect((view.sticks.chain.children[0] as Sprite).texture).toBe(wf.twoStick!.stone);
  });

  it('the flail keys keep their drawn frame, and no other weapon gets the extra sprites', () => {
    const { view, art, layer } = setup('monk');
    view.setWeapon(item('wooden_nunchaku'));
    view.show('ready', false);
    view.show('flail_snap', false);
    expect(view.weapon.texture).toBe(art.frames(item('wooden_nunchaku'))!.named!.textures.snap);
    expect(view.sticks.layout).toBeNull();
    expect(layer.children).not.toContain(view.sticks.second);
    expect(layer.children).not.toContain(view.sticks.chain);
    view.setWeapon(item('long_sword'));
    view.show('ready', false);
    expect(view.sticks.layout).toBeNull();
    expect(layer.children).toHaveLength(5);                                  // under, body, weapon, bar, fist
  });

  it('the sticks follow the body and the extent takes the second stick in', () => {
    const { view, body } = setup('monk');
    view.setWeapon(item('wooden_nunchaku'));
    view.show('victory', false);
    body.position.set(100, 60);
    body.alpha = 0.5;
    body.scale.set(-1, 1);                                                   // the run-away mirror
    for (const s of [view.sticks.second, view.sticks.chain]) {
      s.onRender?.(undefined as never);
      expect(s.visible).toBe(true);
      expect(s.alpha).toBe(0.5);
      expect([s.x, s.y, s.scale.x]).toEqual([100, 60, -1]);
    }
    const lay = view.sticks.layout!;
    const ext = view.extent({ x: 100, y: 100, width: 1, height: 1 });
    expect(ext.x).toBeLessThanOrEqual(lay.second.end[0] * 2);                // the hanging stick, left of the point
    expect(ext.y + ext.height).toBeGreaterThanOrEqual((lay.second.end[1] + 15) * 2);
    body.visible = false;
    view.sticks.second.onRender?.(undefined as never);
    expect(view.sticks.second.visible).toBe(false);
  });
});
