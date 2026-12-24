/**
 * RA-I-222 (docs/REMIX_ATTACK_OPEN_ISSUES.md): a flail on a move's keys. The whole taut sprite shows on the hit key
 * only; on every other key and bridge the handle follows the hand and the head swings on its link, trailing the
 * handle's turn, off the handle's line and never under the floor. The maths (chainSwing.ts), the data
 * (weapon-motion.yaml `twoStick.swing`, the six classes' moves, the committed atlases) and the view.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { chainSwingLayout, headSet, swingFrom, turnOf } from '../../../../src/scenes/battle/weapon/chainSwing.js';
import { stickDir } from '../../../../src/scenes/battle/weapon/twoStick.js';
import { angleIndex, type Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { moveFrames } from '../../../../src/types/attackMoves.js';
import { blankPage, hwSheet, motion } from '../../../helpers/hwFixtures.js';
import type { ItemData } from '../../../../src/types/index.js';

const items = parse(readFileSync('assets/data/remix/items.yaml', 'utf8')) as ItemData[];
const item = (id: string) => items.find((i) => i.id === id)!;
const META = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const HEROES = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as { sheets: Record<string, { grips?: Record<string, Grip>; footRow?: number }> };
const M = motion();
const cfg = M.twoStick!;
const FLAIL = { reach: 15.5, length: 22, head: { length: 9 } };
const grip = (x: number, y: number, a: number, z: 'front' | 'back' = 'back'): Grip => ({ x, y, a, angle: a * 11.25, z });
/** How far point p lies from the line through `g` along its handle (px). */
const offLine = (g: Grip, p: readonly [number, number]): number => {
  const [dx, dy] = stickDir(angleIndex(g));
  return Math.abs((p[0] - g.x) * dy - (p[1] - g.y) * dx);
};
/** The head's far end of a layout (its chain end, then its length the other way). */
const headEnd = (lay: { second: { a: number; end: [number, number] } }, length: number): [number, number] => {
  const [dx, dy] = stickDir(lay.second.a);
  return [lay.second.end[0] - dx * length, lay.second.end[1] - dy * length];
};
const MOVES: [string, string][] = [['cleric', 'lash'], ['paladin', 'lash'], ['inquisitor', 'lash'], ['clockmaker', 'pendulum'],
  ['chronomancer', 'pendulum'], ['plague_doctor', 'censer_swing']];

describe('RA-I-222: which frames swing (pure)', () => {
  it('every frame of a flail move but its hit key swings, from the frame before it in play order', () => {
    expect(swingFrom(M, 'cleric', 'mv_lash_b1')).toBe('ready');
    expect(swingFrom(M, 'cleric', 'mv_lash_k1')).toBe('mv_lash_b1');
    expect(swingFrom(M, 'cleric', 'mv_lash_k2')).toBeNull();                 // the hit key: taut
    expect(swingFrom(M, 'cleric', 'mv_lash_b2')).toBe('mv_lash_k2');
    expect(swingFrom(M, 'cleric', 'mv_lash_k3')).toBe('mv_lash_b2');
    expect(swingFrom(M, 'cleric', 'mv_lash_b3')).toBe('mv_lash_k3');
  });

  it('no swing off a move: READY, a profile key, another class\'s move, no data', () => {
    for (const f of ['ready', 'slash_strike', 'attack', 'mv_pendulum_k1', 'mv_nothing_k1']) expect(swingFrom(M, 'cleric', f), f).toBeNull();
    expect(swingFrom(M, 'warrior', 'mv_lash_k1')).toBeNull();
    expect(swingFrom(null, 'cleric', 'mv_lash_k1')).toBeNull();
  });

  it('the handle\'s turn is taken the short way round', () => {
    expect(turnOf(8, 12)).toBe(4);
    expect(turnOf(30, 28)).toBe(-2);
    expect(turnOf(28, 0)).toBe(4);
    expect(turnOf(2, 30)).toBe(-4);
  });
});

describe('RA-I-222: the swung head (pure)', () => {
  it('the head trails the turn: off the handle\'s line, on the side the handle came from', () => {
    const g = grip(30, 30, 0);                                               // level, pointing screen-left
    const up = chainSwingLayout(cfg, g, grip(0, 0, 4), FLAIL, undefined)!;   // it came down from above
    const down = chainSwingLayout(cfg, g, grip(0, 0, 28), FLAIL, undefined)!;   // it came up from below
    expect(up.held).toMatchObject({ x: 30, y: 30, a: 0, z: 'back' });
    expect(headEnd(up, 9)[1]).toBeLessThan(30 - 4);                          // still above the handle
    expect(headEnd(down, 9)[1]).toBeGreaterThan(30 + 4);                     // still below it
    for (const lay of [up, down]) {
      expect(offLine(g, headEnd(lay, 9))).toBeGreaterThan(4);
      expect(lay.links.length).toBeGreaterThanOrEqual(1);
      expect(lay.second.z).toBe('back');
      expect(lay.tuck).toBe(false);
    }
  });

  it('a handle that hardly turned lets the head hang (null: the rest layout), as does data without `swing`', () => {
    expect(chainSwingLayout(cfg, grip(30, 30, 9), grip(0, 0, 8), FLAIL, 77)).toBeNull();
    expect(chainSwingLayout({ ...cfg, swing: undefined }, grip(30, 30, 0), grip(0, 0, 8), FLAIL, 77)).toBeNull();
  });

  it('invariant: the swung head never passes the floor, on every handle angle and turn', () => {
    for (let a = 0; a < 32; a++) for (const from of [a - 6, a - 2, a + 2, a + 6]) {
      const lay = chainSwingLayout(cfg, grip(25, 60, a), grip(0, 0, (from + 32) % 32), FLAIL, 77)!;
      const tipY = 60 + stickDir(a)[1] * FLAIL.reach;
      if (tipY > 77) continue;                                               // the handle itself is under the floor: not a hand's pose
      expect(headEnd(lay, 9)[1], `angle ${a} from ${from}`).toBeLessThanOrEqual(77 + 1e-9);
    }
  });

  it('the schema takes `swing` and refuses a bad one', () => {
    const raw = (): Record<string, unknown> => parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8'));
    const bad = (swing: unknown) => () => { const d = raw(); (d.twoStick as Record<string, unknown>).swing = swing; validateWeaponMotion(d); };
    expect(cfg.swing).toMatchObject({ lag: 6, sag: 0.5, chain: 6, minTurn: 2 });
    expect(bad({ lag: 6, sag: 0.5, chain: 6, minTurn: 2, heads: { cleric: { mv_lash_k1: 32 } } })).toThrow(/swing.heads/);
    expect(bad({ lag: 6, sag: 0.5, chain: 6, minTurn: 2, heads: { cleric: { ready: 4 } } })).toThrow(/swing.heads/);
    expect(bad({ lag: 40, sag: 0.5, chain: 6, minTurn: 2 })).toThrow(/twoStick.swing/);
    expect(bad({ lag: 6, sag: 0.5, chain: 6 })).toThrow(/twoStick.swing/);
  });
});

describe('RA-I-222: the six classes\' flail moves on their recorded grips', () => {
  it.each(MOVES)('%s %s: off the hit key the head is off the handle\'s line and above the floor', (cls, id) => {
    const sheet = HEROES.sheets[`${cls}@hw`];
    const floor = sheet.footRow! + 1;
    const w = META.weapons.morning_star.twoStick!;
    const stick = { reach: w.reach, length: w.length, head: { length: w.headLength! } };
    let swung = 0;
    for (const f of moveFrames(id)) {
      const from = swingFrom(M, cls, f);
      if (f === `mv_${id}_k2`) { expect(from).toBeNull(); continue; }
      const g = sheet.grips![f];
      const lay = chainSwingLayout(cfg, g, sheet.grips![from!], stick, floor, headSet(cfg, cls, f));
      if (!lay) continue;                                                    // hardly turned: it hangs
      swung++;
      const end = headEnd(lay, stick.head.length);
      expect(offLine(g, end), f).toBeGreaterThan(3);
      expect(end[1], f).toBeLessThanOrEqual(floor);
    }
    expect(swung).toBeGreaterThanOrEqual(2);                                 // the wind-up and the follow-through at least
  });
});

describe('tf-yp5: a hand-set head direction (`swing.heads`)', () => {
  it('only the listed frame of the listed class is hand-set', () => {
    expect(headSet(cfg, 'plague_doctor', 'mv_censer_swing_k1')).toBe(24);
    expect(headSet(cfg, 'plague_doctor', 'mv_censer_swing_k3')).toBeUndefined();
    expect(headSet(cfg, 'cleric', 'mv_lash_k1')).toBeUndefined();
    expect(headSet({ ...cfg, swing: undefined }, 'plague_doctor', 'mv_censer_swing_k1')).toBeUndefined();
  });

  it('the set direction replaces the trailing one, even on a handle that hardly turned, and still keeps off the floor', () => {
    const g = grip(30, 30, 0);
    const lay = chainSwingLayout(cfg, g, grip(0, 0, 4), FLAIL, undefined, 24)!;
    expect(lay.second.a).toBe(8);                                            // its chain end points up: it hangs straight down
    expect(lay.second.end[0]).toBeCloseTo(30 - FLAIL.reach);
    expect(lay.second.end[1]).toBeCloseTo(30 + cfg.swing!.chain);
    expect(chainSwingLayout(cfg, g, grip(0, 0, 0), FLAIL, undefined, 24)).not.toBeNull();
    const low = chainSwingLayout(cfg, grip(30, 70, 0), grip(0, 0, 4), FLAIL, 77, 24)!;
    expect(headEnd(low, FLAIL.head.length)[1]).toBeLessThanOrEqual(77);
  });

  it.each(['threshing_flail', 'morning_star', 'mythril_flail', 'scorpion_tail', 'skullbreaker'])(
    'the plague doctor\'s censer_swing key 1 with %s: the head hangs below the coat\'s hem, between the legs, above the floor', (id) => {
      const sheet = HEROES.sheets['plague_doctor@hw'];
      const floor = sheet.footRow! + 1;
      const w = META.weapons[id].twoStick!;
      const stick = { reach: w.reach, length: w.length, head: { length: w.headLength! } };
      const g = sheet.grips!.mv_censer_swing_k1;
      const lay = chainSwingLayout(cfg, g, sheet.grips!.mv_censer_swing_b1, stick, floor, headSet(cfg, 'plague_doctor', 'mv_censer_swing_k1'))!;
      // the gap between the legs on that frame of the approved sheet: columns 32 to 48 are clear from row 66 down
      // (the handle's tip is at row 61 to 63, under the coat's hem); a long head leans to stay off the floor
      expect(lay.second.end[0]).toBeGreaterThan(32);
      expect(lay.second.end[0]).toBeLessThan(48);
      expect(lay.second.end[1]).toBeGreaterThanOrEqual(65);
      expect(headEnd(lay, stick.head.length)[1]).toBeLessThanOrEqual(floor);
    });
});

describe('RA-I-222: the view', () => {
  function setup() {
    const art = new WeaponArt();
    art.setData(META, blankPage(META.page.w * 2, META.page.h * 2), M);
    const base = hwSheet();
    const grips = HEROES.sheets['cleric@hw'].grips!;
    const names = ['ready', ...moveFrames('lash')];
    const hero = { ...base, id: 'cleric@hw', poses: [...base.poses, ...moveFrames('lash')],
      grips: { ...base.grips, ...Object.fromEntries(names.map((n) => [n, grips[n]])) } };
    const layer = new Container();
    const body = new Sprite(Texture.EMPTY);
    layer.addChild(body);
    const view = new HeroWeaponView(body, hero, art);
    view.setWeapon(item('morning_star'));
    return { view, wf: art.frames(item('morning_star'))!, layer };
  }

  it('a non-hit move key: the handle at the grip, links and the head off the handle\'s line', () => {
    const { view, wf, layer } = setup();
    for (const f of ['mv_lash_k1', 'mv_lash_k3', 'mv_lash_b3']) {
      view.show(f, false, 'attack_mv_lash');
      const lay = view.sticks.layout!;
      expect(lay, f).not.toBeNull();
      expect(view.weapon.texture, f).toBe(wf.textures[lay.held.a!]);         // the handle alone, not the taut flail
      expect(view.sticks.second.texture, f).toBe(wf.twoStick!.head!.textures[lay.second.a]);
      expect(layer.children, f).toContain(view.sticks.second);
      expect(view.sticks.chain.children.length, f).toBeGreaterThanOrEqual(1);
      expect(offLine(lay.held, headEnd(lay, wf.twoStick!.head!.length)), f).toBeGreaterThan(3);
      // the head is not hanging straight down: it swings
      expect(lay.second.a, f).not.toBe(8);
    }
  });

  it('the last key does not lie on the ground: handle and head are two pieces, the head above the floor', () => {
    const { view, wf } = setup();
    view.show('mv_lash_k3', false, 'attack_mv_lash');
    const lay = view.sticks.layout!;
    expect(view.weapon.texture).not.toBe(wf.drawn!.textures[lay.held.a!]);
    expect(headEnd(lay, wf.twoStick!.head!.length)[1]).toBeLessThanOrEqual(77);
    expect(view.extent({ x: 0, y: 0, width: 160, height: 160 }).y + view.extent({ x: 0, y: 0, width: 160, height: 160 }).height).toBeLessThanOrEqual(160);
  });

  it('the hit key alone is the taut whole flail (the `drawn` set), with no extra pieces', () => {
    const { view, wf, layer } = setup();
    view.show('mv_lash_k2', false, 'attack_mv_lash');
    expect(view.sticks.layout).toBeNull();
    expect(wf.drawn!.textures).toContain(view.weapon.texture);
    expect(layer.children).not.toContain(view.sticks.second);
  });

  it('at rest the head still hangs straight down', () => {
    const { view } = setup();
    view.show('ready', false);
    expect(view.sticks.layout!.second.a).toBe(8);
  });

  it('an off-hand flail (a barbarian\'s `cross`) stays the taut whole flail on every move frame: no swing is drawn off the held place', () => {
    const art = new WeaponArt();
    art.setData(META, blankPage(META.page.w * 2, META.page.h * 2), M);
    const base = hwSheet();
    const grips = HEROES.sheets['barbarian@hw'].grips!;
    const frames = moveFrames('cross', 6);
    const hero = { ...base, id: 'barbarian@hw', poses: [...base.poses, ...frames],
      grips: { ...base.grips, ...Object.fromEntries(['ready', ...frames].map((n) => [n, grips[n]])) } };
    const body = new Sprite(Texture.EMPTY);
    new Container().addChild(body);
    const wf = art.frames(item('morning_star'))!;
    const off = new HeroWeaponView(body, hero, art);
    off.setWeapon(item('morning_star'), undefined, { place: 'off' });
    const main = new HeroWeaponView(body, hero, art);
    main.setWeapon(item('morning_star'));
    let shown = 0;
    for (const f of frames) {
      expect(swingFrom(M, 'barbarian', f) === null, f).toBe(f === 'mv_cross_k2');
      off.show(f, false, 'attack_mv_cross');
      if (!off.weapon.visible) continue;                                     // a frame with no `off` grip
      shown++;
      expect(wf.drawn!.textures, f).toContain(off.weapon.texture);
      expect(off.sticks.layout, f).toBeNull();
      expect(off.boxAt(f, 'attack_mv_cross'), f).toEqual(off.box);
      // the main hand of the same sheet swings on the same frame (but its hit key)
      main.show(f, false, 'attack_mv_cross');
      expect(wf.drawn!.textures.includes(main.weapon.texture), f).toBe(f === 'mv_cross_k2');
    }
    expect(shown).toBeGreaterThanOrEqual(6);
  });
});
