/**
 * Pass HW D-HW38 (the weapon hand rules H1-H7, user rulings 2026-12-13): the grip a frame shows inside an animation.
 * The pure lookup (the animation a frame plays in, a frame override's point / angle / layer / inferred hand, the fist
 * patch only for the recorded grip), the view (READY inside the walk is carried, not planted; an override draws no fist
 * patch), the validator's refusals, and the real data: every class's every animation has one weapon hand and every
 * frame's weapon is drawn on that hand's layer; an inferred grip is behind the body with no patch; a staff is never
 * hidden but on the frames `weaponHands.hiddenStaff` lists.
 * H8 (hw-weapons-v4, user ruling 2026-12-13): the layer is the weapon hand's (lead, screen-left: behind the body;
 * rear: in front) on every frame but the explicit exceptions (a frame's `z` with its `why`).
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Sprite, Texture } from 'pixi.js';
import { animationOf, handGrip, layerOfHand } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { bladeHoldFor, holdTableFor, type BladeHoldRow } from '../../../../src/scenes/battle/weapon/bladeHold.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import type { Grip } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { WeaponArt, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { type PagedBattleMeta } from '../../../../src/rendering/battleAtlasPages.js';
import { sliceHeroSheet, type HwSheetEntry } from '../../../../src/rendering/heroSheet.js';
import type { ItemData } from '../../../../src/types/index.js';
import type { WeaponHandsData } from '../../../../src/types/weaponHands.js';
import { MOVE_ANIM } from '../../../../src/types/attackMoves.js';
import { classMoveFrames } from '../../../../src/data/attackMoves.js';
import { heroKeys } from '../../../../src/scenes/battle/weapon/weaponProfiles.js';
import { blankPage, motion } from '../../../helpers/hwFixtures.js';
import { equipClass, hwClasses } from '../../../helpers/hwClasses.js';
import { classRow } from '../../../../src/data/classRows.js';

const items = parse(readFileSync('assets/data/items.yaml', 'utf8')) as ItemData[];
const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as PagedBattleMeta;
const weapons = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const raw = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as Record<string, unknown>;
const m = motion();
const hands = m.weaponHands!;
// D-HW48: the classes are the `@hw` sheets of the built atlas; a class's weaponHands row is its own, else its
// `copyOf` class's (src/data/classRows.ts)
const CLASSES = hwClasses();
const rowOf = (cls: string): WeaponHandsData['classes'][string] => classRow(hands.classes, cls) ?? {};
const page = blankPage(8192, 8192);
/** The frames of an animation: the table's, or a move's own (pass RA: `attack_mv_<id>` is not in the table; pass
 *  RA-F: as many keys as class `cls`'s row gives the move). */
const framesOf = (a: string, cls: string): string[] => {
  const mv = MOVE_ANIM.exec(a);
  return mv ? classMoveFrames(m, cls, mv[1]) : hands.animations[a];
};
/** Pass RA: the move animations a sheet draws (its `moves`), each wanting a row beside the table's animations. */
const moveAnims = (cls: string): string[] => (sheet(cls).moves ?? []).map((id) => `attack_mv_${id}`);

const view = (cls: string): HeroWeaponView => {
  const wa = new WeaponArt();
  wa.setData(weapons, blankPage(weapons.page.w, weapons.page.h), m);
  return new HeroWeaponView(new Sprite(Texture.EMPTY), sliceHeroSheet(atlas, page, `${cls}@hw`)!, wa);
};
const sheet = (cls: string): HwSheetEntry => atlas.sheets[`${cls}@hw`] as HwSheetEntry;
/** The first weapon of each family the class can hold (items.yaml order). */
const kit = (cls: string): ItemData[] => {
  const seen = new Set<string>();
  return items.filter((i) => i.type === 'weapon' && i.family && i.usableBy.includes(equipClass(cls)) && weapons.weapons[i.id]
    && !seen.has(i.family) && !!seen.add(i.family));
};

/** hero_hw_intent.yaml `aliases`: an attack_core frame is its slash source's picture and takes its hold row. */
const ALIAS_OF: Record<string, string | undefined> = { attack: 'slash_strike', atk_wind1: 'slash_b1',
  atk_wind2: 'slash_wind', atk_mid: 'slash_b2', atk_follow: 'slash_follow' };
/** Ruling R5 applies: idle and the walk draw `ready` on different layers by weaponHands (monk, master). */
const oneLayer = (cls: string): boolean => {
  const z = (a: string): string => rowOf(cls)[a].frames?.ready?.z ?? layerOfHand(rowOf(cls)[a].weaponHand);
  return z('idle') !== z('walk');
};
/** HW-S FIX1: the layer of a HAND-SET lock row of the hold table (assets-src/gen/hero_hw_hold/<class>.json: `lock`
 *  with a `why` and no `by: solver`), else undefined. Gate G9 of hero_hw_gates.py states the rule: a blade's layer
 *  other than its hand's "needs a `lock` row with a `why`" (the master's and the white wizard's follow-through: the
 *  lead arm's fist is drawn in front of the thigh / the robe, and behind the body the blade did not show). */
const lockLayer = (cls: string, f: string): 'front' | 'back' | undefined => {
  const file = `assets-src/gen/hero_hw_hold/${cls}.json`;
  if (!existsSync(file)) return undefined;
  const row = (JSON.parse(readFileSync(file, 'utf8')) as { frames: Record<string, { z: 'front' | 'back';
    lock?: boolean; why?: string; by?: string }> }).frames[f];
  return row?.lock && row.why && !row.by ? row.z : undefined;
};

/** HW-F F4: the row of a hold GROUP's table (the staff's: `bladeHold.groups`, assets-src/gen/hero_hw_hold/<group>/)
 *  that draws frame `f` inside animation `a`, or undefined (no group holds the family, or the frame has no row). */
const groupRow = (cls: string, family: string | undefined, f: string, a?: string): BladeHoldRow | undefined => {
  const hold = sheet(cls).bladeHold;
  return holdTableFor(hold, family) === hold ? undefined : bladeHoldFor(hold, family, f, a) ?? undefined;
};

const H: WeaponHandsData = {
  animations: { idle: ['ready', 'idle_b'], walk: ['walk_a', 'ready'], cast: ['cast_gather', 'cast'], item: ['item'] },
  classes: {
    c: {
      // H8: the layer is the hand's (rear: front) but on an exception's own z
      walk: { weaponHand: 'rear', frames: { ready: { at: [50, 46], z: 'back', why: 'w' }, walk_a: { z: 'back', why: 'w' } } },
      cast: { weaponHand: 'rear', frames: { cast_gather: { at: [48, 50], angle: 123.75 } } },
      item: { weaponHand: 'rear', frames: { item: { at: [54, 46], angle: 33.75, inferred: true } } },
      idle: { weaponHand: 'lead' },
    },
  },
};
const G: Grip = { x: 20, y: 50, angle: 22.5, a: 2, z: 'front', hand: 'n', twoHand: true, second: [24, 52] };

describe('D-HW38: the animation a frame plays in, and its grip there', () => {
  it('a frame of one animation is that animation; a shared frame takes the caller\'s, else none', () => {
    expect(animationOf(H, 'walk_a')).toBe('walk');
    expect(animationOf(H, 'cast_gather', 'attack_slash')).toBe('cast');   // not a frame of the caller's animation
    expect(animationOf(H, 'ready')).toBeUndefined();
    expect(animationOf(H, 'ready', 'walk')).toBe('walk');
    expect(animationOf(H, 'ready', 'cast')).toBeUndefined();               // READY before the cast is the idle frame
    expect(animationOf(H, 'hurt')).toBeUndefined();
    expect(animationOf(undefined, 'walk_a')).toBeUndefined();
  });

  it('an override moves the point, the angle and the layer; the recorded grip keeps its fist patch only unmoved', () => {
    // H8: READY with no animation plays as the idle frame, whose lead hand draws it behind the body
    expect(handGrip(H, 'c', 'ready', undefined, G)).toEqual({ grip: { ...G, z: 'back' }, patch: true, anim: 'idle', overridden: false });
    expect(handGrip(H, 'other', 'ready', undefined, G)).toEqual({ grip: G, patch: true, anim: 'idle', overridden: false });
    const r = handGrip(H, 'c', 'ready', 'walk', G);
    expect(r.grip).toMatchObject({ x: 50, y: 46, angle: 22.5, a: 2, z: 'back' });
    expect(r.grip?.second).toBeUndefined();          // the second fist was the recorded hand's
    expect(r.patch).toBe(false);
    const z = handGrip(H, 'c', 'walk_a', undefined, G);
    expect(z.grip).toMatchObject({ x: 20, y: 50, z: 'back', second: [24, 52] });
    expect(z.patch).toBe(true);
    const c = handGrip(H, 'c', 'cast_gather', undefined, G);
    expect(c.grip).toMatchObject({ x: 48, y: 50, angle: 123.75, a: 11, z: 'front' });
    expect(handGrip(H, 'other', 'cast_gather', undefined, G).grip).toBe(G);
  });

  it('H7 and H5: an inferred grip is behind the body with no patch; a stowed frame takes the override\'s grip', () => {
    const r = handGrip(H, 'c', 'item', undefined, undefined);
    expect(r.grip).toMatchObject({ x: 54, y: 46, angle: 33.75, a: 3, z: 'back', inferred: true });
    expect(r.patch).toBe(false);
    expect(handGrip(H, 'c', 'cast', undefined, undefined).grip).toBeNull();
  });
});

describe('D-HW38: the validator', () => {
  const bad = (patch: (w: Record<string, unknown>) => void) => () => {
    const w = JSON.parse(JSON.stringify(raw.weaponHands)) as Record<string, unknown>;
    patch(w);
    return validateWeaponMotion({ ...raw, weaponHands: w });
  };
  const cls = (w: Record<string, unknown>) => (w.classes as Record<string, Record<string, Record<string, unknown>>>);
  // a class of its own, so each refusal changes one field of an otherwise valid entry
  const first = (w: Record<string, unknown>) => {
    const c = cls(w);
    c.zz ??= { idle: { weaponHand: 'lead', frames: { ready: { z: 'front', why: 'both hands at the front' } } } };
    return c.zz;
  };
  it('takes the shipped data and a valid class', () => {
    expect(() => validateWeaponMotion(raw)).not.toThrow();
    expect(bad((w) => { first(w).walk = { weaponHand: 'rear', frames: { ready: { at: [1, 2], inferred: true } } }; }))
      .not.toThrow();
  });
  it.each([
    ['an unknown weaponHand', (w: Record<string, unknown>) => { first(w).idle.weaponHand = 'left'; }],
    ['a missing weaponHand', (w: Record<string, unknown>) => { delete first(w).idle.weaponHand; }],
    ['the retired name `hand`', (w: Record<string, unknown>) => { first(w).idle.hand = 'lead'; }],
    // H8 (hw-weapons-v4): replaces 'a missing layer' (the layer is no longer stated)
    ['a stated layer (retired, H8)', (w: Record<string, unknown>) => { first(w).idle.layer = 'back'; }],
    ['a z that is already the hand\'s layer', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { z: 'back', why: 'x' } }; }],
    ['a layer exception without its why', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { z: 'front' } }; }],
    ['a why without an exception', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { angle: 0, why: 'x' } }; }],
    ['an unknown animation', (w: Record<string, unknown>) => { first(w).dance = { weaponHand: 'lead' }; }],
    ['a frame not of the animation', (w: Record<string, unknown>) => { first(w).idle.frames = { walk_a: { z: 'back' } }; }],
    ['an unknown override field', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { fist: [1, 2] } }; }],
    ['an empty override', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: {} }; }],
    ['a bad point', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { at: [1] } }; }],
    ['a bad angle', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { angle: 360 } }; }],
    ['a bad z', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { z: 'over', why: 'x' } }; }],
    ['inferred in front', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { at: [1, 2], z: 'front', why: 'x', inferred: true } }; }],
    ['inferred without a point', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { inferred: true } }; }],
    ['inferred false', (w: Record<string, unknown>) => { first(w).idle.frames = { ready: { at: [1, 2], inferred: false } }; }],
    ['a frame listed twice', (w: Record<string, unknown>) => { (w.animations as Record<string, string[]>).idle = ['ready', 'ready']; }],
    ['a hidden staff without its reason', (w: Record<string, unknown>) => { w.hiddenStaff = { warrior: { item: '' } }; }],
    ['an unknown key', (w: Record<string, unknown>) => { w.hands = {}; }],
  ])('refuses %s', (_what, patch) => expect(bad(patch)).toThrow(/weaponHands/));

  it('refuses a hold animation or a <frame>@<animation> staff angle the table does not know', () => {
    const holds = JSON.parse(JSON.stringify((raw.idleHold as Record<string, unknown>).holds)) as Record<string, unknown>[];
    holds[0].animations = ['nap'];
    expect(() => validateWeaponMotion({ ...raw, idleHold: { ...(raw.idleHold as object), holds } })).toThrow(/animations/);
    const mid = JSON.parse(JSON.stringify(raw.midGrip)) as { classes: Record<string, { angles: Record<string, number> }> };
    // D-HW42b: every class is on rod copies (no midGrip row is left), so the bad angle is put on a row made here
    mid.classes = { ...(mid.classes ?? {}), warrior: { angles: { 'ready@nap': 45 } } };
    expect(() => validateWeaponMotion({ ...raw, midGrip: mid })).toThrow(/@/);
  });
});

describe('D-HW38: READY inside the walk is carried, not planted, and draws no patch at the old hand', () => {
  it('every listed class has a redrawn sheet', () => {
    for (const cls of Object.keys(hands.classes)) expect(sheet(cls)?.poses, cls).toBeDefined();
  });
  // D-HW42: a sheet with four walk keys never shows READY inside its walk (the knight)
  it.each(CLASSES.filter((c) => kit(c).some((w) => w.family === 'staff') && !sheet(c).poses!.includes('walk_c')))('%s', (cls) => {
    const v = view(cls);
    v.setWeapon(kit(cls).find((w) => w.family === 'staff')!);
    v.show('ready', false);
    const idle = v.box!;
    v.show('ready', false, 'walk');
    // HW-F F4 (ruling R24): with the staff's hold table the walk draws READY by its own row, `ready@walk`. It is a
    // mid grip (carried) for every class but one whose mid grip cannot show: the red mage's walk is R24's third
    // choice, an upright walking-staff hold (a hand-set `plant` lock row), which stands where idle's pole stands.
    const row = groupRow(cls, 'staff', 'ready', 'walk');
    if (row?.plant) {
      expect(cls).toBe('red_mage');
      expect(v.z).toBe(row.z);
      return;
    }
    expect(v.box).not.toEqual(idle);
    // H8: the walk's lead hand is behind the body, but on an explicit exception (the master's READY stance, H9);
    // R24: a staff row is in front where the pole could not show behind (gate G9 of the staff group holds it)
    expect(v.z).toBe(row?.z ?? rowOf(cls).walk.frames?.ready?.z ?? 'back');
    if (v.z === 'back') expect(v.fist.visible).toBe(false);
  });
});

describe('D-HW38: the real data', () => {
  it('every animation is played by some class sheet', () => {
    for (const [a, fr] of Object.entries(hands.animations)) {
      expect(Object.values(atlas.sheets).some((e) => fr.every((f) => (e as HwSheetEntry).poses?.includes(f))), a).toBe(true);
    }
  });

  it('covers every class with a redrawn sheet: the classic classes by their own rows, a copy by its own or its original\'s', () => {
    for (const cls of CLASSES) expect(classRow(hands.classes, cls), cls).toBeDefined();
    for (const cls of CLASSES.filter((c) => equipClass(c) === c)) expect(hands.classes, cls).toHaveProperty(cls);
  });

  it.each(CLASSES)('%s: every animation its sheet plays has exactly one weapon hand, and only those', (cls) => {
    const poses = sheet(cls).poses!;
    const plays = [...Object.keys(hands.animations).filter((a) => hands.animations[a].every((f) => poses.includes(f))), ...moveAnims(cls)];
    for (const a of moveAnims(cls)) for (const f of framesOf(a, cls)) expect(poses, `${cls}: ${a}`).toContain(f);
    // D-HW48: a row read through `copyOf` is the original's: it may name animations this sheet does not play (a run
    // on a sheet with no run keys), but every animation the sheet plays needs its hand; an own row is exact
    if (Object.prototype.hasOwnProperty.call(hands.classes, cls)) expect(Object.keys(rowOf(cls)).sort()).toEqual(plays.sort());
    else expect(Object.keys(rowOf(cls))).toEqual(expect.arrayContaining(plays));
    for (const a of plays) expect(['lead', 'rear']).toContain(rowOf(cls)[a].weaponHand);
  });

  it.each(CLASSES)('%s: every frame draws its weapon on its hand side\'s layer (H8), but the listed exceptions', (cls) => {
    const v = view(cls);
    const off: string[] = [];
    for (const w of kit(cls)) {
      v.setWeapon(w);
      for (const [a, spec] of Object.entries(rowOf(cls))) {
        if (a === 'attack_punch' && w.family !== 'claw') continue;       // only claws play the punch keys
        for (const f of framesOf(a, cls)) {
          v.show(f, false, a);
          if (!v.box) continue;                                         // hidden: the H5 test below
          if (sheet(cls).grips?.[f]?.drop) continue;                     // dropped: no hand holds it
          const o = spec.frames?.[f];
          // the hand side's layer (lead: back, rear: front), an inferred hand behind, or the frame's explicit exception
          let want = o?.inferred ? 'back' : o?.z ?? layerOfHand(spec.weaponHand);
          // HW-S WP5: a sword or katana on a frame with a hold row is drawn by the hold table
          // (assets-src/gen/hero_hw_hold/<class>.json, the sheet's `bladeHold`; gate G9 of hero_hw_gates.py holds its
          // layers to the hand rules). The table replaces the weaponHands layer on purpose in two places:
          //  - an attack_core alias (atk_*) takes its slash source's row, that frame's layer exception included: the
          //    same px are drawn the same way (before, the alias drew on the plain hand layer);
          //  - ruling R5: `ready` and its breathing drop have ONE layer in every animation. Where idle's exception
          //    and the walk differ (monk, master: front in idle, back in the walk) it is the idle hand's own layer.
          //  - FIX1: a hand-set lock row (`lockLayer`, gate G9's stated exception) names its own layer. Only the
          //    blade is drawn there: every other family on the same frame is still held to the hand's layer.
          // HW-F F4 (ruling R24): a row of a hold GROUP (the staff) names its own layer: the hand's, or `front`
          // where the pole could not show on both sides of the fist behind the body and the fist is drawn free of the
          // torso (hero_hw_solve_layer.py; gate G9 of `hero_hw_gates.py check --group staff` holds every such row to
          // the grip record's `side`). So it is never moved BEHIND a hand that is in front.
          const row = groupRow(cls, w.family, f, a);
          if (row) {
            if (row.z !== want && row.z !== 'front') off.push(`${a}/${f} ${w.id}: a group row behind a front hand`);
            want = row.z;
          } else if (bladeHoldFor(sheet(cls).bladeHold, w.family, f)) {
            const src = ALIAS_OF[f];
            if (a === 'attack_core' && src) want = bladeHoldFor(sheet(cls).bladeHold, w.family, src)?.z ?? want;
            else if (a === 'idle' && oneLayer(cls)) want = layerOfHand(spec.weaponHand);
            else want = lockLayer(cls, f) ?? want;
          }
          // D-HW45: a tucked two-stick weapon (READY and its breathing drop, a class with a tuck row) is held
          // upright in FRONT of the arm, whatever the hand's layer (pass RA: the ranger's READY rod is behind)
          const tuck = m.twoStick?.tuck;
          if (m.twoStick?.families.includes(w.family!) && tuck?.frames.includes(f) && classRow(tuck.classes, cls)) want = 'front';
          if (v.z !== want) off.push(`${a}/${f} ${w.id} ${v.z}`);
        }
      }
    }
    expect(off).toEqual([]);
  });

  it.each(CLASSES)('%s: every layer exception differs from the hand side and says why (H8)', (cls) => {
    for (const [a, spec] of Object.entries(rowOf(cls))) {
      for (const [f, o] of Object.entries(spec.frames ?? {})) {
        if (o.z === undefined) continue;
        expect(o.z, `${a}/${f}`).not.toBe(layerOfHand(spec.weaponHand));
        expect(o.why?.trim().length, `${a}/${f}`).toBeGreaterThan(0);
      }
    }
  });

  it.each(CLASSES)('%s: an inferred grip is behind the body and draws no fist patch (H7)', (cls) => {
    const v = view(cls);
    v.setWeapon(kit(cls)[0]);
    for (const [a, spec] of Object.entries(rowOf(cls))) {
      for (const [f, o] of Object.entries(spec.frames ?? {})) {
        if (!o.inferred) continue;
        v.show(f, false, a);
        expect(v.z, `${a}/${f}`).toBe('back');
        expect(v.fist.visible, `${a}/${f}`).toBe(false);
      }
    }
  });

  it.each(CLASSES)('%s: a staff is never hidden but on the listed frames (H5)', (cls) => {
    const staff = kit(cls).find((w) => w.family === 'staff');
    const listed = hands.hiddenStaff?.[cls] ?? {};
    if (!staff) {
      expect(listed, 'a class that holds no staff lists no hidden staff frame').toEqual({});
      return;
    }
    const v = view(cls);
    v.setWeapon(staff);
    const hidden: string[] = [];
    // pass RA: a sheet with no profile keys (a new class's) plays the core attack frames
    const keys = heroKeys(m, cls, staff, sheet(cls).poses ?? []).keys;
    // (and a class with moves plays its staff on a move's keys, `mv_<id>`: the animation attack_mv_<id>)
    const played = keys === 'attack' ? 'attack_core' : `attack_${keys}`;
    expect(rowOf(cls), `${cls}: the weapon hand of the attack its staff plays`).toHaveProperty(played);
    for (const [a] of Object.entries(rowOf(cls))) {
      if (a.startsWith('attack_') && a !== played) continue;     // D-HW43: heavy keys where the sheet has them, else slash
      for (const f of framesOf(a, cls)) {
        // pass RA: a new class's sheet has no run, item, offhand ... keys: only the frames it carries are shown
        if (sheet(cls).moves && !sheet(cls).poses?.includes(f)) continue;
        v.show(f, false, a);
        if (!v.box && !(f in listed)) hidden.push(`${a}/${f}`);
      }
    }
    expect(hidden).toEqual([]);
    for (const f of Object.keys(listed)) expect(sheet(cls).poses, `hiddenStaff.${cls}.${f}`).toContain(f);
  });
});
