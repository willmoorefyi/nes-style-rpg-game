/**
 * Pass CG-2 (docs/CLASSIC_GAPS_PLAN.md 5): the original's gear the game lacked works as the original's. The Ribbon wards every element
 * and status (a resisted status misses, D-CG3; a resisted element is halved), the Flame gear wards ice and the Ice gear
 * fire, and the item spells cast from the battle Item command (Heal Staff / Heal Helmet HEAL, Mage Staff FIR2, Light
 * Axe HRM2, Bane Sword BANE).
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { Character } from '../../src/entities/Character.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { ClassRegistry } from '../../src/data/ClassRegistry.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { BattleStateMachine } from '../../src/battle/BattleStateMachine.js';
import { isProtected } from '../../src/battle/SpellStatus.js';
import { wornCastCommand } from '../../src/battle/itemCast.js';
import type { SpellData } from '../../src/types/index.js';
import { loadRealRegistries } from '../helpers/realData.js';
import { testEnemy } from '../helpers/testUtils.js';

let SPELLS: SpellData[];
const spell = (id: string): SpellData => SPELLS.find((s) => s.id === id)!;

function wearer(cls: string, ...ids: string[]): Character {
  const c = new Character({ name: cls.slice(0, 5).toUpperCase(), classData: ClassRegistry.getClass(cls)!, level: 30 });
  for (const id of ids) {
    const it = ItemRegistry.getItem(id)!;
    expect(c.equip(it.slot ?? (it.type === 'weapon' ? 'weapon' : 'armor'), it), id).not.toBe(false);
  }
  return c;
}

function useWorn(c: Character, itemId: string): string {
  const b = new BattleStateMachine({ party: [c], enemies: [testEnemy({ id: 'gob', name: 'Goblin', stats: { hp: 999 } })],
    spells: SPELLS, inventory: new Inventory() }, () => 0.5);
  b.startBattle();
  b.advanceFromIntro();
  const item = ItemRegistry.getItem(itemId)!;
  expect(b.submitCommand(wornCastCommand('party_0', item, spell(item.battleSpell!)))).toBe(true);
  b.executeRound();
  return b.currentMessages.map((m) => m.text).join(' | ');
}

describe('CG-2: the original\'s gear works', () => {
  beforeAll(async () => {
    await loadRealRegistries();
    SPELLS = parse(readFileSync('assets/data/spells.yaml', 'utf-8')) as SpellData[];
  });

  it.each(['slep', 'hold', 'mute', 'bane', 'brak', 'rub', 'xxxx'])('a Ribbon wearer is protected from %s', (id) => {
    expect(isProtected(wearer('white_mage', 'ribbon'), spell(id))).toBe(true);
    expect(isProtected(wearer('white_mage'), spell(id))).toBe(false);
  });

  it('the Ribbon resists every element; the Flame gear ice and the Ice gear fire', () => {
    const r = wearer('white_mage', 'ribbon');
    for (const e of ['fire', 'ice', 'lightning', 'earth', 'holy', 'dark', 'water', 'wind']) expect(r.hasTempResist(e), e).toBe(true);
    expect(wearer('warrior', 'flame_armor').hasTempResist('ice')).toBe(true);
    expect(wearer('warrior', 'flame_shield').hasTempResist('fire')).toBe(false);
    expect(wearer('warrior', 'ice_armor').hasTempResist('fire')).toBe(true);
    expect(wearer('warrior', 'ice_shield').hasTempResist('ice')).toBe(false);
  });

  it.each([
    ['white_mage', 'heal_staff', 'HEAL'], ['knight', 'heal_helmet', 'HEAL'], ['black_mage', 'mage_staff', 'FIR2'],
    ['warrior', 'light_axe', 'HRM2'], ['knight', 'bane_sword', 'BANE'],
  ])('a %s using the worn %s casts %s', (cls, item, name) => {
    const c = wearer(cls, item);
    expect(useWorn(c, item)).toContain(`uses the ${ItemRegistry.getItem(item)!.name}: ${name}!`);
  });

  it('only the Ninja wields the Katana; the monks take no ProCape (the original\'s lists)', () => {
    expect(wearer('ninja').canEquip(ItemRegistry.getItem('katana')!)).toBe(true);
    expect(wearer('knight').canEquip(ItemRegistry.getItem('katana')!)).toBe(false);
    expect(wearer('master').canEquip(ItemRegistry.getItem('procape')!)).toBe(false);
    expect(wearer('white_wizard').canEquip(ItemRegistry.getItem('procape')!)).toBe(true);
  });
});
