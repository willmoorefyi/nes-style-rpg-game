/**
 * Pass CG-2 (docs/CLASSIC_GAPS_PLAN.md 5, D-CG5, D-CG6): the 16 gear items of the original the game lacked, in 22 chests on the
 * floors where the NES keeps them (the randomizer's vanilla chest table, docs/orig-facts/facts.md 10). Nine are new chests in carved nooks, 13
 * are swaps of a consumable (a new id, so a new flag). The Ice Armor's chest is guarded (the original's Frost Dragons), and the
 * Temple of Fiends' Were and Rune Swords sit behind a Mystic Key door, as on the NES.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { MapData } from '../../src/types/index.js';
import { foundText } from '../../src/systems/pickupText.js';
import { loadRealRegistries } from '../helpers/realData.js';

/** [row, map, x, y, item, chest NPC id, chest flag, guard]. */
const CHESTS: ReadonlyArray<[string, string, number, number, string, string, string, string[] | undefined]> = [
  ['C1', 'temple-of-fiends', 13, 9, 'were_sword', 'chest_were_sword', 'CHEST_TOF_WERE_SWORD', undefined],
  ['C2', 'temple-of-fiends', 16, 9, 'rune_sword', 'chest_rune_sword', 'CHEST_TOF_RUNE_SWORD', undefined],
  ['C3', 'dwarf-hall', 40, 14, 'dragon_sword', 'chest_ert_o_hall_dragon_sword', 'CHEST_ERT_O_HALL_DRAGON_SWORD', undefined],
  ['C4', 'gurgu-b2', 52, 3, 'giant_sword', 'chest_gallery_giant_sword', 'CHEST_FIR_D1_GALLERY_GIANT_SWORD', undefined],
  ['C5', 'gurgu-b4', 31, 3, 'flame_shield', 'chest_maze_flame_shield', 'CHEST_FIR_D1_MAZE_FLAME_SHIELD', undefined],
  ['C6', 'gurgu-b5', 1, 13, 'flame_armor', 'chest_court_flame_armor', 'CHEST_FIR_D1_COURT_FLAME_ARMOR', undefined],
  ['C7', 'ice-cavern-b3', 36, 38, 'ice_shield', 'chest_fir_d2_b1_pocket_east_shield', 'CHEST_FIR_D2_B1_POCKET_EAST_SHIELD', undefined],
  ['C8', 'ice-cavern-b3', 10, 41, 'ice_armor', 'chest_fir_d2_b3_landing_armor', 'CHEST_FIR_D2_B3_LANDING_ARMOR', ['white_dragon']],
  ['C9', 'citadel-3f', 22, 19, 'heal_staff', 'chest_niche_east_staff', 'CHEST_ORD_O_NICHE_EAST_STAFF', undefined],
  ['C10', 'waterfall-cave', 41, 21, 'ribbon', 'chest_wat_o_falls_drip_ribbon', 'CHEST_WAT_O_FALLS_DRIP_RIBBON', undefined],
  ['C11', 'sea-shrine-b4', 14, 28, 'ribbon', 'chest_wat_d_b4_nook_ribbon', 'CHEST_WAT_D_B4_NOOK_RIBBON', undefined],
  ['C12', 'sea-shrine-b4', 20, 46, 'light_axe', 'chest_wat_d_b4_carrel_axe', 'CHEST_WAT_D_B4_CARREL_AXE', undefined],
  ['C13', 'sea-shrine-b2', 42, 10, 'light_axe', 'chest_wat_d_b2_infirmary_axe', 'CHEST_WAT_D_B2_INFIRMARY_AXE', undefined],
  ['C14', 'sea-shrine-b2', 12, 38, 'mage_staff', 'chest_wat_d_b2_ossuary_staff', 'CHEST_WAT_D_B2_OSSUARY_STAFF', undefined],
  ['C15', 'mirage-1f', 40, 12, 'heal_helmet', 'chest_store_north_helmet', 'CHEST_WND_D1_STORE_NORTH_HELMET', undefined],
  ['C16', 'sky-castle-1f', 16, 37, 'heal_helmet', 'chest_chandlery_helmet', 'CHEST_WND_D2_CHANDLERY_HELMET', undefined],
  ['C17', 'sky-castle-1f', 23, 37, 'bane_sword', 'chest_loft_sword', 'CHEST_WND_D2_LOFT_SWORD', undefined],
  ['C18', 'sky-castle-2f', 10, 18, 'ribbon', 'chest_bridge_ribbon', 'CHEST_WND_D2_BRIDGE_RIBBON', undefined],
  ['C19', 'sky-castle-3f', 12, 24, 'katana', 'chest_copy_room_katana', 'CHEST_WND_D2_COPY_ROOM_KATANA', undefined],
  ['C20', 'sky-castle-3f', 25, 24, 'procape', 'chest_instrument_cape', 'CHEST_WND_D2_INSTRUMENT_CAPE', undefined],
  ['C21', 'past-temple-2', 41, 26, 'katana', 'chest_cross_east_katana', 'CHEST_PST_CROSS_EAST_KATANA', undefined],
  ['C22', 'past-temple-2', 3, 28, 'procape', 'chest_cross_west_cape', 'CHEST_PST_CROSS_WEST_CAPE', undefined],
];
const load = (id: string): MapData => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;

describe('CG-2: the original\'s gear chests C1-C22', () => {
  beforeAll(loadRealRegistries);

  it.each(CHESTS)('%s %s (%i, %i) holds %s', (_row, map, x, y, itemId, id, flag, guard) => {
    const chest = load(map).npcs.find((n) => n.x === x && n.y === y && n.chestItem);
    expect(chest).toMatchObject({ id, chestItem: itemId, chestFlag: flag });
    expect(chest!.guard).toEqual(guard);
    expect(chest!.dialog).toEqual([foundText(itemId)]);
  });

  it('each chest flag is unique on its map', () => {
    for (const [, map, , , , , flag] of CHESTS) {
      expect(load(map).npcs.filter((n) => n.chestFlag === flag)).toHaveLength(1);
    }
  });

  it('the swapped chests are gone (their old ids and flags)', () => {
    const OLD: Array<[string, string]> = [['ice-cavern-b1', 'chest_fir_d2_b1_pocket_east'],
      ['ice-cavern-b3', 'chest_fir_d2_b3_landing'], ['citadel-3f', 'chest_niche_east'],
      ['sea-shrine-b2', 'chest_wat_d_b2_infirmary'], ['sea-shrine-b2', 'chest_wat_d_b2_ossuary'],
      ['mirage-1f', 'chest_store_north'], ['sky-castle-1f', 'chest_chandlery_a'], ['sky-castle-1f', 'chest_loft_a'],
      ['sky-castle-2f', 'chest_bridge_west'], ['sky-castle-3f', 'chest_copy_room'],
      ['sky-castle-3f', 'chest_instrument_a'], ['past-temple-2', 'chest_cross_east_vestibule'],
      ['past-temple-2', 'chest_cross_west']];
    for (const [map, id] of OLD) expect(load(map).npcs.some((n) => n.id === id), `${map}: ${id}`).toBe(false);
  });

  it("the Temple of Fiends' treasury is behind a Mystic Key door (NES)", () => {
    const gate = (load('temple-of-fiends').keyItemGates ?? []).find((g) => g.x === 14 && g.y === 12);
    expect(gate).toMatchObject({ requiredItem: 'mystic_key' });
  });
});
