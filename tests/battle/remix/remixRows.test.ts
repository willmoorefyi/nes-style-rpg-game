/**
 * Step B4 (docs/REMIX_BATTLE_SYSTEM_PLAN.md 4 and 5): rows and reach on both sides, the Row command, the formations
 * (Back Attack, Surrounded, Flank), stagger, and the row a hero keeps in the save. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { AtbClock } from '../../../src/battle/remix/AtbClock.js';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import { BattleRows, defaultRow, formationFor, formationOpening, type Formation } from '../../../src/battle/remix/remixRows.js';
import { STAGGERED, keyStrike } from '../../../src/battle/remix/remixFight.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { makeEnemyInstances } from '../../../src/battle/enemyInstances.js';
import { Character } from '../../../src/entities/Character.js';
import { ItemRegistry } from '../../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import type { RemixEnemyFile } from '../../../src/types/remix.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixMember, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const rules = () => RemixWorld.rules!.battle!.rows!;
const foes = (...ids: string[]) => makeEnemyInstances(ids.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)));
const partyMap = (party: Character[]) => new Map(party.map((c, i) => [`party_${i}`, c]));
/** Party R at stage 4: warrior (front), arquebusier, hunter (rear), thief (front), black mage (rear). */
const rowsOf = (enemies: string[], formation?: Formation) => {
  const party = remixParty('R', 4), e = foes(...enemies);
  return { rows: new BattleRows(rules(), partyMap(party), e, formation), party, e };
};

describe('rows', () => {
  it('a hero stands where its class does until the player chooses; the choice wins', () => {
    const [warrior, , hunter] = remixParty('R', 4);
    expect([defaultRow(warrior, rules()), defaultRow(hunter, rules())]).toEqual(['front', 'rear']);
    hunter.row = 'front';
    expect(defaultRow(hunter, rules())).toBe('front');
    expect(defaultRow(warrior, undefined)).toBe('front');
  });
  it('targeting weights: front 2, rear 1', () => {
    const { rows } = rowsOf(['ogre']);
    expect(rows.weights(['party_0', 'party_1', 'party_2', 'party_3', 'party_4'])).toEqual([2, 1, 1, 2, 1]);
  });
  it('a melee strike from the rear or on the rear is halved, both ways a quarter; a ranged strike ignores rows', () => {
    const { rows, e } = rowsOf(['ogre', 'ogre_mage']);
    expect(rows.heroStrike('party_0', e[0], false)).toBe(1);
    expect(rows.heroStrike('party_0', e[1], false)).toBe(0.5);
    expect(rows.heroStrike('party_4', e[0], false)).toBe(0.5);
    expect(rows.heroStrike('party_4', e[1], false)).toBe(0.25);
    expect(rows.heroStrike('party_2', e[1], true)).toBe(1);
    expect([rows.enemyStrike(e[0], 'party_0'), rows.enemyStrike(e[0], 'party_1'), rows.enemyStrike(e[1], 'party_0'), rows.enemyStrike(e[1], 'party_1')]).toEqual([1, 0.5, 0.5, 0.25]);
  });
  it('an enemy of the rear is covered only while an enemy of the front stands', () => {
    const { rows, e } = rowsOf(['ogre', 'ogre_mage']);
    expect(rows.enemy(e[1])).toBe('rear');
    e[0].currentHp = 0;
    expect(rows.enemy(e[1])).toBe('front');
    expect(rows.heroStrike('party_0', e[1], false)).toBe(1);
  });
  it('the Row command changes the row; without the rules there are no rows', () => {
    const { rows, party, e } = rowsOf(['ogre']);
    expect(rows.move('party_0')).toBe('rear');
    expect(party[0].row).toBe('rear');   // the hero keeps the row after the battle
    expect(rows.move('party_0')).toBe('front');
    expect(party[0].row).toBe('front');
    const off = new BattleRows(undefined, partyMap(party), e, undefined);
    expect([off.on, off.hero('party_1'), off.heroStrike('party_1', e[0], false), off.weights(['party_0', 'party_1'])]).toEqual([false, 'front', 1, [1, 1]]);
  });
  it('the bow, chakram, musket, pistol and crossbow families reach; a sword does not', () => {
    const reach = (family: string) => ItemRegistry.getAllByType('weapon').filter((i) => i.family === family).map((i) => i.reach);
    for (const f of ['bow', 'chakram', 'musket', 'pistol', 'crossbow']) {
      expect(reach(f).length, f).toBeGreaterThan(0);
      expect(new Set(reach(f)), f).toEqual(new Set(['ranged']));
    }
    expect(new Set(reach('sword'))).toEqual(new Set([undefined]));
  });
  it('the enemy file calls its casters to the rear, and the copy carries the row', () => {
    const file = parse(readFileSync('assets/data/remix/enemies.yaml', 'utf-8')) as RemixEnemyFile;
    const rear = Object.entries(file.enemies).filter(([, r]) => r.row === 'rear').map(([id]) => id);
    expect(rear.sort()).toEqual(['dark_wizard', 'earth_medusa', 'medusa', 'ogre_mage', 'pyrolisk', 'rakshasa', 'spirit_naga', 'water_naga']);
    expect(remixEnemy(enemyCopy('ogre_mage'), RemixWorld.rules).row).toBe('rear');
    expect(remixEnemy(enemyCopy('ogre'), RemixWorld.rules).row).toBeUndefined();
  });
  it('a hero keeps its row in the save', () => {
    const c = remixMember('warrior', 2);
    c.row = 'rear';
    const back = Character.fromJSON(c.toJSON());
    expect(back?.row).toBe('rear');
    expect(Character.fromJSON(remixMember('warrior', 2).toJSON())).toMatchObject({ level: c.level });
    expect(Character.fromJSON(remixMember('warrior', 2).toJSON())?.row).toBeUndefined();
  });
});

describe('formations', () => {
  it('an ambush is a Back Attack two times in three, else Surrounded; a first strike is a Flank one time in three', () => {
    expect([formationFor('normal', () => 0), formationFor('surprised', () => 0.2), formationFor('surprised', () => 0.5),
      formationFor('first', () => 0.2), formationFor('first', () => 0.5)]).toEqual([undefined, 'surrounded', 'back', 'flank', undefined]);
  });
  it('the gauges open as an ambush (back, surrounded) or a first strike (flank), each with its line', () => {
    const base = { party: [], enemies: [] };
    expect(formationOpening({ ...base, formation: 'back' })).toEqual({ opening: 'surprised', line: 'Back attack!' });
    expect(formationOpening({ ...base, formation: 'surrounded' })).toEqual({ opening: 'surprised', line: 'Surrounded!' });
    expect(formationOpening({ ...base, formation: 'flank' })).toEqual({ opening: 'first', line: 'The enemy is flanked!' });
    expect(formationOpening({ ...base, opening: 'first' }).opening).toBe('first');
  });
  it('a Back Attack swaps the heroes\' rows; Surrounded has none; a Flank adds a quarter to every strike', () => {
    const back = rowsOf(['ogre'], 'back'), around = rowsOf(['ogre'], 'surrounded'), flank = rowsOf(['ogre'], 'flank');
    expect([back.rows.hero('party_0'), back.rows.hero('party_1')]).toEqual(['rear', 'front']);
    expect(back.rows.weights(['party_0', 'party_1'])).toEqual([1, 2]);
    expect([around.rows.hero('party_1'), around.rows.heroStrike('party_1', around.e[0], false)]).toEqual(['front', 1]);
    expect([flank.rows.heroStrike('party_0', flank.e[0], false), flank.rows.heroStrike('party_2', flank.e[0], true)]).toEqual([1.25, 1.25]);
  });
});

describe('the clock', () => {
  it('take: points come off a gauge, and a gauge with fewer owes the rest (a stagger costs the same whenever it lands)', () => {
    const clock = new AtbClock(atbRules(), [{ id: 'a', pace: 1, active: () => true }]);
    clock.set('a', 0.5);
    clock.take('a', 25);
    expect(clock.gauge('a')).toBe(25);
    clock.take('a', 40);
    expect(clock.gauge('a')).toBe(-15);
    clock.advance(clock.fillSeconds('a') * 0.15);
    expect(clock.gauge('a')).toBeCloseTo(0, 6);
  });
});

interface Setup { m: RemixBattleMachine; party: Character[] }
/** `tough`: the enemies have fifty times their HP (a fight long enough to count turns). */
function battle(enemies: string[], o: { formation?: Formation; seed?: number; canRun?: boolean; tough?: boolean } = {}): Setup {
  const party = remixParty('R', 4);
  party[2] = remixMember('hunter', 4, 2, { families: ['bow'] });   // the bow is a swift foe's key
  const m = new RemixBattleMachine({ party, enemies: enemies.map((id) => remixEnemy(enemyCopy(id), RemixWorld.rules)).map((e) => (o.tough ? { ...e, stats: { ...e.stats, hp: e.stats.hp * 50 } } : e)), spells: SPELLS,
    canRun: o.canRun ?? false, formation: o.formation }, atbRules(), mulberry32(o.seed ?? 7));
  m.startBattle();
  m.begin();
  return { m, party };
}
/** Step until `heroId` is ready, giving every other ready hero a wait (defer); enemies act as they will. */
function until(m: RemixBattleMachine, done: () => boolean, seconds = 120): StagedAction[] {
  const seen: StagedAction[] = [];
  for (const end = m.clock.time + seconds; m.clock.time < end && !m.isOver && !done();) {
    const a = m.update(Math.max(m.untilNext(), 0.01));
    if (a) seen.push(a);
  }
  return seen;
}
const texts = (a: StagedAction | undefined) => (a?.messages ?? []).map((x) => x.text);

describe('the machine', () => {
  it('Row: the hero moves, the line says so, and the turn is spent', () => {
    const { m, party } = battle(['ogre']);
    until(m, () => m.ready.includes('party_0'));
    expect(m.submit({ type: 'row', actorId: 'party_0' })).toBe(true);
    const acts = until(m, () => !m.ready.includes('party_0') && m.clock.gauge('party_0') < 50 && m.rows.hero('party_0') === 'rear');
    expect(acts.flatMap(texts)).toContain(`${party[0].name} moves to the rear.`);
    expect(m.rows.hero('party_0')).toBe('rear');
    expect(m.clock.gauge('party_0')).toBeLessThan(50);
  });
  it('a formation opens the battle with its line; a Flank makes Run certain', () => {
    const { m } = battle(['ogre'], { formation: 'flank', canRun: true });
    until(m, () => m.ready.length > 0);
    m.submit({ type: 'run', actorId: m.ready[0] });
    until(m, () => m.isOver);
    expect(m.state).toBe('escaped');
    const back = new RemixBattleMachine({ party: remixParty('R', 4), enemies: [remixEnemy(enemyCopy('ogre'), RemixWorld.rules)], spells: SPELLS, formation: 'back' }, atbRules(), mulberry32(1));
    back.startBattle();
    expect(back.currentMessages[0].text).toMatch(/Back attack!$/);
  });
  it('a key strike staggers: the bow on a swift foe takes 40 points off its gauge, once between two of its turns', () => {
    const { m, party } = battle(['gargoyle'], { seed: 3, tough: true });
    const [foe] = m.allEnemies;
    expect(keyStrike(party[2], foe)).toBe(true);
    expect(keyStrike(party[0], foe)).toBe(false);
    let staggers = 0, enemyTurns = 0, between = 0, worst = 0;
    for (let i = 0; i < 20000 && m.clock.time < 90 && !m.isOver; i++) {
      for (const id of [...m.ready]) { if (id === 'party_2') m.submit({ type: 'fight', actorId: id, targetId: foe.id }); else m.defer(id); }
      for (const c of party) c.currentHp = c.maxHp;   // the fight goes on
      const before = m.clock.gauge(foe.id), acting = m.stage?.action.actorId === foe.id;   // its own turn's end empties the gauge
      const a = m.update(Math.max(m.untilNext(), 0.01));
      if (!a) continue;
      if (a.isEnemy) { enemyTurns++; between = 0; continue; }
      if (texts(a).includes(STAGGERED)) {
        staggers++; between++;
        worst = Math.max(worst, between);
        if (!acting) { const d = before - m.clock.gauge(foe.id); expect(d).toBeGreaterThan(38); expect(d).toBeLessThanOrEqual(40 + 1e-6); };
      }
    }
    expect(staggers).toBeGreaterThan(0);
    expect(enemyTurns).toBeGreaterThan(0);
    expect(worst).toBe(1);
  });
  it('a boss loses 20 points, and a strike that is not a key takes none', () => {
    const { m, party } = battle(['moon_sentinel'], { seed: 5, tough: true });
    const [boss] = m.allEnemies;
    const drops: number[] = [];
    for (let i = 0; i < 20000 && m.clock.time < 90 && !m.isOver && drops.length < 3; i++) {
      for (const id of [...m.ready]) { if (id === 'party_2' || id === 'party_0') m.submit({ type: 'fight', actorId: id, targetId: boss.id }); else m.defer(id); }
      for (const c of party) c.currentHp = c.maxHp;   // the fight goes on
      const before = m.clock.gauge(boss.id), acting = m.stage?.action.actorId === boss.id;
      const a = m.update(Math.max(m.untilNext(), 0.01));
      if (a && !a.isEnemy && a.actorId === 'party_0') expect(texts(a)).not.toContain(STAGGERED);
      if (a && texts(a).includes(STAGGERED) && !acting) drops.push(before - m.clock.gauge(boss.id));
    }
    expect(drops.length).toBeGreaterThan(0);
    for (const d of drops) { expect(d).toBeGreaterThan(19); expect(d).toBeLessThanOrEqual(20 + 1e-6); };
  });
  it('enemies pick front heroes about twice as often as rear ones', () => {
    const hit = [0, 0, 0, 0, 0];
    for (let seed = 1; seed <= 30; seed++) {
      const { m, party } = battle(['ogre', 'ogre'], { seed });
      for (let i = 0; i < 20000 && m.clock.time < 60 && !m.isOver; i++) {
        for (const id of [...m.ready]) m.defer(id);
        const a = m.update(Math.max(m.untilNext(), 0.01));
        if (a?.isEnemy && a.command?.type === 'fight' && a.command.targetId) hit[Number(a.command.targetId.split('_')[1])]++;
        for (const c of party) c.currentHp = c.maxHp;
      }
    }
    const front = (hit[0] + hit[3]) / 2, rear = (hit[1] + hit[2] + hit[4]) / 3;
    expect(front / rear).toBeGreaterThan(1.6);
    expect(front / rear).toBeLessThan(2.5);
  });
});
