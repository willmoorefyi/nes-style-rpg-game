/**
 * Pass RP, RP2 (docs/REMIX_PLACEMENT_PLAN.md 8, docs/REMIX_PLACEMENT_REVIEW.md): the Remix world's data rules: every
 * id exists; a chest changes only if it held a consumable (a unique may take a gold chest), and a consumable no shop
 * sells is lost only under an authored placement; the uniques sit once each in their named chest and are sold and
 * dropped nowhere; every item that is not pending can be had; the shops keep the classic stock first; a monster drops
 * a piece of its own stage or the one below and is no boss; treasure.yaml is the generator's output.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { EnemyData, ItemData, MapData, ShopData } from '../../src/types/index.js';
import type { RemixAccess, RemixDrops, RemixTreasureFile } from '../../src/types/remix.js';
import { classesOf, remixItem } from '../../src/data/remix/RemixWorld.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const R = 'assets/data/remix';
type Rec = ItemData & { stage: number; pending?: string };
const classic = read<ItemData[]>('assets/data/items.yaml');
const remix = read<Rec[]>(`${R}/items.yaml`);
const access = read<RemixAccess>(`${R}/access.yaml`);
const shops = read<ShopData[]>(`${R}/shops.yaml`);
const classicShops = read<ShopData[]>('assets/data/shops.yaml');
const treasureFile = read<RemixTreasureFile>(`${R}/treasure.yaml`);
const treasure = treasureFile.chests;
const drops = read<RemixDrops>(`${R}/drops.yaml`);
const rules = read<{ groups: Array<{ id: string; stage: number; maps: string[] }>; unique: Record<string, Placed>; fixed: Record<string, Placed> }>(`${R}/treasure-rules.yaml`);
interface Placed { group: string; chest: string }
const enemies = read<EnemyData[]>('assets/data/enemies.yaml');
const classes = read<Array<{ id: string; upgradeFrom?: string }>>('assets/data/classes.yaml');

const classicById = new Map(classic.map((i) => [i.id, i]));
const remixById = new Map(remix.map((i) => [i.id, i]));
const unique = new Set(Object.keys(rules.unique));
const groupOfMap = new Map(rules.groups.flatMap((g) => g.maps.map((m) => [m, g] as const)));
const chests = new Map<string, { map: string; item?: string; gold?: number; guard: boolean; showIf: boolean; said: string }>();
for (const g of rules.groups) {
  for (const m of g.maps) {
    const npcs = read<MapData>(`assets/maps/ai/${m}.yaml`).npcs ?? [];
    const said = JSON.stringify(npcs.filter((n) => !n.chestFlag)).toLowerCase();
    for (const n of npcs) {
      if (n.chestFlag) chests.set(n.chestFlag, { map: m, item: n.chestItem, gold: n.chestGold, guard: !!n.guard, showIf: !!n.showIf, said });
    }
  }
}
const sold = new Set(shops.flatMap((s) => s.inventory));
const classicSold = new Set(classicShops.flatMap((s) => s.inventory));
const pending = new Set(remix.filter((i) => i.pending).map((i) => i.id));
const authored = new Map([...Object.entries(rules.unique), ...Object.entries(rules.fixed)]);
const stageOfShop = (id: string): number[] => ({ cornelia: [1], pravoka: [2], elfheim: [3], dwarf: [3], melmond: [4], crescent: [5], onrac: [6, 7], gaia: [6, 7] })[id.split('_')[0]] ?? [];

describe('pass RP: the Remix items and who may equip them', () => {
  it('149 records, each a real item with a price, a help line and its users from access.yaml; a weapon has its own hit and crit (invariant)', () => {
    expect(remix).toHaveLength(149);
    const ids = new Set(classes.map((c) => c.id));
    for (const rec of remix) {
      const item = remixItem(rec as unknown as Record<string, unknown>, access);
      expect(item.price, rec.id).toBeGreaterThan(0);
      expect(item.ownClass).toBe(true);
      expect(item.usableBy.length, rec.id).toBeGreaterThan(0);
      for (const c of item.usableBy) expect(ids.has(c), `${rec.id}: ${c}`).toBe(true);
      if (item.type === 'weapon') expect(typeof rec.hit === 'number' && typeof rec.crit === 'number', rec.id).toBe(true);
      expect(item.description, rec.id).toMatch(rec.stats?.defense === undefined && rec.type === 'armor' ? /^[A-Z][a-z]+\. \S/ : /^[A-Z].*(ATK|DEF) \d+/);
      expect(classicById.has(rec.id), `${rec.id} is also a classic id`).toBe(false);
    }
    expect(pending.size).toBe(6);   // RP2 F6, RE1: the instruments and kits wait for their abilities (the tomes are wired: `potency`)
    for (const i of remix) expect(!!i.pending, i.id).toBe(i.type === 'armor' && i.stats?.defense === undefined && !i.bonus && !i.ammoFor && !i.potency);
    const crit = (id: string) => remixById.get(id)!.crit!;   // RP2 F3: a "High crit" piece out-crits its family's step below
    expect(crit('killer_bow')).toBeGreaterThan(crit('mythril_bow'));
    expect(crit('moonring')).toBeGreaterThan(crit('mythril_chakram'));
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
    expect(classesOf(access.armour.gloves, access)).toHaveLength(62);   // D-RG19: not the barbarian line
    for (const l of access.armour.plate.lines!) expect(access.armour.mail.lines, l).toContain(l);   // RG 6.3a: plate wears mail
    for (const i of classic.filter((c) => c.type === 'armor')) expect(access.classic[i.id], i.id).toBeDefined();
    for (const i of classic.filter((c) => c.type === 'weapon')) expect(access.families[i.family ?? ''], i.id).toBeDefined();
    for (const f of Object.keys(access.families)) expect(users(f).has('jester') || users(f).has('harlequin'), f).toBe(false);
  });
});

describe('pass RP: the Remix treasure', () => {
  const kind = (flag: string): 'gold' | 'sold' | 'rare' | 'other' => {
    const c = chests.get(flag)!;
    if (c.gold !== undefined) return 'gold';
    if (classicById.get(c.item ?? '')?.type !== 'consumable') return 'other';
    return classicSold.has(c.item!) ? 'sold' : 'rare';
  };

  it('a changed chest held a consumable, or gold under a unique: no gear, key, guarded or showIf chest (invariant)', () => {
    expect(Object.keys(treasure).length).toBeGreaterThan(60);
    for (const [flag, row] of Object.entries(treasure)) {
      const c = chests.get(flag);
      expect(c, flag).toBeDefined();
      expect(c!.guard || c!.showIf, flag).toBe(false);
      expect(remixById.has(row.item) && !pending.has(row.item), `${flag}: ${row.item}`).toBe(true);
      if (kind(flag) === 'gold') expect(rules.unique[row.item]?.chest, `${flag}: a gold chest`).toBe(flag);
      else expect(['sold', 'rare'], flag).toContain(kind(flag));
    }
    expect(treasure.CHEST_ELF_T_TNT).toBeUndefined();
    expect(treasure.CHEST_WND_D2_ADAMANT).toBeUndefined();
  });

  it('RP2 F4: a chest of a consumable no shop sells changes only under an authored placement: 11 of them (6 Ether, 2 Hi-Potion, 3 Phoenix Down; pass RW took an Ether of the Sky Castle for the Philosophers Flask; since bead tf-n45 the Leviathan Spine lies in a gold chest of the Tusk Barrens)', () => {
    const rare = Object.entries(treasure).filter(([flag]) => kind(flag) === 'rare');
    for (const [flag, row] of rare) expect(authored.get(row.item)?.chest, flag).toBe(flag);
    const lost = (id: string) => rare.filter(([flag]) => chests.get(flag)!.item === id).length;
    expect([lost('ether'), lost('hi_potion'), lost('phoenix_down')]).toEqual([6, 2, 3]);
    // a poison dungeon keeps an antidote chest, and no villager's promise is broken
    expect(rules.groups.find((g) => g.id === 'marsh-cave')!.maps.some((m) =>
      [...chests.entries()].some(([flag, c]) => c.map === m && c.item === 'antidote' && !treasure[flag]))).toBe(true);
    for (const flag of Object.keys(treasure)) {
      const c = chests.get(flag)!;
      const name = classicById.get(c.item ?? '')?.name.toLowerCase();
      if (name) expect(new RegExp(`\\b${name}\\b`).test(c.said), `${flag}: its map's people speak of the ${name}`).toBe(false);
    }
  });

  it('the 30 uniques and the 8 fixed pieces: each in its named chest of its group; a unique is sold and dropped nowhere (invariant)', () => {
    expect(unique.size).toBe(30);
    expect(treasureFile.unique).toEqual(Object.keys(rules.unique));
    for (const [item, row] of authored) {
      const at = Object.entries(treasure).filter(([, r]) => r.item === item);
      expect(at.map(([flag]) => flag), item).toEqual([row.chest]);
      expect(groupOfMap.get(chests.get(row.chest)!.map)?.id, item).toBe(row.group);
      if (!unique.has(item)) continue;
      expect(sold.has(item), `${item} is sold`).toBe(false);
      expect(Object.values(drops.drops).includes(item), `${item} drops`).toBe(false);
    }
    expect(new Set(remix.filter((i) => i.stage === 8).map((i) => i.id))).toEqual(unique);
    const special = remix.filter((i) => i.stage < 8 && ['kusarigama', 'scythe', 'pistol', 'orb'].includes(i.family ?? ''));
    expect(new Set(special.map((i) => i.id))).toEqual(new Set(Object.keys(rules.fixed)));   // RP2 F5: sold late, with a chest
    for (const i of special) expect(sold.has(i.id), i.id).toBe(true);
  });

  it('RP2 F4: a unique lies on the deeper half of its dungeon wherever that half has a consumable or gold chest', () => {
    for (const [item, row] of Object.entries(rules.unique)) {
      const maps = rules.groups.find((g) => g.id === row.group)!.maps;
      const deep = maps.slice(Math.floor(maps.length / 2));
      const usable = [...chests.entries()].some(([flag, c]) => deep.includes(c.map) && !c.guard && !c.showIf && kind(flag) !== 'other');
      if (item === 'drakescale_jerkin') continue;   // RP3: the sixth armour top; no deep chest of a G8 site was left
      if (item === 'leviathan_spine') continue;     // bead tf-n45 (ruling of 2026-12-25): the Tusk Barrens' lake island; no G8 side dungeon has a free deep chest
      if (usable) expect(deep, `${item} at ${chests.get(row.chest)!.map}`).toContain(chests.get(row.chest)!.map);
    }
  });

  it('no item lies twice; beyond the authored chests a dungeon gives up at most half its shop-sold consumable chests (one at least); an item lies in its stage', () => {
    const items = Object.values(treasure).map((r) => r.item);
    expect(new Set(items).size).toBe(items.length);
    for (const g of rules.groups) {
      const cands = [...chests.entries()].filter(([flag, c]) => g.maps.includes(c.map) && !c.guard && !c.showIf && kind(flag) === 'sold');
      const dealt = cands.filter(([flag]) => treasure[flag] && !authored.has(treasure[flag].item));
      const free = cands.filter(([flag]) => !treasure[flag] || !authored.has(treasure[flag].item)).length;
      expect(dealt.length, g.id).toBeLessThanOrEqual(Math.max(Math.floor(free / 2), Math.min(free, 1)));
      for (const [flag, c] of chests) {
        if (g.maps.includes(c.map) && treasure[flag]) expect(remixById.get(treasure[flag].item)!.stage, flag).toBe(g.stage);
      }
    }
  });

  it('treasure.yaml is the generator\'s output (remix_treasure.py --check)', () => {
    const out = execFileSync('python3', ['-I', 'assets-src/tools/remix_treasure.py', '--check'], { encoding: 'utf-8' });
    expect(out).toContain('remix_treasure: OK');
  });
});

describe('pass RP: the Remix shops', () => {
  it('every Remix item that is not pending can be had: sold, in a chest, or both; a pending one is nowhere (invariant)', () => {
    const found = new Set(Object.values(treasure).map((r) => r.item));
    for (const i of remix) {
      const had = sold.has(i.id) || found.has(i.id) || Object.values(drops.drops).includes(i.id);
      expect(had, i.id).toBe(!pending.has(i.id));
    }
    expect(remix.filter((i) => !unique.has(i.id) && !pending.has(i.id)).every((i) => sold.has(i.id))).toBe(true);
  });

  it('a record replaces a classic weapon, armour or item shop, keeps its classic stock in order and sells nothing early', () => {
    for (const s of shops) {
      const was = classicShops.find((c) => c.id === s.id);
      expect(was, s.id).toBeDefined();
      expect(['weapon', 'armor', 'item']).toContain(was!.type);
      expect(s.closed).toBeUndefined();
      expect(s.inventory.filter((id) => was!.inventory.includes(id)), s.id).toEqual(was!.inventory);
      expect(new Set(s.inventory).size, s.id).toBe(s.inventory.length);
      for (const id of s.inventory) {
        const r = remixById.get(id);
        expect(r ?? classicById.get(id), `${s.id}: ${id}`).toBeDefined();
        if (r) expect(r.stage, `${s.id} sells ${id} early`).toBeLessThanOrEqual(Math.max(...stageOfShop(s.id)));
      }
    }
    expect(shops.find((s) => s.id === 'cornelia_weapon')!.inventory).toHaveLength(16);
    expect(shops.find((s) => s.id === 'cornelia_armor')!.inventory).toContain('robe');   // RG 6.3a
    for (const id of ['dwarf_item', 'melmond_item', 'onrac_weapon', 'onrac_armor']) {   // the four Classic leaves closed
      expect(classicShops.find((c) => c.id === id)!.closed, id).toBe(true);
      expect(shops.find((s) => s.id === id)?.greeting?.length, id).toBeGreaterThan(0);
    }
  });
});

describe('pass RP: the Remix drops', () => {
  const quest = readFileSync('assets/data/quest.yaml', 'utf-8');
  const world = read<MapData & { encounterZones: Array<{ id: string; encounters: MapData['encounters'] }> }>('assets/maps/ai/overworld.yaml');
  const ZONE: Record<string, number> = { east_pocket: 1, temple_approach: 1, a1_mainland: 1, a1_aldi: 2, a1_north_sea: 2, elf: 3, ert: 4, fir: 5, ord: 6, wat: 7, wnd: 7 };
  const stage = new Map<string, number>();
  const see = (encounters: MapData['encounters'] | undefined, s: number) => {
    for (const e of encounters ?? []) for (const g of e.groups ?? []) stage.set(g.id, Math.min(stage.get(g.id) ?? 9, s));
  };
  for (const g of rules.groups) for (const m of g.maps) see(read<MapData>(`assets/maps/ai/${m}.yaml`).encounters, g.stage);
  see(world.encounters, 1);
  for (const z of world.encounterZones) see(z.encounters, ZONE[z.id] ?? ZONE[z.id.split('_')[0]]);

  it('RP2 F7: a monster that is met and is no boss drops a sold piece of its own stage or the one below; G8 monsters carry G7 weapons (invariant)', () => {
    expect(drops.chance).toBe(40);
    for (const [id, item] of Object.entries(drops.drops)) {
      const e = enemies.find((x) => x.id === id) as (EnemyData & { baseEnemy?: string }) | undefined;
      expect(e, id).toBeDefined();
      expect(!!e!.bossPhases || !!e!.formOf || !!e!.baseEnemy, `${id} is a boss record`).toBe(false);
      expect(new RegExp(`boss: \\[[^\\]]*\\b${id}\\b`).test(quest), `${id} is a stage boss`).toBe(false);
      const rec = remixById.get(item)!;
      expect(sold.has(item) && !unique.has(item) && !pending.has(item), `${id}: ${item}`).toBe(true);
      const gap = stage.get(id)! - rec.stage;
      expect(gap === 0 || gap === 1, `${id} (G${stage.get(id)}) drops ${item} (G${rec.stage})`).toBe(true);
    }
  });

  it('every sold piece has a dropper but four G1 pieces, the Ogrekiller, the Witchfire Bolts, the Primer and the Lufenian Codex (more pieces than monsters at G1 and at G7, and no G2 or G3 monster is free for the Primer; the white dragon carries the Grimoire, 2026-12-24; bead tf-n45 gave the four sold harpoons and flasks theirs; logged)', () => {
    const dropped = new Set(Object.values(drops.drops));
    const none = remix.filter((i) => sold.has(i.id) && !dropped.has(i.id)).map((i) => i.id);
    expect(none.sort()).toEqual(['lufenian_codex', 'motley', 'ogrekiller', 'oilskin_coat', 'paper_fan', 'primer', 'training_gi', 'witchfire_bolts']);
    expect(Object.values(drops.drops).some((i) => remixById.get(i)!.type === 'armor')).toBe(true);
  });
});
