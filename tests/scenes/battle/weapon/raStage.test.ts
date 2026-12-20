/**
 * Pass RA2 (docs/REMIX_ATTACK_PLAN.md 5.2, 6: E4 projectiles, E5 hit effects, E6 overlay states), on fixture moves
 * (the live data has no `attackMoves` row yet): an arrow leaves on its step and the action resolves as it lands; a
 * thrown weapon hides the overlay until READY, a returning one until it is caught; each effect lands on its own step
 * in place of the one slash; a step's `hidden` and `drawn` overlay and the class's `rest` state; `isRanged`.
 * A class without moves is untouched: raIsolation.test.ts pins it, and the last block here its one slash.
 */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { hitStep, isRanged, resolvesOnArrival } from '../../../../src/data/attackMoves.js';
import { HIT_EFFECTS, type WeaponMotionData } from '../../../../src/types/weapons.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { validatePreviewWeapons } from '../../../../src/core/schemaValidationPreviewWeapons.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { advanceFrames } from '../../../../src/scenes/battle/attackChoreography.js';
import { moveStepAt } from '../../../../src/scenes/battle/weapon/moveChoreography.js';
import { flightAt, flightFrames, launchPoint, travelAngleIndex, travelRotation } from '../../../../src/scenes/battle/weapon/moveProjectile.js';
import { hitEffect } from '../../../../src/scenes/battle/weapon/hitEffects.js';
import { HeroWeaponView } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { playlist } from '../../../../src/scenes/battle/weapon/heroMotionPreview.js';
import { WeaponArt, type WeaponArt as WeaponArtType, type WeaponAtlasMeta } from '../../../../src/rendering/WeaponArt.js';
import { ClassRegistry } from '../../../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../../../src/data/ItemRegistry.js';
import { Character } from '../../../../src/entities/Character.js';
import type { ItemData } from '../../../../src/types/index.js';
import { loadRealRegistries } from '../../../helpers/realData.js';
import { blankPage, hwSheet, WEAPON_META } from '../../../helpers/hwFixtures.js';
import { fightHarness } from '../../../helpers/fightHarness.js';
import { CLASSES, ITEMS, MOTION, RAW_MOTION } from '../../../helpers/raIsolation.js';
import { FIXTURE_MOVES, motionWithMoves, rawWithMoves } from '../../../helpers/raFixtures.js';

const item = (id: string): ItemData => ITEMS.find((i) => i.id === id)!;
const PREVIEW = validatePreviewWeapons(parse(readFileSync('assets/data/preview-weapons.yaml', 'utf-8')));
const BOW = PREVIEW.find((w) => w.id === 'preview_bow')!;
const k = (key: 1 | 2 | 3, frames: number, overlay?: 'shown' | 'hidden' | 'drawn') => ({ key, frames, ...(overlay ? { overlay } : {}) });

/** The hunter with, beside its fixture bow move: a knife thrown from its place (`returns` / `tether` as asked), and
 *  a sword move of two effects on two steps (its fallback). */
function hunterMoves(projectile: Record<string, unknown>, rest: 'shown' | 'hidden' = 'shown'): WeaponMotionData {
  const row = {
    fallback: 'double', fallbackGroup: 'sword', rest,
    moves: {
      shoot: FIXTURE_MOVES.hunter.moves.shoot,
      throw: { families: ['knife'], path: 'place', place: 'held', sequence: [k(1, 8), k(2, 6), k(3, 8)],
        effects: [{ step: 'arrival', effect: 'stab' }], projectile: { sprite: 'weapon', fromStep: 2, ...projectile } },
      double: { families: ['sword'], path: 'lunge', place: 'held', sequence: [k(1, 8), k(2, 6), k(3, 8)],
        effects: [{ step: 2, effect: 'slash' }, { step: 3, effect: 'impact' }] },
    },
  };
  return motionWithMoves({ hunter: row });
}

/** A party view of one hero of class `cls` showing `weapon` (no sprite is built: the projectile leaves the hero's box). */
function partyOf(cls: string, weapon: ItemData | null, motion: WeaponMotionData, frames: WeaponArtType['frames'] = () => null): PartySpriteView {
  const art = { motion, load: () => Promise.resolve(), frames } as unknown as WeaponArtType;
  const view = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)! })], art);
  view.weaponOverride.set(0, weapon);
  return view;
}

const labels = (c: Container): string[] => c.children.map((x) => x.label);
/** Play a harness to the end of its action; `each` runs after every frame. */
function play(h: ReturnType<typeof fightHarness>, each: () => void): void {
  for (let i = 0; i < 600 && h.ctrl.animPhase !== 'round_end'; i++) { h.tick(); each(); }
  expect(h.ctrl.animPhase).toBe('round_end');
}

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });

describe('pass RA E4: the pure parts of a projectile', () => {
  const P = MOTION.projectiles!;

  it('the live data: 40 px a frame, at least 6 frames, an arrow and a shot drawn from data', () => {
    expect([P.speed, P.minFrames, Object.keys(P.sprites)]).toEqual([40, 6, ['arrow', 'shot']]);
    expect(P.sprites.arrow).toEqual({ length: 14, width: 1, head: 3, colours: ['#c8a868', '#f0f0f8'] });
  });

  it('a flight lasts its distance at the speed, never less than the minimum; its point is clamped to its ends', () => {
    expect(flightFrames(P, { x: 1380, y: 380 }, { x: 680, y: 380 })).toBe(18);
    expect(flightFrames(P, { x: 100, y: 0 }, { x: 60, y: 0 })).toBe(6);
    expect(flightAt({ x: 100, y: 0 }, { x: 0, y: 50 }, 5, 10)).toEqual({ x: 50, y: 25 });
    expect(flightAt({ x: 100, y: 0 }, { x: 0, y: 50 }, 99, 10)).toEqual({ x: 0, y: 50 });
    expect(flightAt({ x: 100, y: 0 }, { x: 0, y: 50 }, -1, 10)).toEqual({ x: 100, y: 0 });
  });

  it('the weapon points along its travel: atlas angle 0 flies left, 8 up, 16 right, 24 down', () => {
    const o = { x: 0, y: 0 };
    expect([{ x: -9, y: 0 }, { x: 0, y: -9 }, { x: 9, y: 0 }, { x: 0, y: 9 }].map((to) => travelAngleIndex(o, to))).toEqual([0, 8, 16, 24]);
    expect(travelRotation(o, { x: -9, y: 0 })).toBeCloseTo(Math.PI);
    expect(travelRotation(o, { x: 9, y: 0 })).toBeCloseTo(0);
  });

  it('it leaves the weapon box: its middle for the weapon itself, its end nearest the target for an arrow; no box: the hero\'s', () => {
    const weapon = { x: 100, y: 40, width: 20, height: 60 };
    const hero = { x: 110, y: 0, width: 160, height: 160 };
    expect(launchPoint(true, weapon, hero, { x: 0, y: 0 })).toEqual({ x: 110, y: 70 });
    expect(launchPoint(false, weapon, hero, { x: 0, y: 0 })).toEqual({ x: 100, y: 70 });
    expect(launchPoint(false, weapon, hero, { x: 900, y: 0 })).toEqual({ x: 120, y: 70 });
    expect(launchPoint(true, null, hero, { x: 0, y: 0 })).toEqual({ x: 110, y: 80 });
  });

  it('the step that has started: 0 on the bridge in, the hit step from the advance\'s end, the later ones on the way back', () => {
    const stab = FIXTURE_MOVES.legionnaire.moves.stab;           // a lunge, steps 8, 6, 8, hit on 2: step 1 ends as it arrives
    const n = advanceFrames('lunge');
    expect([0, n - 9, n - 8, n - 1, n, n + 25].map((t) => moveStepAt(stab, 'advance', t))).toEqual([0, 0, 1, 1, 2, 2]);
    expect([0, 7, 8, 30].map((t) => moveStepAt(stab, 'return', t))).toEqual([3, 3, 3, 3]);
    const shoot = FIXTURE_MOVES.hunter.moves.shoot;              // place, steps 10, 12, 8, the arrow on 3
    expect([0, 9, 10, 21, 22, 60].map((t) => moveStepAt(shoot, 'advance', t))).toEqual([1, 1, 2, 2, 3, 3]);
    expect(moveStepAt(shoot, 'return', 0)).toBe(3);
  });

  it('isRanged: a move in place with a projectile, and no other', () => {
    expect(isRanged(FIXTURE_MOVES.hunter.moves.shoot)).toBe(true);
    expect(isRanged(FIXTURE_MOVES.hunter.moves.cut)).toBe(false);
    expect(isRanged(FIXTURE_MOVES.bard.moves.strum)).toBe(false);                      // in place, no projectile
    expect(isRanged({ ...FIXTURE_MOVES.hunter.moves.shoot, path: 'lunge' })).toBe(false);   // thrown on the run
    expect(resolvesOnArrival(FIXTURE_MOVES.hunter.moves.shoot)).toBe(true);
    expect(hitStep(FIXTURE_MOVES.hunter.moves.shoot)).toBe(3);
  });
});

describe('pass RA E4: the projectiles validator', () => {
  const bad = (p: unknown, re: RegExp): void => { expect(() => validateWeaponMotion({ ...RAW_MOTION, projectiles: p })).toThrow(re); };
  const live = RAW_MOTION.projectiles as Record<string, unknown>;

  it('refuses a malformed section', () => {
    bad({ ...live, speed: 0 }, /projectiles\.speed/);
    bad({ ...live, minFrames: 0.5 }, /projectiles\.minFrames/);
    bad({ ...live, sprites: { weapon: { length: 3, width: 1, head: 1, colours: ['#ffffff', '#ffffff'] } } }, /projectiles\.sprites\.weapon/);
    bad({ ...live, sprites: { arrow: { length: 3, width: 1, head: 4, colours: ['#ffffff', '#ffffff'] } } }, /projectiles\.sprites\.arrow/);
    bad({ ...live, sprites: { arrow: { length: 3, width: 1, head: 1, colours: ['white', '#ffffff'] } } }, /projectiles\.sprites\.arrow\.colours/);
    bad({ ...live, tether: { width: 1, colour: 'grey' } }, /projectiles\.tether/);
    bad({ ...live, gravity: 1 }, /projectiles/);
  });

  it('a move\'s projectile sprite is `weapon` or a drawn sprite of the section, and needs the section', () => {
    const withSprite = (sprite: string): unknown => rawWithMoves({ hunter: { ...FIXTURE_MOVES.hunter,
      moves: { ...FIXTURE_MOVES.hunter.moves, shoot: { ...FIXTURE_MOVES.hunter.moves.shoot, projectile: { sprite, fromStep: 3 } } } } });
    for (const s of ['arrow', 'shot', 'weapon']) expect(() => validateWeaponMotion(withSprite(s)), s).not.toThrow();
    expect(() => validateWeaponMotion(withSprite('knife'))).toThrow(/moves\.shoot\.projectile\.sprite: expected one of weapon, arrow, shot/);
    const { projectiles: _gone, ...rest } = withSprite('arrow') as Record<string, unknown>;
    expect(() => validateWeaponMotion(rest)).toThrow(/moves\.shoot\.projectile: needs the projectiles section/);
  });
});

describe('pass RA E4: an arrow in battle', () => {
  it('leaves as its step starts, flies to the target, and the action resolves as it lands; the bow is drawn on step 2', () => {
    const view = partyOf('hunter', BOW, motionWithMoves());
    const h = fightHarness(() => 0.5, view, true);
    const stage = h.ctrl.attack.stage!;
    const seen: { t: number; flying: boolean; overlay: string; resolved: boolean; x: number | null }[] = [];
    let t = -1;                                                   // sample t: t frames into the advance
    while (!h.resolved && t < 400) {
      h.tick();
      if (h.ctrl.animPhase !== 'step_forward' && !h.resolved) continue;
      if (t < 0) { t = 0; continue; }                             // the announce frame that hands over: no advance yet
      seen.push({ t: ++t, flying: stage.flying, overlay: view.overlayOf(0), resolved: h.resolved, x: stage.projectile?.x ?? null });
    }
    const at = (n: number) => seen.find((s) => s.t === n)!;
    // steps of 10, 12 and 8 frames: shown, drawn, then the arrow leaves on step 3
    expect([at(1).overlay, at(9).overlay, at(10).overlay, at(21).overlay, at(22).overlay]).toEqual(['shown', 'shown', 'drawn', 'drawn', 'shown']);
    expect(seen.filter((s) => s.flying).map((s) => s.t)).toEqual(Array.from({ length: 18 }, (_, i) => 22 + i));   // 22 .. 39
    expect(at(21).x).toBeNull();
    expect(at(22).x).toBe(1380);                                  // the hero box's end nearest the target
    expect(at(30).x!).toBeLessThan(at(23).x!);
    expect(seen.filter((s) => s.resolved).map((s) => s.t)).toEqual([40]);   // 22 + 18 frames of flight
    expect(at(40).flying).toBe(false);                            // it landed: gone
    expect(labels(h.layers.fx.spell)).toEqual([]);
    expect(labels(h.layers.fx.flash)).toEqual(['hit.arrow']);     // the arrival effect, in place of the slash
    expect(h.ctrl.effects.floatingTexts.length).toBe(1);          // the damage number, once
    play(h, () => {});
    expect(view.overlayOverride.size).toBe(0);
  });

  it('the projectile is the data\'s drawn arrow, turned to fly left', () => {
    const h = fightHarness(() => 0.5, partyOf('hunter', BOW, motionWithMoves()), true);
    for (let i = 0; i < 400 && !h.ctrl.attack.stage!.flying; i++) h.tick();
    const p = h.ctrl.attack.stage!.projectile!;
    expect(p.label).toBe('projectile.arrow');
    expect(p.parent).toBe(h.layers.fx.spell);
    expect(p.rotation).toBeCloseTo(Math.PI);
    expect([Math.round(p.getLocalBounds().width), Math.round(p.getLocalBounds().height)]).toEqual([28, 2]);   // 14 x 1 native px, x2
  });

  it('a miss: the arrow still flies, no effect is drawn', () => {
    const h = fightHarness(() => 0.5, partyOf('hunter', BOW, motionWithMoves()));
    expect(h.advance()).toBe(40);
    expect(labels(h.layers.fx.flash)).toEqual([]);
  });

  it('a fallback weapon (a sabre) and bare hands never fire: no projectile at any frame', () => {
    for (const w of [item('sabre'), null]) {
      const h = fightHarness(() => 0.5, partyOf('hunter', w, motionWithMoves()), true);
      play(h, () => expect(h.ctrl.attack.stage!.flying).toBe(false));
    }
  });
});

describe('pass RA E4: a thrown weapon', () => {
  /** The overlay state at each change, with the phase and pose it changed in. */
  function throwKnife(projectile: Record<string, unknown>, rest: 'shown' | 'hidden' = 'shown') {
    const view = partyOf('hunter', item('small_knife'), hunterMoves(projectile, rest));
    const reshow = vi.spyOn(view, 'reshow');
    const h = fightHarness(() => 0.5, view, true);
    const setPose = h.display.setActorPose as unknown as { mock: { calls: [unknown, string | null][] } };
    const log: string[] = [];
    let tether = false;
    play(h, () => {
      const pose = setPose.mock.calls[setPose.mock.calls.length - 1]?.[1] ?? 'none';
      const now = `${view.overlayOf(0)} ${h.ctrl.animPhase} ${pose}${h.ctrl.attack.stage!.flying ? ' flying' : ''}`;
      if (log[log.length - 1] !== now) log.push(now);
      tether ||= labels(h.layers.fx.spell).includes('projectile.tether');
    });
    return { log, reshow, tether, h, view };
  }

  it('without `returns`: the overlay is hidden from the throw until the hero stands at READY', () => {
    const { log, reshow, tether, h } = throwKnife({});
    expect(log[0]).toBe('shown announce none');
    const thrown = log.findIndex((l) => l.includes('flying'));
    expect(log[thrown]).toBe('hidden step_forward attack flying');          // it leaves on step 2 (key 2)
    const back = log.findIndex((l, i) => i > thrown && l.startsWith('shown'));
    expect(log[back]).toMatch(/^shown (step_back ready|beat|round_end)/);
    for (const l of log.slice(thrown, back)) expect(l).toMatch(/^hidden /);  // through the result and the last key
    expect(log.slice(thrown, back).some((l) => l.startsWith('hidden result'))).toBe(true);
    expect(log.slice(thrown, back).some((l) => l.startsWith('hidden step_back atk_follow'))).toBe(true);
    expect(log.slice(back).every((l) => l.startsWith('shown'))).toBe(true);
    expect(reshow).not.toHaveBeenCalled();
    expect(tether).toBe(false);
    expect(labels(h.layers.fx.spell)).toEqual([]);
  });

  it('with `returns`: it flies back and the overlay shows again when it is caught, before READY; `tether` draws the line', () => {
    const { log, reshow, tether, h } = throwKnife({ returns: true, tether: true });
    const thrown = log.findIndex((l) => l.includes('flying'));
    expect(log[thrown]).toBe('hidden step_forward attack flying');
    expect(log).toContain('hidden result attack flying');                    // still away after the hit: on its way back
    const caught = log.findIndex((l, i) => i > thrown && l.startsWith('shown'));
    expect(log[caught]).toMatch(/^shown result (attack|atk_follow)$/);       // caught while the result shows
    expect(log.slice(caught).every((l) => l.startsWith('shown'))).toBe(true);
    expect(reshow).toHaveBeenCalledTimes(1);
    expect(tether).toBe(true);
    expect(labels(h.layers.fx.spell)).toEqual([]);                           // the line goes with it
  });

  it('the thrown weapon is its own atlas sprite, on the frame that points along its travel', () => {
    const art = new WeaponArt();
    art.setData({ ...WEAPON_META, weapons: { small_knife: WEAPON_META.weapons.long_sword } }, blankPage(1280, 64), hunterMoves({}));
    const view = partyOf('hunter', item('small_knife'), art.motion!, (i) => art.frames(i));
    const h = fightHarness(() => 0.5, view, true);
    for (let i = 0; i < 400 && !h.ctrl.attack.stage!.flying; i++) h.tick();
    const p = h.ctrl.attack.stage!.projectile!;
    expect(p.label).toBe('projectile.weapon');
    expect(p).toBeInstanceOf(Sprite);
    expect((p as Sprite).texture).toBe(art.frames(item('small_knife'))!.textures[0]);   // angle 0: it flies left
    expect(p.y + 6).toBe(380);                                               // its 30 x 6 px frame centred on the line
  });

  it('a class whose rest state is hidden: nothing in the hand before the first step and after READY', () => {
    const { log } = throwKnife({ returns: true }, 'hidden');
    expect(log[0]).toBe('hidden announce none');
    expect(log.some((l) => l.startsWith('shown step_forward atk_wind2'))).toBe(true);   // step 1 names no state: shown
    expect(log[log.length - 1]).toMatch(/^hidden /);
  });
});

describe('pass RA E5: each effect of a move on its own step', () => {
  it('two effects land on two steps: the first as the action resolves, the second as its step starts (while the result shows, RA3); one number', () => {
    const h = fightHarness(() => 0.5, partyOf('hunter', item('long_sword'), hunterMoves({})), true);
    const first: Record<string, string> = {};
    let numbers = 0;
    play(h, () => {
      for (const l of labels(h.layers.fx.flash)) first[l] ??= h.ctrl.animPhase;
      numbers = Math.max(numbers, h.ctrl.effects.floatingTexts.length);
      expect(labels(h.layers.fx.flash).every((l) => l.startsWith('hit.'))).toBe(true);   // never the classic slash
    });
    expect(first).toEqual({ 'hit.slash': 'result', 'hit.impact': 'result' });   // 6 frames apart: raPlaces.test.ts
    expect(numbers).toBe(1);
  });

  it('on a miss none is drawn, on either step', () => {
    const h = fightHarness(() => 0.5, partyOf('hunter', item('long_sword'), hunterMoves({})));
    play(h, () => expect(labels(h.layers.fx.flash)).toEqual([]));
  });

  it('every effect has a drawing, tinted by the weapon\'s element; slash is the classic three strokes', () => {
    const box = { x: 100, y: 100, width: 160, height: 160 };
    for (const e of HIT_EFFECTS) {
      const g = hitEffect(e, box, 0xff8040);
      expect([g.label, g.tint], e).toEqual([`hit.${e}`, 0xff8040]);
      const b = g.getLocalBounds();
      expect(b.width > 8 && b.height > 0 && b.x >= box.x - 40 && b.x + b.width <= box.x + box.width + 40, e).toBe(true);
    }
  });

  it('a class without moves keeps its one slash (drawn by the action numbers, no stage run)', () => {
    const h = fightHarness(() => 0.5, partyOf('warrior', item('long_sword'), hunterMoves({})), true);
    h.advance();
    expect(h.ctrl.attack.move).toBeNull();
    expect(h.layers.fx.flash.children.length).toBe(1);
    expect(labels(h.layers.fx.flash)[0].startsWith('hit.')).toBe(false);
    play(h, () => expect(h.ctrl.attack.stage!.flying).toBe(false));
  });
});

describe('pass RA E6: the overlay states', () => {
  const hero = hwSheet();
  const drawnSet = WEAPON_META.weapons.staff.frames;
  const meta: WeaponAtlasMeta = { ...WEAPON_META, weapons: { ...WEAPON_META.weapons, preview_bow: { ...WEAPON_META.weapons.long_sword, drawn: drawnSet } } };
  const art = new WeaponArt();
  art.setData(meta, blankPage(1280, 64), MOTION);
  const shown = (w: ItemData, overlay?: 'shown' | 'hidden' | 'drawn') => {
    const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, art);
    v.setWeapon(w, undefined, { overlay });
    v.show('ready', false);
    return { visible: v.weapon.visible, width: v.box?.width ?? null, lead: v.boxAt('ready')?.width ?? null, fist: v.fist.visible };
  };

  it('drawn: the item\'s second sprite when the atlas entry carries one, else its normal sprite', () => {
    expect(art.frames(BOW)!.drawn!.frames).toBe(drawnSet);
    expect(art.frames(item('long_sword'))!.drawn).toBeUndefined();
    expect(shown(BOW)).toMatchObject({ visible: true, width: 60, lead: 60 });            // the 30 px sprite, x2
    expect(shown(BOW, 'drawn')).toMatchObject({ visible: true, width: 100, lead: 100 }); // the 50 px drawn set
    expect(shown(item('long_sword'), 'drawn')).toEqual(shown(item('long_sword')));
  });

  it('hidden: no weapon, no box, no fist patch; the weapon is still the hero\'s', () => {
    expect(shown(BOW, 'hidden')).toEqual({ visible: false, width: null, lead: null, fist: false });
    const v = new HeroWeaponView(new Sprite(Texture.EMPTY), hero, art);
    v.setWeapon(BOW, undefined, { overlay: 'hidden' });
    expect(v.weaponItem).toBe(BOW);
  });

  it('the party view: a step\'s state over the class\'s rest state; `named` draws as shown; a class without moves is always shown', () => {
    const view = partyOf('hunter', BOW, hunterMoves({}, 'hidden'));
    expect(view.overlayOf(0)).toBe('hidden');
    view.overlayOverride.set(0, 'drawn');
    expect(view.overlayOf(0)).toBe('drawn');
    view.overlayOverride.set(0, 'named');
    expect(view.overlayOf(0)).toBe('shown');
    expect(partyOf('warrior', item('long_sword'), hunterMoves({}, 'hidden')).overlayOf(0)).toBe('shown');
    expect(partyOf('hunter', BOW, MOTION).overlayOf(0)).toBe('shown');                   // the live data: no row
  });

  it('the preview loop carries each step\'s state: the bow drawn on its second key, the rest state on READY and the bridges', () => {
    const cls = CLASSES.find((c) => c.id === 'hunter')!;
    const list = playlist('moves', cls, ItemRegistry.getAllByType('weapon'), motionWithMoves(), [], PREVIEW);
    expect(list[0].weapon?.id).toBe('preview_bow');
    expect(list[0].seq.map((s) => [s.frame, s.overlay])).toEqual([['ready', undefined], ['atk_wind1', undefined], ['atk_wind2', 'shown'],
      ['attack', 'drawn'], ['atk_follow', 'shown']]);
    // a class without a row names no state on any frame
    const classic = playlist('moves', CLASSES.find((c) => c.id === 'warrior')!, ItemRegistry.getAllByType('weapon'), MOTION, [], PREVIEW);
    expect(classic.every((p) => p.seq.every((s) => s.overlay === undefined))).toBe(true);
  });
});
