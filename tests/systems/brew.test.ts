/**
 * Matoya's brew (the user's ruling of 2026-12-24; docs/agents/remix-world.md "Matoya's brew"): in Remix she makes
 * Hi-Potions, 2 Potions and 1,000 G a bottle, 5 a batch, the next batch 20 battles won after the first bottle sold.
 * Classic has no brew, and her quest dialogue (the crystal eye, the herb) is the same in both modes.
 */
import { describe, it, expect, beforeAll, afterAll, beforeEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { Game } from '../../src/core/Game.js';
import type { MapNPC, ShopData } from '../../src/types/index.js';
import type { RemixBrew } from '../../src/types/remix.js';
import { GameFlags } from '../../src/core/GameFlags.js';
import { Inventory } from '../../src/entities/Inventory.js';
import { PartyManager } from '../../src/entities/PartyManager.js';
import { ItemRegistry } from '../../src/data/ItemRegistry.js';
import { RemixWorld } from '../../src/data/remix/RemixWorld.js';
import { validateBrew, readBrew } from '../../src/data/remix/remixBrew.js';
import { battlesWon, brewBottle, brewRefusal, brewState, countBattleWon, type BrewPurse } from '../../src/systems/brew.js';
import { BattleTrigger } from '../../src/systems/BattleTrigger.js';
import { SaveManager } from '../../src/systems/SaveManager.js';
import { BREW_SCENE, brewPrompt } from '../../src/scenes/exploration/FieldBrew.js';
import { PurchaseScene } from '../../src/scenes/PurchaseScene.js';
import { installRemix } from '../helpers/remixKits.js';
import { member, npcHost } from '../helpers/npcActions.js';
import { createMockGame } from '../helpers/testUtils.js';

const read = <T>(path: string): T => parse(readFileSync(path, 'utf-8')) as T;
const FILE = read<RemixBrew>('assets/data/remix/brew.yaml');
const MATOYA = read<{ npcs: MapNPC[] }>('assets/maps/ai/matoya-cave.yaml').npcs.find((n) => n.id === 'matoya')!;
const SEEN = 'A1_O_HERB_GIVEN';

const store = new Map<string, string>();
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: {
  getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => { store.set(k, v); },
  removeItem: (k: string) => { store.delete(k); },
} });

function purse(potions: number, gold: number): BrewPurse & { party: PartyManager } {
  const inventory = new Inventory(), party = new PartyManager();
  if (potions > 0) inventory.add('potion', potions);
  party.setGold(gold);
  return { flags: new GameFlags(), inventory, party };
}
const win = (flags: GameFlags, n: number): void => { for (let i = 0; i < n; i++) countBattleWon(flags); };
const last = <T>(list: T[]): T | undefined => list[list.length - 1];
const tick = (): Promise<void> => new Promise((r) => setTimeout(r, 0));

/** Matoya's cave with a party at her side: `eye` puts the crystal eye in the bag, `seen` sets the herb's flag. */
function cave(o: { potions?: number; gold?: number; eye?: boolean; seen?: boolean } = {}) {
  const h = npcHost([MATOYA], { gold: o.gold ?? 0, party: [member('A', 5)] });
  h.map.id = 'matoya-cave';
  if (o.potions) h.game.inventory.add('potion', o.potions);
  if (o.eye) h.game.inventory.add('crystal_eye', 1);
  if (o.seen) h.game.gameFlags.set(SEEN);
  const offer = (): PurchaseScene | undefined => last(h.game.scenes.register.mock.calls.filter((c) => c[0] === BREW_SCENE))?.[1] as PurchaseScene | undefined;
  return { ...h, offer, talk: () => h.actions.talk(h.entity('matoya')) };
}

describe('the brew\'s numbers are data (assets/data/remix/brew.yaml)', () => {
  it('the ruling: Matoya in her cave, a Hi-Potion for 2 Potions and 1,000 G, 5 a batch, 20 battles between batches', () => {
    expect(validateBrew(FILE)).toMatchObject({ map: 'matoya-cave', npc: 'matoya', gives: 'hi_potion',
      takes: { item: 'potion', count: 2, gold: 1000 }, batch: 5, battles: 20 });
  });

  it('a bad record throws, and is read as no brew', () => {
    expect(() => validateBrew({ ...FILE, batch: 0 })).toThrow(/batch/);
    expect(() => validateBrew({ ...FILE, takes: { item: 'potion', count: 2 } })).toThrow(/takes/);
    expect(() => validateBrew([FILE])).toThrow(/one record/);
    expect(readBrew(undefined)).toBeNull();
  });

  it('no shop sells the Hi-Potion, in either mode, and it still sells back for 75 G (price 150)', () => {
    const shops = [...read<ShopData[]>('assets/data/shops.yaml'), ...read<ShopData[]>('assets/data/remix/shops.yaml')];
    expect(shops.filter((s) => s.inventory.includes('hi_potion')).map((s) => s.id)).toEqual([]);
    expect(read<{ id: string; price: number }[]>('assets/data/items.yaml').find((i) => i.id === 'hi_potion')?.price).toBe(150);
  });
});

describe('the brew\'s rules (src/systems/brew.ts), on the file\'s numbers', () => {
  it('a bottle takes 2 Potions and 1,000 G and adds 1 Hi-Potion', () => {
    const p = purse(7, 2500);
    expect(brewBottle(FILE, p)).toBeNull();
    expect([p.inventory.getQuantity('potion'), p.party.gold, p.inventory.getQuantity('hi_potion')]).toEqual([5, 1500, 1]);
    expect(brewState(FILE, p.flags)).toEqual({ left: 4, wait: 20 });
  });

  it('the sixth bottle of a batch is refused, and nothing is taken', () => {
    const p = purse(30, 20000);
    for (let i = 0; i < 5; i++) expect(brewBottle(FILE, p)).toBeNull();
    expect(brewBottle(FILE, p)).toBe('soldOut');
    expect([p.inventory.getQuantity('potion'), p.party.gold, p.inventory.getQuantity('hi_potion')]).toEqual([20, 15000, 5]);
    expect(brewState(FILE, p.flags)).toEqual({ left: 0, wait: 20 });
  });

  it('a new batch of 5 is ready after 20 battles won, and not after 19', () => {
    const p = purse(30, 20000);
    for (let i = 0; i < 5; i++) brewBottle(FILE, p);
    win(p.flags, 19);
    expect(brewState(FILE, p.flags)).toEqual({ left: 0, wait: 1 });
    expect(brewBottle(FILE, p)).toBe('soldOut');
    win(p.flags, 1);
    expect(brewState(FILE, p.flags)).toEqual({ left: 5, wait: 0 });
    for (let i = 0; i < 5; i++) expect(brewBottle(FILE, p)).toBeNull();
    expect(brewBottle(FILE, p)).toBe('soldOut');
    expect(p.inventory.getQuantity('hi_potion')).toBe(10);
  });

  it('a partly sold batch refills to 5, 20 battles after its first bottle (bottles bought later do not restart the count)', () => {
    const p = purse(30, 20000);
    brewBottle(FILE, p);
    win(p.flags, 12);
    brewBottle(FILE, p);
    expect(brewState(FILE, p.flags)).toEqual({ left: 3, wait: 8 });
    win(p.flags, 8);
    expect(brewState(FILE, p.flags)).toEqual({ left: 5, wait: 0 });
    brewBottle(FILE, p);   // the first bottle of the new batch starts a new count
    expect(brewState(FILE, p.flags)).toEqual({ left: 4, wait: 20 });
  });

  it('battles won before the first bottle do not count toward the next batch', () => {
    const p = purse(30, 20000);
    win(p.flags, 50);
    for (let i = 0; i < 5; i++) brewBottle(FILE, p);
    expect(brewState(FILE, p.flags)).toEqual({ left: 0, wait: 20 });
  });

  it('refused without 2 Potions, without 1,000 G, and with a full bag of Hi-Potions', () => {
    expect(brewRefusal(FILE, purse(1, 5000))).toBe('item');
    expect(brewRefusal(FILE, purse(2, 999))).toBe('gold');
    const full = purse(2, 1000);
    full.inventory.add('hi_potion', 99);
    expect(brewBottle(FILE, full)).toBe('bag');
    expect([full.inventory.getQuantity('potion'), full.party.gold]).toEqual([2, 1000]);
    expect(brewBottle(FILE, purse(2, 1000))).toBeNull();
  });

  it('the state survives a save and a load', () => {
    const p = purse(30, 20000);
    win(p.flags, 7);
    for (let i = 0; i < 3; i++) brewBottle(FILE, p);
    win(p.flags, 4);
    p.party.add(member('A', 5));
    expect(SaveManager.save(0, p.party, p.inventory, p.flags, 'matoya-cave', { x: 13, y: 6 }, 0)).toBe(true);
    const loaded = SaveManager.load(0)!;
    expect(battlesWon(loaded.flags)).toBe(11);
    expect(brewState(FILE, loaded.flags)).toEqual({ left: 2, wait: 16 });
    expect(loaded.inventory.getQuantity('hi_potion')).toBe(3);
    win(loaded.flags, 16);
    expect(brewState(FILE, loaded.flags)).toEqual({ left: 5, wait: 0 });
  });
});

describe('Matoya in Remix: the brew after her lines', () => {
  beforeAll(installRemix);
  afterAll(() => { RemixWorld.apply('classic'); });
  beforeEach(() => { RemixWorld.apply('remix'); });

  it('RemixWorld carries the file\'s record in Remix and none in Classic', () => {
    expect(RemixWorld.brew).toEqual(FILE);
    expect(ItemRegistry.getItem(FILE.gives)?.name).toBe('Hi-Potion');
    expect(ItemRegistry.getItem(FILE.takes.item)?.name).toBe('Potion');
    RemixWorld.apply('classic');
    expect(RemixWorld.brew).toBeNull();
  });

  it('once she sees again: her lines, then the offer with the price, the bottles left and the party\'s Potions and gold', () => {
    const h = cave({ potions: 7, gold: 3200, seen: true });
    expect(h.talk()).toBe(true);
    expect(h.lines[0][0]).toMatch(/^Matoya: I can count the cobwebs again/);
    expect(h.actions.runPending()).toBe(true);
    expect(h.game.scenes.push).toHaveBeenCalledWith(BREW_SCENE);
    expect(h.offer()!.transparent).toBe(true);
    expect(h.offer()!.prompt).toBe('Brew a Hi-Potion for 2 Potions and 1000 G?\nBottles left: 5 of 5\nYou have: 7 Potions\nGold: 3200 G');
  });

  it('Yes brews a bottle and the offer returns, with the battles until the next batch; No takes nothing', async () => {
    const h = cave({ potions: 7, gold: 3200, seen: true });
    h.talk();
    h.actions.runPending();
    h.offer()!.answer(true);
    await tick();
    expect([h.game.inventory.getQuantity('potion'), h.game.party.gold, h.game.inventory.getQuantity('hi_potion')]).toEqual([5, 2200, 1]);
    expect(last(h.lines)).toEqual(['You handed over 2 Potions and 1000 G.', 'You received a Hi-Potion!']);
    expect(h.actions.runPending()).toBe(true);   // those lines closed: the offer again
    expect(h.offer()!.prompt).toContain('Bottles left: 4 of 5  Next batch: 20 more battles\nYou have: 5 Potions\nGold: 2200 G');
    h.offer()!.answer(false);
    await tick();
    expect(last(h.lines)).toEqual(['Another time, then.']);
    expect(h.actions.runPending()).toBe(false);
    expect([h.game.inventory.getQuantity('potion'), h.game.party.gold, h.game.inventory.getQuantity('hi_potion')]).toEqual([5, 2200, 1]);
  });

  it('five bottles, then she says how many battles remain; after them the pot is full again', async () => {
    const h = cave({ potions: 20, gold: 9000, seen: true });
    h.talk();
    for (let i = 0; i < 5; i++) {
      expect(h.actions.runPending()).toBe(true);
      h.offer()!.answer(true);
      await tick();
    }
    expect(h.game.inventory.getQuantity('hi_potion')).toBe(5);
    expect(h.actions.runPending()).toBe(true);   // after the fifth: the refusal, once
    expect(last(h.lines)).toEqual(['Matoya: The pot is empty. Win 20 more battles and the next batch of 5 will be ready.']);
    expect(h.actions.runPending()).toBe(false);
    win(h.game.gameFlags, 19);
    h.talk();
    h.actions.runPending();
    expect(last(h.lines)).toEqual(['Matoya: The pot is empty. Win 1 more battle and the next batch of 5 will be ready.']);
    win(h.game.gameFlags, 1);
    h.talk();
    h.actions.runPending();
    expect(h.offer()!.prompt).toContain('Bottles left: 5 of 5\n');
  });

  it('a clear line without the Potions, the gold or the bag room, and no question', () => {
    const few = cave({ potions: 1, gold: 5000, seen: true });
    few.talk();
    few.actions.runPending();
    expect(last(few.lines)).toEqual(['Matoya: A bottle takes 2 Potions and 1000 G (5 of 5 bottles left). You have only 1 Potion.']);
    const poor = cave({ potions: 4, gold: 640, seen: true });
    poor.talk();
    poor.actions.runPending();
    expect(last(poor.lines)).toEqual(['Matoya: A bottle takes 2 Potions and 1000 G (5 of 5 bottles left). You have only 640 G.']);
    const full = cave({ potions: 4, gold: 5000, seen: true });
    full.game.inventory.add('hi_potion', 99);
    full.talk();
    full.actions.runPending();
    expect(last(full.lines)).toEqual(['You can\'t carry another Hi-Potion.']);
    for (const h of [few, poor, full]) expect(h.offer()).toBeUndefined();
  });

  it('the state changed under an open question: Yes is refused and nothing is taken', async () => {
    const h = cave({ potions: 2, gold: 1000, seen: true });
    h.talk();
    h.actions.runPending();
    h.game.party.spendGold(1);
    h.offer()!.answer(true);
    await tick();
    expect(last(h.lines)?.[0]).toMatch(/You have only 999 G\.$/);
    expect(h.game.inventory.getQuantity('hi_potion')).toBe(0);
  });

  it('the prompt names the wait in the singular', () => {
    const p = purse(10, 5000);
    brewBottle(FILE, p);
    win(p.flags, 19);
    expect(brewPrompt(FILE, p)).toContain('Bottles left: 4 of 5  Next batch: 1 more battle\n');
  });

  it('a won battle is counted in Remix and not in Classic; a lost or fled one never', () => {
    const game = createMockGame();
    const trigger = new BattleTrigger(game as unknown as Game);
    trigger.onBattleEnd({ victory: true, xpReward: 0, goldReward: 0 });
    trigger.onBattleEnd({ victory: false, xpReward: 0, goldReward: 0 });
    trigger.onBattleEnd({ victory: false, escaped: true, xpReward: 0, goldReward: 0 });
    expect(battlesWon(game.gameFlags)).toBe(1);
    RemixWorld.apply('classic');
    trigger.onBattleEnd({ victory: true, xpReward: 0, goldReward: 0 });
    expect(battlesWon(game.gameFlags)).toBe(1);
  });
});

describe.each(['classic', 'remix'] as const)('Matoya\'s quest dialogue in %s', (mode) => {
  beforeAll(async () => { await installRemix(); RemixWorld.apply(mode); });
  afterAll(() => { RemixWorld.apply('classic'); });

  it('blind: her plea for the eye, and nothing after it (no brew before she sees)', () => {
    const h = cave({ potions: 10, gold: 9000 });
    expect(h.talk()).toBe(true);
    expect(h.lines[0][0]).toMatch(/^Matoya: Who's there\?/);
    expect(h.actions.runPending()).toBe(false);
    expect(h.offer()).toBeUndefined();
  });

  it('with the crystal eye: she knows it, and the sight cutscene plays (never the brew)', () => {
    const h = cave({ potions: 10, gold: 9000, eye: true });
    h.talk();
    expect(h.lines[0][0]).toMatch(/Something in your pack is humming at me/);
    expect(h.actions.runPending()).toBe(true);
    expect(h.offer()).toBeUndefined();
    expect(h.game.inventory.getQuantity('crystal_eye')).toBe(1);   // the cutscene takes it, not the talk
  });

  it(`after the herb: her last lines${mode === 'classic' ? ', and no brew' : ', then the brew'}`, () => {
    const h = cave({ potions: 10, gold: 9000, seen: true });
    h.talk();
    expect(h.lines[0]).toHaveLength(3);
    expect(h.lines[0][2]).toMatch(/^Off with you!/);
    expect(h.actions.runPending()).toBe(mode === 'remix');
    expect(h.offer() !== undefined).toBe(mode === 'remix');
    expect(h.game.scenes.push.mock.calls.length).toBe(mode === 'remix' ? 1 : 0);
  });
});
