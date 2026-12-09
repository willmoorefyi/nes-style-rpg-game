/**
 * Pass CS (docs/CLASSIC_SITES_PLAN.md 4.1, D-CS21, D-CS22): the verifier skips the site maps, which is safe only if
 * a site map cannot reach the main game's state. Every flag a site map sets or clears (chests, gifts, permanent gates,
 * scripted encounters and their cutscenes, NPC cutscenes, levers, sequences) is a site flag of its own site; no
 * chest, gift, guard or cutscene gives a key item or an item the verifier reads; and the derived flags of later
 * waves (`tide.highFlag`, `timers[].litFlag` / `startFlag`) appear only in patches, gates, transitions,
 * `dark.lightFlag` and inspect `requiredFlag`. RED fixtures for each rule.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { SITE_FLAG } from '../../src/core/GameFlags.js';
import type { MapData } from '../../src/types/index.js';
import { compiled, compiledIds, SITE_MAP_IDS, SITES } from '../helpers/sitesRepo.js';

type Cut = { id: string; steps?: { type: string; flag?: string; item?: string }[] };
const CUTS = new Map((parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as Cut[]).map((c) => [c.id, c.steps ?? []]));
const ITEMS = parse(readFileSync('assets/data/items.yaml', 'utf-8')) as { id: string; type: string }[];
const KEY = new Set(ITEMS.filter((i) => i.type === 'key').map((i) => i.id));
const READ = new Set<string>();
for (const id of compiledIds()) {
  if (SITE_MAP_IDS.has(id)) continue;
  const m = compiled(id);
  for (const g of m.keyItemGates ?? []) if (g.requiredItem) READ.add(g.requiredItem);
  for (const n of m.npcs) if (n.requiredItem) READ.add(n.requiredItem);
}

/** D-CS21's violations on one site map of site `n`. */
export function siteFlagErrors(map: MapData, n: number): string[] {
  const own = (f: string): boolean => SITE_FLAG.test(f) && f.replace(/^CHEST_/, '').startsWith(`CS${String(n).padStart(2, '0')}_`);
  const set: string[] = [];
  const gives: string[] = [];
  const cut = (id?: string): void => {
    for (const st of (id && CUTS.get(id)) || []) {
      if (st.type === 'set_flag' && st.flag) set.push(st.flag);
      if (st.type === 'give_item' && st.item) gives.push(st.item);
    }
  };
  for (const npc of map.npcs) {
    if (npc.chestFlag) set.push(npc.chestFlag);
    if (npc.giftFlag) set.push(npc.giftFlag);
    if (npc.chestItem) gives.push(npc.chestItem);
    if (npc.giftItem) gives.push(npc.giftItem);
    if (npc.cutscene) { set.push(npc.cutscene.onceFlag); cut(npc.cutscene.id); }
  }
  for (const g of map.keyItemGates ?? []) if (g.permanent && g.flag) set.push(g.flag);
  for (const e of map.scriptedEncounters ?? []) { set.push(e.flag); cut(e.postVictoryCutscene); }
  for (const c of map.inspect ?? []) [c.setFlag, c.clearFlag, c.toggleFlag].forEach((f) => f && set.push(f));
  for (const s of map.sequences ?? []) set.push(s.flag);
  return [...set.filter((f) => !own(f)).map((f) => `${map.id} sets ${f}`),
    ...gives.filter((i) => KEY.has(i) || READ.has(i)).map((i) => `${map.id} gives ${i}`)];
}

type Raw = Record<string, unknown>;
/** D-CS22: the derived flags of a map's raw data, and the forbidden readers that name one. */
export function derivedFlagErrors(map: Raw): string[] {
  const tide = map.tide as { highFlag?: string } | undefined;
  const timers = (map.timers as { litFlag?: string; startFlag?: string }[] | undefined) ?? [];
  // CS-3: a warden's blink flags (real time, never saved) may name only patches and hazards: the solver never sees
  // them, so they may gate nothing (no gate, transition, lever need or encounter)
  const blinks = ((map.blinks as { flag?: string; eyesFlag?: string }[] | undefined) ?? []).flatMap((b) => [b.flag, b.eyesFlag]);
  const blink = new Set(blinks.filter((f): f is string => !!f));
  const derived = new Set([tide?.highFlag, ...timers.flatMap((t) => [t.litFlag, t.startFlag]), ...blink].filter((f): f is string => !!f));
  if (!derived.size) return [];
  const computed = new Set([tide?.highFlag, ...timers.map((t) => t.litFlag), ...blink].filter((f): f is string => !!f));
  const out: string[] = [];
  const needs = (o: Raw): string[] => [o.requiredFlag, ...((o.requiredFlags as string[]) ?? [])].filter((f): f is string => blink.has(f as string));
  for (const g of (map.keyItemGates as Raw[] | undefined) ?? []) if (needs(g).length) out.push(`gate ${String(g.x)},${String(g.y)} reads a blink`);
  for (const t of (map.transitions as Raw[] | undefined) ?? []) if (needs(t).length) out.push(`transition ${String(t.x)},${String(t.y)} reads a blink`);
  for (const c of (map.inspect as Raw[] | undefined) ?? []) if (needs(c).length) out.push(`inspect ${String(c.x)},${String(c.y)} reads a blink`);
  for (const n of (map.npcs as Raw[] | undefined) ?? []) {
    for (const k of ['showIf', 'hideIf']) if (derived.has(n[k] as string)) out.push(`npc ${String(n.id)} ${k} ${String(n[k])}`);
    const c = n.cutscene as Raw | undefined;
    if (c && [c.requiredFlag, ...((c.requiredFlags as string[]) ?? [])].some((f) => derived.has(f as string))) out.push(`npc ${String(n.id)} cutscene`);
  }
  for (const v of (map.vehicles as Raw[] | undefined) ?? []) if (derived.has(v.requiredFlag as string)) out.push(`vehicle ${String(v.type)}`);
  for (const e of (map.scriptedEncounters as Raw[] | undefined) ?? []) if (derived.has(e.requiredFlag as string)) out.push(`battle ${String(e.flag)}`);
  for (const c of (map.inspect as Raw[] | undefined) ?? []) {
    if ([c.setFlag, c.clearFlag, c.toggleFlag].some((f) => computed.has(f as string))) out.push(`inspect ${String(c.x)},${String(c.y)} writes a derived flag`);
    if (c.once && timers.some((t) => t.startFlag === c.setFlag)) out.push(`inspect ${String(c.x)},${String(c.y)}: a timer's lever is once`);
  }
  return out;
}

describe('D-CS21: a site map sets only its own site flags and gives nothing the main game reads', () => {
  for (const s of SITES.sites) {
    it(`${s.id}`, () => {
      expect(s.maps.flatMap((m) => siteFlagErrors(compiled(m.id), s.number))).toEqual([]);
    });
  }

  it('RED: a lever setting CANAL_OPEN, a lever clearing a story flag, a hermit giving a key item, another site\'s flag', () => {
    const m = structuredClone(compiled('a1-erdrick-crypt-b1'));
    m.inspect = [...(m.inspect ?? []), { x: 1, y: 1, text: ['x'], setFlag: 'CANAL_OPEN' }, { x: 2, y: 1, text: ['x'], clearFlag: 'BIKKE_DEFEATED' },
      { x: 3, y: 1, text: ['x'], toggleFlag: 'CS03_BEACON' }];
    m.npcs = [...m.npcs, { id: 'hermit', x: 1, y: 2, sprite: 'sage', dialog: ['Take it.'], giftItem: 'mystic_key', giftFlag: 'CS01_HERMIT' }];
    expect(siteFlagErrors(m, 1)).toEqual(['a1-erdrick-crypt-b1 sets CANAL_OPEN', 'a1-erdrick-crypt-b1 sets BIKKE_DEFEATED',
      'a1-erdrick-crypt-b1 sets CS03_BEACON', 'a1-erdrick-crypt-b1 gives mystic_key']);
  });
});

describe('D-CS22: derived flags only in the readers that see them', () => {
  it('no site map has a derived flag in a forbidden reader', () => {
    for (const id of SITE_MAP_IDS) expect(derivedFlagErrors(compiled(id) as unknown as Raw)).toEqual([]);
  });

  it('RED: a tide flag in a showIf and a once timer lever', () => {
    const raw: Raw = { tide: { period: 10, highFlag: 'CS21_HIGH' }, timers: [{ id: 't', startFlag: 'CS26_LIT', litFlag: 'CS26_BURN', steps: 20 }],
      npcs: [{ id: 'crab', showIf: 'CS21_HIGH' }], inspect: [{ x: 1, y: 1, setFlag: 'CS26_LIT', once: true }],
      patches: [{ flag: 'CS21_HIGH' }] };
    expect(derivedFlagErrors(raw)).toEqual(['npc crab showIf CS21_HIGH', 'inspect 1,1: a timer\'s lever is once']);
  });

  it('RED (CS-3): a warden\'s blink flag gating a transition and a lever writing it', () => {
    const raw: Raw = { blinks: [{ flag: 'CS11_GAZE_1', eyesFlag: 'CS11_EYES_1' }], hazards: [{ requiredFlag: 'CS11_GAZE_1' }],
      patches: [{ flag: 'CS11_EYES_1' }], transitions: [{ x: 2, y: 2, requiredFlag: 'CS11_GAZE_1' }],
      inspect: [{ x: 1, y: 1, setFlag: 'CS11_EYES_1' }] };
    expect(derivedFlagErrors(raw)).toEqual(['transition 2,2 reads a blink', 'inspect 1,1 writes a derived flag']);
  });
});
