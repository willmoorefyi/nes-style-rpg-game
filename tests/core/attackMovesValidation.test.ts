/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 3, 5.1, E1, E2): the validators of the hold groups, the class families, the
 * attack moves, a move's animation in the weapon hands table, and the preview weapons.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import { validatePreviewWeapons } from '../../src/core/schemaValidationPreviewWeapons.js';
import { HOLD_GROUPS, WEAPON_FAMILIES } from '../../src/types/weapons.js';
import { holdGroupOf, resolveMove } from '../../src/data/attackMoves.js';
import type { ItemData } from '../../src/types/index.js';
import { MOTION, RAW_MOTION, ITEMS, CLASSES } from '../helpers/raIsolation.js';
import { FIXTURE_MOVES, rawWithMoves } from '../helpers/raFixtures.js';

const clone = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
/** The fixture moves with one change. */
const moved = (change: (m: typeof FIXTURE_MOVES) => void): unknown => { const m = clone(FIXTURE_MOVES); change(m); return rawWithMoves(m); };

describe('pass RA E1: the 13 new families and the hold groups', () => {
  it('30 families: the 16 before pass RA, the 13 of plan section 3, then pass RG\'s musket (the merge of 2026-12-23)', () => {
    expect(WEAPON_FAMILIES.slice(16)).toEqual(['polearm', 'crossbow', 'pistol', 'whip', 'flail', 'mace', 'kusarigama', 'scythe',
      'chakram', 'fan', 'harpoon', 'flask', 'orb', 'musket']);
    expect(WEAPON_FAMILIES).toHaveLength(30);
    for (const f of WEAPON_FAMILIES) expect(MOTION.families[f], f).toBeDefined();
  });

  it('no Classic item has a new family', () => {
    const fresh: readonly string[] = WEAPON_FAMILIES.slice(16);
    expect(ITEMS.filter((i) => fresh.includes(i.family ?? '')).map((i) => i.id)).toEqual([]);
  });

  it('every family has exactly one default hold group, as the plan\'s table', () => {
    expect(Object.keys(MOTION.holdGroups!)).toEqual([...HOLD_GROUPS]);
    expect(MOTION.holdGroups).toEqual({
      knife: ['knife', 'pistol', 'fan', 'chakram', 'tool', 'flask'], sword: ['sword', 'katana', 'mace'], fencing: ['rapier'],
      heavy: ['great_sword', 'hammer', 'axe', 'scythe'], pole: ['staff', 'spear', 'polearm', 'harpoon'],
      nunchaku: ['nunchaku', 'flail', 'whip', 'kusarigama'], fist: ['claw'], longgun: ['gun', 'crossbow', 'musket'], bow: ['bow'],
      object: ['tome', 'orb', 'instrument'], float: [], mount: [],
    });
    for (const f of WEAPON_FAMILIES) expect(holdGroupOf(MOTION, f), f).toBeDefined();
    expect(holdGroupOf(MOTION, 'axe')).toBe('heavy');
    expect(holdGroupOf(MOTION, 'spear')).toBe('pole');
  });

  it('the validator refuses a family in two groups, a family in none, an unknown group', () => {
    const groups = RAW_MOTION.holdGroups as Record<string, string[]>;
    const withGroups = (g: unknown): unknown => ({ ...RAW_MOTION, holdGroups: g });
    expect(() => validateWeaponMotion(withGroups({ ...groups, bow: ['bow', 'gun'] }))).toThrow(/holdGroups\.bow: gun is already in longgun/);
    expect(() => validateWeaponMotion(withGroups({ ...groups, bow: [] }))).toThrow(/holdGroups: bow has no default hold group/);
    expect(() => validateWeaponMotion(withGroups({ ...groups, sling: [] }))).toThrow(/holdGroups\.sling: unknown hold group/);
    expect(() => validateWeaponMotion(withGroups({ ...groups, bow: ['bow', 'sling'] }))).toThrow(/holdGroups\.bow/);
  });

  it('classFamilies: the legionnaire, hunter, barbarian (any), gravity and beastmaster pairs; classes that exist', () => {
    const gravity = ['staff', 'orb', 'sword', 'great_sword', 'hammer', 'mace', 'chakram'];
    expect(MOTION.classFamilies).toEqual({ legionnaire: ['sword', 'spear'], centurion: ['sword', 'spear'],
      hunter: ['bow', 'crossbow', 'knife'], ranger: ['bow', 'crossbow', 'knife', 'sword', 'spear'],
      barbarian: 'any', berserker: 'any', gravity_adept: gravity, void_walker: gravity,
      beastmaster: ['whip', 'claw'], summoner: ['whip', 'claw', 'staff'],   // ruling 2026-12-22: no knife, no axe
      arquebusier: ['musket', 'crossbow', 'pistol', 'knife'], rifleman: ['musket', 'crossbow', 'pistol', 'knife'],
      ronin: ['katana', 'great_sword'], samurai: ['katana', 'great_sword', 'bow', 'spear'],
      fencer: ['rapier', 'knife', 'whip'], duelist: ['rapier', 'knife', 'whip', 'pistol'],
      aeronaut: ['sword', 'knife', 'pistol', 'musket'], sky_captain: ['sword', 'knife', 'pistol', 'musket'],
      witch_hunter: ['crossbow', 'pistol', 'sword', 'knife'], inquisitor: ['crossbow', 'pistol', 'sword', 'knife', 'mace', 'flail'],
      dancer_hero: ['fan', 'knife', 'whip', 'chakram'], blade_dancer: ['fan', 'knife', 'sword', 'whip'],
      diver: ['spear', 'knife', 'hammer', 'harpoon'], abyssal_knight: ['spear', 'knife', 'hammer', 'harpoon', 'claw'],
      landsknecht: ['spear', 'polearm', 'great_sword'], dragoon: ['spear', 'polearm', 'great_sword'],
      shieldmaiden: ['spear', 'sword', 'mace', 'axe'], valkyrie: ['spear', 'sword', 'mace', 'axe'],
      tinker: ['tool', 'hammer', 'crossbow'], machinist: ['tool', 'hammer', 'crossbow', 'pistol'],
      cleric: ['mace', 'hammer', 'staff', 'flail'], paladin: ['mace', 'hammer', 'staff', 'sword', 'flail'],
      clockmaker: ['rapier', 'flail', 'chakram'], chronomancer: ['rapier', 'staff', 'flail', 'chakram'],
      apothecary: ['flask', 'knife', 'tool'], plague_doctor: ['flask', 'knife', 'tool', 'staff', 'flail'],
      shaman: ['staff', 'mace', 'spear', 'knife'], druid: ['staff', 'mace', 'spear', 'knife', 'scythe', 'whip'],
      bard: ['instrument', 'rapier', 'knife'], virtuoso: ['instrument', 'rapier', 'knife'],
      rune_knight: ['sword', 'great_sword', 'katana', 'mace', 'spear'], mystic_warrior: ['sword', 'great_sword', 'katana', 'mace', 'spear'],
      warlock: ['knife', 'staff', 'tome', 'orb'], necromancer: ['knife', 'staff', 'tome', 'orb', 'scythe'],
      scholar_hero: ['tome', 'orb', 'staff'], sage_hero: ['tome', 'orb', 'staff'],
      automaton: ['claw', 'hammer', 'tool', 'pistol', 'sword'], android: ['claw', 'hammer', 'tool', 'pistol', 'sword'],
      dark_fighter_hero: ['great_sword', 'sword', 'axe', 'scythe'], death_knight_hero: ['great_sword', 'sword', 'axe', 'scythe'] });
    for (const id of Object.keys(MOTION.classFamilies!)) expect(CLASSES.some((c) => c.id === id), id).toBe(true);
    const withFams = (f: unknown): unknown => ({ ...RAW_MOTION, classFamilies: f });
    expect(() => validateWeaponMotion(withFams({ hunter: ['bow', 'sling'] }))).toThrow(/classFamilies\.hunter/);
    expect(() => validateWeaponMotion(withFams({ hunter: ['bow', 'bow'] }))).toThrow(/classFamilies\.hunter/);
    expect(() => validateWeaponMotion(withFams({ hunter: ['bow', 'crossbow', 'knife'] }))).not.toThrow();
  });
});

describe('pass RA E2: the attack moves validator', () => {
  it('the live data: the legionnaire pair has its rows and no override; the fencer pair has its moves and no override either (RA4)', () => {
    const live = MOTION.attackMoves!;
    expect(Object.keys(live).sort()).toEqual(['abyssal_knight', 'aeronaut', 'android', 'apothecary', 'arquebusier', 'automaton', 'barbarian', 'bard', 'beastmaster', 'berserker', 'blade_dancer', 'centurion', 'chronomancer', 'cleric', 'clockmaker', 'dancer_hero', 'dark_fighter_hero', 'death_knight_hero', 'diver', 'dragoon', 'druid', 'duelist', 'fencer', 'gravity_adept', 'hunter', 'inquisitor', 'landsknecht', 'legionnaire', 'machinist', 'mystic_warrior', 'necromancer', 'paladin', 'plague_doctor', 'ranger', 'rifleman', 'ronin', 'rune_knight', 'sage_hero', 'samurai', 'scholar_hero', 'shaman', 'shieldmaiden', 'sky_captain', 'summoner', 'tinker', 'valkyrie', 'virtuoso', 'void_walker', 'warlock', 'witch_hunter']);
    // the arquebusier pair: the shot fired in place (a `shot` flies from the firing key), the knife cut a dash
    expect([live.arquebusier.fallback, live.arquebusier.fallbackGroup, Object.keys(live.arquebusier.moves)]).toEqual(['cut', 'knife', ['fire', 'cut']]);
    expect(live.arquebusier.moves.fire).toMatchObject({ path: 'place', families: ['musket', 'crossbow', 'pistol'], projectile: { sprite: 'shot', fromStep: 2 } });
    expect(Object.keys(live.rifleman.moves)).toEqual(['kneel_fire', 'cut']);
    // 2026-12-23: pass RG's `musket` is the long gun of every fire move (pass RA's `gun` has no item and is in no class or move)
    const musket = (parse(readFileSync('assets/data/remix/items.yaml', 'utf8')) as ItemData[]).find((i) => i.family === 'musket')!;
    for (const [cls, id] of [['arquebusier', 'fire'], ['rifleman', 'kneel_fire'], ['aeronaut', 'fire'], ['sky_captain', 'flourish_fire']] as const) {
      expect(resolveMove(MOTION, cls, musket.family!), `${cls} ${musket.id}`).toMatchObject({ id, fallback: false, groupOnly: false, projectile: { sprite: 'shot', fromStep: 2 } });
      expect(live[cls].moves[id].path).toBe('place');
      expect(holdGroupOf(MOTION, musket.family!)).toBe('longgun');
      expect(live[cls].moves[id].effects).toEqual([{ step: 'arrival', effect: 'shot' }]);
      expect(MOTION.classFamilies![cls]).toContain('musket');
    }
    expect(JSON.stringify([MOTION.classFamilies, Object.values(live).map((r) => Object.values(r.moves).map((m) => m.families))])).not.toMatch(/"gun"/);
    // the ronin pair: the weapon shown at rest and on every key of the draw (ruling 2026-12-22; it was hidden at rest and on key 1), any weapon plays the draw cut
    expect([live.ronin.fallback, live.ronin.fallbackGroup, live.ronin.rest, live.samurai.rest]).toEqual(['draw_cut', 'sword', 'shown', 'shown']);
    expect(live.ronin.moves.draw_cut.sequence.map((s) => s.overlay ?? 'shown')).toEqual(['shown', 'shown', 'shown']);
    expect(Object.keys(live.samurai.moves)).toEqual(['draw_cut', 'overhead_draw', 'thrust']);
    // the fencer pair: a lunge (rapier, knife), the whip's lash on a lunge, the duelist's pistol fired in place
    expect([live.fencer.fallback, live.fencer.fallbackGroup, Object.keys(live.fencer.moves)]).toEqual(['lunge', 'fencing', ['lunge', 'lash']]);
    expect([live.duelist.fallback, Object.keys(live.duelist.moves)]).toEqual(['feint_lunge', ['feint_lunge', 'lash', 'side_shot']]);
    // RA5, the aeronaut pair: a swoop on a leap, a shot in place; the sky captain's point-and-fire is its dual move
    expect([live.aeronaut.fallback, live.aeronaut.fallbackGroup, Object.keys(live.aeronaut.moves)]).toEqual(['swoop_cut', 'sword', ['swoop_cut', 'fire']]);
    expect(live.aeronaut.moves.swoop_cut).toMatchObject({ path: 'leap', families: ['sword', 'knife'] });
    expect(Object.entries(live.sky_captain.moves).map(([id, m]) => [id, m.place])).toEqual([['swoop_cut', 'held'], ['point_fire', 'dual'], ['flourish_fire', 'held']]);
    // RA5, the witch hunter pair: a shot in place, a backhand on a dash; the inquisitor's overhead and lash on a lunge
    expect([live.witch_hunter.fallback, live.witch_hunter.fallbackGroup, Object.keys(live.witch_hunter.moves)]).toEqual(['backhand', 'sword', ['fire', 'backhand']]);
    expect(Object.entries(live.inquisitor.moves).map(([id, m]) => [id, m.path])).toEqual([['fire', 'place'], ['overhead', 'lunge'], ['lash', 'lunge']]);
    // RA5, the dancer pair: a turn on a dash, a lash, a thrown chakram; the blade dancer's five-key double spin is its dual move
    expect(Object.entries(live.dancer_hero.moves).map(([id, m]) => [id, m.path])).toEqual([['pirouette', 'dash'], ['ribbon_lash', 'lunge'], ['throw', 'place']]);
    expect(live.blade_dancer.moves.double_spin).toMatchObject({ place: 'dual', resolve: 4 });
    expect(live.blade_dancer.moves.double_spin.sequence).toHaveLength(5);
    expect(live.duelist.moves.side_shot).toMatchObject({ path: 'place', families: ['pistol'], projectile: { sprite: 'shot', fromStep: 2 } });
    // RA3, the gravity pair: no hand holds the weapon, so the one move of each is its fallback too, in place: the
    // adept's flies out and back, the void walker's blinks (hidden on key 2); a Classic knife plays it with no flight
    expect([live.gravity_adept.fallback, live.gravity_adept.fallbackGroup, live.gravity_adept.rest, Object.keys(live.gravity_adept.moves)]).toEqual(['hover_strike', 'float', 'shown', ['hover_strike']]);
    expect(live.gravity_adept.moves.hover_strike).toMatchObject({ path: 'place', place: 'float', projectile: { sprite: 'weapon', fromStep: 2, returns: true }, effects: [{ step: 'arrival', effect: 'impact' }] });
    expect(live.void_walker.moves.rift_strike).toMatchObject({ path: 'place', place: 'float', projectile: { sprite: 'weapon', fromStep: 2, blink: true } });
    expect(live.void_walker.moves.rift_strike.sequence.map((s) => s.overlay ?? 'shown')).toEqual(['shown', 'hidden', 'shown']);
    expect(resolveMove(MOTION, 'gravity_adept', 'staff')).toMatchObject({ id: 'hover_strike', fallback: false, group: 'float', projectile: { returns: true } });
    expect(resolveMove(MOTION, 'gravity_adept', 'knife')).toMatchObject({ id: 'hover_strike', fallback: true, group: 'float', projectile: null });
    expect(resolveMove(MOTION, 'void_walker', null)).toMatchObject({ id: 'rift_strike', fallback: true, overlay: false, projectile: null });
    // RA3, the beastmaster: the whip (and a Classic nunchaku) cracks in place on its named frames, a claw and bare hands rake;
    // ruling 2026-12-22: the cut is gone, any other weapon plays the rake (the fallback), held on the knife group at rest
    expect([live.beastmaster.fallback, live.beastmaster.fallbackGroup, Object.keys(live.beastmaster.moves)]).toEqual(['rake', 'knife', ['lash', 'rake']]);
    expect(live.beastmaster.moves.lash).toMatchObject({ families: ['whip', 'nunchaku'], path: 'place', place: 'held', effects: [{ step: 2, effect: 'whip' }] });
    expect(live.beastmaster.moves.lash.sequence.map((s) => s.frame)).toEqual(['wind', 'snap', undefined]);
    expect(resolveMove(MOTION, 'beastmaster', null)).toMatchObject({ id: 'rake', fallback: false, overlay: false });
    expect(resolveMove(MOTION, 'beastmaster', 'nunchaku')).toMatchObject({ id: 'lash', fallback: false });
    expect(resolveMove(MOTION, 'beastmaster', 'knife')).toMatchObject({ id: 'rake', fallback: true, group: 'knife', projectile: null });
    // the summoner: the beastmaster's two moves, and a staff commands in place (the called beast's claw lands on step 2)
    const { command, ...two } = live.summoner.moves;
    expect({ ...live.summoner, moves: two }).toEqual(live.beastmaster);
    expect(command).toMatchObject({ families: ['staff'], path: 'place', place: 'held', effects: [{ step: 2, effect: 'claw' }] });
    expect(resolveMove(MOTION, 'summoner', 'staff')).toMatchObject({ id: 'command', fallback: false });
    expect(resolveMove(MOTION, 'summoner', 'nunchaku')).toMatchObject({ id: 'lash', fallback: false });
    expect(resolveMove(MOTION, 'summoner', 'axe')).toMatchObject({ id: 'rake', fallback: true, group: 'knife' });
    // the berserker: the barbarian's row from a leap, on its own six keys
    expect(live.berserker).toEqual({ ...live.barbarian, fallback: 'leap_cross', moves: { leap_cross: { ...live.barbarian.moves.cross, path: 'leap' } } });
    expect(resolveMove(MOTION, 'berserker', null)).toMatchObject({ id: 'leap_cross', fallback: false, overlay: false });
    // RA3, the barbarian: one move for every family (`families: any`), a weapon in each hand, on a lunge; six keys
    // since the first feedback round: a swipe a hand (steps 2 and 4), presented on the second
    expect([live.barbarian.fallback, live.barbarian.fallbackGroup, live.barbarian.rest, Object.keys(live.barbarian.moves)]).toEqual(['cross', 'sword', 'shown', ['cross']]);
    expect(live.barbarian.moves.cross).toMatchObject({ families: 'any', path: 'lunge', place: 'dual', resolve: 4,
      effects: [{ step: 2, effect: 'slash', hand: 'main' }, { step: 4, effect: 'slash', hand: 'off' }] });
    expect(live.barbarian.moves.cross.sequence).toEqual([{ key: 1, frames: 8 }, { key: 2, frames: 6 }, { key: 3, frames: 6 }, { key: 4, frames: 6 }, { key: 5, frames: 8 }, { key: 6, frames: 8 }]);
    for (const f of WEAPON_FAMILIES) expect(resolveMove(MOTION, 'barbarian', f), f).toMatchObject({ id: 'cross', fallback: false });
    expect(resolveMove(MOTION, 'barbarian', null)).toMatchObject({ id: 'cross', fallback: false, overlay: false });
    // `any` owns every family: a second move may list none, and anything else than a list or `any` is refused
    type RawMoves = Record<string, { moves: Record<string, Record<string, unknown>> }>;
    const liveMoved = (change: (m: RawMoves) => void): unknown => { const raw = clone(RAW_MOTION) as { attackMoves: RawMoves }; change(raw.attackMoves); return raw; };
    expect(() => validateWeaponMotion(liveMoved((m) => { m.barbarian.moves.chop = { ...m.barbarian.moves.cross, families: ['axe'] }; })))
      .toThrow(/attackMoves\.barbarian\.moves\.chop\.families: axe is already played by the move cross/);
    expect(() => validateWeaponMotion(liveMoved((m) => { m.barbarian.moves.cross.families = 'all'; }))).toThrow(/moves\.cross\.families: expected a list of families, none twice, or any/);
    // RA2, the hunter pair: a shot in place whose arrow resolves the action on arrival, a cut on the fallback, and
    // the ranger's thrown spear (the weapon's own sprite flies; key 3 hides the overlay)
    expect([live.hunter.fallback, live.hunter.fallbackGroup, Object.keys(live.hunter.moves)]).toEqual(['cut', 'knife', ['shoot', 'cut']]);
    expect(live.hunter.moves.shoot).toMatchObject({ families: ['bow', 'crossbow'], path: 'place', place: 'held',
      projectile: { sprite: 'arrow', fromStep: 3 }, effects: [{ step: 'arrival', effect: 'arrow' }] });
    expect(live.hunter.moves.shoot.sequence[1]).toMatchObject({ key: 2, overlay: 'drawn' });
    expect(live.hunter.moves.cut).toMatchObject({ families: ['knife'], path: 'dash', effects: [{ step: 2, effect: 'slash' }] });
    expect([live.ranger.fallback, live.ranger.fallbackGroup, Object.keys(live.ranger.moves)]).toEqual(['cut', 'knife', ['kneel_shot', 'cut', 'throw']]);
    expect(live.ranger.moves.cut.families).toEqual(['knife', 'sword']);
    expect(live.ranger.moves.throw).toMatchObject({ families: ['spear'], path: 'place', projectile: { sprite: 'weapon', fromStep: 3 },
      effects: [{ step: 'arrival', effect: 'stab' }] });
    expect(live.ranger.moves.throw.projectile?.returns).toBeUndefined();
    expect(live.ranger.moves.throw.sequence[2]).toMatchObject({ key: 3, overlay: 'hidden' });
    for (const id of ['hunter', 'ranger']) expect(MOTION.classes[id]?.override, id).toBeUndefined();
    expect([live.legionnaire.fallback, live.legionnaire.fallbackGroup, Object.keys(live.legionnaire.moves)]).toEqual(['stab', 'sword', ['stab']]);
    expect(live.legionnaire.moves.stab).toMatchObject({ families: ['sword', 'spear'], path: 'lunge', place: 'held', effects: [{ step: 2, effect: 'stab' }] });
    expect([live.centurion.fallback, live.centurion.fallbackGroup, Object.keys(live.centurion.moves)]).toEqual(['shield_stab', 'sword', ['shield_stab', 'overhand']]);
    expect(live.centurion.moves.shield_stab).toMatchObject({ families: ['sword'], path: 'lunge', effects: [{ step: 1, effect: 'blunt' }, { step: 2, effect: 'stab' }] });
    expect(live.centurion.moves.overhand).toMatchObject({ families: ['spear'], path: 'lunge', effects: [{ step: 2, effect: 'stab' }] });
    for (const id of ['legionnaire', 'centurion']) expect(MOTION.classes[id]?.override, id).toBeUndefined();
    for (const id of ['fencer', 'duelist']) expect(MOTION.classes[id]?.override, id).toBeUndefined();   // RA4: the pair's moves landed
  });

  it('accepts the fixture moves (the plan\'s hunter example among them)', () => {
    expect(() => validateWeaponMotion(rawWithMoves())).not.toThrow();
  });

  it('refuses a family in two moves of one class', () => {
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.moves.cut.families = ['knife', 'bow']; })))
      .toThrow(/attackMoves\.hunter\.moves\.cut\.families: bow is already played by the move shoot/);
    // the same family in moves of two classes is fine
    expect(() => validateWeaponMotion(moved((m) => { m.bard.moves.flourish.families = ['rapier', 'knife', 'sword']; }))).not.toThrow();
  });

  it('refuses a class with both an attackMoves row and a classes.<id>.override', () => {
    // no live class has an override since the fencer pair's moves landed (RA4): one is given to the warrior here
    const classes = { ...(RAW_MOTION.classes as Record<string, object>), warrior: { override: { sword: 'thrust' } } };
    expect(() => validateWeaponMotion({ ...RAW_MOTION, classes, attackMoves: { warrior: FIXTURE_MOVES.legionnaire } }))
      .toThrow(/attackMoves\.warrior: the class also has classes\.warrior\.override/);
    expect(() => validateWeaponMotion({ ...RAW_MOTION, attackMoves: { hunter: FIXTURE_MOVES.hunter } })).not.toThrow();
  });

  it('refuses a fallback move that is in place, has a projectile, or uses an overlay state', () => {
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.fallback = 'shoot'; }))).toThrow(/attackMoves\.hunter\.fallback: shoot is in place/);
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.moves.cut.projectile = { sprite: 'weapon', fromStep: 2 }; })))
      .toThrow(/attackMoves\.hunter\.fallback: cut has a projectile/);
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.moves.cut.sequence[1].overlay = 'hidden'; })))
      .toThrow(/attackMoves\.hunter\.fallback: cut uses an overlay state/);
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.moves.cut.sequence[1].overlay = 'shown'; }))).not.toThrow();
    // RA4: a class sheathed at rest (`rest: hidden`, the ronin line) may hide a fallback step; never draw or name one
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.rest = 'hidden'; m.hunter.moves.cut.sequence[0].overlay = 'hidden'; }))).not.toThrow();
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.rest = 'hidden'; m.hunter.moves.cut.sequence[1].overlay = 'drawn'; })))
      .toThrow(/attackMoves\.hunter\.fallback: cut uses an overlay state/);
    expect(() => validateWeaponMotion(moved((m) => { m.hunter.fallback = 'slice'; }))).toThrow(/attackMoves\.hunter\.fallback: expected the id of one of its moves/);
  });

  it('RA3: a class no hand holds a weapon for (fallback group float or mount) names an in-place move with a projectile or an overlay state as its fallback', () => {
    const hover = (group: string, extra: Record<string, unknown> = {}): unknown => ({ ...RAW_MOTION, attackMoves: { gravity_adept: { fallback: 'hover', fallbackGroup: group, rest: 'shown',
      moves: { hover: { families: ['orb'], path: 'place', place: 'float', sequence: [{ key: 1, frames: 8 }, { key: 2, frames: 6, overlay: 'hidden' }, { key: 3, frames: 8 }],
        effects: [{ step: 'arrival', effect: 'impact' }], projectile: { sprite: 'weapon', fromStep: 2, returns: true }, ...extra } } } } });
    expect(() => validateWeaponMotion(hover('float'))).not.toThrow();
    expect(() => validateWeaponMotion(hover('mount', { place: 'held' }))).not.toThrow();
    expect(() => validateWeaponMotion(hover('sword'))).toThrow(/attackMoves\.gravity_adept\.fallback: hover is in place/);
    expect(() => validateWeaponMotion({ ...RAW_MOTION, attackMoves: { gravity_adept: { fallback: 'none', fallbackGroup: 'float', rest: 'shown',
      moves: (hover('float') as { attackMoves: { gravity_adept: { moves: unknown } } }).attackMoves.gravity_adept.moves } } })).toThrow(/fallback: expected the id of one of its moves/);
  });

  it('refuses a malformed move: path, place, sequence, effects, projectile, ids, unknown keys', () => {
    const bad = (change: (m: Record<string, Record<string, unknown>>) => void, re: RegExp): void => {
      expect(() => validateWeaponMotion(moved((m) => change(m.hunter.moves as unknown as Record<string, Record<string, unknown>>)))).toThrow(re);
    };
    bad((m) => { m.cut.path = 'classic'; }, /moves\.cut\.path/);
    bad((m) => { m.cut.place = 'thrown'; }, /moves\.cut\.place/);
    bad((m) => { m.cut.families = ['sling']; }, /moves\.cut\.families/);
    bad((m) => { m.cut.sequence = []; }, /moves\.cut\.sequence/);
    bad((m) => { m.cut.sequence = [{ key: 7, frames: 6 }]; }, /sequence\[0\]\.key/);   // RA-F: a move has at most six keys
    bad((m) => { m.cut.sequence = [{ key: 1, frames: 0 }]; }, /sequence\[0\]\.frames/);
    bad((m) => { m.cut.sequence = [{ key: 1, frames: 6, hold: 3 }]; }, /sequence\[0\]\.hold/);
    bad((m) => { m.shoot.sequence = [{ key: 1, frames: 6, overlay: 'glowing' }]; }, /sequence\[0\]\.overlay/);
    bad((m) => { m.cut.effects = []; }, /moves\.cut\.effects/);
    bad((m) => { m.cut.effects = [{ step: 4, effect: 'slash' }]; }, /effects\[0\]\.step/);
    bad((m) => { m.cut.effects = [{ step: 'arrival', effect: 'slash' }]; }, /effects\[0\]\.step: arrival needs a projectile/);
    bad((m) => { m.cut.effects = [{ step: 2, effect: 'splash' }]; }, /effects\[0\]\.effect/);
    bad((m) => { m.shoot.projectile = { sprite: 'arrow', fromStep: 4 }; }, /projectile\.fromStep/);
    bad((m) => { m.shoot.projectile = { sprite: 'arrow', fromStep: 3, returns: 'yes' }; }, /projectile\.returns/);
    bad((m) => { m.cut.speed = 2; }, /moves\.cut\.speed: unknown key/);
    bad((m) => { m.QuickCut = m.cut; delete m.cut; }, /moves\.QuickCut: a move id/);
    bad((m) => { m['2cut'] = m.cut; delete m.cut; }, /moves\.2cut: a move id/);
    bad((m) => { m['quick-cut'] = m.cut; delete m.cut; }, /moves\.quick-cut: a move id/);
    expect(() => validateWeaponMotion(moved((m) => { (m.hunter as unknown as Record<string, unknown>).rest = 'drawn'; }))).toThrow(/attackMoves\.hunter\.rest/);
    expect(() => validateWeaponMotion(moved((m) => { (m.hunter as unknown as Record<string, unknown>).fallbackGroup = 'club'; }))).toThrow(/fallbackGroup/);
  });

  it('a move id may carry underscores (the art cards\' shield_stab: frames mv_shield_stab_k1)', () => {
    const m = clone(FIXTURE_MOVES);
    m.legionnaire.moves = { shield_stab: m.legionnaire.moves.stab };
    m.legionnaire.fallback = 'shield_stab';
    expect(() => validateWeaponMotion(rawWithMoves(m))).not.toThrow();
  });

  it('parses the later phases\' fields: dual, float, a repeated held key, a returning tethered projectile', () => {
    const later = {
      gravity_adept: {
        fallback: 'hover', fallbackGroup: 'float', rest: 'hidden',
        moves: {
          hover: { families: ['staff', 'orb'], path: 'lunge', place: 'float', effects: [{ step: 3, effect: 'impact' }],
            sequence: [{ key: 1, frames: 8 }, { key: 2, frames: 6 }, { key: 2, frames: 10, hold: true }, { key: 1, frames: 4 }, { key: 2, frames: 6 }, { key: 3, frames: 8 }] },
          throw: { families: ['harpoon'], path: 'place', place: 'float', sequence: [{ key: 1, frames: 8 }, { key: 2, frames: 6, overlay: 'hidden' }, { key: 3, frames: 8 }],
            effects: [{ step: 'arrival', effect: 'stab' }, { step: 3, effect: 'blunt' }], projectile: { sprite: 'weapon', fromStep: 2, returns: true, tether: true } },
          both: { families: ['sword'], path: 'leap', place: 'dual', sequence: [{ key: 1, frames: 8 }, { key: 2, frames: 6 }], effects: [{ step: 2, effect: 'slash' }] },
        },
      },
    };
    expect(validateWeaponMotion({ ...RAW_MOTION, attackMoves: later }).attackMoves).toEqual(later);
  });
});

describe('pass RA E2: a move\'s animation in the weapon hands table', () => {
  const hands = RAW_MOTION.weaponHands as { animations: Record<string, string[]>; classes: Record<string, unknown> };
  const withRow = (row: unknown, animations = hands.animations): unknown =>
    ({ ...RAW_MOTION, weaponHands: { ...hands, animations, classes: { ...hands.classes, legionnaire: row } } });

  it('accepts attack_mv_<id> without a row in `animations`; its frames are the move\'s six', () => {
    expect(() => validateWeaponMotion(withRow({ attack_mv_stab: { weaponHand: 'rear' } }))).not.toThrow();
    expect(() => validateWeaponMotion(withRow({ attack_mv_stab: { weaponHand: 'rear', frames: { mv_stab_k2: { angle: 0 } } } }))).not.toThrow();
    expect(() => validateWeaponMotion(withRow({ attack_mv_stab: { weaponHand: 'rear', frames: { mv_stab_b3: { at: [30, 40] } } } }))).not.toThrow();
    expect(() => validateWeaponMotion(withRow({ attack_mv_shield_stab: { weaponHand: 'rear', frames: { mv_shield_stab_k2: { angle: 0 } } } }))).not.toThrow();
  });

  it('refuses a frame of another move, an unknown animation, and a move animation listed in `animations`', () => {
    expect(() => validateWeaponMotion(withRow({ attack_mv_stab: { weaponHand: 'rear', frames: { mv_cut_k2: { angle: 0 } } } })))
      .toThrow(/attack_mv_stab\.frames\.mv_cut_k2: not a frame of the animation/);
    expect(() => validateWeaponMotion(withRow({ attack_stab: { weaponHand: 'rear' } }))).toThrow(/not an animation/);
    expect(() => validateWeaponMotion(withRow({ attack_mv_Stab: { weaponHand: 'rear' } }))).toThrow(/not an animation/);
    expect(() => validateWeaponMotion(withRow({ idle: { weaponHand: 'lead' } }, { ...hands.animations, attack_mv_stab: ['mv_stab_k1'] })))
      .toThrow(/animations\.attack_mv_stab: a move's animation is not listed/);
  });
});

describe('pass RA E1: the preview weapons', () => {
  const raw = parse(readFileSync('assets/data/preview-weapons.yaml', 'utf-8')) as ItemData[];
  // the file is an empty list since pass RW (2026-12-23); a sample row for the validator's refusals
  const spear = { id: 'preview_whip', name: 'Whip', description: 'Preview only.', type: 'weapon', family: 'whip', stats: { attack: 1 }, price: 0, usableBy: [] } as unknown as ItemData;

  it('no item since pass RW (every family has drawn Remix items or pieces); a sample row is a weapon of its family nobody equips', () => {
    expect(validatePreviewWeapons(raw)).toEqual([]);
    expect(validatePreviewWeapons([spear]).map((i) => [i.id, i.type, i.family, i.usableBy])).toEqual([['preview_whip', 'weapon', 'whip', []]]);
  });

  it('never a Classic item: no id of items.yaml, every family is one a class family names', () => {
    const ids = new Set(ITEMS.map((i) => i.id));
    const fams = new Set(Object.values(MOTION.classFamilies ?? {}).flat());
    for (const i of validatePreviewWeapons(raw)) {
      expect(ids.has(i.id), i.id).toBe(false);
      expect(fams.has(i.family!), `${i.id}: ${i.family} is in a class's classFamilies`).toBe(true);
    }
  });

  it('refuses a list that is not one, an id without the prefix, a duplicate, a non-weapon, no family, a usable item', () => {
    expect(() => validatePreviewWeapons({ items: raw })).toThrow(/expected a list/);
    expect(() => validatePreviewWeapons([{ ...spear, id: 'spear' }])).toThrow(/starts with preview_/);
    expect(() => validatePreviewWeapons([{ ...spear, id: 'preview_' }])).toThrow(/starts with preview_/);
    expect(() => validatePreviewWeapons([spear, spear])).toThrow(/listed twice/);
    expect(() => validatePreviewWeapons([{ ...spear, type: 'armor' }])).toThrow(/expected a weapon with a family/);
    expect(() => validatePreviewWeapons([{ ...spear, family: undefined }])).toThrow(/expected a weapon with a family/);
    expect(() => validatePreviewWeapons([{ ...spear, family: 'sling' }])).toThrow(/preview-weapons\[0\]: ItemData\.family/);
    expect(() => validatePreviewWeapons([{ ...spear, usableBy: ['warrior'] }])).toThrow(/usableBy must be empty/);
  });
});
