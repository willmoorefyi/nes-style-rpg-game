/**
 * Pass RA-F, A1 and A2 (docs/REMIX_ATTACK_PLAN.md "RA-F"), on fixtures (the barbarian's six-key sheet has not landed:
 * tests/helpers/raFixtures.ts `SIX_KEY_CROSS`, raLiveFights.ts `sixKeyBarbarian`): a move of up to six keys plays
 * each key by its frame name; the action is computed on the first effect's step and presented on the move's
 * `resolve` step (a swipe on step 2 with no number; the number, the result line, the sound and the enemy's reaction
 * on step 4; a miss: no swipe, Miss on step 4); an effect's `hand`; the validator's new rules; the off hand's fist
 * patch. The classes that were live before are pinned by raLiveFights.test.ts.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { classMoveFrames, hitStep, moveKeyCount, resolveStep, sheetHasMove } from '../../../../src/data/attackMoves.js';
import { MOVE_FRAME, moveFrames, type AttackMove } from '../../../../src/types/attackMoves.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { setWeaponOverlay } from '../../../../src/core/weaponOverlay.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { RETURN_FRAMES } from '../../../../src/scenes/battle/attackChoreography.js';
import { keyPose, moveAdvanceAt, moveReturnAt, moveReturnFrames, presentDelay } from '../../../../src/scenes/battle/weapon/moveChoreography.js';
import { moveSequence } from '../../../../src/scenes/battle/weapon/profileChoreography.js';
import { heroKeys } from '../../../../src/scenes/battle/weapon/weaponProfiles.js';
import { placedGrip } from '../../../../src/scenes/battle/weapon/heldPlacement.js';
import { WeaponArt } from '../../../../src/rendering/WeaponArt.js';
import type { ItemData } from '../../../../src/types/index.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { blankPage, WEAPON_META } from '../../../helpers/hwFixtures.js';
import { fightHarness } from '../../../helpers/fightHarness.js';
import { CLASSES, MOTION, RAW_MOTION, sheetPoses } from '../../../helpers/raIsolation.js';
import { SIX_KEY_CROSS, motionWithMoves, rawWithMoves } from '../../../helpers/raFixtures.js';
import { bandlessBarbarian, liveFight, realSheet, sixKeyBarbarian, weaponOfFamily, type FightState } from '../../../helpers/raLiveFights.js';

const LIVE = RAW_MOTION.attackMoves as Record<string, unknown>;
const SIX = motionWithMoves({ ...LIVE, barbarian: SIX_KEY_CROSS });
const cross = SIX.attackMoves!.barbarian.moves.cross;
const K = (n: number): string => `mv_cross_k${n}`;
/** The live classes whose move has six keys and presents on its fourth step (the barbarian pair). */
const SIX_KEY_CLASSES = ['barbarian', 'berserker'];
const FIVE_KEY_MOVES = ['blade_dancer.double_spin'];     // RA5: the blade dancer's two cuts, the second on key 4
/** The shield pair (shared rod, round three): the shield punch hits on step 2, the strike presents the result
 *  (`resolve`), one hand: [keys, resolve step, present delay]. */
const SHIELD_MOVES: Record<string, number[]> = { 'shieldmaiden.shield_strike': [4, 3, 6], 'valkyrie.turn_strike': [5, 4, 12] };

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });
afterEach(() => { setWeaponOverlay(null); vi.restoreAllMocks(); });

/** Every frame of the barbarian's six-key Fight (`off`: the off-hand item; null: an empty off hand). */
function fight(outcome: 'hit' | 'miss', off: ItemData | null = weaponOfFamily('axe')) {
  const rows: FightState[] = [];
  const boxes = new Map<object, [number, number]>();
  liveFight({ cls: 'barbarian', weapon: weaponOfFamily('sword'), off, outcome, motion: SIX, hero: sixKeyBarbarian() }, (s) => {
    rows.push(s);
    for (const c of s.flash.children) if (!boxes.has(c)) boxes.set(c, [Math.round(c.getLocalBounds().x), Math.round(c.getLocalBounds().y)]);
  });
  const first = (frame: string): number => rows.findIndex((r) => r.frame === frame);
  return { rows, first, swipes: [...boxes.values()] };
}

describe('pass RA-F: a move of up to six keys, the pure parts', () => {
  it('the frames of a move: b1, k1, then each later key and its bridge; three keys are the six frames they were', () => {
    expect(moveFrames('stab')).toEqual(['b1', 'k1', 'k2', 'b2', 'k3', 'b3'].map((k) => `mv_stab_${k}`));
    expect(moveFrames('cross', 6)).toEqual(['b1', 'k1', 'k2', 'b2', 'k3', 'b3', 'k4', 'b4', 'k5', 'b5', 'k6', 'b6'].map((k) => `mv_cross_${k}`));
    expect(classMoveFrames(SIX, 'barbarian', 'cross')).toHaveLength(12);
    expect(classMoveFrames(MOTION, 'barbarian', 'cross')).toEqual(moveFrames('cross', 6));     // live since its sheet C6
    expect(classMoveFrames(MOTION, 'legionnaire', 'stab')).toEqual(moveFrames('stab'));
    expect(classMoveFrames(MOTION, 'warrior', 'cross')).toEqual(moveFrames('cross'));          // no row: three keys
    expect(['mv_cross_k6', 'mv_cross_b6', 'mv_cross_k7', 'mv_cross_b0'].map((f) => MOVE_FRAME.test(f))).toEqual([true, true, false, false]);
  });

  it('the key count is the highest key named (3 at least); the action resolves on the first effect\'s step and presents on `resolve`', () => {
    expect([moveKeyCount(cross), hitStep(cross), resolveStep(cross), presentDelay(cross)]).toEqual([6, 2, 4, 12]);
    for (const cls of Object.keys(MOTION.attackMoves!)) {
      for (const [id, m] of Object.entries(MOTION.attackMoves![cls].moves)) {
        // the live rows: three keys, presented on the hit, but the barbarian pair's six-key moves (the second swing)
        expect([moveKeyCount(m), resolveStep(m), presentDelay(m)], `${cls}.${id}`).toEqual(SIX_KEY_CLASSES.includes(cls) ? [6, 4, 12] : FIVE_KEY_MOVES.includes(`${cls}.${id}`) ? [5, 4, 12] : SHIELD_MOVES[`${cls}.${id}`] ?? [3, hitStep(m), 0]);
      }
    }
    const late: AttackMove = { ...cross, resolve: 6 };
    expect([resolveStep(late), presentDelay(late)]).toEqual([6, 6 + 6 + 6 + 8]);
  });

  it('a sheet carries a move only with every key the move draws; without them the class plays its profile keys, as ever', () => {
    const live = sheetPoses('barbarian');
    const three = live.filter((p) => !/^mv_cross_[kb][456]$/.test(p));                         // the sheet as it was with three keys
    expect([sheetHasMove(three, 'cross'), sheetHasMove(three, 'cross', 6), sheetHasMove(live, 'cross', 6), sheetHasMove(sixKeyBarbarian().poses, 'cross', 6)]).toEqual([true, false, true, true]);
    const sword = weaponOfFamily('sword');
    expect(heroKeys(SIX, 'barbarian', sword, sixKeyBarbarian().poses).keys).toBe('mv_cross');
    expect(heroKeys(SIX, 'barbarian', sword, three).keys).toBe('attack');                      // three keys on the sheet: the core attack frames
    expect(heroKeys(MOTION, 'barbarian', sword, live).keys).toBe('mv_cross');
  });

  it('a step\'s frame names its key; keys 4 to 6 stand on a second strike and its follow on a sheet without them', () => {
    expect([1, 2, 3, 4, 5, 6].map((k) => keyPose(k as 1))).toEqual(['atk_wind2', 'attack', 'atk_follow', 'attack', 'atk_follow', 'atk_follow']);
    expect(moveAdvanceAt(cross, 0, 500)).toMatchObject({ pose: 'atk_wind1' });
    expect(moveAdvanceAt(cross, 0, 500).key).toBeUndefined();                                  // the bridge in
    expect(moveAdvanceAt(cross, 999, 500)).toMatchObject({ pose: 'attack', key: 2 });
    const from = { dx: -500, dy: 0, pose: 'attack' as const };
    expect([0, 6, 12, 19, 20, 27].map((t) => moveReturnAt(cross, from, t).key)).toEqual([3, 4, 5, 5, 6, 6]);
    expect(moveReturnFrames(cross)).toBe(6 + 6 + 8 + 8 + RETURN_FRAMES);
    expect(moveReturnAt(cross, from, 28)).toMatchObject({ pose: 'atk_follow', key: 6 });       // the way back starts on the last key
    expect(moveReturnAt(cross, from, 28 + RETURN_FRAMES).key).toBeUndefined();
  });

  it('the preview loop: READY, b1, k1, k2, b2, k3, b3, k4, b4, k5, b5, k6, b6; the contact on the hit step', () => {
    const seq = moveSequence('mv_cross', cross.sequence, hitStep(cross));
    expect(seq.map((s) => s.frame)).toEqual(['ready', ...moveFrames('cross', 6)]);
    expect(seq.filter((s) => s.contact).map((s) => s.frame)).toEqual([K(2)]);
    expect(seq.filter((s) => /_k\d$/.test(s.frame)).map((s) => s.frames)).toEqual([8, 6, 6, 6, 8, 8]);
    expect(moveSequence('attack', cross.sequence, 2).map((s) => s.frame)).toEqual(['ready', 'atk_wind1', 'atk_wind2', 'attack', 'atk_follow', 'attack', 'atk_follow', 'atk_follow']);
  });
});

describe('pass RA-F: the validator\'s new rules', () => {
  const bad = (change: (m: Record<string, unknown>) => void, re: RegExp): void => {
    const row = structuredClone(SIX_KEY_CROSS) as unknown as { moves: { cross: Record<string, unknown> } };
    change(row.moves.cross);
    expect(() => validateWeaponMotion(rawWithMoves({ ...LIVE, barbarian: row }))).toThrow(re);
  };
  const steps = (...keys: number[]) => keys.map((key) => ({ key, frames: 6 }));

  it('accepts the six-key row, which is the barbarian\'s live row (the berserker\'s is the same from a leap); the other live rows have neither `resolve` nor a `hand`', () => {
    expect(cross.resolve).toBe(4);
    expect(cross.effects.map((e) => e.hand)).toEqual(['main', 'off']);
    expect(MOTION.attackMoves!.barbarian).toEqual(SIX.attackMoves!.barbarian);
    for (const [cls, row] of Object.entries(MOTION.attackMoves!)) {
      if (SIX_KEY_CLASSES.includes(cls)) continue;
      for (const [id, m] of Object.entries(row.moves)) expect([m.resolve, m.effects.some((e) => e.hand)], `${cls}.${id}`).toEqual(FIVE_KEY_MOVES.includes(`${cls}.${id}`) ? [4, true] : SHIELD_MOVES[`${cls}.${id}`] ? [SHIELD_MOVES[`${cls}.${id}`][1], false] : [undefined, false]);
    }
  });

  it('every key 1 to n is shown, n at most 6', () => {
    bad((m) => { m.sequence = steps(1, 2, 4); m.resolve = 2; m.effects = [{ step: 2, effect: 'slash' }]; }, /sequence: key 3 is never shown/);
    bad((m) => { m.sequence = steps(2, 3); m.resolve = 2; m.effects = [{ step: 2, effect: 'slash' }]; }, /sequence: key 1 is never shown/);
    bad((m) => { m.sequence = steps(1, 2, 3, 4, 5, 6, 7); }, /sequence\[6\]\.key: expected a key, 1 to 6/);
    bad((m) => { m.sequence = steps(1, 2, 0); }, /sequence\[2\]\.key/);
  });

  it('`resolve` is a step from the first effect\'s to the last, and never with an arrival first effect', () => {
    bad((m) => { m.resolve = 1; }, /resolve: expected a step from the first effect's \(2\) to the last \(6\)/);
    bad((m) => { m.resolve = 7; }, /resolve: expected a step/);
    bad((m) => { m.resolve = 2.5; }, /resolve: expected a step/);
    bad((m) => {
      m.place = 'held'; m.projectile = { sprite: 'arrow', fromStep: 2 };
      m.effects = [{ step: 'arrival', effect: 'arrow' }];
    }, /resolve: the action resolves as the projectile arrives/);
  });

  it('an effect\'s `hand` is main or off, on a dual move only; no effect after the last step', () => {
    bad((m) => { m.effects = [{ step: 2, effect: 'slash', hand: 'left' }]; }, /effects\[0\]\.hand: expected main or off/);
    bad((m) => { m.place = 'held'; }, /effects\[0\]\.hand: only a place: dual move has two hands/);
    bad((m) => { m.effects = [{ step: 2, effect: 'slash' }, { step: 7, effect: 'slash' }]; }, /effects\[1\]\.step/);
  });
});

describe('pass RA-F: a six-key move in battle', () => {
  it('plays b1, then k1 to k6 in order by their frame names, each for its frames, then READY', () => {
    const { rows } = fight('hit');
    const runs: [string, number][] = [];
    for (const r of rows.filter((x) => x.phase !== 'announce' && x.phase !== 'round_end')) {
      const last = runs[runs.length - 1];
      if (last && last[0] === r.frame) last[1]++; else runs.push([r.frame, 1]);
    }
    expect(runs.map(([f]) => f)).toEqual(['ready', 'mv_cross_b1', K(1), K(2), K(3), K(4), K(5), K(6), 'ready']);
    expect(runs.slice(2, 6).map(([, n]) => n)).toEqual([8, 6, 6, 6]);                           // k5 and k6 hold while the result shows
    expect(runs[6][1]).toBe(8);
  });

  it('a hit: a swipe on step 2 with no number; the second swipe, the number, the line, the sound and the enemy\'s reaction on step 4', () => {
    const { rows, first, swipes } = fight('hit');
    const k2 = rows[first(K(2))];
    expect([k2.phase, k2.hits, k2.numbers, k2.presented, k2.sounds]).toEqual(['effect', ['hit.slash'], [], 0, 0]);
    expect(k2.lines.some((l) => l === 'Hero hits!')).toBe(false);
    const before = rows[first(K(4)) - 1];                                                     // the last frame of key 3
    expect([before.frame, before.phase, before.numbers, before.presented, before.sounds]).toEqual([K(3), 'effect', [], 0, 0]);
    const k4 = rows[first(K(4))];
    expect([k4.phase, k4.numbers, k4.sounds]).toEqual(['result', ['5'], 1]);
    expect(k4.presented).toBeGreaterThan(0);
    expect(k4.lines[k4.lines.length - 1]).toBe('Hero hits!');
    expect(first(K(4)) - first(K(2))).toBe(12);                                                // steps 2 and 3
    expect(swipes).toHaveLength(2);                                                            // one a hand, on its own step
    expect([swipes[1][0] - swipes[0][0], swipes[1][1] - swipes[0][1]]).toEqual(MOTION.places!.dual.effectOffset);
    expect(rows.filter((r) => r.frame === K(4)).every((r) => r.hits.includes('hit.slash'))).toBe(true);
    expect(rows.flatMap((r) => r.numbers).every((n) => n === '5')).toBe(true);                 // one number, never a second
    expect(rows.filter((r) => r.phase === 'step_back')).toHaveLength(RETURN_FRAMES);            // every step was played at the enemy
  });

  it('a miss: no swipe on any step, and Miss on step 4', () => {
    const { rows, first, swipes } = fight('miss');
    expect(swipes).toEqual([]);
    expect(rows.slice(0, first(K(4))).every((r) => r.numbers.length === 0)).toBe(true);
    expect([rows[first(K(4))].phase, rows[first(K(4))].numbers]).toEqual(['result', ['Miss']]);
    expect(rows.filter((r) => /_k\d$/.test(r.frame)).map((r) => r.frame).filter((f, i, a) => a.indexOf(f) === i)).toEqual([1, 2, 3, 4, 5, 6].map(K));
  });

  it('an empty off hand: the second swing is still played, one swipe, and the number on step 4', () => {
    const { rows, first, swipes } = fight('hit', null);
    expect(swipes).toHaveLength(1);
    expect(rows[first(K(2))].hits).toEqual(['hit.slash']);
    expect(rows[first(K(4))].numbers).toEqual(['5']);
    expect(rows[first(K(4)) - 1].numbers).toEqual([]);
    expect(rows.some((r) => r.frame === K(5)) && rows.some((r) => r.frame === K(6))).toBe(true);
    expect(rows.every((r) => r.off === null)).toBe(true);
  });

  it('a lost turn is neither played nor held back: a sleeping hero with a move shows no attack key', () => {
    const view = { moveOf: () => ({ id: 'cross', move: cross, fallback: false, group: 'sword', groupOnly: false, overlay: true, projectile: null, rest: 'shown' }),
      keyOverride: new Map(), overlayOverride: new Map(), namedOverride: new Map(), offhandOf: () => null, weaponOf: () => null, motion: SIX };
    const h = fightHarness(() => 0.5, view, true);
    (h.battle as unknown as { nextActorLosesTurn: () => boolean }).nextActorLosesTurn = () => true;
    const phases = new Set<string>();
    for (let i = 0; i < 400 && h.ctrl.animPhase !== 'round_end'; i++) { h.tick(); phases.add(h.ctrl.animPhase); }
    expect(h.ctrl.animPhase).toBe('round_end');
    expect(phases.has('effect')).toBe(false);
    const poses = (h.display.setActorPose as unknown as { mock: { calls: [unknown, string | null][] } }).mock.calls.map((c) => c[1]);
    expect(poses.filter((p) => p !== null)).toEqual([]);
  });
});

describe('pass RA-F, A2: the off hand\'s fist patch', () => {
  it('the loader: a cell of the off over band for each frame whose off grip says `over`, at the frame\'s column', () => {
    const hero = sixKeyBarbarian();
    const live = realSheet('barbarian@hw');
    // the live sheet carries the band since the importer's half of RA-F: a cell on each front off grip, on no other frame
    expect(live.poses.filter((_, i) => live.offOvers[i])).toEqual(live.poses.filter((p) => live.grips[p]?.off?.z === 'front'));
    expect(live.offOvers.some((t) => t !== null)).toBe(true);
    expect(bandlessBarbarian().offOvers.every((t) => t === null)).toBe(true);                  // a sheet without the band
    const front = hero.poses.filter((p) => hero.grips[p]?.off?.z === 'front');
    expect(front).toEqual(expect.arrayContaining([K(1), K(2), 'mv_cross_b2', K(3), 'mv_cross_b3', K(4)]));
    expect(hero.poses.filter((_, i) => hero.offOvers[i])).toEqual(front);
    const i = hero.poses.indexOf(K(2));
    const f = hero.offOvers[i]!.frame;
    // cols 24, cell 80 x 80 native px at the atlas scale 2: frame i at column i % 24 of band row 6 + floor(i / 24)
    expect([f.x, f.y, f.width, f.height]).toEqual([(i % 24) * 160, (6 + Math.floor(i / 24)) * 160, 160, 160]);
    const top = Math.min(...hero.textures.map((t) => t.frame.y));                               // the sheet's own first row on its page
    expect([hero.textures[i].frame.x, hero.textures[i].frame.y]).toEqual([(i % 24) * 160, top + Math.floor(i / 24) * 160]);   // the body cell: the same column
  });

  it('placedGrip(off): the patch on a front off grip that says `over`; none on a back grip, without the flag, or for the main hand', () => {
    const hero = sixKeyBarbarian();
    const art = new WeaponArt();
    art.setData(WEAPON_META, blankPage(1280, 64), SIX);
    const h = { hero, art, item: weaponOfFamily('axe') };
    expect(placedGrip(h, K(2), undefined, 'off').over).toBe(hero.offOvers[hero.poses.indexOf(K(2))]);
    expect(hero.grips.ready.off?.z).toBe('back');
    expect(placedGrip(h, 'ready', undefined, 'off').over).toBeUndefined();
    expect(placedGrip({ ...h, hero: bandlessBarbarian() }, K(2), undefined, 'off').over).toBeUndefined();
    expect(placedGrip(h, K(2), undefined, 'off').patch).toBe(false);
  });

  it('in battle: on a front off grip the off fist is drawn over the off weapon, which is over the body; on a back grip no fist', () => {
    let seen = 0;
    liveFight({ cls: 'barbarian', weapon: weaponOfFamily('sword'), off: weaponOfFamily('axe'), outcome: 'hit', motion: SIX, hero: sixKeyBarbarian() }, (s) => {
      const off = s.offView!;
      const at = (c: object): number => s.layer.children.indexOf(c as never);
      if (s.off === 'front') {
        seen++;
        expect(off.fist.visible, s.frame).toBe(true);
        expect(at(off.fist), s.frame).toBeGreaterThan(at(off.weapon));
        expect(at(off.weapon), s.frame).toBeGreaterThan(at(s.body));
      } else {
        expect(off.fist.visible, s.frame).toBe(false);
      }
    });
    expect(seen).toBeGreaterThan(20);
  });
});
