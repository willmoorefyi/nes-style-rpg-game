/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.1, 6: E2, E3, E9 and the isolation test's variants), on fixture moves
 * (tests/helpers/raFixtures.ts) and on the live rows of the legionnaire pair: which move a class and weapon resolve
 * to, the keys and frames a sheet with and without the move's keys shows, the move's timeline in battle (its path,
 * its sequence's timing, no advance in place, the step the action resolves on), the hold group of a weapon outside
 * the class's lists, and the preview loop.
 */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { hitStep, resolveMove, sheetMoves } from '../../../../src/data/attackMoves.js';
import { MOVE_FRAME } from '../../../../src/types/attackMoves.js';
import { classProfiles } from '../../../../src/data/heroProfiles.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { PreviewWeapons } from '../../../../src/data/PreviewWeapons.js';
import { advanceAt, advanceFrames, RETURN_FRAMES } from '../../../../src/scenes/battle/attackChoreography.js';
import { BATTLE_POSES, characterAtlas } from '../../../../src/rendering/CharacterAtlas.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { moveAdvanceAt, moveAdvanceFrames, moveParts, moveReturnAt, moveReturnFrames } from '../../../../src/scenes/battle/weapon/moveChoreography.js';
import { heroKeys } from '../../../../src/scenes/battle/weapon/weaponProfiles.js';
import { contactFrame, moveSequence, profileFrame, profileSequence, profileSteps } from '../../../../src/scenes/battle/weapon/profileChoreography.js';
import { animationOf, handGrip } from '../../../../src/scenes/battle/weapon/weaponHands.js';
import { bladeHoldFor, holdTableFor, type BladeHold } from '../../../../src/scenes/battle/weapon/bladeHold.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { debugShownWeapon, setDebugShownWeapons } from '../../../../src/scenes/battle/weapon/offhand.js';
import { heroMotionPreview, playlist, setHeroAnim } from '../../../../src/scenes/battle/weapon/heroMotionPreview.js';
import { WeaponArt, weaponArt, type WeaponArt as WeaponArtType, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { ClassRegistry } from '../../../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../../../src/data/ItemRegistry.js';
import { Character } from '../../../../src/entities/Character.js';
import type { ItemData } from '../../../../src/types/index.js';
import { WEAPON_FAMILIES, type WeaponMotionData } from '../../../../src/types/weapons.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { blankPage, hwSheet, WEAPON_META } from '../../../helpers/hwFixtures.js';
import { fightHarness } from '../../../helpers/fightHarness.js';
import { CHOREO, CLASSES, CLASSIC, ITEMS, MOTION, attackRow, sheetPoses } from '../../../helpers/raIsolation.js';
import { FIXTURE_MOVES, motionWithMoves, moveFramesOf } from '../../../helpers/raFixtures.js';

const M = motionWithMoves();
const item = (id: string): ItemData => ITEMS.find((i) => i.id === id)!;
import { PREVIEW, REMIX_WEAPONS } from '../../../helpers/raPreview.js';
const SPEAR = PREVIEW.find((w) => w.family === 'spear')!;     // the javelin, since the merge with pass RG
/** A redrawn sheet's frames (the warrior's), and the same with the keys and bridges of the moves `ids`. */
const SHEET = sheetPoses('warrior');
const withMoves = (...ids: string[]): string[] => [...SHEET, ...ids.flatMap(moveFramesOf)];
const frames = (motion: WeaponMotionData, cls: string, w: ItemData | null, poses: readonly string[]): string =>
  attackRow(motion, cls, w, poses).split('|')[1];

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });

describe('pass RA isolation: a variant holding a family none of its moves lists plays its fallback move', () => {
  it.each([
    ['legionnaire', 'hand_axe', 'stab', 'sword', 'lunge'],
    ['hunter', 'sabre', 'cut', 'knife', 'dash'],        // its listed moves start with a ranged one
    ['bard', 'long_sword', 'flourish', 'fencing', 'lunge'],
  ] as const)('%s with %s: the fallback move %s, the %s group\'s grips, no projectile, never in place', (cls, weapon, id, group, path) => {
    const w = item(weapon);
    expect(Object.values(FIXTURE_MOVES[cls].moves).some((m) => m.families.includes(w.family!)), 'the family is in none of its moves').toBe(false);
    const r = resolveMove(M, cls, w.family!)!;
    expect([r.id, r.fallback, r.group, r.groupOnly, r.projectile, r.overlay]).toEqual([id, true, group, true, null, true]);
    expect(r.move.path).toBe(path);
    expect(r.move.path).not.toBe('place');
    expect(r.move.projectile).toBeUndefined();
    expect(r.move.sequence.every((s) => s.overlay === undefined)).toBe(true);
    // on a sheet with the move's keys it plays them
    expect(frames(M, cls, w, withMoves(id))).toBe(`mv_${id}_b1,mv_${id}_k1,mv_${id}_k1,mv_${id}_k2,mv_${id}_k3`);
  });

  it('bare hands: the hunter plays its fallback cut with nothing in the hand, never the shot', () => {
    const r = resolveMove(M, 'hunter', null)!;
    expect([r.id, r.fallback, r.overlay, r.projectile, r.move.path]).toEqual(['cut', true, false, null, 'dash']);
  });

  it('bare hands: the beastmaster plays the move that lists claw (the rake), not its fallback', () => {
    const r = resolveMove(M, 'beastmaster', null)!;
    expect([r.id, r.fallback, r.overlay, r.projectile, r.move.path]).toEqual(['rake', false, false, null, 'leap']);
    // a cat claw in the hand plays the same move with the weapon drawn
    expect(resolveMove(M, 'beastmaster', 'claw')).toMatchObject({ id: 'rake', fallback: false, overlay: true });
  });

  it('the classic 12 resolve to no move on the live data and on the fixture data, and their rows do not change', () => {
    for (const cls of CLASSIC) {
      for (const w of [...ITEMS.filter((i) => i.type === 'weapon' && i.usableBy.includes(cls)), null]) {
        expect(resolveMove(MOTION, cls, w?.family ?? null), `${cls} ${w?.id}`).toBeNull();
        expect(resolveMove(M, cls, w?.family ?? null), `${cls} ${w?.id}`).toBeNull();
        expect(heroKeys(M, cls, w, sheetPoses(cls)).move).toBeUndefined();
        expect(attackRow(M, cls, w, sheetPoses(cls))).toBe(attackRow(MOTION, cls, w, sheetPoses(cls)));
      }
    }
  });
});

describe('pass RA E2: move resolution', () => {
  it('the equipped family picks the move that lists it', () => {
    expect(resolveMove(M, 'hunter', 'bow')).toMatchObject({ id: 'shoot', fallback: false, groupOnly: false, group: 'knife', projectile: { sprite: 'arrow', fromStep: 3 } });
    expect(resolveMove(M, 'hunter', 'crossbow')!.id).toBe('shoot');
    expect(resolveMove(M, 'hunter', 'knife')).toMatchObject({ id: 'cut', fallback: false, projectile: null });
    expect(resolveMove(M, 'legionnaire', 'spear')).toMatchObject({ id: 'stab', fallback: false, rest: 'shown' });
  });

  it('a class without a row has no move; a row is the class\'s own, never its copyOf class\'s or its copies\'', () => {
    expect(resolveMove(M, 'warrior', 'sword')).toBeNull();
    expect(resolveMove(M, 'centurion', 'sword')).toBeNull();     // promoted from the legionnaire, a copy of the knight
    expect(resolveMove(M, 'toString', 'sword')).toBeNull();
    expect(resolveMove(null, 'hunter', 'bow')).toBeNull();
  });

  it('the action resolves on the step the first effect names; an arrival on the step the projectile leaves on', () => {
    expect(hitStep(FIXTURE_MOVES.hunter.moves.cut)).toBe(2);
    expect(hitStep(FIXTURE_MOVES.hunter.moves.shoot)).toBe(3);
    expect(hitStep({ ...FIXTURE_MOVES.hunter.moves.cut, effects: [{ step: 1, effect: 'punch' }, { step: 3, effect: 'slash' }] })).toBe(1);
  });

  it('sheetMoves reads a move only when all three of its keys are on the sheet', () => {
    expect([...sheetMoves([...moveFramesOf('stab'), 'mv_cut_k1', 'mv_cut_k2', 'slash_wind'])]).toEqual(['stab']);
    expect([...sheetMoves(moveFramesOf('shield_stab'))]).toEqual(['shield_stab']);
  });

  it('an id with underscores: its frames, keys and animation parse one way (the id is read greedily)', () => {
    const moves = { ...FIXTURE_MOVES, legionnaire: { ...FIXTURE_MOVES.legionnaire, fallback: 'shield_stab', moves: { shield_stab: FIXTURE_MOVES.legionnaire.moves.stab } } };
    const m = motionWithMoves(moves);
    const hk = heroKeys(m, 'legionnaire', item('long_sword'), withMoves('shield_stab'));
    expect(hk.keys).toBe('mv_shield_stab');
    expect(CHOREO.map((p) => profileFrame(p, hk.keys))).toEqual(['mv_shield_stab_b1', 'mv_shield_stab_k1', 'mv_shield_stab_k1', 'mv_shield_stab_k2', 'mv_shield_stab_k3']);
    for (const f of moveFramesOf('shield_stab')) expect(animationOf(m.weaponHands, f), f).toBe('attack_mv_shield_stab');
    expect(MOVE_FRAME.exec('mv_feint_k1_b2')!.slice(1)).toEqual(['feint_k1', 'b', '2']);
    expect(MOVE_FRAME.test('mv_stab_k6')).toBe(true);                         // RA-F: up to six keys
    expect(MOVE_FRAME.test('mv_stab_k7')).toBe(false);
    expect(MOVE_FRAME.test('slash_b1')).toBe(false);
  });

  it('npm run hero-profiles: a class with a row lists its moves, their keys and whether its sheet draws them', () => {
    const m = classProfiles(ITEMS, CLASSES, M, { hunter: withMoves('cut') });
    expect(m.hunter.moves).toEqual([
      { id: 'shoot', families: ['bow', 'crossbow'], path: 'place', place: 'held', keys: ['mv_shoot_k1', 'mv_shoot_k2', 'mv_shoot_k3'], frames: [10, 12, 8], fallback: false, drawn: false },
      { id: 'cut', families: ['knife'], path: 'dash', place: 'held', keys: ['mv_cut_k1', 'mv_cut_k2', 'mv_cut_k3'], frames: [6, 6, 8], fallback: true, drawn: true },
    ]);
    expect(m.warrior.moves).toBeUndefined();
    const live = classProfiles(ITEMS, CLASSES, MOTION, Object.fromEntries(['legionnaire', 'centurion', 'hunter', 'ranger', 'barbarian', 'berserker', 'beastmaster', 'summoner', 'gravity_adept', 'void_walker', 'arquebusier', 'rifleman', 'ronin', 'samurai', 'fencer', 'duelist', 'aeronaut', 'sky_captain', 'witch_hunter', 'inquisitor', 'dancer_hero', 'blade_dancer', 'diver', 'abyssal_knight', 'landsknecht', 'dragoon', 'shieldmaiden', 'valkyrie', 'tinker', 'machinist', 'cleric', 'paladin', 'clockmaker', 'chronomancer', 'apothecary', 'plague_doctor', 'shaman', 'druid', 'bard', 'virtuoso', 'rune_knight', 'mystic_warrior', 'warlock', 'necromancer', 'scholar_hero', 'sage_hero', 'automaton', 'android', 'dark_fighter_hero', 'death_knight_hero'].map((c) => [c, sheetPoses(c)])));
    // the live data: the legionnaire pair, the hunter pair (RA2) and the barbarian (RA3), whose sheets draw their moves
    expect(Object.fromEntries(Object.entries(live).filter(([, c]) => c.moves).map(([id, c]) => [id, c.moves!.map((v) => [v.id, v.drawn])])))
      .toEqual({ legionnaire: [['stab', true]], centurion: [['shield_stab', true], ['overhand', true]],
        hunter: [['shoot', true], ['cut', true]], ranger: [['kneel_shot', true], ['cut', true], ['throw', true]], barbarian: [['cross', true]],
        berserker: [['leap_cross', true]], beastmaster: [['lash', true], ['rake', true]], summoner: [['lash', true], ['rake', true], ['command', true]],
        gravity_adept: [['hover_strike', true]], void_walker: [['rift_strike', true]],
        arquebusier: [['fire', true], ['cut', true]], rifleman: [['kneel_fire', true], ['cut', true]],
        ronin: [['draw_cut', true]], samurai: [['draw_cut', true], ['overhead_draw', true], ['thrust', true]],
        fencer: [['lunge', true], ['lash', true]], duelist: [['feint_lunge', true], ['lash', true], ['side_shot', true]],
        aeronaut: [['swoop_cut', true], ['fire', true]], sky_captain: [['swoop_cut', true], ['point_fire', true], ['flourish_fire', true]],
        witch_hunter: [['fire', true], ['backhand', true]], inquisitor: [['fire', true], ['overhead', true], ['lash', true]],
        dancer_hero: [['pirouette', true], ['ribbon_lash', true], ['throw', true]], blade_dancer: [['double_spin', true], ['ribbon_lash', true]],
        diver: [['lunge', true], ['harpoon_throw', true]], abyssal_knight: [['lunge', true], ['harpoon_throw', true], ['anchor_drop', true], ['drill_punch', true]],
        landsknecht: [['braced_thrust', true]], dragoon: [['plunge', true]],
        shieldmaiden: [['shield_strike', true]], valkyrie: [['turn_strike', true]],
        tinker: [['bonk', true], ['fire', true]], machinist: [['bonk', true], ['hip_fire', true]],
        cleric: [['overhead', true], ['lash', true]], paladin: [['sky_cut', true], ['lash', true]],
        clockmaker: [['tick_thrust', true], ['pendulum', true], ['gear_throw', true]], chronomancer: [['tick_thrust', true], ['pendulum', true], ['gear_throw', true]],
        apothecary: [['lob', true], ['flick', true]], plague_doctor: [['lob', true], ['flick', true], ['cane_rap', true], ['censer_swing', true]],
        shaman: [['stamp_sweep', true]], druid: [['thump', true], ['hook_pull', true], ['vine_lash', true]],
        bard: [['strum', true], ['flourish_cut', true]], virtuoso: [['windmill_strum', true], ['flourish_cut', true]],
        rune_knight: [['rune_cut', true]], mystic_warrior: [['salute_sweep', true]],
        warlock: [['dagger_stab', true], ['staff_strike', true], ['invoke', true]], necromancer: [['dagger_stab', true], ['staff_strike', true], ['invoke', true], ['reap', true]],
        scholar_hero: [['gesture', true], ['prod', true]], sage_hero: [['raise_tome', true], ['prod', true]],
        automaton: [['piston', true]], android: [['unfold_cut', true]], dark_fighter_hero: [['drag_cut', true]], death_knight_hero: [['level_sweep', true]] });
    // RA3: a move of `families: any` lists every family
    expect(live.barbarian.moves![0].families).toEqual([...WEAPON_FAMILIES]);
    expect(live.legionnaire.classFamilies).toEqual(['sword', 'spear']);
    expect(live.warrior.classFamilies).toBeUndefined();
  });
});

describe('pass RA E2 / E9: the keys a sheet plays, and the clean fallback when it lacks a move\'s keys', () => {
  const sword = item('long_sword');

  it('a sheet with the move\'s keys plays them: bridge in, k1, k1, k2, k3; the contact frame is k2', () => {
    const hk = heroKeys(M, 'legionnaire', sword, withMoves('stab'));
    expect([hk.keys, hk.fellBack, hk.move?.id]).toEqual(['mv_stab', false, 'stab']);
    expect(CHOREO.map((p) => profileFrame(p, hk.keys))).toEqual(['mv_stab_b1', 'mv_stab_k1', 'mv_stab_k1', 'mv_stab_k2', 'mv_stab_k3']);
    expect(contactFrame(hk.keys)).toBe('mv_stab_k2');
    expect(profileFrame('ready', hk.keys)).toBe('ready');
  });

  it('a sheet without them plays the family\'s profile keys (the move still resolves: its path and timing play)', () => {
    const hk = heroKeys(M, 'legionnaire', sword, SHEET);
    expect([hk.keys, hk.profile, hk.fellBack, hk.move?.id]).toEqual(['slash', 'slash', false, 'stab']);
    expect(frames(M, 'legionnaire', sword, SHEET)).toBe('slash_b1,slash_wind,slash_wind,slash_strike,slash_follow');
    // two of the three keys are not the move
    expect(heroKeys(M, 'legionnaire', sword, [...SHEET, 'mv_stab_k1', 'mv_stab_k2']).keys).toBe('slash');
  });

  it('a sheet with neither (no named frames) ends on the core attack key', () => {
    const hk = heroKeys(M, 'legionnaire', sword, []);
    expect([hk.keys, hk.profile, hk.fellBack, hk.move?.id]).toEqual(['attack', 'attack', true, 'stab']);
    expect(CHOREO.map((p) => profileFrame(p, hk.keys))).toEqual([...CHOREO]);
    // the live data and the built sheets: the pair plays its moves; the centurion picks by family
    const live = (c: string, w: ItemData): unknown[] => { const k = heroKeys(MOTION, c, w, sheetPoses(c)); return [k.keys, k.fellBack, k.move?.id]; };
    expect(live('legionnaire', sword)).toEqual(['mv_stab', false, 'stab']);
    expect(live('legionnaire', SPEAR)).toEqual(['mv_stab', false, 'stab']);
    expect(live('centurion', sword)).toEqual(['mv_shield_stab', false, 'shield_stab']);
    expect(live('centurion', SPEAR)).toEqual(['mv_overhand', false, 'overhand']);
    // a Classic weapon outside their lists and bare hands: the fallback move
    expect(live('legionnaire', item('hand_axe'))).toEqual(['mv_stab', false, 'stab']);
    expect(live('centurion', item('hand_axe'))).toEqual(['mv_shield_stab', false, 'shield_stab']);
    expect(heroKeys(MOTION, 'centurion', null, sheetPoses('centurion')).move?.id).toBe('shield_stab');
    // the pair's old override is gone: a sheet with only profile keys slashes
    expect(heroKeys(MOTION, 'legionnaire', sword, SHEET).keys).toBe('slash');
    expect(heroKeys(MOTION, 'centurion', sword, SHEET).keys).toBe('slash');
  });

  it('a move\'s frames play in its own animation, attack_mv_<id>, and take its weapon hand', () => {
    const hands = { ...M.weaponHands!, classes: { ...M.weaponHands!.classes, legionnaire: { attack_mv_stab: { weaponHand: 'rear' as const } } } };
    for (const f of moveFramesOf('stab')) expect(animationOf(hands, f), f).toBe('attack_mv_stab');
    expect(animationOf(hands, 'slash_strike')).toBe('attack_slash');
    const g = handGrip(hands, 'legionnaire', 'mv_stab_k2', undefined, { x: 20, y: 40, angle: 0, a: 0, z: 'back' });
    expect([g.anim, g.grip?.z]).toEqual(['attack_mv_stab', 'front']);      // the rear hand: in front of the body
  });
});

describe('pass RA E3: a move\'s timeline', () => {
  const stab = FIXTURE_MOVES.legionnaire.moves.stab;
  const shoot = FIXTURE_MOVES.hunter.moves.shoot;
  const reach = { dx: 500, dy: 30 };

  it('the sequence splits at the hit step', () => {
    expect(moveParts(stab)).toEqual({ pre: [stab.sequence[0]], hit: stab.sequence[1], post: [stab.sequence[2]] });
    expect(moveParts(shoot)).toEqual({ pre: shoot.sequence.slice(0, 2), hit: shoot.sequence[2], post: [] });
  });

  it('a lunge move: the path\'s own advance, the bridge in until key 1 starts, key 1 for its 8 frames, key 2 on arrival', () => {
    const n = advanceFrames('lunge');
    expect(moveAdvanceFrames(stab)).toBe(n);
    expect(moveAdvanceAt(stab, 0, reach).pose).toBe('atk_wind1');
    expect(moveAdvanceAt(stab, n - 9, reach).pose).toBe('atk_wind1');
    expect(moveAdvanceAt(stab, n - 8, reach).pose).toBe('atk_wind2');
    expect(moveAdvanceAt(stab, n - 1, reach).pose).toBe('atk_wind2');
    expect(moveAdvanceAt(stab, n, reach)).toEqual({ dx: -500, dy: 30, pose: 'attack', key: 2 });   // RA-F: a step's frame names its key
    for (const t of [0, 5, 12, 20, n]) {
      const { dx, dy } = advanceAt('lunge', t, reach);
      expect(moveAdvanceAt(stab, t, reach)).toMatchObject({ dx, dy });
    }
  });

  it('steps longer than the path stretch the advance to their length', () => {
    const slow = { ...stab, path: 'dash' as const, sequence: [{ key: 1 as const, frames: 20 }, { key: 2 as const, frames: 10 }, { key: 3 as const, frames: 8 }], effects: [{ step: 3, effect: 'stab' as const }] };
    expect(advanceFrames('dash')).toBe(15);
    expect(moveAdvanceFrames(slow)).toBe(30);
    expect(moveAdvanceAt(slow, 0, 400).pose).toBe('atk_wind2');
    expect(moveAdvanceAt(slow, 20, 400).pose).toBe('attack');
    expect(moveAdvanceAt(slow, 30, 400)).toEqual({ dx: -400, dy: 0, pose: 'atk_follow', key: 3 });
    expect(moveAdvanceAt(slow, 15, 400).dx).toBeCloseTo(advanceAt('dash', 7.5, 400).dx);
  });

  it('place: no advance at any frame; the action resolves when the steps before the hit have played', () => {
    expect(moveAdvanceFrames(shoot)).toBe(22);
    for (let t = 0; t <= 30; t++) expect(moveAdvanceAt(shoot, t, reach)).toMatchObject({ dx: 0, dy: 0 });
    expect([0, 9, 10, 21, 22].map((t) => moveAdvanceAt(shoot, t, reach).pose)).toEqual(['atk_wind2', 'atk_wind2', 'attack', 'attack', 'atk_follow']);
    expect(moveReturnFrames(shoot)).toBe(RETURN_FRAMES);
    expect(moveReturnAt(shoot, { dx: 0, dy: 0, pose: 'atk_follow' }, 2)).toEqual({ dx: 0, dy: 0, pose: 'atk_follow' });
    expect(moveReturnAt(shoot, { dx: 0, dy: 0, pose: 'atk_follow' }, 12)).toEqual({ dx: 0, dy: 0, pose: 'ready' });
  });

  it('the way back: the steps after the hit at the contact point, then the path\'s return', () => {
    const from = { dx: -500, dy: 30, pose: 'attack' as const };
    expect(moveReturnFrames(stab)).toBe(8 + RETURN_FRAMES);
    expect(moveReturnAt(stab, from, 0)).toEqual({ dx: -500, dy: 30, pose: 'atk_follow', key: 3 });
    expect(moveReturnAt(stab, from, 7)).toEqual({ dx: -500, dy: 30, pose: 'atk_follow', key: 3 });
    expect(moveReturnAt(stab, from, 8 + RETURN_FRAMES)).toMatchObject({ dx: -0, pose: 'ready' });
    expect(Math.abs(moveReturnAt(stab, from, 8 + RETURN_FRAMES / 2).dx)).toBeLessThan(500);
  });
});

/** A party view of one hero of class `cls` showing `weapon`, on motion data `motion` (no sprite is built). */
function partyOf(cls: string, weapon: ItemData | null, motion: WeaponMotionData = M): PartySpriteView {
  const art = { motion, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArtType;
  const view = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)! })], art);
  view.weaponOverride.set(0, weapon);
  return view;
}

describe('pass RA E3: a Fight of a class with moves plays its move', () => {
  it.each([0, 0.5, 0.99])('the legionnaire always lunges (rng %s), with a sword, the preview spear and an axe', (r) => {
    for (const w of [item('long_sword'), SPEAR, item('hand_axe')]) {
      const h = fightHarness(() => r, partyOf('legionnaire', w));
      expect(h.advance(), w.id).toBe(advanceFrames('lunge'));
      expect(h.ctrl.attackStyle, w.id).toBe('lunge');
      expect(h.ctrl.attack.move?.id, w.id).toBe('stab');
      expect(h.hero.x).toBeLessThan(1380 - 400);            // it ran in
    }
  });

  it('the hunter: a knife or a sabre always dashes; a bow shoots from its place: the arrow leaves after 22 frames and the action resolves as it lands', () => {
    for (const r of [0, 0.5, 0.99]) {
      for (const id of ['small_knife', 'sabre']) {
        const h = fightHarness(() => r, partyOf('hunter', item(id)));
        expect(h.advance()).toBe(advanceFrames('dash'));
        expect(h.ctrl.attackStyle).toBe('dash');
      }
    }
    const bow = PREVIEW.find((w) => w.id === 'short_bow')!;
    const h = fightHarness(() => 0.5, partyOf('hunter', bow));
    const xs: number[] = [];
    const poses: string[] = [];
    const setPose = h.display.setActorPose as unknown as { mock: { calls: [unknown, string | null][] } };
    expect(h.advance()).toBe(22 + 18);                      // 700 px at 40 px a frame (raStage.test.ts)
    expect(h.ctrl.attack.move).toMatchObject({ id: 'shoot', fallback: false });
    xs.push(h.hero.x);
    for (let i = 0; i < 200 && h.ctrl.animPhase !== 'round_end'; i++) { h.ctrl.updateAnimating(1); xs.push(h.hero.x); }
    for (const [, p] of setPose.mock.calls) if (p && poses[poses.length - 1] !== p) poses.push(p);
    expect(new Set(xs)).toEqual(new Set([1380]));           // place: it never left the line
    expect(poses).toEqual(['atk_wind2', 'attack', 'atk_follow', 'ready']);
    expect(h.ctrl.attack.move).toBeNull();                  // the action is over: nothing of the move is left
  });

  it('the steps after the hit play before the hero goes back: the return lasts 8 frames more', () => {
    const count = (party?: unknown): number => {
      const h = fightHarness(() => 0, party);
      h.advance();
      let back = 0;
      for (let i = 0; i < 400 && h.ctrl.animPhase !== 'round_end'; i++) { if (h.ctrl.animPhase === 'step_back') back++; h.ctrl.updateAnimating(1); }
      return back;
    };
    expect(count()).toBe(RETURN_FRAMES);
    expect(count(partyOf('legionnaire', item('long_sword')))).toBe(RETURN_FRAMES + 8);
  });

  it('`?attack=` (the dev override) wins over a move', () => {
    const h = fightHarness(() => 0, partyOf('legionnaire', item('long_sword')));
    h.ctrl.attackOverride = 'leap';
    expect(h.advance()).toBe(advanceFrames('leap'));
    expect([h.ctrl.attackStyle, h.ctrl.attack.move]).toEqual(['leap', null]);
  });

  it('a class without moves beside one with them keeps the random path (the party view answers no move)', () => {
    for (const [r, style] of [[0, 'lunge'], [0.5, 'dash'], [0.99, 'leap']] as const) {
      const h = fightHarness(() => r, partyOf('warrior', item('long_sword')));
      expect(h.advance()).toBe(advanceFrames(style));
      expect([h.ctrl.attackStyle, h.ctrl.attack.move]).toEqual([style, null]);
    }
    // and on the live data the legionnaire has its row: the lunge of its stab, whatever the roll
    const h = fightHarness(() => 0.99, partyOf('legionnaire', item('long_sword'), MOTION));
    h.advance();
    expect([h.ctrl.attackStyle, h.ctrl.attack.move?.id]).toEqual(['lunge', 'stab']);
  });

  it('a debug scenario\'s showWeapon: the hero shows it in place of its equipped weapon and plays its family\'s move (ra_legionnaire_fight)', () => {
    // no override here: the view reads the member's own weapon (none: bare hands), as a real battle does
    const fight = (over?: ItemData): string | undefined => {
      const view = partyOf('centurion', null, MOTION);
      view.weaponOverride.clear();
      if (over) view.weaponOverride.set(0, over);
      const h = fightHarness(() => 0.5, view);
      h.advance();
      return `${view.weaponOf(0)?.id ?? 'bare'}: ${h.ctrl.attack.move?.id}`;
    };
    expect(fight()).toBe('bare: shield_stab');
    try {
      setDebugShownWeapons([SPEAR]);
      expect(debugShownWeapon(0)?.id).toBe('javelin');
      expect(fight()).toBe('javelin: overhand');
      expect(fight(item('long_sword'))).toBe('long_sword: shield_stab');     // a preview's override still wins
    } finally {
      setDebugShownWeapons([]);
    }
    expect([debugShownWeapon(0), fight()]).toEqual([null, 'bare: shield_stab']);
    const scenarios = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as { id: string; heroAnim?: string; enemies: string[]; party: { class: string; equipment: string[]; showWeapon?: string }[] }[];
    const s = scenarios.find((x) => x.id === 'ra_legionnaire_fight')!;
    expect([s.heroAnim, s.enemies]).toEqual([undefined, ['goblin', 'goblin']]);
    expect(s.party.map((m) => [m.class, m.equipment[0], m.showWeapon])).toEqual([['legionnaire', 'long_sword', undefined], ['centurion', 'long_sword', 'javelin']]);
    for (const x of scenarios) for (const m of x.party) if (m.showWeapon) expect(PREVIEW.some((w) => w.id === m.showWeapon) || REMIX_WEAPONS.some((w) => w.id === m.showWeapon) || !!item(m.showWeapon), `${x.id}: ${m.showWeapon}`).toBe(true);
  });
});

describe('pass RA E2: the hold group of a weapon outside the class\'s lists', () => {
  const row = (x: number) => ({ x, y: 40, a: 4, z: 'front' as const });
  const HOLD: BladeHold = { families: [], frames: {}, groups: [
    { name: 'sword', families: ['sword', 'katana'], frames: { ready: row(10) } },
    { name: 'heavy', families: ['great_sword', 'axe', 'hammer'], frames: { ready: row(20) } },
    { name: 'pole', families: ['staff'], frames: { ready: row(30) } },
  ] };

  it('without a fallback group a family takes its own table, and none when the sheet has no table for it', () => {
    expect(bladeHoldFor(HOLD, 'axe', 'ready')?.x).toBe(20);
    expect(holdTableFor(HOLD, 'spear')).toBeNull();
  });

  it('a fallback move holds every family by the fallback group; a listed family keeps its own table, else the group\'s', () => {
    expect(bladeHoldFor(HOLD, 'axe', 'ready', undefined, { group: 'sword', only: true })?.x).toBe(10);
    expect(bladeHoldFor(HOLD, 'axe', 'ready', undefined, { group: 'sword' })?.x).toBe(20);
    expect(bladeHoldFor(HOLD, 'spear', 'ready', undefined, { group: 'pole' })?.x).toBe(30);
    // a sheet without the named group: the family's own table
    expect(bladeHoldFor(HOLD, 'axe', 'ready', undefined, { group: 'knife', only: true })?.x).toBe(20);
  });

  it('the weapon view places an axe at the sword group\'s grip when its move is the fallback', () => {
    const hero = { ...hwSheet(), bladeHold: HOLD };
    const meta: WeaponAtlasMeta = { ...WEAPON_META, weapons: { ...WEAPON_META.weapons, hand_axe: WEAPON_META.weapons.long_sword } };
    const art = new WeaponArt();
    art.setData(meta, blankPage(1280, 64), M);
    const box = (via?: { group: string; only?: boolean }): unknown => {
      const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, art);
      v.setWeapon(item('hand_axe'), via);
      v.show('ready', false);
      return v.box;
    };
    expect(box()).not.toBeNull();
    expect(box({ group: 'sword', only: true })).not.toBeNull();
    expect(box({ group: 'sword', only: true })).not.toEqual(box());
    expect(box({ group: 'heavy', only: true })).toEqual(box());
  });
});

describe('pass RA E9: the preview loop of a class\'s moves', () => {
  const weapons = (): ItemData[] => ItemRegistry.getAllByType('weapon');
  const cls = (id: string) => CLASSES.find((c) => c.id === id)!;

  it('the preview spear is never in the item registry', () => {
    expect(ItemRegistry.getItem('javelin')).toBeUndefined();
    expect(weapons().some((w) => w.id.startsWith('preview_'))).toBe(false);
    PreviewWeapons.set(PREVIEW);
    expect(PreviewWeapons.ofFamilies(['sword', 'spear']).map((w) => w.id)).toEqual(['javelin']);
    PreviewWeapons.set([]);
  });

  it('moves: the preview weapons of the class families, then every weapon it can equip, then bare hands', () => {
    const list = playlist('moves', cls('legionnaire'), weapons(), MOTION, [], PREVIEW);
    const usable = weapons().filter((w) => w.usableBy.includes('warrior')).map((w) => w.id);
    expect(list.map((p) => p.weapon?.id ?? null)).toEqual(['javelin', ...usable, null]);
    // the hunter: the preview bow and crossbow, then its knives; the ranger the preview spear too
    expect(playlist('moves', cls('hunter'), weapons(), MOTION, [], PREVIEW).slice(0, 2).map((p) => p.weapon?.id)).toEqual(['short_bow', 'light_crossbow']);
    expect(playlist('moves', cls('ranger'), weapons(), MOTION, [], PREVIEW).slice(0, 3).map((p) => p.weapon?.id)).toEqual(['short_bow', 'light_crossbow', 'javelin']);
  });

  it('the live pair on its built sheets: every item loops a move of the class on the move\'s own frames and timing', () => {
    const frames = (id: string): string[] => ['ready', `mv_${id}_b1`, `mv_${id}_k1`, `mv_${id}_k2`, `mv_${id}_b2`, `mv_${id}_k3`, `mv_${id}_b3`];
    const leg = playlist('moves', cls('legionnaire'), weapons(), MOTION, sheetPoses('legionnaire'), PREVIEW);
    expect(leg[0].weapon?.id).toBe('javelin');
    expect(leg[0].seq).toEqual([
      { frame: 'ready', frames: 12 }, { frame: 'mv_stab_b1', frames: 4 }, { frame: 'mv_stab_k1', frames: 8, overlay: 'shown' },
      { frame: 'mv_stab_k2', frames: 6, contact: true, overlay: 'shown' }, { frame: 'mv_stab_b2', frames: 4 },
      { frame: 'mv_stab_k3', frames: 8, overlay: 'shown' }, { frame: 'mv_stab_b3', frames: 4 },
    ]);
    for (const p of leg) expect([p.anim, p.seq.map((s) => s.frame)], p.weapon?.id).toEqual(['attack_mv_stab', frames('stab')]);
    expect(leg.some((p) => p.weapon?.family === 'axe') && leg.some((p) => !p.weapon)).toBe(true);
    // the centurion: the overhand with a spear (a longer wind), the shield stab with everything else
    const cen = playlist('moves', cls('centurion'), weapons(), MOTION, sheetPoses('centurion'), PREVIEW);
    for (const p of cen) {
      const id = p.weapon?.family === 'spear' ? 'overhand' : 'shield_stab';
      expect([p.anim, p.seq.map((s) => s.frame)], p.weapon?.id).toEqual([`attack_mv_${id}`, frames(id)]);
      expect(p.seq[2].frames, p.weapon?.id).toBe(id === 'overhand' ? 10 : 8);
    }
    expect(cen.map((p) => p.weapon?.family)).toEqual(expect.arrayContaining(['spear', 'sword', 'axe', undefined]));
  });

  it('with its row and its keys: the move\'s own sequence on the move\'s frames, in the move\'s animation', () => {
    const list = playlist('moves', cls('legionnaire'), weapons(), M, withMoves('stab'), PREVIEW);
    expect(list[0].anim).toBe('attack_mv_stab');
    expect(list[0].seq).toEqual([
      { frame: 'ready', frames: 12 }, { frame: 'mv_stab_b1', frames: 4 }, { frame: 'mv_stab_k1', frames: 8, overlay: 'shown' },
      { frame: 'mv_stab_k2', frames: 6, contact: true, overlay: 'shown' }, { frame: 'mv_stab_b2', frames: 4 },
      { frame: 'mv_stab_k3', frames: 8, overlay: 'shown' }, { frame: 'mv_stab_b3', frames: 4 },
    ]);
    // an axe (outside its lists) and bare hands loop the same fallback move
    for (const p of list) expect(p.anim, p.weapon?.id).toBe('attack_mv_stab');
  });

  it('with its row but a sheet without the keys: the move\'s timing on the profile keys', () => {
    const list = playlist('moves', cls('legionnaire'), weapons(), M, SHEET, PREVIEW);
    const sword = list.find((p) => p.weapon?.id === 'long_sword')!;
    expect(sword.anim).toBe('attack_slash');
    expect(sword.seq.map((s) => [s.frame, s.frames])).toEqual([['ready', 12], ['slash_b1', 4], ['slash_wind', 8], ['slash_strike', 6],
      ['slash_b2', 4], ['slash_follow', 8], ['slash_b3', 4]]);
  });

  it('a profile\'s three steps as a move sequence are the profile\'s own preview sequence; a repeated key gets no false bridge', () => {
    expect(moveSequence('heavy', profileSteps(MOTION.profiles.heavy), 2)).toEqual(profileSequence('heavy', MOTION.profiles.heavy));
    const twice = [{ key: 1, frames: 4 }, { key: 2, frames: 4 }, { key: 2, frames: 9, hold: true }, { key: 1, frames: 4 }, { key: 2, frames: 4 }, { key: 3, frames: 6 }] as const;
    expect(moveSequence('mv_tick', twice, 5).map((s) => s.frame)).toEqual(['ready', 'mv_tick_b1', 'mv_tick_k1', 'mv_tick_k2', 'mv_tick_k2',
      'mv_tick_k1', 'mv_tick_k2', 'mv_tick_b2', 'mv_tick_k3', 'mv_tick_b3']);
  });

  it('the older modes are unchanged: profiles and weapons skip a sheet without keys', () => {
    expect(playlist('profiles', cls('legionnaire'), weapons(), MOTION, [])).toEqual([]);
    const list = playlist('profiles', cls('warrior'), weapons(), MOTION, sheetPoses('warrior'));
    expect(list.map((p) => [p.profile, p.anim])).toEqual([['thrust', 'attack_thrust'], ['heavy', 'attack_heavy'], ['slash', 'attack_slash'], ['punch', 'attack_punch']]);
  });

  it('the loop itself: in `moves` a hero on an old sheet loops (spear first); in the older modes it is left alone', () => {
    const view = partyOf('legionnaire', null, MOTION);
    const classes = [cls('legionnaire')];
    weaponArt.setData(null, null, MOTION);
    PreviewWeapons.set(PREVIEW);
    try {
      setHeroAnim('profiles');
      heroMotionPreview.reset();
      heroMotionPreview.tick(view, classes, 1);
      expect(view.frameOverride.size).toBe(0);
      setHeroAnim('moves');
      heroMotionPreview.reset();
      const seen: string[] = [];
      for (let t = 1; t < 38; t++) {                              // the spear's 38 frames: the clock runs 1 to 37
        heroMotionPreview.tick(view, classes, 1);
        const f = view.frameOverride.get(0)!;
        if (seen[seen.length - 1] !== f) seen.push(f);
        expect(view.weaponOverride.get(0)?.id).toBe('javelin');
        expect(view.animOverride.get(0)).toBe('attack_core');
      }
      expect(seen).toEqual(['ready', 'atk_wind1', 'atk_wind2', 'attack', 'atk_follow']);
      heroMotionPreview.tick(view, classes, 1);                    // the next item: the class's first own weapon
      expect(view.weaponOverride.get(0)?.id).toBe(weapons().find((w) => w.usableBy.includes('warrior'))!.id);
    } finally {
      setHeroAnim(null);
      heroMotionPreview.reset();
      PreviewWeapons.set([]);
      weaponArt.setData(null, null, MOTION);
    }
  });

  it('the party view shows the preview\'s frame on an old sheet too, and answers the move of the weapon it shows', () => {
    const view = partyOf('legionnaire', SPEAR);
    expect(view.moveOf(0)).toMatchObject({ id: 'stab', fallback: false });
    expect(view.moveOf(1)).toBeNull();
    expect(view.moveOf(-1)).toBeNull();
    expect(view.frameName(0, 'attack')).toBe('attack');
    view.frameOverride.set(0, 'atk_wind2');
    expect(view.frameName(0, 'ready')).toBe('atk_wind2');
  });

  it('an old sheet (no named frames) shows the preview\'s core pose; a frame it does not have keeps the battle\'s pose', () => {
    const frames = BATTLE_POSES.map(() => blankPage(160, 160));
    vi.spyOn(characterAtlas, 'getBattleFrames').mockReturnValue({ frames, scale: 2, cell: [80, 80], footRow: 76 });
    const view = partyOf('legionnaire', SPEAR);
    view.create(new Container());
    const body = view.sprites[0] as Sprite;
    expect(view.heroPoses(0)).toBeNull();
    view.show(0, 'ready', false);
    expect(body.texture).toBe(frames[BATTLE_POSES.indexOf('ready')]);
    view.frameOverride.set(0, 'atk_wind2');
    view.show(0, 'ready', false);
    expect(body.texture).toBe(frames[BATTLE_POSES.indexOf('atk_wind2')]);
    view.frameOverride.set(0, 'mv_stab_k2');
    view.show(0, 'hurt', false);
    expect(body.texture).toBe(frames[BATTLE_POSES.indexOf('hurt')]);
    vi.restoreAllMocks();
  });
});
