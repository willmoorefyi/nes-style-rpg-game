/**
 * Plan E13 of docs/REMIX_ATTACK_PLAN.md (D-RX36, D-RG10): the off-hand weapon's strike. A two-weapon class with a
 * weapon in its off-hand slot deals a second, separate damage event on Fight, with that weapon's own numbers under
 * `rules.offhand.strike` of access.yaml; an empty off hand, a fan, a move that is not `dual` and Classic are unchanged.
 * Real data, injected RNG.
 */
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { fightAttack, offhandAttack, partyAttack, partyCrit, partyHitPercent, withEquipped } from '../../../src/battle/CombatStats.js';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { offhandStriker, strikeBoth } from '../../../src/battle/remix/offhandStrike.js';
import { resolveRemixAttack } from '../../../src/battle/remix/remixFight.js';
import type { PhysicalHitDeps } from '../../../src/battle/physicalHit.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { ClassRegistry } from '../../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { Character } from '../../../src/entities/Character.js';
import { logLine } from '../../../src/scenes/battle/remix/remixLog.js';
import { actionInfo } from '../../../src/battle/remix/remixInfo.js';
import { equipPreview } from '../../../src/scenes/EquipScene.js';
import { compareEquip } from '../../../src/scenes/shopComparison.js';
import { loadFightMoves, previewAttack } from '../../../src/scenes/fightPreview.js';
import { handRows } from '../../../src/scenes/shop/equipHands.js';
import { PartySpriteView } from '../../../src/scenes/battle/partySpriteView.js';
import { weaponArt, type WeaponArt } from '../../../src/rendering/WeaponArt.js';
import { MOTION } from '../../helpers/raIsolation.js';
import type { ItemData } from '../../../src/types/index.js';
import type { RemixAccess } from '../../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const DUAL = ['barbarian', 'berserker', 'blade_dancer', 'sky_captain'];
const FACTOR = 0.75;
const item = (id: string): ItemData => ItemRegistry.getItem(id)!;
function hero(cls: string, gear: { weapon?: string; shield?: string } = {}, level = 30): Character {
  const c = new Character({ name: cls.slice(0, 5).toUpperCase(), classData: ClassRegistry.getClass(cls)!, level });
  if (gear.weapon) expect(c.equip('weapon', item(gear.weapon)), gear.weapon).not.toBe(false);
  if (gear.shield) expect(c.equip('shield', item(gear.shield)), gear.shield).not.toBe(false);
  return c;
}

/** A battle of `c` alone against one ogre of fifty times its HP (no strike fells it), every roll `roll`. */
function battle(c: Character, o: { roll?: number; dualFight?: (i: number) => boolean; hp?: number } = {}): RemixBattleMachine {
  const ogre = remixEnemy(enemyCopy('ogre'), RemixWorld.rules);
  const m = new RemixBattleMachine({ party: [c], enemies: [{ ...ogre, stats: { ...ogre.stats, hp: o.hp ?? ogre.stats.hp * 50 } }], spells: SPELLS,
    opening: 'first', canRun: false, dualFight: o.dualFight }, atbRules(), () => o.roll ?? 0.3);
  m.startBattle();
  m.begin();
  return m;
}
/** The hero's Fight: the action that left the stage. */
function fight(m: RemixBattleMachine): StagedAction {
  expect(m.submit({ type: 'fight', actorId: 'party_0', targetId: 'enemy_0' })).toBe(true);
  for (let i = 0; i < 400; i++) {
    const a = m.update(Math.max(m.untilNext(), 0.01));
    if (a && a.actorId === 'party_0') return a;
  }
  throw new Error('the Fight never took the stage');
}
const onFoe = (a: StagedAction): number[] => a.damageEvents.filter((e) => e.targetId === 'enemy_0' && !e.isHeal).map((e) => e.damage);

describe('plan E13: the rule and the class records', () => {
  it('access.yaml `rules.offhand.strike` is 0.75 and reaches the four two-weapon classes only; Classic records carry none', () => {
    const access = parse(readFileSync('assets/data/remix/access.yaml', 'utf-8')) as RemixAccess;
    expect(access.rules?.offhand).toEqual({ strike: FACTOR });
    for (const cls of DUAL) expect(ClassRegistry.getClass(cls)!.offhandStrike, cls).toBe(FACTOR);
    for (const cls of ['warrior', 'dancer_hero', 'aeronaut', 'knight']) expect(ClassRegistry.getClass(cls)!.offhandStrike, cls).toBeUndefined();
    RemixWorld.apply('classic');
    for (const cls of DUAL) expect(ClassRegistry.getClass(cls)!.offhandStrike, cls).toBeUndefined();
    RemixWorld.apply('remix');
  });
});

describe('plan E13: the off hand\'s numbers', () => {
  it('the off hand strikes with its own weapon\'s attack, hit and crit (the hero with its hands swapped), the attack shown at x0.75', () => {
    const c = hero('barbarian', { weapon: 'labrys', shield: 'ogrekiller' });
    const alone = hero('barbarian', { weapon: 'ogrekiller' });
    const off = offhandStriker(c)!;
    expect(off.getEquipped('weapon')?.id).toBe('ogrekiller');
    expect(off.getEquipped('shield')?.id).toBe('labrys');
    expect([partyAttack(off), partyHitPercent(off), partyCrit(off)]).toEqual([partyAttack(alone), partyHitPercent(alone), partyCrit(alone)]);
    expect(offhandAttack(c)).toBe(Math.floor(partyAttack(alone) * FACTOR));
    expect(fightAttack(c)).toBe(partyAttack(c) + offhandAttack(c));
    expect(partyAttack(c)).toBe(partyAttack(hero('barbarian', { weapon: 'labrys' })));   // the main hand is as it was
  });
  it('D-RG10: an off-family second weapon is penalised twice (the class\'s x0.75 on its attack, then the off hand\'s x0.75)', () => {
    const c = hero('barbarian', { weapon: 'labrys', shield: 'bronze_sword' });
    const half = Math.floor(c.baseStats.strength / 2);
    expect(c.classData.weaponRules?.sword?.attack).toBe(0.75);
    expect(offhandAttack(c)).toBe(Math.floor((half + Math.floor(item('bronze_sword').stats.attack! * 0.75)) * FACTOR));
  });
  it('the striker is the hero itself: HP and statuses are read from and written to the hero', () => {
    const c = hero('barbarian', { weapon: 'labrys', shield: 'ogrekiller' });
    const off = offhandStriker(c)!;
    off.currentHp = c.maxHp - 7;
    expect(c.currentHp).toBe(c.maxHp - 7);
    c.statusTracker.apply('blind');
    expect(off.statusTracker.has('blind')).toBe(true);
    expect(off.name).toBe(c.name);
  });
  it('no second strike: an empty off hand, the blade dancer\'s fan, a one-weapon class, and every class in Classic', () => {
    expect(offhandStriker(hero('barbarian', { weapon: 'labrys' }))).toBeNull();
    const dancer = hero('blade_dancer', { weapon: 'bronze_sword', shield: 'paper_fan' });
    expect([offhandStriker(dancer), offhandAttack(dancer), fightAttack(dancer)]).toEqual([null, 0, partyAttack(dancer)]);
    expect(offhandStriker(hero('warrior', { weapon: 'bronze_sword' }))).toBeNull();
    RemixWorld.apply('classic');
    const classic = hero('barbarian');
    // Classic has no off-hand slot; even a view with a weapon there strikes once
    expect(fightAttack(withEquipped(withEquipped(classic, 'weapon', item('hand_axe')), 'shield', item('hand_axe')))).toBe(partyAttack(withEquipped(classic, 'weapon', item('hand_axe'))));
    RemixWorld.apply('remix');
  });
});

describe('plan E13: the Fight in the machine (every roll 0.3)', () => {
  it('two weapons: two separate damage events, the second the off-hand weapon\'s own strike at x0.75', () => {
    for (const cls of DUAL) {
      const gear = cls === 'sky_captain' ? { weapon: 'bronze_sword', shield: 'flintlock' } : cls === 'blade_dancer' ? { weapon: 'bronze_sword', shield: 'long_sword' }
        : { weapon: 'labrys', shield: 'ogrekiller' };
      const c = hero(cls, gear);
      const m = battle(c);
      const foe = m.livingEnemies[0];
      const main = resolveRemixAttack(c, foe, () => 0.3), second = resolveRemixAttack(offhandStriker(c)!, foe, () => 0.3);
      expect([main.hit, second.hit], cls).toEqual([true, true]);
      const hp = foe.currentHp;
      const a = fight(m);
      const rows = m.rows.heroStrike('party_0', foe, false);   // the class may start in the rear (a melee strike from there is scaled)
      const scale = (d: number, f: number): number => (f === 1 ? d : Math.max(1, Math.floor(d * f)));
      const ranged = (id: string): boolean => item(id).reach === 'ranged';
      const want = [scale(main.damage, ranged(gear.weapon) ? 1 : rows), scale(second.damage, (ranged(gear.shield) ? 1 : rows) * FACTOR)];
      expect(onFoe(a), cls).toEqual(want);
      expect(hp - foe.currentHp, cls).toBe(want[0] + want[1]);
      expect(a.missed, cls).toBe(false);
      expect(a.kind, cls).toBe('heroFight');
    }
  });
  it('each strike\'s event names its hand (the view shows each on its hand\'s step); a one-weapon Fight\'s names none', () => {
    const two = fight(battle(hero('barbarian', { weapon: 'labrys', shield: 'ogrekiller' })));
    expect(two.damageEvents.map((e) => e.hand)).toEqual(['main', 'off']);
    const one = fight(battle(hero('barbarian', { weapon: 'labrys' })));
    expect(one.damageEvents.map((e) => e.hand)).toEqual([undefined]);
  });
  it('the log line gives both strikes (`A + B`); a one-weapon Fight reads as before', () => {
    const two = battle(hero('barbarian', { weapon: 'labrys', shield: 'ogrekiller' }));
    const a = fight(two);
    const [first, second] = onFoe(a);
    const line = logLine(actionInfo(a, two, SPELLS), a.messages, 4000);
    expect(line).toMatch(new RegExp(`>Ogre (x\\d+ )?${first} \\+ (x\\d+ )?${second}$`));
    const one = battle(hero('barbarian', { weapon: 'labrys' }));
    const b = fight(one);
    expect(logLine(actionInfo(b, one, SPELLS), b.messages, 4000)).not.toContain(' + ');
  });
  it('unchanged: an empty off hand and the fan deal the one number they dealt before', () => {
    for (const [cls, gear] of [['barbarian', { weapon: 'labrys' }], ['blade_dancer', { weapon: 'bronze_sword', shield: 'paper_fan' }]] as const) {
      const c = hero(cls, gear);
      const m = battle(c);
      const foe = m.livingEnemies[0];
      const main = resolveRemixAttack(c, foe, () => 0.3);
      const rows = m.rows.heroStrike('party_0', foe, false);
      expect(onFoe(fight(m)), cls).toEqual([rows === 1 ? main.damage : Math.max(1, Math.floor(main.damage * rows))]);
    }
  });
  it('a move that is not `dual` (the view says so) strikes once; a `dual` one twice', () => {
    const gear = { weapon: 'labrys', shield: 'ogrekiller' };
    expect(onFoe(fight(battle(hero('barbarian', gear), { dualFight: () => false })))).toHaveLength(1);
    expect(onFoe(fight(battle(hero('barbarian', gear), { dualFight: (i) => i === 0 })))).toHaveLength(2);
  });
  it('a target the first strike fells takes no second one; the Fight is a miss only when both strikes miss', () => {
    const c = hero('barbarian', { weapon: 'labrys', shield: 'ogrekiller' });
    const felled = fight(battle(c, { hp: 1 }));
    expect(onFoe(felled)).toHaveLength(1);
    // the strikes' own misses are counted: the action is a miss only when both missed
    const second = offhandStriker(c)!;
    const run = (misses: [boolean, boolean]): { missed: number; strikers: (string | undefined)[] } => {
      let missed = 0;
      const deps: PhysicalHitDeps = { rng: () => 0.3, enemies: [], partyMember: () => c, partyIds: ['party_0'], say: () => undefined, damage: () => undefined, missed: () => { missed += 1; } };
      const strikers = strikeBoth(deps, 'party_0', second, (hit, off) => {
        if (misses[off ? 1 : 0]) hit.missed();
        return hit.partyMember('party_0')?.getEquipped('weapon')?.id;
      });
      return { missed, strikers };
    };
    expect(run([true, true])).toEqual({ missed: 1, strikers: ['labrys', 'ogrekiller'] });
    expect([run([true, false]).missed, run([false, true]).missed, run([false, false]).missed]).toEqual([0, 0, 0]);
  });
  it('the balance parties wear no second weapon (their measured values stand)', () => {
    for (const stage of [1, 4, 8] as const) {
      for (const c of [...remixParty('S', stage), ...remixParty('R', stage)]) expect(offhandStriker(c), `${c.classData.id} G${stage}`).toBeNull();
    }
  });
});

describe('plan E13: the previews outside battle', () => {
  it('the Equip screen\'s ATK counts the second weapon, and previews a weapon for the off hand with its gain', () => {
    const c = hero('barbarian', { weapon: 'labrys' });
    const one = partyAttack(c), gain = Math.floor(partyAttack(hero('barbarian', { weapon: 'ogrekiller' })) * FACTOR);
    expect(equipPreview(c).split('\n')[0]).toBe(`ATK ${one}`);
    expect(equipPreview(c, 'shield', item('ogrekiller')).split('\n')[0]).toBe(`ATK ${one} -> ${one + gain}  +${gain}`);
    c.equip('shield', item('ogrekiller'));
    expect(equipPreview(c).split('\n')[0]).toBe(`ATK ${one + gain}`);
    expect(equipPreview(c, 'shield', null).split('\n')[0]).toBe(`ATK ${one + gain} -> ${one}  -${gain}`);
  });
  it('the "Which hand?" comparison shows the off hand\'s gain; a one-weapon class compares as before', () => {
    const c = hero('barbarian', { weapon: 'labrys' });
    const gain = Math.floor(partyAttack(hero('barbarian', { weapon: 'ogrekiller' })) * FACTOR);
    expect(compareEquip(c, item('ogrekiller'), 'shield')).toMatchObject({ label: 'ATK', now: partyAttack(c), diff: gain });
    const w = hero('warrior', { weapon: 'bronze_sword' });
    expect(compareEquip(w, item('long_sword'), 'weapon').now).toBe(partyAttack(w));
  });
});

describe('the previews count the off hand only on a `place: dual` move (the follow-up to plan E13)', () => {
  /** [class, main, second, the move, whether it is dual]. Access today gives the sky captain no knife and the blade
   *  dancer no whip (access.yaml `families`; the move table is ahead of it), so those two are worn past the equip
   *  rule (`worn`); the chakram (in no move: the fallback, the swoop) is what a sky captain can wear today on a held move. */
  const CASES: [string, string, string, string, boolean][] = [
    ['sky_captain', 'main_gauche', 'flintlock', 'swoop_cut', false],
    ['blade_dancer', 'leather_whip', 'long_sword', 'ribbon_lash', false],
    ['sky_captain', 'steel_chakram', 'flintlock', 'swoop_cut', false],
    ['sky_captain', 'long_sword', 'flintlock', 'point_fire', true],
    ['blade_dancer', 'long_sword', 'short_sword', 'double_spin', true],
    ['barbarian', 'labrys', 'ogrekiller', '', true],
  ];
  const PAST_RULE = new Set(['main_gauche', 'leather_whip']);
  /** `hero`, with a main weapon the class's access does not give yet put in its hand all the same. */
  function worn(cls: string, gear: { weapon: string; shield?: string }): Character {
    if (!PAST_RULE.has(gear.weapon)) return hero(cls, gear);
    const c = hero(cls);
    const rule = c.canEquipIn.bind(c);
    expect(rule('weapon', item(gear.weapon)), `${cls} ${gear.weapon}: access gives it now, wear it by the rule`).toBe(false);
    c.canEquipIn = () => true;
    c.equip('weapon', item(gear.weapon));
    c.canEquipIn = rule;
    if (gear.shield) expect(c.equip('shield', item(gear.shield)), gear.shield).not.toBe(false);
    return c;
  }
  const viewOf = (c: Character): PartySpriteView =>
    new PartySpriteView([c], { motion: MOTION, load: () => Promise.resolve(), frames: () => null } as unknown as WeaponArt);
  /** The battle's own answer, as `RemixBattleScene.dualFight` asks the view. */
  function viewDual(c: Character): boolean {
    const move = viewOf(c).moveOf(0);
    return !move || move.move.place === 'dual';
  }

  it('the Equip screen\'s ATK is what the Fight deals: one strike on a held move, both hands on a dual one', () => {
    for (const [cls, weapon, shield, moveId, dual] of CASES) {
      const c = worn(cls, { weapon, shield });
      if (moveId) expect(viewOf(c).moveOf(0)?.id, `${cls} ${weapon}`).toBe(moveId);
      expect(viewDual(c), `${cls} ${weapon}`).toBe(dual);
      // the Fight itself: as many damage events as hands that strike
      const strikes = onFoe(fight(battle(c, { dualFight: () => viewDual(c) })));
      expect(strikes, `${cls} ${weapon}`).toHaveLength(dual ? 2 : 1);
      const atk = partyAttack(c) + (dual ? offhandAttack(c) : 0);
      expect(offhandAttack(c), cls).toBeGreaterThan(0);
      expect(previewAttack(c, MOTION), `${cls} ${weapon}`).toBe(atk);
      expect(equipPreview(c, undefined, undefined, MOTION).split('\n')[0], `${cls} ${weapon}`).toBe(`ATK ${atk}`);
      // taking the second weapon off changes nothing on a held move
      const off = equipPreview(c, 'shield', null, MOTION).split('\n')[0];
      expect(off, `${cls} ${weapon}`).toBe(dual ? `ATK ${atk} -> ${partyAttack(c)}  -${atk - partyAttack(c)}` : `ATK ${atk} -> ${atk}`);
    }
  });

  it('the "Which hand?" rows: the off hand gains nothing behind a knife or a whip, and its strike behind a dual weapon', () => {
    for (const [cls, weapon, shield, , dual] of CASES) {
      const c = worn(cls, { weapon });
      const cmp = compareEquip(c, item(shield), 'shield', MOTION);
      expect(cmp, `${cls} ${weapon}`).toMatchObject({ label: 'ATK', now: partyAttack(c), diff: dual ? offhandAttack(worn(cls, { weapon, shield })) : 0 });
    }
    // the main hand's row: a knife taken in place of the sword stops the pistol's strike
    const sky = hero('sky_captain', { weapon: 'long_sword', shield: 'flintlock' });
    const knife = withEquipped(sky, 'weapon', item('main_gauche'));
    expect(compareEquip(sky, item('main_gauche'), 'weapon', MOTION)).toMatchObject({ now: partyAttack(sky) + offhandAttack(sky), next: partyAttack(knife) });
  });

  it('the scenes read the loaded motion data; with none loaded every second weapon counts (as a headless battle)', async () => {
    const sky = worn('sky_captain', { weapon: 'main_gauche', shield: 'flintlock' });
    const before = { meta: weaponArt.meta, motion: weaponArt.motion };
    try {
      expect(weaponArt.motion).toBeNull();
      expect(previewAttack(sky)).toBe(partyAttack(sky) + offhandAttack(sky));
      // the field loads it only where a class has an off-hand strike (the Remix records)
      const load = vi.spyOn(weaponArt, 'load').mockImplementation(() => { weaponArt.setData(null, null, MOTION); return Promise.resolve(); });
      RemixWorld.apply('classic');
      await loadFightMoves();
      expect(load).not.toHaveBeenCalled();
      RemixWorld.apply('remix');
      await loadFightMoves();
      expect(load).toHaveBeenCalledTimes(1);
      load.mockRestore();
      expect(previewAttack(sky)).toBe(partyAttack(sky));
      expect(equipPreview(sky).split('\n')[0]).toBe(`ATK ${partyAttack(sky)}`);
      const bare = worn('sky_captain', { weapon: 'main_gauche' });
      expect(handRows(bare, item('flintlock'), ['shield'])[0]).toMatch(new RegExp(`ATK ${partyAttack(bare)}→${partyAttack(bare)}  0$`));
    } finally {
      weaponArt.motion = before.motion;
      weaponArt.meta = before.meta;
    }
  });
});

