/** Pass RP3 (REMIX_PLACEMENT_PLAN 13.2): the late Remix weapons differ by profile, measured against the stage's lance. */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

interface Rec { id: string; type: string; family?: string; stage: number; stats?: { attack?: number }; hit?: number; crit?: number }
const remix = parse(readFileSync('assets/data/remix/items.yaml', 'utf-8')) as Rec[];
const HEAVY = ['axe', 'hammer', 'great_sword', 'flail'];
/** Step B2: a fixed piece's `attack` is its whole damage number and its `hit` sets its hits alone, so the guns are measured apart. */
const FIXED = ['crossbow', 'musket', 'pistol'];
const FLURRY = ['spear', 'chakram', 'claw', 'whip'];
const PRECISE = ['katana', 'rapier', 'knife', 'kusarigama', 'pistol', 'scythe', 'bow'];
const YARD: Record<number, string> = { 7: 'dragon_lance', 8: 'holy_lance' };

describe('pass RP3: weapon profiles at G7 and G8', () => {
  const late = remix.filter((r) => r.type === 'weapon' && r.stage >= 7);
  const of = (families: string[]) => late.filter((r) => families.includes(r.family ?? ''));
  const yard = (r: Rec) => remix.find((y) => y.id === YARD[r.stage])!;

  it('every profile has pieces at both stages', () => {
    for (const set of [HEAVY, FLURRY, PRECISE, FIXED]) for (const stage of [7, 8]) expect(of(set).some((r) => r.stage === stage)).toBe(true);
  });
  it('heavy: more attack and less hit than the lance', () => {
    for (const r of of(HEAVY)) {
      expect(r.stats!.attack!, r.id).toBeGreaterThanOrEqual(yard(r).stats!.attack! * 1.4);
      expect(r.hit!, r.id).toBeLessThanOrEqual(yard(r).hit! - 15);
    }
  });
  it('flurry: less attack and at least 25 more hit than the lance', () => {
    for (const r of of(FLURRY)) {
      expect(r.stats!.attack!, r.id).toBeLessThan(yard(r).stats!.attack!);
      expect(r.hit!, r.id).toBeGreaterThanOrEqual(yard(r).hit! + 25);
    }
  });
  it('precise: at least 15 more crit than the lance and under a heavy piece in attack', () => {
    for (const r of of(PRECISE)) {
      expect(r.crit!, r.id).toBeGreaterThanOrEqual(yard(r).crit! + 15);
      if (!FIXED.includes(r.family!)) expect(r.stats!.attack!, r.id).toBeLessThan(Math.min(...of(HEAVY).filter((h) => h.stage === r.stage).map((h) => h.stats!.attack!)));
    }
  });
  it('fixed (B2): a gun or crossbow carries more attack than the lance, since no strength is added to it', () => {
    for (const r of of(FIXED)) expect(r.stats!.attack!, r.id).toBeGreaterThan(yard(r).stats!.attack!);
  });
});
