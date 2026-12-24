/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 5, D-CS4): the Classic treasure rule, re-derived from the data. A gear item's
 * tier is its shop tier (the first town whose open shop sells it); the bars (key items, items read as conditions,
 * stage and cutscene grants, items no shop sells) are derived; every site chest equals the seeded draw of
 * `layouts/sites/site_loot.py`, each site's chest count is its sites.yaml row, and every band's pool holds at least 3
 * items in each tier it draws (a thinner tier widens to the tier below).
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import type { MapNPC } from '../../src/types/index.js';
import { compiled, compiledIds, SITES } from '../helpers/sitesRepo.js';

type Item = { id: string; type: string; price?: number; name: string };
const ITEMS = new Map((parse(readFileSync('assets/data/items.yaml', 'utf-8')) as Item[]).map((i) => [i.id, i]));
const SHOPS = parse(readFileSync('assets/data/shops.yaml', 'utf-8')) as { id: string; closed?: boolean; inventory?: string[] }[];
const QUEST = parse(readFileSync('assets/data/quest.yaml', 'utf-8')) as { stages: { grants: { items: string[] }; requires: { items: string[] } }[] };
const CUTS = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as { steps?: { type: string; item?: string }[] }[];
const TOWN_BAND: Record<string, number> = { cornelia: 0, pravoka: 1, elfheim: 2, dwarf: 2, melmond: 3, crescent: 4, onrac: 5, gaia: 6, lufenia: 7 };

const shopTier = new Map<string, number>();
for (const s of [...SHOPS].sort((a, b) => (TOWN_BAND[a.id.slice(0, a.id.lastIndexOf('_'))] ?? 99) - (TOWN_BAND[b.id.slice(0, b.id.lastIndexOf('_'))] ?? 99))) {
  const town = s.id.slice(0, s.id.lastIndexOf('_'));
  if (s.closed || TOWN_BAND[town] === undefined) continue;
  for (const i of s.inventory ?? []) if (!shopTier.has(i)) shopTier.set(i, TOWN_BAND[town]);
}
const barred = new Set<string>([...ITEMS.values()].filter((i) => i.type === 'key').map((i) => i.id));
for (const s of QUEST.stages) [...s.grants.items, ...s.requires.items].forEach((i) => barred.add(i));
for (const c of CUTS) for (const st of c.steps ?? []) if (st.type === 'give_item' && st.item) barred.add(st.item);
for (const id of compiledIds()) {
  const m = compiled(id);
  for (const g of m.keyItemGates ?? []) if (g.requiredItem) barred.add(g.requiredItem);
  for (const n of m.npcs) if (n.requiredItem) barred.add(n.requiredItem);
}
const gearTier = (i: string): number | undefined => (['weapon', 'armor'].includes(ITEMS.get(i)?.type ?? '') && !barred.has(i) ? shopTier.get(i) : undefined);
function tierPool(t: number): string[] {
  const out: string[] = [];
  for (let k = t; k >= 0; k--) {
    out.push(...[...ITEMS.keys()].filter((i) => gearTier(i) === k).sort());
    if (out.length >= 3) break;
  }
  return out;
}
const consumables = (cap: number): string[] => [...ITEMS.values()].filter((i) => i.type === 'consumable' && shopTier.has(i.id)
  && !barred.has(i.id) && (i.price ?? 0) <= cap).map((i) => i.id).sort();

function draw(site: string, chest: string, band: string, last: boolean, boss: boolean): { item?: string; gold?: number } {
  const b = SITES.bands![band];
  const h = createHash('sha256').update(`CS|${site}|${chest}`).digest('hex');
  const r = [0, 8, 16, 24].map((i) => parseInt(h.slice(i, i + 8), 16));
  const kind = last || boss ? 'gear' : r[0] % 100 < 55 ? 'gold' : r[0] % 100 < 85 ? 'consumable' : 'gear';
  if (kind === 'gold') {
    const [lo, hi] = b.gold;
    const v = (lo + (r[3] % (hi - lo + 1))) / 5;
    const even = Math.abs(v % 1) === 0.5 ? (Math.floor(v) % 2 === 0 ? Math.floor(v) : Math.ceil(v)) : Math.round(v);  // Python's round
    return { gold: even * 5 };
  }
  if (kind === 'consumable') { const p = consumables(b.consumableCap); return { item: p[r[2] % p.length] }; }
  const tier = boss ? Math.min(b.gearCap + 1, 7) : b.gearCap - (r[1] % 2);
  const p = tierPool(Math.max(tier, 0));
  return { item: p[r[2] % p.length] };
}

describe('the treasure bands (plan 5)', () => {
  it('B1 draws tiers 0 and 1 (cap 1) and its boss chests tier 2, each with at least 3 items, and its consumables', () => {
    expect(tierPool(0).length).toBe(8);
    expect(tierPool(1)).toEqual(['gloves', 'hand_axe', 'iron_armor', 'scimitar', 'short_sword', 'wooden_shield']);
    expect(tierPool(2).length).toBe(9);
    expect(consumables(SITES.bands!.B1.consumableCap)).toEqual(['antidote', 'potion', 'tent']);
  });

  it('every band\'s drawn tiers hold at least 3 items; the thin tiers that widen to the one below are recorded', () => {
    const widened = new Set<number>();
    for (const [, b] of Object.entries(SITES.bands!)) {
      for (const t of [b.gearCap - 1, b.gearCap, Math.min(b.gearCap + 1, 7)]) {
        expect(tierPool(t).length, `tier ${t}`).toBeGreaterThanOrEqual(3);
        if ([...ITEMS.keys()].filter((i) => gearTier(i) === t).length < 3) widened.add(t);
      }
    }
    // Onrac's weapon and armour shops are closed (the original has none) and Lufenia sells no gear; Gaia's 3 are enough
    expect([...widened].sort()).toEqual([5, 7]);
  });

  it('the bars include the key items and the priceless rarities, and no pool holds one', () => {
    for (const i of ['crown', 'mystic_key', 'masamune', 'excalibur', 'ribbon', 'dragon_armor']) {
      expect(gearTier(i)).toBeUndefined();
    }
  });
});

describe('the site chests (plan 5, 6)', () => {
  for (const s of SITES.sites) {
    it(`${s.id}: ${s.chests} chests, each the seeded draw of its band, the boss chest tier cap + 1`, () => {
      const chests: { npc: MapNPC; band: string }[] = s.maps.flatMap((m) => compiled(m.id).npcs
        .filter((n) => n.chestFlag).map((npc) => ({ npc, band: m.band })));
      expect(chests.length).toBe(s.chests);
      const lastId = chests.filter((c) => !c.npc.id.endsWith('_boss')).length;
      chests.forEach(({ npc, band }, i) => {
        const cid = npc.id.slice(`${s.id}_chest_`.length);
        expect(npc.chestFlag).toBe(`CHEST_CS${s.id.slice(2)}_${cid.toUpperCase()}`);
        const isLast = i === chests.length - 2;
        const isBoss = i === chests.length - 1;
        const d = draw(s.id, cid, band, isLast, isBoss);
        if (d.gold !== undefined) {
          expect(npc.chestGold).toBe(d.gold);
          const [lo, hi] = SITES.bands![band].gold;
          expect(npc.chestGold!).toBeGreaterThanOrEqual(lo - 2);
          expect(npc.chestGold!).toBeLessThanOrEqual(hi + 2);
        } else {
          expect(npc.chestItem, `${npc.id}`).toBe(d.item);
          expect(barred.has(npc.chestItem!)).toBe(false);
        }
        // the boss tier, widened to the tier below where it is thin (B5's tier 5: CS-L71)
        if (isBoss) expect(tierPool(Math.min(SITES.bands![band].gearCap + 1, 7))).toContain(npc.chestItem!);
        if (isBoss) expect(gearTier(npc.chestItem!)!).toBeGreaterThanOrEqual(SITES.bands![band].gearCap);
      });
      expect(lastId).toBeGreaterThan(0);
    });
  }
});
