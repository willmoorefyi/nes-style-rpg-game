/**
 * NW-1 (docs/NATURAL_WORLD_PLAN.md 4.2, 2.2): the re-fitted anchors of the 256x256 world,
 * `assets/data/world-anchors.yaml` (committed source only). Pass S1 (docs/STEPS_ORIG_PLAN.md 5.3.2): every target is
 * CORNELIA_NW (146, 155) + ref at s* 1.0, the refs the original's offsets but the ruled ones; proof (g) passes at the targets
 * and at 20,000 random +-2 placements of the non-act-1 anchors (at most 0.05 % may fail).
 */
import { describe, it, expect } from 'vitest';
import { loadLateData, type GeoData } from '../../src/progression/questLateData.js';
import { geoCheck } from '../../src/progression/questGeo.js';

type XY = [number, number];
const nw = loadLateData(process.cwd(), { anchors: 'assets/data/world-anchors.yaml' }).geo!;
const today = loadLateData(process.cwd(), { anchors: 'tests/fixtures/passW/world-anchors.yaml' }).geo!;  // pass W's, frozen at NW-5
const A1 = new Set(['cornelia', 'temple', 'matoya', 'pravoka']);
const CORNELIA_NW: XY = [146, 155];
const S_STAR = 1.0;                   // pass S1 (D-S4): the original's scale (NW: 0.86)
const cellsOf = (geo: GeoData, move: (name: string, t: XY) => XY = (_n, t) => t): Map<string, XY> =>
  new Map(geo.anchors.map((a) => [a.name, move(a.name, a.target)]));

/** Pass S1 (docs/STEPS_ORIG_PLAN.md 5.3.2, D-S4): the original's offsets; dwarf, ice, Sarda and Bahamut kept (rulings). */
const S1_REFS: Record<string, XY> = {
  temple: [-22, -39], matoya: [16, -45], pravoka: [58, -12], keep: [-49, 24], elfheim: [-16, 60], marsh: [-50, 74],
  melmond: [-71, -2], earth_cave: [-87, 25], giant: [-110, 12], crescent: [67, 56], volcano: [36, 43],
  desert: [69, 75], citadel: [-22, -117], onrac: [-90, -106], waterfall: [-98, -133], caravan: [-123, -113],
  gaia: [69, -134], mirage: [42, -103], lufenia: [83, -63],
};
/** The detour pairs left once the original's approach rules gate their legs (5.3.5); ice-desert's factor 2.5 -> 3.5. */
const S1_DETOURS = ['pravoka-dwarf', 'melmond-sarda', 'melmond-crescent', 'ice-desert'];

describe('NW anchors (4.2) at the original\'s scale (pass S1)', () => {
  it('keeps pass W\'s anchors and pairs; the original\'s refs (dwarf, ice, Sarda, Bahamut ruled to stay); no exemption', () => {
    const nw2: Record<string, XY> = { dwarf: [-54, -40], ice: [79, -55], sarda: [-109, 44] };
    expect(nw.anchors.map((a) => [a.name, a.entrance, a.ref]))
      .toEqual(today.anchors.map((a) => [a.name, a.entrance, S1_REFS[a.name] ?? nw2[a.name] ?? a.ref]));
    expect(nw.pairs).toEqual(today.pairs);
    expect(nw.pairs).toHaveLength(31);
    expect(nw.distanceExempt).toEqual([]);
    expect(nw.detours.map((d) => d.pair.join('-'))).toEqual(S1_DETOURS);
    expect(nw.detours.find((d) => d.pair.join('-') === 'ice-desert')!.factor).toBe(3.5);
    expect([nw.tolerance, nw.scale, nw.longPair]).toEqual([2, [0.95, 1.05], 23]);
    expect([nw.ratio, nw.bearing]).toEqual([today.ratio, today.bearing]);
  });

  it('targets: CORNELIA_NW + ref at s* 1.0 for every anchor (act 1 included: its pins are the original\'s)', () => {
    for (const a of nw.anchors) {
      expect(a.target, a.name).toEqual([CORNELIA_NW[0] + S_STAR * a.ref[0], CORNELIA_NW[1] + S_STAR * a.ref[1]]);
    }
  });

  it('proof (g) passes at the targets, s* within [0.95, 1.05]', () => {
    const at = geoCheck({ geo: nw, cells: cellsOf(nw), strict: true });
    expect(at.failures.map((f) => f.message)).toEqual([]);
    expect(at.scale).toBeGreaterThan(0.95);
    expect(at.scale).toBeLessThan(1.05);
  });

  it('20,000 random +-2 placements of the non-act-1 anchors: at most 0.05 % fail', () => {
    let seed = 20000;
    const rnd = (): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    const off = (): number => Math.floor(rnd() * 5) - 2;
    let bad = 0;
    for (let i = 0; i < 20000; i++) {
      const cells = cellsOf(nw, (n, t) => (A1.has(n) ? t : [t[0] + off(), t[1] + off()]));
      if (geoCheck({ geo: { ...nw, tolerance: 2 }, cells }).failures.length) bad++;
    }
    expect(bad / 20000).toBeLessThanOrEqual(0.0005);
  });
});
