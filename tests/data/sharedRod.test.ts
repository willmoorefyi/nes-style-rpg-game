/**
 * The shared rod (the user's ruling, 2026-12-21; weapon-motion.yaml `sharedRod`): a class recorded from then on has
 * one rod, its base group's; every other hold group is placed from that rod's grips by the group's rule. The rule is
 * data; the importer bakes it into the sheet's `bladeHold.groups` (assets-src/gen/hero_hw_types.py), which is all the
 * engine reads. This file holds the validator, and the atlas to the rule: a shared-rod sheet's derived groups are the
 * base group's rows changed by the rule and by nothing else, and the classes imported with copies carry no rule.
 */
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { validateWeaponMotion } from '../../src/core/schemaValidationWeaponMotion.js';
import type { BladeHold, BladeHoldGroup } from '../../src/scenes/battle/weapon/bladeHold.js';
import { MOTION, RAW_MOTION } from '../helpers/raIsolation.js';
import { LIVE_CLASSES } from '../helpers/raLiveFights.js';

const ATLAS = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as
  { sheets: Record<string, { bladeHold?: BladeHold }> };
interface Scheme { base: string; shared?: boolean; copied?: string[] }
const schemeOf = (cls: string): Scheme | undefined => {
  const p = `assets-src/gen/approved/${cls}/hw/battle.json`;
  return existsSync(p) ? (JSON.parse(readFileSync(p, 'utf8')) as { rod_scheme?: Scheme }).rod_scheme : undefined;
};
const SHARED = Object.keys(ATLAS.sheets).filter((k) => k.endsWith('@hw')).map((k) => k.slice(0, -3))
  .filter((c) => schemeOf(c)?.shared);
/** The classes imported with their own group copies before the ruling: never re-derived. */
const WITH_COPIES = LIVE_CLASSES.slice(0, 22);
const UPRIGHT = 8;
const LEVEL = 0;
const withRule = (r: unknown): unknown => ({ ...RAW_MOTION, sharedRod: r });
const RULES = RAW_MOTION.sharedRod as Record<string, Record<string, unknown>>;

describe('the shared rod: the rule (weapon-motion.yaml sharedRod)', () => {
  it('the ruling\'s rows: pole, heavy, long gun and bow; the short groups the guard of an object base (ruling 2026-12-22, the bard pair) and their own layer (RA-I-102)', () => {
    const guard = { base: ['object'], angles: { walk: 29, walk4: 29, idle: 4 } };
    expect(MOTION.sharedRod).toEqual({
      pole: { mid: 0.45, upright: ['idle', 'walk', 'walk4'], copy: ['staff'] },
      heavy: { mid: 0.2, guard },
      // RA-I-102: the short groups have a layer of their own where the base rod is behind the figure
      // sword and fencing 0.18 since factory bead tf-47s7: it lifts the abyssal knight's VICTORY_B short sword (17 %) and moves no other row
      sword: { guard, layer: { reach: 22, show: 0.18 } },
      // 16 px / 0.2 since the follow-up of 2026-12-24: it lifts the landsknecht's VICTORY_B knife and moves no other row
      knife: { guard, layer: { reach: 16, show: 0.2 } },
      fencing: { guard, layer: { reach: 22, show: 0.18 } },
      longgun: { mid: 0.3, level: ['idle', 'walk', 'walk4'], copy: ['musket', 'crossbow'] },
      bow: { mid: 0.5, upright: ['idle', 'walk', 'walk4'] },
      // factory bead tf-47s7 (2026-12-24): a claw takes the layer rule too; 16 px / 0.15 moved no atlas row at its landing
      fist: { layer: { reach: 16, show: 0.15 } },
      // the user's choice of 2026-12-23 (RA-I-223): the bard pair's instrument lies back across the body
      object: { turn: { classes: ['bard', 'virtuoso'], angles: { idle: 20 }, moves: { strum: 19, windmill_strum: 19 } } },
    });
    expect(RULES.nunchaku).toBeUndefined();
  });

  it('the validator refuses an unknown group or key, a mid outside 0..1, an unknown animation, one both ways, a foreign family', () => {
    expect(() => validateWeaponMotion(withRule({ ...RULES, lance: {} }))).toThrow(/sharedRod\.lance: unknown hold group/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, heavy: { mid: 0.2, tilt: 3 } }))).toThrow(/sharedRod\.heavy\.tilt: unknown key/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, heavy: { mid: 1.2 } }))).toThrow(/sharedRod\.heavy\.mid/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, bow: { upright: ['stroll'] } }))).toThrow(/sharedRod\.bow\.upright: stroll is no animation/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, bow: { upright: ['idle'], level: ['idle'] } }))).toThrow(/sharedRod\.bow: idle is both upright and level/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, pole: { copy: ['gun'] } }))).toThrow(/sharedRod\.pole\.copy: gun is no family of the pole group/);
    const guarded = (g: unknown): unknown => withRule({ ...RULES, sword: { guard: g } });
    expect(() => validateWeaponMotion(guarded({ base: ['lute'], angles: { idle: 4 } }))).toThrow(/sharedRod\.sword\.guard\.base: lute is no other hold group/);
    expect(() => validateWeaponMotion(guarded({ base: ['sword'], angles: { idle: 4 } }))).toThrow(/sharedRod\.sword\.guard\.base: sword is no other hold group/);
    expect(() => validateWeaponMotion(guarded({ base: ['object'], angles: { stroll: 4 } }))).toThrow(/guard\.angles: stroll is no animation/);
    expect(() => validateWeaponMotion(guarded({ base: ['object'], angles: { idle: 32 } }))).toThrow(/guard\.angles\.idle: expected an angle index/);
    expect(() => validateWeaponMotion(guarded({ base: ['object'], tilt: 1, angles: { idle: 4 } }))).toThrow(/guard\.tilt: unknown key/);
    expect(() => validateWeaponMotion(withRule({ ...RULES, bow: { upright: ['idle'], guard: { base: ['object'], angles: { idle: 4 } } } }))).toThrow(/idle is turned by the row and by its guard/);
    const turned = (t: unknown): unknown => withRule({ ...RULES, object: { turn: t } });
    expect(() => validateWeaponMotion(turned({ angles: { idle: 20 } }))).toThrow(/sharedRod\.object\.turn\.classes/);
    expect(() => validateWeaponMotion(turned({ classes: ['bard'] }))).toThrow(/sharedRod\.object\.turn: expected angles or moves/);
    expect(() => validateWeaponMotion(turned({ classes: ['bard'], angles: { stroll: 20 } }))).toThrow(/turn\.angles: stroll is no animation/);
    expect(() => validateWeaponMotion(turned({ classes: ['bard'], moves: { strum: 32 } }))).toThrow(/turn\.moves\.strum: expected an angle index/);
    expect(() => validateWeaponMotion(turned({ classes: ['bard'], tilt: 1, moves: { strum: 19 } }))).toThrow(/turn\.tilt: unknown key/);
    const layered = (l: unknown): unknown => withRule({ ...RULES, knife: { layer: l } });
    expect(() => validateWeaponMotion(layered({ reach: 14, show: 0.15 }))).not.toThrow();
    expect(() => validateWeaponMotion(layered('front'))).toThrow(/sharedRod\.knife\.layer: expected \{reach, show\}/);
    expect(() => validateWeaponMotion(layered({ reach: 4, show: 0.15 }))).toThrow(/sharedRod\.knife\.layer\.reach/);
    expect(() => validateWeaponMotion(layered({ reach: 14 }))).toThrow(/sharedRod\.knife\.layer\.show/);
    expect(() => validateWeaponMotion(layered({ reach: 14, show: 1.5 }))).toThrow(/sharedRod\.knife\.layer\.show/);
    expect(() => validateWeaponMotion(layered({ reach: 14, show: 0.15, z: 'front' }))).toThrow(/sharedRod\.knife\.layer\.z: unknown key/);
    // the fist group (a claw) is not placed by a rule: its row may carry a layer and nothing else
    const fisted = (r: unknown): unknown => withRule({ ...RULES, fist: r });
    expect(() => validateWeaponMotion(fisted({ layer: { reach: 16, show: 0.15 } }))).not.toThrow();
    expect(() => validateWeaponMotion(fisted({ mid: 0.2, layer: { reach: 16, show: 0.15 } }))).toThrow(/sharedRod\.fist\.mid: the fist group takes only a layer/);
    expect(() => validateWeaponMotion(fisted({ upright: ['idle'] }))).toThrow(/sharedRod\.fist\.upright: the fist group takes only a layer/);
    expect(() => validateWeaponMotion(fisted({ layer: { reach: 16 } }))).toThrow(/sharedRod\.fist\.layer\.show/);
    expect(() => validateWeaponMotion(withRule({}))).not.toThrow();
  });
});

describe('the shared rod: the atlas is the base rod plus the rule', () => {
  it('the diver pair, the lance pair, the shield pair, the tinker pair, the cleric pair, the clockmaker pair, the apothecary pair, the shaman pair, the bard pair, the rune knight pair and the warlock pair are the shared-rod classes; the classes imported with copies carry no rule', () => {
    expect(SHARED.sort()).toEqual(['abyssal_knight', 'diver', 'dragoon', 'landsknecht', 'machinist', 'shieldmaiden', 'tinker', 'valkyrie'].concat(['cleric', 'paladin', 'clockmaker', 'chronomancer', 'apothecary', 'plague_doctor', 'shaman', 'druid', 'bard', 'virtuoso', 'rune_knight', 'mystic_warrior', 'warlock', 'necromancer', 'scholar_hero', 'sage_hero', 'automaton', 'android', 'dark_fighter_hero', 'death_knight_hero']).sort());
    expect(WITH_COPIES).toHaveLength(22);
    for (const c of WITH_COPIES) expect(schemeOf(c)?.shared, c).toBeUndefined();
  });

  for (const cls of SHARED) {
    it(`${cls}: every group but the base, the fist and a copied one is the base group's rows changed by its rule alone`, () => {
      const scheme = schemeOf(cls)!;
      const hold = ATLAS.sheets[`${cls}@hw`].bladeHold!;
      const base = hold.groups!.find((g) => g.name === scheme.base)!;
      const anims = MOTION.weaponHands!.animations as Record<string, string[]>;
      const derived = hold.groups!.filter((g: BladeHoldGroup) => g.name !== scheme.base && g.name !== 'fist' && !(scheme.copied ?? []).includes(g.name));
      expect(derived.length).toBeGreaterThanOrEqual(4);
      for (const g of derived) {
        const rule = MOTION.sharedRod?.[g.name as keyof NonNullable<typeof MOTION.sharedRod>];
        expect(g.mid, `${g.name} mid`).toBe(rule?.mid);
        const turned = new Map<string, number>();
        // a mount base (the automaton pair): no hand turns the weapon, so a rule's angles do not apply (its `mid` does)
        const held = scheme.base !== 'mount';
        for (const a of held ? rule?.upright ?? [] : []) for (const f of anims[a]) turned.set(f, UPRIGHT);
        for (const a of held ? rule?.level ?? [] : []) for (const f of anims[a]) turned.set(f, LEVEL);
        // the guard (ruling 2026-12-22): a non-instrument weapon on an object base, at the fencer's angles
        const guard = rule?.guard?.base.includes(scheme.base as 'object') ? rule.guard.angles : {};
        for (const [a, i] of Object.entries(guard)) for (const f of anims[a]) turned.set(f, i);
        expect(Object.keys(g.frames).sort()).toEqual(Object.keys(base.frames).sort());
        for (const [f, row] of Object.entries(g.frames)) {
          const b = base.frames[f];
          // a move's row drawn with this group's own rod (the warlock's staff strike: no pole copy on sheets A, W, D)
          // carries the drawn hold's `mid`; only a move's frames may
          const { mid, ...rest } = row as typeof row & { mid?: number };
          if (mid !== undefined) expect(f, `${g.name} ${f}: a row's own mid`).toMatch(/^(mv_|atk_|attack)/);
          // the layer rule (RA-I-102): only a group with a `layer` row may leave the base rod's layer, only from
          // behind the figure to in front of it, never on a mount base; the fist is then drawn over it where one shows
          const lifted = rest.z === 'front' && b.z === 'back';
          if (lifted) {
            expect(rule?.layer, `${g.name} ${f}: in front of a base rod that is behind`).toBeDefined();
            expect(held, `${g.name} ${f}`).toBe(true);
          }
          const { over, ...placed } = rest as typeof rest & { over?: boolean };
          expect(placed, `${g.name} ${f}`).toEqual({ x: b.x, y: b.y, z: lifted ? 'front' : b.z, a: turned.get(f) ?? b.a });
          if (!lifted) expect(over, `${g.name} ${f} over`).toBe(b.over ? true : undefined);
        }
      }
    });
  }

  it('the fist group (a claw) is the base rod as it is, but for its layer row: only from behind the figure to in front, never on a mount base (tf-47s7)', () => {
    const layer = MOTION.sharedRod?.fist?.layer;
    expect(layer).toEqual({ reach: 16, show: 0.15 });
    const lifted: string[] = [];
    for (const cls of SHARED) {
      const scheme = schemeOf(cls)!;
      const hold = ATLAS.sheets[`${cls}@hw`].bladeHold!;
      const base = hold.groups!.find((g) => g.name === scheme.base)!;
      const fist = hold.groups!.find((g) => g.name === 'fist')!;
      expect(fist.mid, cls).toBeUndefined();
      expect(Object.keys(fist.frames).sort()).toEqual(Object.keys(base.frames).sort());
      for (const [f, row] of Object.entries(fist.frames)) {
        const b = base.frames[f];
        const up = row.z === 'front' && b.z === 'back';
        if (up) {
          lifted.push(`${cls} ${f}`);
          expect(scheme.base, `${cls} ${f}`).not.toBe('mount');
        }
        const { over, ...placed } = row as typeof row & { over?: boolean };
        expect(placed, `${cls} ${f}`).toEqual({ x: b.x, y: b.y, z: up ? 'front' : b.z, a: b.a });
        if (!up) expect(over, `${cls} ${f} over`).toBe(b.over ? true : undefined);
      }
    }
    // the rows the rule lifts today (a new one is a change of look: show it to the user before it lands here)
    // VICTORY_B of the abyssal knight and the dragoon: the rod is behind the figure as drawn (their hand-sets were
    // dropped), a claw stays in front
    expect(lifted.sort()).toEqual(['abyssal_knight victory_b', 'dragoon victory_b']);
  });

  it('the turn (RA-I-223, the user\'s choice of 2026-12-23): the bard pair hold an instrument back across the body on READY and every strum frame; no other row moves', () => {
    const turn = MOTION.sharedRod!.object!.turn!;
    const anims = MOTION.weaponHands!.animations as Record<string, string[]>;
    for (const cls of turn.classes) {
      expect(schemeOf(cls)?.base, cls).toBe('object');
      const sheet = ATLAS.sheets[`${cls}@hw`] as { bladeHold?: BladeHold; grips?: Record<string, { a: number; x: number; y: number }> };
      const rows = sheet.bladeHold!.groups!.find((g) => g.name === 'object')!.frames;
      const want = new Map<string, number>();
      for (const [a, i] of Object.entries(turn.angles ?? {})) for (const f of anims[a]) want.set(f, i);
      const moves = Object.keys(turn.moves ?? {}).filter((m) => MOTION.attackMoves?.[cls]?.moves[m]);
      expect(moves, `${cls}: one strum move`).toHaveLength(1);
      const strum = Object.keys(rows).filter((f) => f.startsWith(`mv_${moves[0]}_`));
      expect(strum, cls).toHaveLength(6);          // three keys and three bridges
      for (const f of strum) want.set(f, turn.moves![moves[0]]);
      for (const [f, row] of Object.entries(rows)) {
        const drawn = sheet.grips![f];
        expect([row.x, row.y], `${cls} ${f}: the fist stays where it is drawn`).toEqual([drawn.x, drawn.y]);
        expect(row.a, `${cls} ${f}`).toBe(want.get(f) ?? drawn.a);
      }
    }
    // the other object-base classes (a tome, an orb) keep the drawn hold
    const others = SHARED.filter((c) => schemeOf(c)?.base === 'object' && !turn.classes.includes(c));
    expect(others.sort()).toEqual(['sage_hero', 'scholar_hero']);
    for (const cls of others) {
      const sheet = ATLAS.sheets[`${cls}@hw`] as { bladeHold?: BladeHold; grips?: Record<string, { a: number }> };
      const rows = sheet.bladeHold!.groups!.find((g) => g.name === 'object')!.frames;
      for (const [f, row] of Object.entries(rows)) expect(row.a, `${cls} ${f}`).toBe(sheet.grips![f].a);
    }
  });

  it('the diver: a hammer sits a fifth of the way up its haft, a knife and a sword on the pole rod as it is', () => {
    const hold = ATLAS.sheets['diver@hw'].bladeHold!;
    const by = Object.fromEntries(hold.groups!.map((g) => [g.name, g]));
    expect(by.heavy.mid).toBe(0.2);
    expect(by.knife.mid).toBeUndefined();
    expect(by.sword.mid).toBeUndefined();
    expect(by.knife.frames.ready).toEqual(by.sword.frames.ready);
    expect(by.pole.mid).toBeGreaterThan(0);      // the base rod's own reading (the fist's place where a key shows it)
  });
});
