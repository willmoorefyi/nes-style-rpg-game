/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md 8): the Remix world's data rules: every id exists, only consumable chests
 * change, the uniques sit once each in their named dungeon and are sold and dropped nowhere, every Remix item can be
 * had, the shops keep the classic stock first, the drops name sold weapons and no boss, and treasure.yaml is the
 * generator's output.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { EnemyData, ItemData, MapData, ShopData } from '../../src/types/index.js';
import type { RemixAccess, RemixDrops, RemixTreasure } from '../../src/types/remix.js';
import { classesOf, remixItem } from '../../src/data/remix/RemixWorld.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const R = 'assets/data/remix';
type Rec = ItemData & { stage: number };
const classic = read<ItemData[]>('assets/data/items.yaml');
const remix = read<Rec[]>(`${R}/items.yaml`);
const access = read<RemixAccess>(`${R}/access.yaml`);
const shops = read<ShopData[]>(`${R}/shops.yaml`);
const classicShops = read<ShopData[]>('assets/data/shops.yaml');
const treasure = read<{ chests: RemixTreasure }>(`${R}/treasure.yaml`).chests;
const drops = read<RemixDrops>(`${R}/drops.yaml`);
const rules = read<{ groups: Array<{ id: string; stage: number; maps: string[] }>; unique: Record<string, string> }>(`${R}/treasure-rules.yaml`);
const enemies = read<EnemyData[]>('assets/data/enemies.yaml');
const classes = read<Array<{ id: string; upgradeFrom?: string }>>('assets/data/classes.yaml');

const classicById = new Map(classic.map((i) => [i.id, i]));
const remixById = new Map(remix.map((i) => [i.id, i]));
const unique = new Set(Object.keys(rules.unique));
const groupOfMap = new Map(rules.groups.flatMap((g) => g.maps.map((m) => [m, g] as const)));
const chests = new Map<string, { map: string; item?: string; gold?: number; guard: boolean; showIf: boolean }>();
for (const g of rules.groups) {
  for (const m of g.maps) {
    for (const n of read<MapData>(`assets/maps/ai/${m}.yaml`).npcs ?? []) {
      if (n.chestFlag) chests.set(n.chestFlag, { map: m, item: n.chestItem, gold: n.chestGold, guard: !!n.guard, showIf: !!n.showIf });
    }
  }
}
const sold = new Set(shops.flatMap((s) => s.inventory));
const stageOfShop = (id: string): number[] => ({ cornelia: [1], pravoka: [2], elfheim: [3], dwarf: [4], melmond: [4], crescent: [5], onrac: [6, 7], gaia: [6, 7] })[id.split('_')[0]] ?? [];

describe('pass RP: the Remix items and who may equip them', () => {
  it('133 records, each a real item with a price and its users from access.yaml (invariant)', () => {
    expect(remix).toHaveLength(133);
    const ids = new Set(classes.map((c) => c.id));
    for (const rec of remix) {
      const item = remixItem(rec as unknown as Record<string, unknown>, access);
      expect(item.price, rec.id).toBeGreaterThan(0);
      expect(item.ownClass).toBe(true);
      expect(item.usableBy.length, rec.id).toBeGreaterThan(0);
      for (const c of item.usableBy) expect(ids.has(c), `${rec.id}: ${c}`).toBe(true);
      if (item.type === 'weapon') expect(typeof item.hit === 'number' && typeof item.crit === 'number', rec.id).toBe(true);
      expect(classicById.has(rec.id), `${rec.id} is also a classic id`).toBe(false);
    }
  });

  it('access.yaml: 32 lines of a base class and its promotion; spot rows of the plan tables', () => {
    expect(Object.keys(access.lines)).toHaveLength(32);
    for (const [line, [base, promoted]] of Object.entries(access.lines)) {
      expect(base).toBe(line);
      expect(classes.find((c) => c.id === promoted)?.upgradeFrom, promoted).toBe(base);
    }
    const users = (family: string) => new Set(classesOf(access.families[family], access));
    expect(users('spear')).toEqual(new Set(['shieldmaiden', 'valkyrie', 'diver', 'abyssal_knight', 'legionnaire', 'centurion',
      'landsknecht', 'dragoon', 'barbarian', 'berserker']));
    expect(users('kusarigama')).toEqual(new Set(['ninja', 'barbarian', 'berserker']));   // promoted only, and D-RG10
    expect(users('musket')).toEqual(new Set(['arquebusier', 'rifleman', 'barbarian', 'berserker']));
    expect(users('orb').has('black_wizard') && !users('orb').has('black_mage')).toBe(true);
    expect(new Set(classesOf(access.armour.instrument, access))).toEqual(new Set(['bard', 'virtuoso']));
    expect(classesOf(access.armour.ring, access)).toHaveLength(64);
    for (const f of Object.keys(access.families)) expect(users(f).has('jester') || users(f).has('harlequin'), f).toBe(false);
  });
});

describe('pass RP: the Remix treasure', () => {
  it('only consumable chests change: no gold, gear, key, guarded or showIf chest (invariant)', () => {
    expect(Object.keys(treasure).length).toBeGreaterThan(90);
    for (const [flag, row] of Object.entries(treasure)) {
      const c = chests.get(flag);
      expect(c, flag).toBeDefined();
      expect(classicById.get(c!.item ?? '')?.type, flag).toBe('consumable');
      expect(c!.guard || c!.showIf, flag).toBe(false);
      expect(remixById.has(row.item), `${flag}: ${row.item}`).toBe(true);
    }
    expect(treasure.CHEST_ELF_T_TNT).toBeUndefined();
    expect(treasure.CHEST_WND_D2_ADAMANT).toBeUndefined();
  });

  it('the 30 uniques: one chest each, in the named dungeon, sold and dropped nowhere (invariant)', () => {
    expect(unique.size).toBe(30);
    for (const [item, group] of Object.entries(rules.unique)) {
      const at = Object.entries(treasure).filter(([, row]) => row.item === item);
      expect(at, item).toHaveLength(1);
      expect(groupOfMap.get(chests.get(at[0][0])!.map)?.id, item).toBe(group);
      expect(sold.has(item), `${item} is sold`).toBe(false);
      expect(Object.values(drops.drops).includes(item), `${item} drops`).toBe(false);
    }
    const expected = remix.filter((i) => i.stage === 8 || (i.type === 'weapon' && ['kusarigama', 'scythe', 'pistol', 'orb'].includes(i.family ?? '')));
    expect(new Set(expected.map((i) => i.id))).toEqual(unique);
  });

  it('no item lies twice; a dungeon gives up at most half the consumable chests its uniques left; an item lies in its stage', () => {
    const items = Object.values(treasure).map((r) => r.item);
    expect(new Set(items).size).toBe(items.length);
    for (const g of rules.groups) {
      const cands = [...chests.entries()].filter(([, c]) => g.maps.includes(c.map) && !c.guard && !c.showIf
        && classicById.get(c.item ?? '')?.type === 'consumable');
      const changed = cands.filter(([flag]) => treasure[flag]);
      const uniques = changed.filter(([flag]) => unique.has(treasure[flag].item)).length;
      expect(changed.length - uniques, g.id).toBeLessThanOrEqual(Math.floor((cands.length - uniques) / 2));
      for (const [flag] of changed) expect(remixById.get(treasure[flag].item)!.stage, flag).toBe(g.stage);
    }
  });

  it('treasure.yaml is the generator\'s output (remix_treasure.py --check)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/tools/remix_treasure.py', '--check'], { encoding: 'utf-8' });
    expect(out).toContain('remix_treasure: OK');
  });
});

describe('pass RP: the Remix shops', () => {
  it('every Remix item can be had: sold, in a chest, or both (invariant)', () => {
    const found = new Set(Object.values(treasure).map((r) => r.item));
    for (const i of remix) expect(sold.has(i.id) || found.has(i.id), i.id).toBe(true);
    expect(remix.filter((i) => !unique.has(i.id)).every((i) => sold.has(i.id))).toBe(true);   // the 103 others are all sold
  });

  it('a record replaces a classic weapon, armour or item shop, keeps its classic stock first and sells nothing early', () => {
    for (const s of shops) {
      const was = classicShops.find((c) => c.id === s.id);
      expect(was, s.id).toBeDefined();
      expect(['weapon', 'armor', 'item']).toContain(was!.type);
      expect(s.closed).toBeUndefined();
      expect(s.inventory.slice(0, was!.inventory.length), s.id).toEqual(was!.inventory);
      expect(new Set(s.inventory).size, s.id).toBe(s.inventory.length);
      for (const id of s.inventory) {
        const r = remixById.get(id);
        expect(r ?? classicById.get(id), `${s.id}: ${id}`).toBeDefined();
        if (r) expect(r.stage, `${s.id} sells ${id} early`).toBeLessThanOrEqual(Math.max(...stageOfShop(s.id)));
      }
    }
    expect(shops.find((s) => s.id === 'cornelia_weapon')!.inventory).toHaveLength(16);
    for (const id of ['dwarf_item', 'melmond_item', 'onrac_weapon', 'onrac_armor']) {   // the four Classic leaves closed
      expect(classicShops.find((c) => c.id === id)!.closed, id).toBe(true);
      expect(shops.find((s) => s.id === id)?.greeting?.length, id).toBeGreaterThan(0);
    }
  });
});

describe('pass RP: the Remix drops', () => {
  it('52 rows: every sold Remix weapon once, carried by a monster that is met and is no boss (invariant)', () => {
    const soldWeapons = remix.filter((i) => i.type === 'weapon' && !unique.has(i.id)).map((i) => i.id);
    expect(soldWeapons).toHaveLength(52);
    expect(Object.values(drops.drops).sort()).toEqual([...soldWeapons].sort());
    expect(drops.chance).toBe(32);
    const quest = readFileSync('assets/data/quest.yaml', 'utf-8');
    for (const id of Object.keys(drops.drops)) {
      const e = enemies.find((x) => x.id === id) as (EnemyData & { baseEnemy?: string }) | undefined;
      expect(e, id).toBeDefined();
      expect(!!e!.bossPhases || !!e!.formOf || !!e!.baseEnemy, `${id} is a boss record`).toBe(false);
      expect(new RegExp(`boss: \\[[^\\]]*\\b${id}\\b`).test(quest), `${id} is a stage boss`).toBe(false);
    }
  });
});
