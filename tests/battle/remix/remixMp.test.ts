/**
 * Abilities step A2 (docs/REMIX_ABILITIES_PLAN.md 4, 12.1 to 12.4, 14): a Remix mage pays for spells from a pool of MP;
 * no other class casts; the Ether, the rests and a level-up fill the pool; Classic keeps the original's charges. Real data.
 */
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { chargeStops } from '../../../src/battle/itemCast.js';
import { RemixBattleMachine } from '../../../src/battle/remix/RemixBattleMachine.js';
import type { StagedAction } from '../../../src/battle/remix/remixTurn.js';
import { ClassRegistry } from '../../../src/data/ClassRegistry.js';
import { RemixWorld } from '../../../src/data/remix/RemixWorld.js';
import { remixEnemy } from '../../../src/data/remix/remixBattle.js';
import { Character } from '../../../src/entities/Character.js';
import { Inventory } from '../../../src/entities/Inventory.js';
import { poolMax } from '../../../src/entities/magicPool.js';
import { classCanLearn } from '../../../src/scenes/shop/spellLearners.js';
import { spellLines } from '../../../src/scenes/status/statusLines.js';
import { ItemEffects } from '../../../src/systems/ItemEffects.js';
import { SPELLS, enemyCopy } from '../../helpers/balanceData.js';
import { mulberry32 } from '../../helpers/battlePolicies.js';
import { atbRules } from '../../helpers/remixAtb.js';
import { installRemix, remixParty } from '../../helpers/remixKits.js';

beforeAll(installRemix);
afterAll(() => { RemixWorld.apply('classic'); });

const hero = (cls: string, level: number): Character => new Character({ name: cls, classData: ClassRegistry.getClass(cls)!, level });
const spell = (id: string) => SPELLS.find((s) => s.id === id)!;
const COSTS = [2, 4, 7, 10, 14, 19, 25, 32];
const MAGES = ['white_mage', 'white_wizard', 'black_mage', 'black_wizard', 'red_mage', 'red_wizard'];

describe('the pool on a character', () => {
  it.each(MAGES)('%s: the pool is base + 5 per level + INT / 4, full on creation, at levels 1, 10, 25 and 40', (cls) => {
    const base = cls.startsWith('red') ? 6 : 10;
    for (const level of [1, 10, 25, 40]) {
      const c = hero(cls, level);
      expect(c.classData.mp).toEqual({ base, perLevel: 5, intDiv: 4, costs: COSTS });
      expect(c.maxMp).toBe(base + 5 * (level - 1) + Math.floor(c.baseStats.intelligence / 4));
      expect(c.maxMp).toBe(poolMax(c.classData.mp!, level, c.baseStats.intelligence));
      expect(c.mp).toBe(c.maxMp);
    }
  });

  it('a cast takes the level\'s cost; a pool too small for the level refuses and spends nothing', () => {
    const c = hero('black_mage', 10);
    const full = c.mp;
    expect(c.useCharge(1)).toBe(true);
    expect(c.mp).toBe(full - 2);
    expect(c.useCharge(3)).toBe(true);
    expect(c.mp).toBe(full - 9);
    c.mp = 6;
    expect(c.hasCharges(3)).toBe(false);
    expect(c.useCharge(3)).toBe(false);
    expect(c.mp).toBe(6);
    expect(c.getSpellCharges(1)).toBe(3);   // the charge API answers in casts
    c.setSpellCharges(1, 9);                // and sets nothing
    expect(c.mp).toBe(6);
  });

  it('a level-up adds the pool\'s growth to the points; a save keeps them', () => {
    const c = hero('white_mage', 5);
    c.mp = 3;
    const before = c.maxMp;
    while (c.level === 5) c.addXp(500);
    expect(c.maxMp).toBeGreaterThan(before);
    expect(c.mp).toBe(3 + c.maxMp - before);
    const saved = c.toJSON();
    expect(saved.mp).toBe(c.mp);
    expect(Character.fromJSON(saved)!.mp).toBe(c.mp);
    expect(Character.fromJSON({ ...saved, mp: undefined })!.mp).toBe(c.maxMp);
  });
});

describe('what the Status screen shows', () => {
  it('a mage: the pool on the header and each level\'s cost; Classic: the charges', () => {
    const c = hero('black_mage', 10);
    c.learnSpell('fire', 1);
    c.learnSpell('fir2', 3);
    c.mp = 20;
    expect(spellLines(c)).toEqual([`Spells:  MP 20/${c.maxMp}`, ' L1 2MP  FIRE', ' L3 7MP  FIR2']);
    RemixWorld.apply('classic');
    try {
      const k = hero('black_mage', 10);
      k.learnSpell('fire', 1);
      expect(spellLines(k)[0]).toBe('Spells:');
      expect(spellLines(k)[1]).toBe(` L1 ${k.getSpellCharges(1)}/${k.getMaxCharges(1)}  FIRE`);
    } finally { RemixWorld.apply('remix'); }
  });
});

describe('who casts', () => {
  it('a Remix knight, ninja and every class that is no mage (or a copy of one) has no pool and learns no spell', () => {
    const none = [...ClassRegistry.getAllClasses().values()].filter((c) => !c.mp);
    expect(none.map((c) => c.id)).toEqual(expect.arrayContaining(['knight', 'ninja', 'warrior', 'thief', 'monk']));
    for (const c of none) {
      expect(c.spellLevels, c.id).toEqual({ white: 0, black: 0 });
      expect(SPELLS.filter((s) => classCanLearn(c, s)).map((s) => s.id), c.id).toEqual([]);
      expect(hero(c.id, 30).maxMp).toBe(0);
    }
  });

  it('Classic is as it was: no class has a pool, the knight learns its white spells, a save writes no mp (invariant)', () => {
    RemixWorld.apply('classic');
    try {
      expect([...ClassRegistry.getAllClasses().values()].filter((c) => c.mp)).toEqual([]);
      expect(classCanLearn(ClassRegistry.getClass('knight')!, spell('cure'))).toBe(true);
      const c = hero('black_mage', 10);
      expect(c.maxMp).toBe(0);
      expect(c.getSpellCharges(1)).toBe(c.getMaxCharges(1));
      expect(c.getMaxCharges(1)).toBeGreaterThan(1);
      expect('mp' in c.toJSON()).toBe(false);
    } finally { RemixWorld.apply('remix'); }
  });
});

describe('the Ether and the rests', () => {
  const bag = (id: string): Inventory => { const i = new Inventory(); i.add(id, 2); return i; };

  it('an Ether gives a mage 30 % of the pool (rounded up) and is spent', () => {
    const c = hero('black_wizard', 20), inv = bag('ether');
    c.mp = 5;
    const r = ItemEffects.applyItemEffect('ether', c, inv);
    expect(r).toEqual({ success: true, message: `${c.name} recovers ${Math.ceil(0.3 * c.maxMp)} MP` });
    expect(c.mp).toBe(5 + Math.ceil(0.3 * c.maxMp));
    expect(inv.getQuantity('ether')).toBe(1);
  });

  it('an Ether on a hero with no pool, or a full one, has no effect and is not spent', () => {
    const inv = bag('ether');
    expect(ItemEffects.applyItemEffect('ether', hero('knight', 20), inv)).toEqual({ success: false, message: 'No effect.' });
    expect(ItemEffects.applyItemEffect('ether', hero('white_mage', 20), inv)).toEqual({ success: false, message: 'No effect.' });
    expect(inv.getQuantity('ether')).toBe(2);
  });

  it('a tent gives half the pool, a cabin and a house all of it; the fallen get nothing', () => {
    const party = [hero('white_mage', 12), hero('warrior', 12), hero('black_mage', 12)];
    const [w, , b] = party;
    w.mp = 0; b.mp = 0; b.currentHp = 0;
    ItemEffects.applyPartyItemEffect('tent', party, bag('tent'));
    expect(w.mp).toBe(Math.ceil(0.5 * w.maxMp));
    expect(b.mp).toBe(0);
    for (const id of ['cabin', 'house']) {
      w.mp = 1;
      ItemEffects.applyPartyItemEffect(id, party, bag(id));
      expect(w.mp, id).toBe(w.maxMp);
    }
    w.mp = 0;
    w.restoreAllCharges();   // the inn
    expect(w.mp).toBe(w.maxMp);
  });
});

describe('in battle', () => {
  it('a cast the pool cannot pay for loses the turn with a line; a cast it can pay for takes the cost', () => {
    const party = remixParty('S', 3);
    const i = party.findIndex((c) => c.classData.mp && c.getLearnedSpells().some((s) => s.spellId === 'fire'));
    expect(i).toBeGreaterThanOrEqual(0);
    const mage = party[i], id = `party_${i}`;
    const m = new RemixBattleMachine({ party, enemies: ['ogre', 'ogre'].map((e) => remixEnemy(enemyCopy(e), RemixWorld.rules)), spells: SPELLS, canRun: false },
      atbRules(), mulberry32(5), RemixWorld.rules!.battle);
    m.startBattle(); m.begin();
    const casts: StagedAction[] = [];
    mage.mp = 1;
    while (!m.isOver && casts.length < 2 && m.clock.time < 60) {
      for (const r of [...m.ready]) {
        m.submit(r === id ? { type: 'magic', actorId: id, spellId: 'fire', targetId: m.livingEnemies[0].id } : { type: 'defend', actorId: r });
      }
      const a = m.update(m.untilNext());
      if (a && !a.isEnemy && a.command?.actorId === id) { casts.push(a); if (casts.length === 1) mage.mp = 10; }
    }
    expect(casts).toHaveLength(2);
    expect(casts[0].messages.map((x) => x.text)).toContain(`${mage.name} has too little MP!`);
    expect(casts[0].damageEvents).toEqual([]);
    expect(casts[1].damageEvents.length).toBeGreaterThan(0);
    expect(mage.mp).toBe(8);
  });

  it('a spell cast from a worn item costs no MP', () => {
    const c = hero('black_mage', 10);
    c.mp = 0;
    const lines: string[] = [];
    expect(chargeStops(c, spell('fire'), { type: 'magic', actorId: 'party_0', spellId: 'fire', viaItem: 'mage_staff' }, false, (t) => lines.push(t))).toBe(false);
    expect(c.mp).toBe(0);
    expect(chargeStops(c, spell('fire'), { type: 'magic', actorId: 'party_0', spellId: 'fire' }, false, (t) => lines.push(t))).toBe(true);
    expect(lines).toEqual([`${c.name} has too little MP!`]);
  });
});
