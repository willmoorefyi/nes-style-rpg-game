/** Pass ID (the item detail view, 2026-12-18): the item card's text model, on the game's real items and labels. */
import { beforeAll, describe, expect, it } from 'vitest';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { WALL_RESISTS } from '../../src/battle/spellEffectsLate.js';
import {
  detailText, gameLookups, itemDetailLines, MENU_CARD_CHARS, SHOP_CARD_CHARS,
} from '../../src/ui/itemDetail/itemDetailLines.js';
import { loadRealRegistries, realItemLabels } from '../helpers/realData.js';

beforeAll(loadRealRegistries);

const card = (id: string, chars = SHOP_CARD_CHARS): string[] => detailText(itemDetailLines(ItemRegistry.getItem(id)!, gameLookups(), chars));

describe('pass ID: the item card text', () => {
  it('a weapon with an element and a family bonus', () => {
    expect(card('flame_sword')).toEqual([
      'Flame Sword  Sword', 'ATK 26  HIT +20  CRIT 20', 'Fire: +4 ATK, +40 HIT vs foes weak to it',
      'Strong vs Undead: +4 ATK, +40 HIT', 'Classes: WAR RDM KNT NIN RDW',
    ]);
  });

  it('`all` reads "all foes"; a battle spell is named by the spell registry', () => {
    expect(card('excalibur')).toEqual(['Excalibur  Sword', 'ATK 45  HIT +35  CRIT 39', 'Strong vs all foes: +4 ATK, +40 HIT', 'Classes: KNT']);
    expect(card('mage_staff')).toEqual(['Mage Staff  Staff', 'ATK 12  HIT +10  CRIT 31', 'Use in battle: casts FIR2', 'Classes: BLM NIN BLW']);
  });

  it('a plain weapon has no effect line; all twelve classic classes read "all"', () => {
    expect(card('short_sword')).toEqual(['Short Sword  Sword', 'ATK 15  HIT +10  CRIT 6', 'Classes: WAR RDM KNT NIN RDW']);
    expect(card('masamune')).toEqual(['Masamune  Katana', 'ATK 56  HIT +50  CRIT 40', 'Classes: all']);
  });

  it('armour: the slot, DEF and EVADE (left out at weight 0), resists and its spell', () => {
    expect(card('ribbon')).toEqual(['Ribbon  Helmet', 'DEF 1  EVADE -1', 'Resists every element and ailment', 'Classes: all']);
    expect(card('chain_mail')).toEqual(['Chain Mail  Armor', 'DEF 15  EVADE -15', 'Classes: WAR RDM KNT NIN RDW']);
    expect(card('wooden_shield')).toEqual(['Wooden Shield  Shield', 'DEF 2', 'Classes: WAR KNT NIN']);
    expect(card('white_robe')).toEqual(['White Robe  Armor', 'DEF 24  EVADE -2', 'Use in battle: casts INV2', 'Resists Fire, Death', 'Classes: WHW']);
  });

  it('"every element and ailment" is exactly the WALL list', () => {
    expect([...ItemRegistry.getItem('ribbon')!.resist!].sort()).toEqual([...WALL_RESISTS].sort());
    const labels = realItemLabels();
    for (const r of WALL_RESISTS) expect(labels.elements[r] ?? labels.protections[r], r).toBeTruthy();
  });

  it('a consumable or key item: the title and kind only (its description stays on the help bar)', () => {
    expect(card('potion')).toEqual(['Potion  Item']);
    const key = ItemRegistry.getAllByType('key')[0];
    expect(card(key.id)).toEqual([`${key.name}  Item`]);
  });

  it('at the shop width only the Staff and the ProCape wrap their classes line; nothing wraps in the Item menu', () => {
    expect(card('staff')).toEqual(['Staff', 'ATK 6  HIT +0  CRIT 3', 'Classes: WAR MNK WHM BLM RDM KNT NIN MST WHW', 'BLW RDW']);
    const gear = [...ItemRegistry.getAllByType('weapon'), ...ItemRegistry.getAllByType('armor')];
    const wrapped = gear.filter((i) => itemDetailLines(i, gameLookups(), SHOP_CARD_CHARS).classes.length > 1).map((i) => i.id);
    expect(wrapped.sort()).toEqual(['procape', 'staff']);
    for (const i of gear) {
      const d = itemDetailLines(i, gameLookups(), MENU_CARD_CHARS);
      expect(d.classes.length, i.id).toBe(1);
      expect(d.effects.length, i.id).toBeLessThanOrEqual(2);
    }
  });

  it('every item: every label resolves (no raw id) and no line is wider than the card', () => {
    const all = (['weapon', 'armor', 'consumable', 'key'] as const).flatMap((t) => ItemRegistry.getAllByType(t));
    expect(all.length).toBe(114);
    const labels = realItemLabels();
    const known = new Set([...Object.values(labels.elements), ...Object.values(labels.families), ...Object.values(labels.protections)]);
    for (const item of all) {
      for (const [chars, name] of [[SHOP_CARD_CHARS, 'shop'], [MENU_CARD_CHARS, 'menu']] as const) {
        const d = itemDetailLines(item, gameLookups(), chars);
        for (const line of detailText(d)) expect(line.length, `${item.id} (${name}): ${line}`).toBeLessThanOrEqual(chars);
        const kind = d.title.slice(item.name.length + 2);
        // a weapon named after its kind shows the name once
        if (d.title !== item.name) expect(kind, item.id).toMatch(/^[A-Z][A-Za-z]*( [A-Z][a-z]+)?$/);
        for (const e of d.effects) expect(e, item.id).not.toMatch(/[a-z]_[a-z]|undefined/);
        const resists = d.effects.find((e) => e.startsWith('Resists ') && !e.includes('every'));
        for (const r of resists?.slice('Resists '.length).split(', ') ?? []) expect(known.has(r), `${item.id}: ${r}`).toBe(true);
        const strong = d.effects.find((e) => e.startsWith('Strong vs '))?.match(/^Strong vs (.+):/)?.[1];
        if (strong && strong !== 'all foes') expect(known.has(strong), `${item.id}: ${strong}`).toBe(true);
        const spell = d.effects.find((e) => e.startsWith('Use in battle'))?.split('casts ')[1];
        if (spell) expect(spell, item.id).toMatch(/^[A-Z0-9]+$/);
      }
    }
  });

  it('the bestiary names lightning "Bolt" and poison_stone "Poison/Stone", and so does the card', () => {
    const gear = ItemRegistry.getAllByType('armor');
    const bolt = gear.find((i) => i.resist?.includes('lightning') && i.resist.length < 12)!;
    expect(detailText(itemDetailLines(bolt, gameLookups(), SHOP_CARD_CHARS)).join(' ')).toContain('Bolt');
    const stone = gear.find((i) => i.resist?.includes('poison_stone') && i.resist.length < 12)!;
    expect(detailText(itemDetailLines(stone, gameLookups(), SHOP_CARD_CHARS)).join(' ')).toContain('Poison/Stone');
  });
});
