/**
 * Step B2 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 2, 3): the family table on the Remix records, the attack stats, a gun's
 * hits, the plain enemy, and what a Fight or a damage spell does in the machine. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { partyAttack, partyHits } from '../../../src/battle/CombatStats.js';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { fillAfterFight } from '../../../src/battle/remix/remixFight.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { withFamily } from '../../../src/data/remix/remixFamilies.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import type { ItemData } from '../../../src/types/index.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixMember, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });
const battle = () => RemixWorld.rules!.battle!;
const item = (id: string): ItemData => ItemRegistry.getItem(id)!;

describe('the family table on the Remix records', () => {
  it('a musket is fixed, passes 80 % of armour and reloads; an axe passes 25 % and recovers in 1.2; a knife is finesse at 0.85', () => {
    expect(item('matchlock')).toMatchObject({ attackStat: 'fixed', piercePct: 0.8, reload: 3, accuracyK: 150 });
    expect(item('labrys')).toMatchObject({ piercePct: 0.25, recovery: 1.2 });
    expect(item('labrys').attackStat).toBeUndefined();
    expect(item('assassins_dagger')).toMatchObject({ attackStat: 'finesse', recovery: 0.85, finesseAgility: 0.75 });
  });
  it('a piece\'s own field wins over its family\'s; a family with no rule, armour and Classic records are untouched', () => {
    const own = withFamily({ ...item('matchlock'), reload: 5, piercePct: 0.5 }, battle());
    expect(own).toMatchObject({ reload: 5, piercePct: 0.5, attackStat: 'fixed' });
    const sword = { id: 's', name: 's', type: 'weapon', family: 'sword', stats: { attack: 9 } } as ItemData;
    expect(withFamily(sword, battle())).toBe(sword);
    expect(withFamily({ ...sword, family: 'musket' }, undefined).attackStat).toBeUndefined();
    RemixWorld.apply('classic');
    expect(ItemRegistry.getItem('small_knife')!.attackStat).toBeUndefined();
    RemixWorld.apply('remix');
  });
});

describe('the attack stats', () => {
  it('fixed: the weapon\'s number x (1 + STR / (STR + 150)), with no strength added; hits from the piece\'s hit alone', () => {
    const c = remixMember('arquebusier', 5, 0, { weapon: 'mythril_musket' });
    const own = item('mythril_musket').stats.attack!;
    const str = c.stats.strength;
    expect(partyAttack(c)).toBe(Math.floor(own * (1 + str / (str + 150))));
    expect(partyHits(c)).toBe(1 + Math.floor(item('mythril_musket').hit! / 32));
  });
  it('finesse: half of the larger of strength and 0.75 x agility, plus the weapon', () => {
    const c = remixMember('thief', 5, 0, { weapon: 'main_gauche' });
    expect(partyAttack(c)).toBe(Math.floor(Math.max(c.stats.strength, c.stats.agility * 0.75) / 2) + item('main_gauche').stats.attack!);
  });
});

describe('the plain enemy (every enemy until B3)', () => {
  it('armour 15 and ward 15; HP by the enemy\'s stage, a boss by the boss table', () => {
    const b = battle();
    const goblin = remixEnemy(enemyCopy('goblin'), RemixWorld.rules), lich = remixEnemy(enemyCopy('lich'), RemixWorld.rules);
    expect(goblin).toMatchObject({ armour: 15, ward: 15 });
    expect(goblin.stats.hp).toBe(Math.ceil(enemyCopy('goblin').stats.hp * b.enemyHp[goblin.atb!.stage]));
    expect(lich.stats.hp).toBe(Math.ceil(enemyCopy('lich').stats.hp * b.bossHp[4]));
    expect(lich.atb).toMatchObject({ boss: true, tempo: 0.5 });
  });
});

describe('the fill after a Fight', () => {
  it('a reload is the piece\'s: `reload` fills of its stage\'s reference agility, shortened a little by the wielder\'s agility', () => {
    const rules = atbRules(), b = battle(), gun = item('mythril_musket');
    const ref = rules.ref[gun.stage!];
    expect(fillAfterFight(gun, ref, rules, b)!.pace).toBeCloseTo(ref ** rules.paceExp / 3, 9);
    const quick = fillAfterFight(gun, ref * 2, rules, b)!.pace!, slow = fillAfterFight(gun, ref / 2, rules, b)!.pace!;
    expect(quick / slow).toBeCloseTo((100 + 0.25 * ref * 2) / (100 + 0.25 * ref / 2), 9);
    expect(quick).toBeGreaterThan(slow);
  });
  it('a recovery is a factor on the hero\'s own fill; bare hands use the unarmed row; a sword and no rules give the usual fill', () => {
    const rules = atbRules(), b = battle();
    expect(fillAfterFight(item('labrys'), 50, rules, b)).toEqual({ factor: 1.2 });
    expect(fillAfterFight(item('small_knife'), 50, rules, b)).toEqual({ factor: 0.85 });
    expect(fillAfterFight(null, 50, rules, b)).toEqual({ factor: 0.85 });
    expect(fillAfterFight({ ...item('labrys'), recovery: undefined }, 50, rules, b)).toBeUndefined();
    expect(fillAfterFight(item('labrys'), 50, rules, undefined)).toBeUndefined();
  });
});

describe('in the machine', () => {
  function start(): RemixBattleMachine {
    const m = new RemixBattleMachine({ party: remixParty('R', 2), enemies: [remixEnemy(enemyCopy('garland'), RemixWorld.rules)], spells: SPELLS,
      inventory: new Inventory(), opening: 'first', canRun: false }, atbRules(), () => 0.3);
    m.startBattle();
    m.begin();
    return m;
  }
  /** Submit `cmd` and step until its action has left the stage. */
  function play(m: RemixBattleMachine, cmd: Parameters<RemixBattleMachine['submit']>[0]): void {
    expect(m.submit(cmd)).toBe(true);
    for (let i = 0; i < 200 && m.clock.gauge(cmd.actorId) > 0; i++) m.update(m.untilNext());
  }
  it('party R at G2 carries a sword, a musket and a knife (the test\'s premise)', () => {
    const [war, gun, , thief] = remixParty('R', 2);
    expect(war.getEquipped('weapon')?.recovery).toBeUndefined();
    expect(gun.getEquipped('weapon')?.reload).toBe(3);
    expect(thief.getEquipped('weapon')?.recovery).toBe(0.85);
  });
  it('the first gauge is the usual one; after a Fight the gunner reloads, the thief recovers in 0.85 and the warrior fills as before', () => {
    const m = start();
    const before = ['party_0', 'party_1', 'party_3'].map((id) => m.clock.fillSeconds(id));
    for (const id of ['party_0', 'party_1', 'party_3']) play(m, { type: 'fight', actorId: id, targetId: 'enemy_0' });
    const after = ['party_0', 'party_1', 'party_3'].map((id) => m.clock.fillSeconds(id));
    expect(after[0]).toBeCloseTo(before[0], 6);
    expect(after[1]).toBeGreaterThan(before[1] * 1.8);
    expect(after[3 - 1]).toBeCloseTo(before[2] * 0.85, 6);
  });
  it('a hero\'s FIRE rolls no connect and deals rand(E, 2E) x (1 + INT / 100) under the ward', () => {
    const m = start();
    const foe = m.livingEnemies[0], mage = remixParty('R', 2)[4];
    const hp = foe.currentHp;
    play(m, { type: 'magic', actorId: 'party_4', targetId: 'enemy_0', spellId: 'fire' });
    const e = battle().spellPower!.fire;
    // the fixed 0.3 roll: rand(E, 2E) = E + floor(0.3 x (E + 1))
    expect(hp - foe.currentHp).toBe(Math.floor((e + Math.floor(0.3 * (e + 1))) * (1 + mage.stats.intelligence / 100) * (100 / 115)));
  });
});
