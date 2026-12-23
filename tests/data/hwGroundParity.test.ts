/**
 * Pass HW D-HW36: the review sheets place weapons as the game does. HeroWeaponView (idle hold, hafted kneel hold,
 * ground rule) against its Python twin (hero_hw_poses.HoldAtlas.placement through hero_hw_ground.py --cases) on the
 * real atlas, every class with seven weapons on ten frames; at least 40 of the cases are moved by the ground rule.
 * D-HW37: and the midpoint grip of the staff family (hero_hw_mid.py): three staves, sixteen frames, at least 150 staff
 * cases held at the midpoint.
 * S9-S11 (hw-weapons-v2): the staff angle table (weapon-motion.yaml midGrip.classes.<cls>.angles) on its frames, the
 * bridges included; at least 250 staff cases carry a table angle.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { HeroWeaponView, type WeaponStyle } from '../../src/scenes/battle/weapon/HeroWeaponView.js';
import { placeWeapon, type Grip } from '../../src/scenes/battle/weapon/gripPlacement.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../src/rendering/WeaponArt.js';
import { footRowOf, type PagedBattleMeta } from '../../src/rendering/battleAtlasPages.js';
import type { HwSheetEntry } from '../../src/rendering/heroSheet.js';
import type { ItemData } from '../../src/types/index.js';
import { blankPage, hwSheet, motion } from '../helpers/hwFixtures.js';
import { hwClasses } from '../helpers/hwClasses.js';
import { classRow } from '../../src/data/classRows.js';
import { MOVE_ANIM } from '../../src/types/attackMoves.js';
import { classMoveFrames } from '../../src/data/attackMoves.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const m = motion();
const CLASSES = hwClasses();     // D-HW48: every `@hw` sheet of the built atlas
const WEAPONS = ['long_sword', 'great_axe', 'hand_axe', 'staff', 'hammer', 'masamune', 'giant_sword', 'wizard_staff', 'heal_staff'];
// D-HW37: the midpoint grip's flipped and per-frame-fraction frames too (slash_wind, slash_strike, slash_b2,
// cast_gather, walk_b, victory: weapon-motion.yaml midGrip.classes).
// S11: and the staff angle table's frames, the bridges included (slash_b1, slash_b3, cast_rise, cast_release).
const FRAMES = ['ready', 'kneel_in1', 'kneel', 'kneel_b', 'cast', 'hurt', 'walk_a', 'chant_b', 'slash_follow', 'victory_b',
  'slash_wind', 'slash_strike', 'slash_b2', 'cast_gather', 'walk_b', 'victory', 'slash_b1', 'slash_b3', 'cast_rise',
  'cast_release', 'run_a', 'run_b', 'defend', 'offhand', 'evade', 'ready_gauge'];

/** Pass RA3: a class whose every move is `place: float` (the gravity pair) or `mount` (the automaton pair) is drawn the float way: the weapon at the
 *  recorded grip alone (heldPlacement.ts `placeApart`; twin: hero_hw_poses.HoldAtlas, hero_grip_float.float_classes). */
const styleOf = (cls: string): WeaponStyle => {
  const moves = Object.values(m.attackMoves?.[cls]?.moves ?? {});
  const place = moves[0]?.place;
  return (place === 'float' || place === 'mount') && moves.every((mv) => mv.place === place) ? { place } : {};
};

interface Py { index: number; x: number; y: number; z: 'front' | 'back' }
/** The class sheet's committed hold table (HW-S), as a part of a sliced sheet; nothing when the sheet has none. */
const holdOf = (cls: string): Pick<HwSheetEntry, 'bladeHold'> => {
  const hold = (atlas.sheets[`${cls}@hw`] as HwSheetEntry).bladeHold;
  return hold ? { bladeHold: hold } : {};
};

describe('D-HW36 ground rule and holds: the runtime and the review twin agree on the real atlas', () => {
  const cases: [string, string, string][] = [];
  for (const cls of CLASSES) {
    const grips = (atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {};
    for (const w of WEAPONS) for (const f of FRAMES) if (grips[f] && !grips[f].drop && weapons.weapons[w]) cases.push([cls, w, f]);
  }
  const py = JSON.parse(execFileSync('python3', ['-I', 'assets-src/gen/hero_hw_ground.py', '--cases', JSON.stringify(cases)],
    { encoding: 'utf-8', maxBuffer: 1 << 24 })) as (Py | null)[];

  it(`${cases.length} cases, every placement equal (frame, top-left)`, () => {
    expect(py.length).toBe(cases.length);
    let moved = 0;
    cases.forEach(([cls, w, f], k) => {
      const wa = new WeaponArt();
      wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
      const grips = ((atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {}) as Record<string, Grip>;
      // HW-S WP5: the committed sheet carries its hold table (assets-src/gen/hero_hw_hold/<class>.json as `bladeHold`),
      // which places a sword or katana on its frames in place of the recorded grip, the weaponHands override and the
      // ground rule. The twin reads it from the atlas, so the runtime's sheet here must carry it too.
      const hero = { ...hwSheet(), id: `${cls}@hw`, grips, footRow: footRowOf(atlas, `${cls}@hw`), ...holdOf(cls) };
      const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
      v.setWeapon(items.find((i) => i.id === w)!, undefined, styleOf(cls));
      v.show(f, false);
      const b = v.box!;
      const p = py[k]!;
      const fr = weapons.weapons[w].frames[p.index];
      const at = `${cls} ${w} ${f}`;
      expect([b.x, b.y, b.width, b.height], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2]);
      const raw = placeWeapon(grips[f], weapons.weapons[w].frames, 2)!;
      if (raw.index !== p.index && raw.index === (grips[f].a ?? raw.index) && !(f.startsWith('kneel') || f === 'ready')) moved++;
    });
    expect(moved).toBeGreaterThanOrEqual(40);
    const staves = cases.filter(([, w, f]) => items.find((i) => i.id === w)!.family === 'staff'
      && !m.idleHold!.holds[0].frames.includes(f));
    expect(staves.length).toBeGreaterThanOrEqual(150);
    const angled = staves.filter(([cls, , f]) => classRow(m.midGrip?.classes, cls)?.angles?.[f] !== undefined);
    // D-HW42b: a class imported from rod copies leaves `midGrip.classes`, so the count follows the solved classes
    // left (it was a flat 250 with five; 198 with warrior and the black mages)
    const solved = Object.values(m.midGrip?.classes ?? {}).filter((c) => c.angles && Object.keys(c.angles).length).length;
    expect(angled.length).toBeGreaterThanOrEqual(50 * solved);
  });
});

// D-HW38 (the weapon hand rules): the twins agree inside every animation too: a frame's per-animation grip override
// (another hand, layer or point; READY inside the walk carried, not planted; a stowed frame given a grip), the hold's
// animations and the staff angle keyed `<frame>@<animation>`. Every class, animation and frame of weaponHands, four
// weapons; z compared as well.
describe('D-HW38 weapon hand rules: the runtime and the review twin agree per animation on the real atlas', () => {
  const hands = m.weaponHands!;
  const cases: [string, string, string, string][] = [];
  for (const cls of CLASSES) {
    const anims = classRow(hands.classes, cls) ?? {};       // D-HW48: its own row, else its `copyOf` class's
    for (const a of Object.keys(anims)) {
      const mv = MOVE_ANIM.exec(a);                         // pass RA: a move's animation is not in the table
      for (const f of mv ? classMoveFrames(m, cls, mv[1]) : hands.animations[a]) for (const w of ['staff', 'long_sword', 'hammer', 'heal_staff']) cases.push([cls, w, f, a]);
    }
  }
  const py = JSON.parse(execFileSync('python3', ['-I', 'assets-src/gen/hero_hw_ground.py', '--cases', JSON.stringify(cases)],
    { encoding: 'utf-8', maxBuffer: 1 << 24 })) as (Py | null)[];

  it(`${cases.length} cases, every placement and layer equal`, () => {
    expect(py.length).toBe(cases.length);
    cases.forEach(([cls, w, f, a], k) => {
      const wa = new WeaponArt();
      wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
      const grips = ((atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {}) as Record<string, Grip>;
      // HW-S WP5: the committed sheet carries its hold table (assets-src/gen/hero_hw_hold/<class>.json as `bladeHold`),
      // which places a sword or katana on its frames in place of the recorded grip, the weaponHands override and the
      // ground rule. The twin reads it from the atlas, so the runtime's sheet here must carry it too.
      const hero = { ...hwSheet(), id: `${cls}@hw`, grips, footRow: footRowOf(atlas, `${cls}@hw`), ...holdOf(cls) };
      const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
      v.setWeapon(items.find((i) => i.id === w)!, undefined, styleOf(cls));
      v.show(f, false, a);
      const p = py[k];
      const at = `${cls} ${w} ${a}/${f}`;
      if (!p) {
        // the twin returns null for a drop grip (drawn as recorded) or no grip at all
        if (!grips[f]?.drop) expect(v.box, at).toBeNull();
        return;
      }
      const fr = weapons.weapons[w].frames[p.index];
      expect([v.box?.x, v.box?.y, v.box?.width, v.box?.height, v.z], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2, p.z]);
    });
    expect(cases.length).toBeGreaterThanOrEqual(150 * CLASSES.length);
  });
});

// RA-F, second round (the off hand's ground rule): the OFF hand's weapon of every `dual` class is rested on the ground
// by the main hand's rule (heldPlacement.ts `placeApart`; twin: hero_hw_ground.off_place, `--off`). Every frame with
// an `off` grip, a sword and two axes in the off hand; a `drop` frame is left as recorded, as the main hand's.
describe('RA-F off-hand ground rule: the runtime and the review twin agree on every dual class', () => {
  const OFF = ['long_sword', 'hand_axe', 'great_axe'];
  const dual = CLASSES.filter((cls) => Object.values(m.attackMoves?.[cls]?.moves ?? {}).some((mv) => mv.place === 'dual'));
  const gripsOf = (cls: string): Record<string, Grip> => ((atlas.sheets[`${cls}@hw`] as HwSheetEntry).grips ?? {}) as Record<string, Grip>;
  const cases: [string, string, string][] = [];
  for (const cls of dual) for (const w of OFF) for (const [f, g] of Object.entries(gripsOf(cls))) if (g.off) cases.push([cls, w, f]);
  const py = JSON.parse(execFileSync('python3', ['-I', 'assets-src/gen/hero_hw_ground.py', '--off', '--cases', JSON.stringify(cases)],
    { encoding: 'utf-8', maxBuffer: 1 << 24 })) as (Py | null)[];

  // The rule's reach (maxTurn, slide) is not enough on one frame, logged at the berserker's import: the bridge after
  // key 5 (never shown in battle: only b1 is), the off fist 10 px over the soles, a great axe hanging from it; measured 6.
  const BEYOND_RULE: Record<string, number> = { 'berserker great_axe mv_leap_cross_b5': 6 };

  it(`${cases.length} off-hand cases of ${dual.join(', ')}: every placement and layer equal, none below the tolerance`, () => {
    expect(dual).toContain('barbarian');
    expect(py.length).toBe(cases.length);
    const rule = m.groundRule!;
    const moved: string[] = [];
    cases.forEach(([cls, w, f], k) => {
      const wa = new WeaponArt();
      wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
      const grips = gripsOf(cls);
      const foot = footRowOf(atlas, `${cls}@hw`);
      const hero = { ...hwSheet(), id: `${cls}@hw`, grips, footRow: foot, ...holdOf(cls) };
      const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, wa);
      v.setWeapon(items.find((i) => i.id === w)!, undefined, { place: 'off' });
      v.show(f, false);
      const p = py[k]!;
      const fr = weapons.weapons[w].frames[p.index];
      const at = `${cls} ${w} ${f}`;
      expect([v.box?.x, v.box?.y, v.box?.width, v.box?.height, v.z], at).toEqual([p.x * 2, p.y * 2, fr[2] * 2, fr[3] * 2, p.z]);
      expect(v.boxAt(f), at).toEqual(v.box);
      const raw = placeWeapon({ ...grips[f].off!, z: 'back' }, weapons.weapons[w].frames, 2)!;
      if (grips[f].drop) return expect([p.index, v.box?.y], at).toEqual([raw.index, raw.y]);   // as recorded
      // the low edge (native px below the soles' bottom edge) after the rule, and whether the rule moved the weapon
      expect(Math.round(p.y) + fr[3] - (foot + 1), at).toBeLessThanOrEqual(BEYOND_RULE[at] ?? rule.tolerance);
      if (raw.index !== p.index || raw.y !== v.box?.y) moved.push(at);
    });
    // the logged defect: the barbarian's off axe went through the floor on keys 5 and 6 and their bridges. On the
    // corrected sheet (C7) key 6's off fist is higher: its hand axe is within the tolerance as recorded (2 px), unmoved
    for (const f of ['mv_cross_k5', 'mv_cross_b5', 'mv_cross_b6']) expect(moved).toContain(`barbarian hand_axe ${f}`);
    expect(moved.length).toBeGreaterThanOrEqual(10);
  });
});
