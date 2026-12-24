/**
 * Pass RA3 (docs/REMIX_ATTACK_PLAN.md 5.2, 6: E6 `float` / `mount` / `named`, E7 `dual`, E8 chain weapons), on
 * fixture moves and fixture grips (the live data has no `attackMoves` row and no sheet records an `off` grip yet):
 * the later steps of a move play while the result shows, so a second effect lands as its own step starts; a floating
 * weapon has no fist and bobs outside a move, flies and returns in one, a blink is never drawn between the hero and
 * the target; a mounted one never leaves the body; a dual class draws two weapons (none in an empty off hand) and two
 * hit effects; a chain weapon is handle, chain and head off its lash steps and the item's named frames on them.
 * The nunchaku itself is pinned unchanged by twoStick.test.ts and nunchakuFrames.test.ts, which this pass did not edit.
 */
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Container, Sprite, Texture } from 'pixi.js';
import { classFamiliesOf } from '../../../../src/data/attackMoves.js';
import { WEAPON_FAMILIES, type WeaponMotionData } from '../../../../src/types/weapons.js';
import { setClassCopies } from '../../../../src/data/classRows.js';
import { validateWeaponMotion } from '../../../../src/core/schemaValidationWeaponMotion.js';
import { dualClassesOf } from '../../../../src/core/schemaValidationRemix.js';
import { RETURN_FRAMES } from '../../../../src/scenes/battle/attackChoreography.js';
import { BATTLE_POSES, characterAtlas, type BattleFrames } from '../../../../src/rendering/CharacterAtlas.js';
import { setWeaponOverlay } from '../../../../src/core/weaponOverlay.js';
import { PartySpriteView } from '../../../../src/scenes/battle/partySpriteView.js';
import { HeroWeaponView, type WeaponStyle } from '../../../../src/scenes/battle/weapon/HeroWeaponView.js';
import { placedGrip } from '../../../../src/scenes/battle/weapon/heldPlacement.js';
import { namedStepFrame, placeWeapon, WHIRL_STEP } from '../../../../src/scenes/battle/weapon/gripPlacement.js';
import { twoStickApplies } from '../../../../src/scenes/battle/weapon/twoStick.js';
import { debugOffhand, setDebugOffhands } from '../../../../src/scenes/battle/weapon/offhand.js';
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
import { PREVIEW } from '../../../helpers/raPreview.js';
const preview = (id: string): ItemData => PREVIEW.find((w) => w.id === id)!;
const META = JSON.parse(readFileSync('assets/sprites/weapons-ai.json', 'utf8')) as WeaponAtlasMeta;
const k = (key: 1 | 2 | 3, frames: number, more: Record<string, unknown> = {}) => ({ key, frames, ...more });
const three = [k(1, 8), k(2, 6), k(3, 8)];

/** One class's row with the moves `moves` (the first is its fallback, a plain lunge with the sword). */
function movesOf(cls: string, moves: Record<string, Record<string, unknown>>, rest = 'shown'): WeaponMotionData {
  const cut = { families: ['sword'], path: 'lunge', place: 'held', sequence: three, effects: [{ step: 2, effect: 'slash' }] };
  return motionWithMoves({ [cls]: { fallback: 'cut', fallbackGroup: 'sword', rest, moves: { cut, ...moves } } });
}

/** A party view of one hero of class `cls` showing `weapon` (no sprite is built). */
function partyOf(cls: string, weapon: ItemData | null, motion: WeaponMotionData): PartySpriteView {
  const art = { motion, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArtType;
  const view = new PartySpriteView([new Character({ name: 'HERO', classData: ClassRegistry.getClass(cls)! })], art);
  view.weaponOverride.set(0, weapon);
  return view;
}

const labels = (c: Container): string[] => c.children.map((x) => x.label);
function play(h: ReturnType<typeof fightHarness>, each: () => void): void {
  for (let i = 0; i < 600 && h.ctrl.animPhase !== 'round_end'; i++) { h.tick(); each(); }
  expect(h.ctrl.animPhase).toBe('round_end');
}
/** Every frame of a Fight: the phase, the last pose set, the hit effects on screen. */
function record(h: ReturnType<typeof fightHarness>) {
  const setPose = h.display.setActorPose as unknown as { mock: { calls: [unknown, string | null][] } };
  const rows: { phase: string; pose: string; hits: string[] }[] = [];
  play(h, () => rows.push({ phase: h.ctrl.animPhase, pose: setPose.mock.calls[setPose.mock.calls.length - 1]?.[1] ?? 'none', hits: labels(h.layers.fx.flash) }));
  const first = (label: string): number => rows.findIndex((r) => r.hits.includes(label));
  const poseAt = (pose: string, phase: string): number => rows.findIndex((r) => r.pose === pose && r.phase === phase);
  return { rows, first, poseAt, count: (phase: string): number => rows.filter((r) => r.phase === phase).length };
}

beforeAll(async () => { await loadRealRegistries(); setClassCopies(CLASSES); });
afterEach(() => { setWeaponOverlay(null); setDebugOffhands([]); vi.restoreAllMocks(); });

describe('pass RA3 item 0: a move\'s later steps play while the result shows', () => {
  it('a strike on step 2 and a second effect on step 3: the second lands 6 frames (step 2\'s) after the first, with its key', () => {
    const m = movesOf('hunter', { double: { families: ['knife'], path: 'lunge', place: 'held', sequence: three,
      effects: [{ step: 2, effect: 'slash' }, { step: 3, effect: 'impact' }] } });
    const r = record(fightHarness(() => 0.5, partyOf('hunter', item('small_knife'), m), true));
    const hit = r.first('hit.slash');
    expect(r.rows[hit].phase).toBe('result');
    expect(r.first('hit.impact') - hit).toBe(6);
    expect(r.rows[r.first('hit.impact')].phase).toBe('result');
    expect(r.poseAt('atk_follow', 'result')).toBe(r.first('hit.impact'));     // key 3 starts with its effect
    expect(r.count('step_back')).toBe(RETURN_FRAMES);                         // nothing of the steps is left for the way back
  });

  it('the shield punch: the hit resolves on step 1 (the first effect), the strike is drawn as step 2 starts, then key 3', () => {
    const m = movesOf('hunter', { shield_stab: { families: ['knife'], path: 'lunge', place: 'held', sequence: three,
      effects: [{ step: 1, effect: 'punch' }, { step: 2, effect: 'stab' }] } });
    const h = fightHarness(() => 0.5, partyOf('hunter', item('small_knife'), m), true);
    const r = record(h);
    const hit = r.first('hit.punch');
    expect([r.rows[hit].phase, r.rows[hit].pose]).toEqual(['result', 'atk_wind2']);   // resolved on key 1
    expect(r.first('hit.stab') - hit).toBe(8);                                 // step 1's frames later
    expect(r.poseAt('attack', 'result')).toBe(r.first('hit.stab'));
    expect(r.poseAt('atk_follow', 'result') - r.first('hit.stab')).toBe(6);
    expect(r.rows.filter((x) => x.hits.length > 0).every((x) => x.hits.every((l) => l.startsWith('hit.')))).toBe(true);
    expect(h.ctrl.effects.floatingTexts.length).toBeLessThanOrEqual(1);       // one damage number for the action
  });

  it('a class without moves is not touched: no pose is set while its result shows', () => {
    const r = record(fightHarness(() => 0.5, partyOf('warrior', item('long_sword'), MOTION), true));
    const inResult = r.rows.filter((x) => x.phase === 'result').map((x) => x.pose);
    expect(new Set(inResult).size).toBe(1);
    expect(r.count('step_back')).toBe(RETURN_FRAMES);
  });
});

/** A weapon view on the fixture sheet with the live motion data and the fixture weapon atlas. `cls`: the sheet's
 *  class (`plain`: one with no weapon hands row, so a held weapon keeps its recorded layer and its fist patch). */
function viewOf(style: WeaponStyle, w: ItemData = item('long_sword'), frame = 'slash_strike', cls = 'plain') {
  const art = new WeaponArt();
  art.setData(WEAPON_META, blankPage(1280, 64), MOTION);
  const hero = { ...hwSheet(), id: `${cls}@hw` };
  const layer = new Container();
  const body = new Sprite(Texture.EMPTY);
  layer.addChild(body);
  const view = new HeroWeaponView(body, hero, art);
  view.setWeapon(w, undefined, style);
  view.show(frame, false);
  const lifts = (n: number): number[] => Array.from({ length: n }, () => { view.weapon.onRender?.(undefined as never); return view.lift; });
  return { view, art, hero, layer, body, lifts };
}

describe('pass RA3: place float and mount', () => {
  const g = hwSheet().grips.slash_strike;
  const plain = placeWeapon({ ...g, z: 'front' }, WEAPON_META.weapons.long_sword.frames, 2)!;

  it('the live data: a 1 px bob every 96 frames, the second effect of a dual move 14, 10 px off the first', () => {
    expect(MOTION.places).toEqual({ float: { bob: { amplitude: 1, period: 96 } }, dual: { effectOffset: [14, 10] } });
    expect(() => validateWeaponMotion({ ...RAW_MOTION, places: { float: { bob: { amplitude: 1, period: 0 } }, dual: { effectOffset: [1, 1] } } })).toThrow(/places\.float/);
    expect(() => validateWeaponMotion({ ...RAW_MOTION, places: { float: { bob: { amplitude: 1, period: 9 } } } })).toThrow(/places\.dual/);
  });

  it.each(['float', 'mount'] as const)('%s: the weapon at the recorded grip point and angle, over the body, no fist patch', (place) => {
    const held = viewOf({});
    expect(held.view.fist.visible).toBe(true);                                // the same frame, held: the fist over it
    const { view, layer, body } = viewOf({ place });
    expect(view.weapon.visible).toBe(true);
    expect(view.fist.visible).toBe(false);
    expect(view.z).toBe('front');
    expect(layer.children.indexOf(body)).toBeLessThan(layer.children.indexOf(view.weapon));
    expect(view.box).toEqual(plain.box);
    expect(view.boxAt('slash_strike')).toEqual(plain.box);
  });

  it('a frame whose hand rule puts the held weapon behind the body still floats in front', () => {
    const held = viewOf({}, item('long_sword'), 'ready', 'warrior');             // the warrior's lead hand: behind
    expect(held.view.z).toBe('back');
    expect(viewOf({ place: 'float' }, item('long_sword'), 'ready', 'warrior').view.z).toBe('front');
    expect(placedGrip({ hero: held.hero, art: held.art, item: item('long_sword') }, 'ready', undefined, 'mount'))
      .toMatchObject({ patch: false, grip: { x: held.hero.grips.ready.x, y: held.hero.grips.ready.y, z: 'front' } });
  });

  it('float bobs outside a move: 1 native px up and down once a period; mount, held and a float in a move never move', () => {
    const bob = MOTION.places!.float.bob;
    const seen = viewOf({ place: 'float', bob }).lifts(bob.period);
    expect(new Set(seen)).toEqual(new Set([-2, 0, 2]));                       // whole native px, x2
    expect(seen.slice(0, 5)).toEqual([0, 0, 0, 0, 0]);                        // slow: it starts level
    expect(seen.indexOf(2)).toBeLessThan(seen.indexOf(-2));
    for (const style of [{ place: 'mount' }, {}, { place: 'float' }] as WeaponStyle[]) {
      expect(new Set(viewOf(style).lifts(bob.period)), JSON.stringify(style)).toEqual(new Set([0]));
    }
  });

  it('the party view: a float class bobs at rest and not on a move\'s steps; a mount class and a class without moves never', () => {
    const fl = movesOf('gravity_adept', { hurl: { families: ['orb'], path: 'place', place: 'float', sequence: three,
      effects: [{ step: 'arrival', effect: 'impact' }], projectile: { sprite: 'weapon', fromStep: 2, returns: true } } });
    const view = partyOf('gravity_adept', preview('crystal_orb'), fl);
    expect(view.styleOf(0)).toEqual({ overlay: 'shown', place: 'float', named: undefined, bob: MOTION.places!.float.bob });
    view.overlayOverride.set(0, 'shown');
    expect(view.styleOf(0).bob).toBeUndefined();
    const mt = movesOf('automaton', { arm: { families: ['gun'], path: 'place', place: 'mount', sequence: three, effects: [{ step: 2, effect: 'shot' }] } });
    expect(partyOf('automaton', { ...preview('crystal_orb'), family: 'gun' }, mt).styleOf(0)).toEqual({ overlay: 'shown', place: 'mount', named: undefined, bob: undefined });
    expect(partyOf('warrior', item('long_sword'), fl).styleOf(0)).toEqual({ overlay: 'shown', place: 'held', named: undefined, bob: undefined });
  });

  /** A Fight with the orb: per frame, whether the overlay is hidden, the projectile's x, and the phase. */
  function hurl(projectile: Record<string, unknown>) {
    const m = movesOf('gravity_adept', { hurl: { families: ['orb'], path: 'place', place: 'float', sequence: three,
      effects: [{ step: 'arrival', effect: 'impact' }], projectile: { sprite: 'weapon', fromStep: 2, ...projectile } } });
    const view = partyOf('gravity_adept', preview('crystal_orb'), m);
    const h = fightHarness(() => 0.5, view, true);
    const rows: { hidden: boolean; x: number | null; phase: string; hit: boolean }[] = [];
    play(h, () => rows.push({ hidden: view.overlayOf(0) === 'hidden', x: h.ctrl.attack.stage!.projectile?.x ?? null, phase: h.ctrl.animPhase,
      hit: labels(h.layers.fx.flash).includes('hit.impact') }));
    return { rows, xs: rows.flatMap((r) => (r.x === null ? [] : [r.x])) };
  }

  it('float in a move: the weapon travels to the target and back, hidden from the hand meanwhile', () => {
    const { rows, xs } = hurl({ returns: true });
    expect(xs[0]).toBe(1380);                                                 // it leaves the hero
    expect(Math.min(...xs)).toBe(680);                                        // reaches the target's middle
    expect(xs[xs.length - 1]).toBeGreaterThan(1300);                          // and is back near the hand
    const out = xs.indexOf(680);
    expect(xs.slice(0, out + 1).every((x, i, a) => i === 0 || x < a[i - 1])).toBe(true);
    expect(xs.slice(out).every((x, i, a) => i === 0 || x > a[i - 1])).toBe(true);
    expect(rows.every((r) => (r.x !== null) === r.hidden)).toBe(true);        // away exactly while it flies
    expect(rows[rows.findIndex((r) => r.hit)].x).toBe(680);                   // the hit lands as it arrives
  });

  it('blink: never drawn between the hero and the target; shown at the target for the flight, then gone until READY', () => {
    const { rows, xs } = hurl({ blink: true });
    expect(new Set(xs)).toEqual(new Set([680]));                              // only ever at the target
    expect(xs.length).toBe(18);                                               // the 18 frames a flight would take
    const first = rows.findIndex((r) => r.x !== null);
    const last = rows.map((r) => r.x !== null).lastIndexOf(true);
    expect(rows.findIndex((r) => r.hit)).toBe(last + 1);                      // the hit resolves as they end
    expect(rows.slice(first, last + 1).every((r) => r.hidden)).toBe(true);
    const back = rows.findIndex((r, i) => i > last && !r.hidden);
    expect(rows.slice(last + 1, back).some((r) => r.phase === 'result')).toBe(true);   // hidden through the result
    expect(['step_back', 'beat', 'round_end']).toContain(rows[back].phase);            // back at READY
    expect(() => validateWeaponMotion(rawWithMoves({ hunter: { ...FIXTURE_MOVES.hunter, moves: { ...FIXTURE_MOVES.hunter.moves,
      shoot: { ...FIXTURE_MOVES.hunter.moves.shoot, projectile: { sprite: 'arrow', fromStep: 3, blink: true } } } } }))).toThrow(/projectile\.blink/);
  });

  it('mount never leaves the body: the validator refuses its weapon as a projectile; a shot may still fly', () => {
    const arm = (projectile: unknown): unknown => rawWithMoves({ hunter: { ...FIXTURE_MOVES.hunter, moves: { ...FIXTURE_MOVES.hunter.moves,
      shoot: { ...FIXTURE_MOVES.hunter.moves.shoot, place: 'mount', projectile } } } });
    expect(() => validateWeaponMotion(arm({ sprite: 'weapon', fromStep: 3 }))).toThrow(/a mounted weapon never leaves the body/);
    expect(() => validateWeaponMotion(arm({ sprite: 'shot', fromStep: 3 }))).not.toThrow();
    const m = validateWeaponMotion(arm({ sprite: 'shot', fromStep: 3 }));
    const view = partyOf('hunter', preview('short_bow'), m);
    const h = fightHarness(() => 0.5, view, true);
    play(h, () => expect(view.overlayOf(0)).not.toBe('hidden'));              // the weapon is on the body on every frame
  });
});

describe('pass RA E7: place dual', () => {
  const OFF = { x: 55, y: 48, angle: 90, a: 8, z: 'back' as const };
  const dual = movesOf('warrior', { both: { families: ['axe', 'hammer'], path: 'leap', place: 'dual', sequence: three, effects: [{ step: 2, effect: 'slash' }] } });

  function setup(motion: WeaponMotionData, weapon: string, off?: ItemData | null) {
    const hero = hwSheet();
    hero.grips.ready = { ...hero.grips.ready, off: OFF };
    const artFrames: BattleFrames = { frames: BATTLE_POSES.map((p) => hero.textures[Math.max(0, hero.poses.indexOf(p))]), scale: 2, cell: [80, 80], footRow: 76, hero };
    vi.spyOn(characterAtlas, 'getBattleFrames').mockReturnValue(artFrames);
    setWeaponOverlay(true);
    const wa = new WeaponArt();
    wa.setData({ ...WEAPON_META, weapons: { ...WEAPON_META.weapons, hand_axe: WEAPON_META.weapons.long_sword, hammer: WEAPON_META.weapons.staff } }, blankPage(1280, 64), motion);
    const char = new Character({ name: 'WARR', classData: ClassRegistry.getClass('warrior')! });
    char.equip('weapon', item(weapon));
    const layer = new Container();
    const view = new PartySpriteView([char], wa);
    view.create(layer);
    if (off !== undefined) view.offhandOverride.set(0, off);
    view.show(0, 'ready', false);
    return { view, layer, wa, body: view.sprites[0] as Sprite };
  }

  it('two grips on the frame draw two weapons: the off-hand one at the `off` grip, on its layer, with no fist patch', () => {
    const { view, layer, wa, body } = setup(dual, 'hand_axe', item('hammer'));
    const main = view.weaponView(0)!;
    const off = view.offView(0)!;
    expect([main.weapon.visible, off.weapon.visible]).toEqual([true, true]);
    expect(off.weaponItem?.id).toBe('hammer');
    expect(off.weapon.texture).toBe(wa.frames(item('hammer'))!.textures[8]);          // the off grip's angle
    expect(off.box).toEqual(placeWeapon(OFF, WEAPON_META.weapons.staff.frames, 2)!.box);
    expect(off.fist.visible).toBe(false);
    expect(layer.children.indexOf(off.weapon)).toBeLessThan(layer.children.indexOf(body));   // z back: under the body
    expect(main.weapon.texture).toBe(wa.frames(item('hand_axe'))!.textures[main.weapon.texture === wa.frames(item('hand_axe'))!.textures[24] ? 24 : 8]);
    expect(layer.children.filter((c) => c.label === 'heroWeapon' && c.visible).length).toBeGreaterThanOrEqual(2);
  });

  it('a frame with no `off` grip shows the main weapon alone; so does an empty off hand (no second view at all)', () => {
    const a = setup(dual, 'hand_axe', item('hammer'));
    a.view.frameOverride.set(0, 'slash_strike');
    a.view.show(0, 'ready', false);
    expect([a.view.weaponView(0)!.weapon.visible, a.view.offView(0)!.weapon.visible]).toEqual([true, false]);
    vi.restoreAllMocks();
    for (const off of [undefined, null]) {
      const b = setup(dual, 'hand_axe', off);
      expect(b.view.offhandOf(0)).toBeNull();
      expect(b.view.offView(0)).toBeNull();
      expect(b.layer.children.length).toBe(4);                                         // body, weapon, bar, fist
      vi.restoreAllMocks();
    }
  });

  it('only a dual move reads the off hand: the same class with a held move, or without a row, draws one weapon', () => {
    const held = setup(dual, 'long_sword', item('hammer'));                            // the sword plays the held fallback
    expect([held.view.moveOf(0)?.move.place, held.view.offhandOf(0), held.view.offView(0)]).toEqual(['held', null, null]);
    vi.restoreAllMocks();
    const classic = setup(MOTION, 'hand_axe', item('hammer'));
    expect([classic.view.moveOf(0), classic.view.offhandOf(0), classic.view.offView(0)]).toEqual([null, null, null]);
  });

  it('a debug scenario\'s off-hand item is shown (Classic has no off-hand slot; Remix\'s is task T2); the three RA3 scenarios are in the data', () => {
    const { view } = setup(dual, 'hand_axe');
    expect(view.offhandOf(0)).toBeNull();
    setDebugOffhands([item('hammer')]);
    expect([debugOffhand(0)?.id, debugOffhand(1), view.offhandOf(0)?.id]).toEqual(['hammer', null, 'hammer']);
    setDebugOffhands([]);
    expect(view.offhandOf(0)).toBeNull();
    const scenarios = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as { id: string; heroAnim?: string; party: { class: string; offhand?: string }[] }[];
    const of = (id: string) => scenarios.find((s) => s.id === id)!;
    expect(of('ra_barbarian').party.map((m) => [m.class, m.offhand])).toEqual([['barbarian', 'hand_axe'], ['berserker', 'cudgel']]);
    expect(of('ra_gravity').party.map((m) => m.class)).toEqual(['gravity_adept', 'void_walker']);
    expect(of('ra_beastmaster').party.map((m) => m.class)).toEqual(['beastmaster', 'summoner']);
    for (const id of ['ra_barbarian', 'ra_gravity', 'ra_beastmaster']) expect(of(id).heroAnim, id).toBe('moves');
    for (const s of scenarios) for (const m of s.party) if (m.offhand) expect(ItemRegistry.getItem(m.offhand) ?? preview(m.offhand), `${s.id}: ${m.offhand}`).toBeTruthy();
  });

  it('a dual move\'s two weapons strike on the same step: two effects, the second offset; an empty off hand: one', () => {
    const count = (off: ItemData | null) => {
      const view = partyOf('warrior', item('hand_axe'), dual);
      view.offhandOverride.set(0, off);
      const h = fightHarness(() => 0.5, view, true);
      h.advance();
      return h.layers.fx.flash.children.map((c) => [c.label, Math.round(c.getLocalBounds().x), Math.round(c.getLocalBounds().y)]);
    };
    const one = count(null);
    const two = count(item('hammer'));
    expect(one.map((e) => e[0])).toEqual(['hit.slash']);
    expect(two.map((e) => e[0])).toEqual(['hit.slash', 'hit.slash']);
    expect(two[0]).toEqual(one[0]);
    expect([(two[1][1] as number) - (two[0][1] as number), (two[1][2] as number) - (two[0][2] as number)]).toEqual(MOTION.places!.dual.effectOffset);
  });

  it('the hands table: a class with a dual move may name its second weapon\'s hand, the other one; no other class may', () => {
    const hands = RAW_MOTION.weaponHands as { classes: Record<string, Record<string, Record<string, unknown>>> };
    const withOff = (cls: string, offHand: string, moves: Record<string, unknown> = { warrior: (rawWithMoves(dual.attackMoves) as { attackMoves: Record<string, unknown> }).attackMoves.warrior }): unknown => ({
      ...rawWithMoves(moves),
      weaponHands: { ...hands, classes: { ...hands.classes, [cls]: { ...hands.classes[cls], idle: { ...hands.classes[cls].idle, offHand } } } },
    });
    const main = hands.classes.warrior.idle.weaponHand as string;
    const other = main === 'lead' ? 'rear' : 'lead';
    expect(dualClassesOf(dual.attackMoves)).toEqual(new Set(['warrior']));
    expect(dualClassesOf(MOTION.attackMoves)).toEqual(new Set(['barbarian', 'berserker', 'sky_captain', 'blade_dancer']));     // RA3: the live barbarian pair; RA5: the sky captain, the blade dancer
    const ok = validateWeaponMotion(withOff('warrior', other));
    expect(ok.weaponHands!.classes.warrior.idle.offHand).toBe(other);
    expect(() => validateWeaponMotion(withOff('warrior', main))).toThrow(/idle\.offHand: expected the other hand/);
    expect(() => validateWeaponMotion(withOff('thief', other))).toThrow(/thief\.idle\.offHand: only a class with a dual move/);
    // the off grip's layer is then that hand's (H8: lead behind the body, rear in front), not the recorded one
    const hero = hwSheet();
    hero.grips.ready = { ...hero.grips.ready, off: OFF };
    const wa = new WeaponArt();
    wa.setData(WEAPON_META, blankPage(1280, 64), ok);
    const z = placedGrip({ hero, art: wa, item: item('long_sword') }, 'ready', 'idle', 'off').grip!.z;
    expect(z).toBe(other === 'lead' ? 'back' : 'front');
  });
});

describe('pass RA E8: chain weapons', () => {
  const WHIP = preview('leather_whip');
  const cfg = MOTION.twoStick!;
  const nun = META.weapons.wooden_nunchaku;
  /** The real atlas with a flail and a kusarigama on the nunchaku's art (the second with a head of its own: the staff). */
  const meta: WeaponAtlasMeta = { ...META, weapons: { ...META.weapons, test_flail: nun,
    test_kusa: { ...nun, twoStick: { ...nun.twoStick!, head: META.weapons.staff.frames, headStone: META.weapons.staff.stone, headReach: 4, headLength: 9 } },
    test_plain: META.weapons.long_sword } };
  const chain = (id: string, family: ItemData['family']): ItemData => ({ ...WHIP, id, family });

  function setup(w: ItemData, style: WeaponStyle, frame = 'victory') {
    const art = new WeaponArt();
    art.setData(meta, blankPage(META.page.w * 2, META.page.h * 2), MOTION);
    const base = hwSheet();
    const g = { x: 22, y: 45, angle: 56.25, a: 5, z: 'front' as const, hand: 'n' as const };
    const hero = { ...base, id: 'beastmaster@hw', grips: { ...base.grips, ready: g, victory: g } };
    const layer = new Container();
    const body = new Sprite(Texture.EMPTY);
    layer.addChild(body);
    const view = new HeroWeaponView(body, hero, art);
    view.setWeapon(w, undefined, style);
    view.show(frame, false);
    return { view, wf: art.frames(w)!, layer };
  }

  it('the data: the nunchaku, flail and kusarigama are handle, chain and head; the whip is coiled; all of the nunchaku group', () => {
    expect([cfg.families, cfg.coiled]).toEqual([['nunchaku', 'flail', 'kusarigama'], ['whip']]);
    for (const f of ['nunchaku', 'flail', 'kusarigama']) expect(twoStickApplies(cfg, f, 'victory'), f).toBe(true);
    expect(twoStickApplies(cfg, 'whip', 'victory')).toBe(false);
    expect(() => validateWeaponMotion({ ...RAW_MOTION, twoStick: { ...cfg, families: ['nunchaku', 'sword'] } })).toThrow(/twoStick: sword is not of the nunchaku hold group/);
    expect(() => validateWeaponMotion({ ...RAW_MOTION, twoStick: { ...cfg, coiled: ['flail'] } })).toThrow(/twoStick\.coiled: flail is also in twoStick\.families/);
    expect(['rest', 'wind', 'snap'].map((f) => namedStepFrame(f as 'rest'))).toEqual(['rest', 'wind', 'snap']);
    expect([0, WHIRL_STEP, 2 * WHIRL_STEP].map((t) => namedStepFrame('whirl', t))).toEqual(['whirl_a', 'whirl_b', 'whirl_a']);
  });

  it('a flail off its lash steps: the handle at the grip angle, chain links and the hanging head (the handle\'s frames without a head)', () => {
    const { view, wf, layer } = setup(chain('test_flail', 'flail'), {});
    expect(view.sticks.layout).not.toBeNull();
    expect(view.weapon.texture).toBe(wf.textures[5]);
    expect(view.sticks.chain.children.length).toBeGreaterThanOrEqual(1);
    expect(view.sticks.second.texture).toBe(wf.textures[view.sticks.layout!.second.a]);
    expect(layer.children).toContain(view.sticks.second);
  });

  it('a chain weapon with a head of its own hangs the head, not a second handle', () => {
    const { view, wf } = setup(chain('test_kusa', 'kusarigama'), {});
    const a = view.sticks.layout!.second.a;
    expect(wf.twoStick!.head).toMatchObject({ reach: 4, length: 9 });
    expect(view.sticks.second.texture).toBe(wf.twoStick!.head!.textures[a]);
    expect(view.sticks.second.texture).not.toBe(wf.textures[a]);
    expect(view.weapon.texture).toBe(wf.textures[5]);                                  // the handle is the held piece
  });

  it('the lash steps (overlay: named) show the item\'s named frames and no chain; whirl alternates its two frames', () => {
    for (const [frame, want] of [['wind', 'wind'], ['snap', 'snap'], ['rest', 'rest'], ['whirl', 'whirl_a']] as const) {
      const { view, wf, layer } = setup(chain('test_flail', 'flail'), { named: frame });
      expect(view.weapon.texture, frame).toBe(wf.named!.textures[want]);
      expect(view.sticks.layout, frame).toBeNull();
      expect(layer.children).not.toContain(view.sticks.chain);
    }
    const { view, wf } = setup(chain('test_flail', 'flail'), { named: 'whirl' });
    const seen = Array.from({ length: 2 * WHIRL_STEP }, () => { view.weapon.onRender?.(undefined as never); return view.weapon.texture; });
    expect(new Set(seen)).toEqual(new Set([wf.named!.textures.whirl_a, wf.named!.textures.whirl_b]));
  });

  it('the whip (coiled): its rest frame at the grip on every frame outside the lash, no handle and chain; the lash frames on its steps', () => {
    for (const frame of ['ready', 'victory']) {
      const { view, wf } = setup(WHIP, {}, frame);
      expect(view.weapon.texture, frame).toBe(wf.named!.textures.rest);
      expect(view.sticks.layout, frame).toBeNull();
    }
    const lash = setup(WHIP, { named: 'snap' });
    expect(lash.view.weapon.texture).toBe(lash.wf.named!.textures.snap);
  });

  it('an item with no named frames shows its normal sprite on a named step', () => {
    const { view, wf } = setup(chain('test_plain', 'whip'), { named: 'snap' });
    expect(wf.named).toBeUndefined();
    expect(view.weapon.texture).toBe(wf.textures[5]);
    expect(view.sticks.layout).toBeNull();
  });

  it('in battle the stage names each lash step\'s frame: the beastmaster\'s crack shows wind, snap, then the plain weapon', () => {
    const view = partyOf('beastmaster', WHIP, motionWithMoves());
    const h = fightHarness(() => 0.5, view, true);
    const seen: string[] = [];
    play(h, () => {
      const s = view.styleOf(0);
      const now = `${s.overlay}:${s.named ?? '-'}`;
      if (seen[seen.length - 1] !== now) seen.push(now);
    });
    expect(seen).toEqual(['shown:-', 'shown:wind', 'shown:snap', 'shown:-']);
    expect(view.namedOverride.size).toBe(0);
    const bad = (seq: unknown[]): unknown => rawWithMoves({ beastmaster: { ...FIXTURE_MOVES.beastmaster, moves: { ...FIXTURE_MOVES.beastmaster.moves,
      crack: { ...FIXTURE_MOVES.beastmaster.moves.crack, sequence: seq } } } });
    expect(() => validateWeaponMotion(bad([k(1, 8, { overlay: 'named' }), k(2, 6)]))).toThrow(/sequence\[0\]\.frame/);
    expect(() => validateWeaponMotion(bad([k(1, 8, { overlay: 'named', frame: 'whirl_a' }), k(2, 6)]))).toThrow(/sequence\[0\]\.frame/);
    expect(() => validateWeaponMotion(bad([k(1, 8, { frame: 'wind' }), k(2, 6)]))).toThrow(/sequence\[0\]\.frame/);
  });
});

describe('pass RA3: the preview items and class families', () => {
  it('the preview list: no stand-in is left (pass RW): the first Remix weapon, or off-hand piece with a family, of each family with no Classic item; the whip carries its own named frames', () => {
    expect(PREVIEW.map((w) => [w.id, w.family])).toEqual([['javelin', 'spear'], ['fishing_harpoon', 'harpoon'], ['acid_flask', 'flask'], ['pike', 'polearm'], ['short_bow', 'bow'],
      ['light_crossbow', 'crossbow'], ['matchlock', 'musket'], ['leather_whip', 'whip'], ['cudgel', 'mace'], ['throwing_ring', 'chakram'], ['threshing_flail', 'flail'],
      ['kusarigama', 'kusarigama'], ['harvest_sickle', 'scythe'], ['flintlock', 'pistol'], ['crystal_orb', 'orb'],
      ['mandolin', 'instrument'], ['primer', 'tome'], ['tool_roll', 'tool'], ['paper_fan', 'fan']]);
    expect(PREVIEW.every((w) => w.type === 'weapon')).toBe(true);   // the four pieces are shown as weapons
    expect(Object.keys(META.weapons.leather_whip.named!).sort()).toEqual(['rest', 'snap', 'whirl_a', 'whirl_b', 'wind']);
    expect(META.weapons.leather_whip.twoStick).toBeUndefined();
    expect(META.weapons.preview_whip).toBeUndefined();
    expect(parse(readFileSync('assets/data/preview-weapons.yaml', 'utf-8'))).toEqual([]);
    // drawn art, no stand-in shape (pass RG)
    expect(['crystal_orb', 'cudgel', 'throwing_ring'].map((id) => [META.weapons[id].shape, META.weapons[id].standIn])).toEqual([['crystal_orb', undefined], ['cudgel', undefined], ['throwing_ring', undefined]]);
  });

  it('classFamilies: `any` is every family (the barbarian line); the gravity and beastmaster lines list theirs', () => {
    expect([MOTION.classFamilies!.barbarian, MOTION.classFamilies!.berserker]).toEqual(['any', 'any']);
    expect(classFamiliesOf(MOTION, 'barbarian')).toEqual([...WEAPON_FAMILIES]);
    expect(classFamiliesOf(MOTION, 'void_walker')).toEqual(['staff', 'orb', 'sword', 'great_sword', 'hammer', 'mace', 'chakram']);
    expect(classFamiliesOf(MOTION, 'gravity_adept')).toEqual(classFamiliesOf(MOTION, 'void_walker'));
    expect(classFamiliesOf(MOTION, 'beastmaster')).toEqual(['whip', 'claw']);      // ruling 2026-12-22: no knife, no axe
    expect(classFamiliesOf(MOTION, 'summoner')).toEqual(['whip', 'claw', 'staff']);
    expect(classFamiliesOf(MOTION, 'warrior')).toBeUndefined();
    expect(() => validateWeaponMotion({ ...RAW_MOTION, classFamilies: { barbarian: 'all' } })).toThrow(/classFamilies\.barbarian/);
    const cls = (id: string) => CLASSES.find((c) => c.id === id)!;
    const ids = (id: string) => playlist('moves', cls(id), ItemRegistry.getAllByType('weapon'), MOTION, [], PREVIEW).map((p) => p.weapon?.id);
    expect(ids('barbarian').slice(0, PREVIEW.length).sort()).toEqual(PREVIEW.map((w) => w.id).sort());   // every preview item
    expect(ids('beastmaster')[0]).toBe('leather_whip');
    expect(ids('gravity_adept').slice(0, 3)).toEqual(['crystal_orb', 'cudgel', 'throwing_ring']);
  });
});
