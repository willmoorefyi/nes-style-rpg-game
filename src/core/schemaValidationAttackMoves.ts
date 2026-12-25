/**
 * Validator of pass RA's parts of `assets/data/weapon-motion.yaml` (docs/REMIX_ATTACK_PLAN.md 3, 5.1):
 * `holdGroups` (every family in exactly one known group), `classFamilies` (known families, none twice) and
 * `attackMoves`. A class's moves: a known `fallback` move, `fallbackGroup`, `rest`, and per move its families, path,
 * sequence, effects, place and projectile. Refused: a family in two moves of one class; a class with both a row here
 * and a `classes.<id>.override`; a fallback move that is in place, has a projectile or uses an overlay state (but
 * for a class whose fallback group is `float` or `mount`: no hand holds its weapon, so it has no melee move; and
 * but for `hidden` steps of a class whose `rest` is `hidden`, the ronin line: its weapon is sheathed).
 * Pass RA-F: a move draws keys 1 to n (n at most 6), each at least once; `resolve` is a step from the first effect's
 * to the last, never with an `arrival` first effect; an effect's `hand` only on a `place: dual` move.
 */
import { HIT_EFFECTS, HOLD_GROUPS, WEAPON_FAMILIES } from '../types/weapons.js';
import { MOVE_ID, MOVE_KEYS_MAX, MOVE_PATHS, MOVE_PLACES, NAMED_STEP_FRAMES, OVERLAY_STATES, WEAPON_SPRITE } from '../types/attackMoves.js';

type Need = (ok: boolean, msg: string) => void;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const oneOf = (list: readonly string[], v: unknown): boolean => typeof v === 'string' && list.includes(v);
const isFamily = (v: unknown): boolean => oneOf(WEAPON_FAMILIES, v);
const isCount = (v: unknown): v is number => Number.isInteger(v) && (v as number) > 0;
const families = (v: unknown): v is string[] => Array.isArray(v) && v.length > 0 && v.every(isFamily) && new Set(v).size === v.length;
const onlyKeys = (o: Record<string, unknown>, keys: string[], at: string, need: Need): void => {
  for (const k of Object.keys(o)) need(keys.includes(k), `${at}.${k}: unknown key`);
};

/** `holdGroups`: {<group>: [families]}; every family of WEAPON_FAMILIES in exactly one group. */
export function validateHoldGroups(g: unknown, need: Need): void {
  need(isObj(g), 'holdGroups: expected an object');
  const seen = new Map<string, string>();
  for (const [name, fams] of Object.entries(g as Record<string, unknown>)) {
    need(oneOf(HOLD_GROUPS, name), `holdGroups.${name}: unknown hold group`);
    need(Array.isArray(fams) && fams.every(isFamily), `holdGroups.${name}: expected a list of families`);
    for (const f of fams as string[]) {
      need(!seen.has(f), `holdGroups.${name}: ${f} is already in ${seen.get(f)}`);
      seen.set(f, name);
    }
  }
  for (const f of WEAPON_FAMILIES) need(seen.has(f), `holdGroups: ${f} has no default hold group`);
}

/** `classFamilies`: {<class>: [families]}, none twice; or the literal `any` (every family: the barbarian line). */
export function validateClassFamilies(c: unknown, need: Need): void {
  need(isObj(c), 'classFamilies: expected an object');
  for (const [id, fams] of Object.entries(c as Record<string, unknown>)) {
    need(fams === 'any' || families(fams), `classFamilies.${id}: expected a list of families, none twice, or any`);
  }
}

const isColour = (v: unknown): boolean => typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v);
const isGlyph = (v: unknown): boolean => typeof v === 'string' && /^[a-z_]+\.[a-z_]+$/.test(v);

/** `projectiles` (E4): {speed > 0, minFrames >= 1, sprites: {<name>: {length, width, head <= length, colours: two
 *  #rrggbb, glyph?}}, families?: {<family>: <sprite>}, flash?: {glyph, frames, families}, tether: {width, colour}}. Returns the sprite names a move's projectile may use (`weapon` beside them;
 *  none without the section: a projectile needs its speed). */
export function validateProjectiles(p: unknown, need: Need): string[] {
  if (p === undefined) return [];
  need(isObj(p), 'projectiles: expected an object');
  const pp = p as Record<string, unknown>;
  onlyKeys(pp, ['speed', 'minFrames', 'sprites', 'families', 'flash', 'tether'], 'projectiles', need);
  need(typeof pp.speed === 'number' && pp.speed > 0, 'projectiles.speed: expected a number > 0');
  need(isCount(pp.minFrames), 'projectiles.minFrames: expected a positive integer');
  need(isObj(pp.sprites), 'projectiles.sprites: expected an object');
  for (const [name, s] of Object.entries(pp.sprites as Record<string, unknown>)) {
    const at = `projectiles.sprites.${name}`;
    need(name !== WEAPON_SPRITE, `${at}: ${WEAPON_SPRITE} is the equipped weapon's own sprite`);
    need(isObj(s), `${at}: expected {length, width, head, colours}`);
    const ss = s as Record<string, unknown>;
    onlyKeys(ss, ['length', 'width', 'head', 'colours', 'glyph'], at, need);
    need(ss.glyph === undefined || isGlyph(ss.glyph), `${at}.glyph: expected a battle-fx key (glyph.ramp)`);
    need(isCount(ss.length) && isCount(ss.width) && isCount(ss.head) && ss.head <= ss.length, `${at}: expected length, width and head <= length in whole native px`);
    need(Array.isArray(ss.colours) && ss.colours.length === 2 && ss.colours.every(isColour), `${at}.colours: expected two #rrggbb colours`);
  }
  const names = Object.keys(pp.sprites as object);
  if (pp.families !== undefined) {
    need(isObj(pp.families), 'projectiles.families: expected {<family>: <sprite>}');
    for (const [fam, name] of Object.entries(pp.families as Record<string, unknown>)) {
      need(oneOf(WEAPON_FAMILIES, fam), `projectiles.families.${fam}: not a weapon family`);
      need(oneOf(names, name), `projectiles.families.${fam}: expected one of ${names.join(', ')}`);
    }
  }
  if (pp.flash !== undefined) {
    need(isObj(pp.flash), 'projectiles.flash: expected {glyph, frames, families}');
    const f = pp.flash as Record<string, unknown>;
    onlyKeys(f, ['glyph', 'frames', 'families'], 'projectiles.flash', need);
    need(isGlyph(f.glyph) && isCount(f.frames), 'projectiles.flash: expected a battle-fx key (glyph.ramp) and whole frames >= 1');
    need(Array.isArray(f.families) && f.families.length > 0 && f.families.every((x) => oneOf(WEAPON_FAMILIES, x)), 'projectiles.flash.families: expected a list of weapon families');
  }
  need(isObj(pp.tether) && isCount((pp.tether).width) && isColour((pp.tether).colour), 'projectiles.tether: expected {width, colour: #rrggbb}');
  return [WEAPON_SPRITE, ...Object.keys(pp.sprites as object)];
}

/** `attackMoves`: {<class>: {fallback, fallbackGroup, rest, moves}}; `overrides`: the classes with a
 *  `classes.<id>.override`; `sprites`: the projectile sprites (`validateProjectiles`). */
export function validateAttackMoves(a: unknown, overrides: ReadonlySet<string>, sprites: readonly string[], need: Need): void {
  need(isObj(a), 'attackMoves: expected an object');
  for (const [cls, row] of Object.entries(a as Record<string, unknown>)) {
    const at = `attackMoves.${cls}`;
    need(!overrides.has(cls), `${at}: the class also has classes.${cls}.override; a class with moves ignores it, delete one`);
    need(isObj(row), `${at}: expected an object`);
    const r = row as Record<string, unknown>;
    onlyKeys(r, ['fallback', 'fallbackGroup', 'rest', 'moves'], at, need);
    need(isObj(r.moves) && Object.keys(r.moves).length > 0, `${at}.moves: expected at least one move`);
    const moves = r.moves as Record<string, unknown>;
    const owner = new Map<string, string>();
    for (const [id, m] of Object.entries(moves)) {
      need(MOVE_ID.test(id), `${at}.moves.${id}: a move id is lower-case letters, digits and underscores, starting with a letter (it names mv_<id>_k1)`);
      validateMove(m, `${at}.moves.${id}`, sprites, need);
      const fams = (m as { families: string[] | 'any' }).families;
      for (const f of fams === 'any' ? WEAPON_FAMILIES : fams) {
        need(!owner.has(f), `${at}.moves.${id}.families: ${f} is already played by the move ${owner.get(f)}`);
        owner.set(f, id);
      }
    }
    need(oneOf(HOLD_GROUPS, r.fallbackGroup), `${at}.fallbackGroup: expected one of ${HOLD_GROUPS.join(', ')}`);
    need(r.rest === 'shown' || r.rest === 'hidden', `${at}.rest: expected shown or hidden`);
    need(typeof r.fallback === 'string' && isObj(moves[r.fallback]), `${at}.fallback: expected the id of one of its moves`);
    const fb = moves[r.fallback as string] as Record<string, unknown>;
    // RA3 (plan 5.1): a class whose weapon no hand holds (fallback group float or mount: the gravity and automaton
    // lines) has no melee move: it names its plainest move, which the rules below do not judge
    if (r.fallbackGroup === 'float' || r.fallbackGroup === 'mount') continue;
    need(fb.path !== 'place', `${at}.fallback: ${String(r.fallback)} is in place (path: place); the fallback is a plain melee move`);
    need(fb.projectile === undefined, `${at}.fallback: ${String(r.fallback)} has a projectile; the fallback is a plain melee move`);
    // RA4 (the ronin line): a class whose weapon is sheathed at rest (`rest: hidden`) may hide it on a fallback step too
    need((fb.sequence as Record<string, unknown>[]).every((s) => s.overlay === undefined || s.overlay === 'shown' || (s.overlay === 'hidden' && r.rest === 'hidden')),
      `${at}.fallback: ${String(r.fallback)} uses an overlay state; the fallback is a plain melee move`);
  }
}

function validateMove(m: unknown, at: string, sprites: readonly string[], need: Need): void {
  need(isObj(m), `${at}: expected an object`);
  const mm = m as Record<string, unknown>;
  onlyKeys(mm, ['families', 'path', 'sequence', 'effects', 'place', 'projectile', 'resolve'], at, need);
  need(mm.families === 'any' || families(mm.families), `${at}.families: expected a list of families, none twice, or any (every family)`);
  need(oneOf(MOVE_PATHS, mm.path), `${at}.path: expected one of ${MOVE_PATHS.join(', ')}`);
  need(oneOf(MOVE_PLACES, mm.place), `${at}.place: expected one of ${MOVE_PLACES.join(', ')}`);
  need(Array.isArray(mm.sequence) && mm.sequence.length > 0, `${at}.sequence: expected a list of steps`);
  const steps = mm.sequence as unknown[];
  steps.forEach((s, i) => {
    const sat = `${at}.sequence[${i}]`;
    need(isObj(s), `${sat}: expected {key, frames, hold?, overlay?, frame?}`);
    const ss = s as Record<string, unknown>;
    onlyKeys(ss, ['key', 'frames', 'hold', 'overlay', 'frame'], sat, need);
    // E8: a `named` step names the item's frame it shows, and no other step does
    need(ss.overlay === 'named' ? oneOf(NAMED_STEP_FRAMES, ss.frame) : ss.frame === undefined,
      `${sat}.frame: an overlay: named step (and no other) names one of ${NAMED_STEP_FRAMES.join(', ')}`);
    need(isCount(ss.key) && ss.key <= MOVE_KEYS_MAX, `${sat}.key: expected a key, 1 to ${MOVE_KEYS_MAX}`);
    need(isCount(ss.frames), `${sat}.frames: expected a positive integer`);
    if (ss.hold !== undefined) need(typeof ss.hold === 'boolean', `${sat}.hold: expected a boolean`);
    if (ss.overlay !== undefined) need(oneOf(OVERLAY_STATES, ss.overlay), `${sat}.overlay: expected one of ${OVERLAY_STATES.join(', ')}`);
  });
  // RA-F: the move's keys are 1 to the highest one named, and the sheet draws each of them: none may be skipped
  const named = new Set(steps.map((s) => (s as { key: number }).key));
  for (let key = 1; key <= Math.max(...named); key++) need(named.has(key), `${at}.sequence: key ${key} is never shown (a move's keys are 1 to its highest, each at least once)`);
  const isStep = (v: unknown): boolean => isCount(v) && v <= steps.length;
  if (mm.projectile !== undefined) {
    need(isObj(mm.projectile), `${at}.projectile: expected {sprite, fromStep, returns?, tether?, blink?}`);
    const p = mm.projectile as Record<string, unknown>;
    onlyKeys(p, ['sprite', 'fromStep', 'returns', 'tether', 'blink'], `${at}.projectile`, need);
    // RA3: a mounted weapon never leaves the body; a blink is the weapon itself, with no way back and no line
    need(mm.place !== 'mount' || p.sprite !== WEAPON_SPRITE, `${at}.projectile: a mounted weapon never leaves the body (sprite: weapon)`);
    need(!p.blink || (p.sprite === WEAPON_SPRITE && !p.returns && !p.tether), `${at}.projectile.blink: only the weapon's own sprite, without returns or tether`);
    need(sprites.length > 0, `${at}.projectile: needs the projectiles section (its speed)`);
    need(oneOf(sprites, p.sprite), `${at}.projectile.sprite: expected one of ${sprites.join(', ')}`);
    need(isStep(p.fromStep), `${at}.projectile.fromStep: expected a step of the sequence (1 to ${steps.length})`);
    for (const k of ['returns', 'tether', 'blink']) if (p[k] !== undefined) need(typeof p[k] === 'boolean', `${at}.projectile.${k}: expected a boolean`);
  }
  need(Array.isArray(mm.effects) && mm.effects.length > 0, `${at}.effects: expected at least one {step, effect}`);
  (mm.effects as unknown[]).forEach((e, i) => {
    const eat = `${at}.effects[${i}]`;
    need(isObj(e), `${eat}: expected {step, effect, hand?}`);
    const ee = e as Record<string, unknown>;
    onlyKeys(ee, ['step', 'effect', 'hand'], eat, need);
    if (ee.hand !== undefined) {
      need(ee.hand === 'main' || ee.hand === 'off', `${eat}.hand: expected main or off`);
      need(mm.place === 'dual', `${eat}.hand: only a place: dual move has two hands`);
    }
    need(oneOf(HIT_EFFECTS, ee.effect), `${eat}.effect: expected one of ${HIT_EFFECTS.join(', ')}`);
    if (ee.step === 'arrival') need(mm.projectile !== undefined, `${eat}.step: arrival needs a projectile`);
    else need(isStep(ee.step), `${eat}.step: expected a step of the sequence (1 to ${steps.length}) or arrival`);
  });
  if (mm.resolve !== undefined) {
    const first = (mm.effects as { step: unknown }[])[0].step;
    need(first !== 'arrival', `${at}.resolve: the action resolves as the projectile arrives (the first effect is on arrival)`);
    need(isStep(mm.resolve) && (mm.resolve as number) >= (first as number),
      `${at}.resolve: expected a step from the first effect's (${String(first)}) to the last (${steps.length})`);
  }
}
