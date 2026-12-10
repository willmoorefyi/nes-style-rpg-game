/**
 * CS-1L, lesson L5 (docs/CLASSIC_SITES_PLAN.md 18): a site whose route starts outside it (a world element, a beacon)
 * names its clues in sites.yaml (`clues`), and each clue exists and speaks on the right flags: with the band's start
 * flags plus its own `from` (granted by a stage of the band) and none of the site's own flags, its NPC is present and
 * says the clue, or an inspect cell (a sign) within 3 cells of its spot or entrance does. At least one clue speaks
 * from the band's start, and at least one stands in a town. Every site also has a hint within 6 cells of the first
 * mechanic on its walkthrough route (the solver's; siteMechanicsVisible.test.ts holds the same for every mechanic).
 * RED fixtures: a site with a world element and no clue, a clue gated on a flag the band never grants, a clue whose
 * NPC does not say it.
 */
import { describe, expect, it } from 'vitest';
import { bandStart, loadSiteRepo, solverInput, type SiteRepo } from '../../src/sites/siteLoad.js';
import { siteRoute } from '../../src/sites/siteRoute.js';
import { resolveNPCDialog } from '../../src/types/index.js';
import type { MapData, SiteData } from '../../src/types/index.js';
import { compiled, sourceRaw } from '../helpers/sitesRepo.js';

const repo = loadSiteRepo();
const siteMaps = new Set(repo.sites.sites.flatMap((s) => s.maps.map((m) => m.id)));

/** The flags the band's stages grant (its first stage's ancestors and every stage of the band). */
function bandFlags(r: Pick<SiteRepo, 'sites' | 'quest'>, site: SiteData): Set<string> {
  const out = new Set(bandStart(r, site).flags);
  for (const id of r.sites.bands?.[site.band]?.stages ?? []) r.quest.stages.find((s) => s.id === id)?.grants.flags.forEach((f) => out.add(f));
  return out;
}

/** The clue's failures (empty when it speaks). */
function clueErrors(r: Pick<SiteRepo, 'sites' | 'quest' | 'map'>, site: SiteData): string[] {
  const out: string[] = [];
  const clues = site.clues ?? [];
  if ((site.worldElements ?? []).length && !clues.length) return [`${site.id}: a world element and no clue`];
  const start = new Set(bandStart(r, site).flags);
  const granted = bandFlags(r, site);
  const speaks = clues.map((c) => {
    const m = r.map(c.map);
    if (!m) { out.push(`${site.id}: clue map ${c.map} missing`); return false; }
    const bad = (c.from ?? []).filter((f) => !granted.has(f));
    if (bad.length) { out.push(`${site.id}: clue on ${c.map} needs ${bad.join(', ')}, which band ${site.band} never grants`); return false; }
    const flags = new Set([...start, ...(c.from ?? [])]);
    const has = (f: string): boolean => flags.has(f);
    const says = (lines: string[]): boolean => lines.join(' ').toLowerCase().includes(c.says.toLowerCase());
    if (c.npc) {
      const n = m.npcs.find((x) => x.id === c.npc);
      if (!n) { out.push(`${site.id}: no NPC ${c.npc} on ${c.map}`); return false; }
      const present = (!n.showIf || has(n.showIf)) && (!n.hideIf || !has(n.hideIf));
      if (!present || !says(resolveNPCDialog(n.dialog, has))) { out.push(`${site.id}: ${c.npc} does not say "${c.says}" then`); return false; }
    } else {
      const at = m.spots?.[c.near!]?.at ?? m.entrances?.[c.near!];
      if (!at) { out.push(`${site.id}: no spot or entrance ${c.near} on ${c.map}`); return false; }
      const sign = (m.inspect ?? []).find((i) => Math.max(Math.abs(i.x - at[0]), Math.abs(i.y - at[1])) <= 3 && says(resolveNPCDialog(i.text, has)));
      if (!sign) { out.push(`${site.id}: nothing near ${c.near} says "${c.says}"`); return false; }
    }
    return (c.from ?? []).length === 0;
  });
  if (clues.length && !speaks.some(Boolean)) out.push(`${site.id}: no clue speaks from the band's start`);
  if (clues.length && !clues.some((c) => c.map !== 'overworld' && !siteMaps.has(c.map))) out.push(`${site.id}: no clue in a town`);
  return out;
}

/** The cell of the first mechanic on the walkthrough route: a lever pulled, a plate stepped on, a drop taken, glare ice, a tide ford. */
function firstMechanic(site: SiteData): { map: string; x: number; y: number } | null {
  const input = solverInput(repo, site);
  if (typeof input === 'string') throw new Error(input);
  const route = siteRoute(input);
  if (typeof route === 'string') throw new Error(route);
  let at = route.start;
  for (const { act, to } of route.toBoss) {
    if (act.kind === 'use') return { map: at.map, x: at.x + act.dx, y: at.y + act.dy };
    if (act.kind === 'step') {
      const m = input.maps.get(at.map)!;
      const cell = { x: at.x + act.dx, y: at.y + act.dy };
      if ((m.sequences ?? []).some((s) => s.cells.some(([x, y]) => x === cell.x && y === cell.y))) return { map: at.map, ...cell };
      // CS-4 (M5): the first step onto glare ice
      if ((m.slick ?? []).some(([x0, y0, x1, y1]) => cell.x >= x0 && cell.x <= x1 && cell.y >= y0 && cell.y <= y1)) return { map: at.map, ...cell };
      // CS-5 (M5, M9): the first step into a gust, the first step onto a crack cell
      if ((m.gusts ?? []).some((g) => g.rects.some(([x0, y0, x1, y1]) => cell.x >= x0 && cell.x <= x1 && cell.y >= y0 && cell.y <= y1))) return { map: at.map, ...cell };
      if ((m.cracks ?? []).some((k) => k.cells.some(([x, y]) => x === cell.x && y === cell.y))) return { map: at.map, ...cell };
      // CS-6 (M11): the first step onto a cell the tide floods (a ford)
      const tide = m.tide?.highFlag;
      if (tide && (m.patches ?? []).some((p) => p.flag === tide && p.cells.some(([x, y]) => x === cell.x && y === cell.y))) return { map: at.map, ...cell };
      const t = m.transitions.find((x) => x.x === cell.x && x.y === cell.y);
      if (t && input.maps.has(t.targetMap) && !stairAt(at.map, cell.x, cell.y)) return { map: at.map, ...cell };
    }
    at = to;
  }
  return null;
}

function stairAt(id: string, x: number, y: number): boolean {
  const objs = (sourceRaw(id).objects as { x: number; y: number; parts?: (string | null)[][] }[] | undefined) ?? [];
  return objs.some((o) => /^(stairs|stairwell)/.test(String(o.parts?.[0]?.[0] ?? ''))
    && (o.parts ?? []).some((r, j) => r.some((p, i) => p && o.x + i === x && o.y + j === y)));
}

describe('L5: clues outside the site, a hint by the first mechanic', () => {
  for (const site of repo.sites.sites) {
    it(`${site.id}: its clues speak on the right flags`, () => {
      expect(clueErrors(repo, site)).toEqual([]);
    });

    it(`${site.id}: a hint stands by the first mechanic on its route`, () => {
      if (!site.boss) return;            // CS-5 (cs18, the Hermit's Hut): a quiet room, no boss, no mechanic (CS-L77)
      const m = firstMechanic(site);
      expect(m, 'a mechanic on the route').not.toBeNull();
      const map: MapData = compiled(m!.map);
      const hints = (map.inspect ?? []).filter((c) => !(c.setFlag || c.clearFlag || c.toggleFlag));
      expect(hints.some((h) => Math.abs(h.x - m!.x) + Math.abs(h.y - m!.y) <= 6), `a hint near ${m!.map} (${m!.x}, ${m!.y})`).toBe(true);
    });
  }

  it('cs03: the sign speaks from the start, the townsfolk once Bikke is beaten', () => {
    const cs03 = repo.sites.sites.find((s) => s.id === 'cs03')!;
    expect(cs03.clues?.map((c) => c.from ?? [])).toEqual([[], ['BIKKE_DEFEATED'], ['BIKKE_DEFEATED']]);
  });

  it('RED: no clue; a clue on a flag the band never grants; an NPC that does not say it', () => {
    const cs03 = repo.sites.sites.find((s) => s.id === 'cs03')!;
    expect(clueErrors(repo, { ...cs03, clues: [] })).toEqual(['cs03: a world element and no clue']);
    const late = { ...cs03, clues: [{ map: 'pravoka', npc: 'cs03_lamplighter', from: ['AIRSHIP_RAISED'], says: 'causeway' }] };
    expect(clueErrors(repo, late)).toContain('cs03: clue on pravoka needs AIRSHIP_RAISED, which band B1 never grants');
    const mute = { ...cs03, clues: [{ map: 'pravoka', npc: 'cs03_lamplighter', says: 'causeway' }] };
    expect(clueErrors(repo, mute)).toEqual(['cs03: cs03_lamplighter does not say "causeway" then', "cs03: no clue speaks from the band's start"]);
  });
});
