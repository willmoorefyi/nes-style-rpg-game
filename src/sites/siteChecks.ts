/**
 * The site solver's static checks and targets (docs/CLASSIC_SITES_PLAN.md 4.3): what S1 asks for (the chests, the
 * boss, the anchors), S3 (every transition names an existing map and entrance), S5 (every floor reaches a floor with
 * a door) and the site flags S4 probes. `siteSolver.ts` runs the state search.
 */
import { SITE_FLAG } from '../core/GameFlags.js';
import type { MapData } from '../types/index.js';
import { blinkFlagNames } from '../systems/fieldRulesRails.js';
import type { SiteSolverInput } from './siteSolver.js';

/** Every target S1 asks for: the site's chests, its boss and its anchors. */
export function targets(input: SiteSolverInput): string[] {
  const out = [`boss:${input.site.boss}`];
  for (const m of input.maps.values()) {
    for (const n of m.npcs) if (n.chestFlag) out.push(`chest:${n.chestFlag}`);
    for (const name of Object.keys(m.entrances ?? {})) if (name.includes('_anchor_')) out.push(`anchor:${name}`);
  }
  const guard = [...input.maps.values()].flatMap((m) => m.npcs).find((n) => n.chestFlag && `${n.chestFlag}_GUARD` === input.site.boss);
  return guard ? out.filter((t) => t !== `boss:${input.site.boss}`) : out;
}

export function s3(input: SiteSolverInput): string[] {
  const out: string[] = [];
  for (const m of input.maps.values()) {
    for (const t of m.transitions) {
      const inside = input.maps.get(t.targetMap);
      const ents = inside ? new Set(Object.keys(inside.entrances ?? {})) : input.outsideEntrances(t.targetMap);
      if (!ents) out.push(`${m.id} (${t.x},${t.y}): no map ${t.targetMap}`);
      else if (t.targetEntrance !== undefined && !ents.has(t.targetEntrance)) out.push(`${m.id} (${t.x},${t.y}): ${t.targetMap} has no entrance ${t.targetEntrance}`);
    }
  }
  return out;
}

/** S5: every floor's transitions (with every flag) lead to a floor with a way out. */
export function s5(input: SiteSolverInput): string[] {
  const doorMaps = new Set([...input.maps.values()].filter((m) => m.transitions.some((t) => !input.maps.has(t.targetMap))).map((m) => m.id));
  const out: string[] = [];
  for (const id of input.maps.keys()) {
    const seen = new Set([id]);
    const queue = [id];
    for (let i = 0; i < queue.length; i++) {
      for (const t of input.maps.get(queue[i])!.transitions) {
        if (input.maps.has(t.targetMap) && !seen.has(t.targetMap)) { seen.add(t.targetMap); queue.push(t.targetMap); }
      }
    }
    if (![...seen].some((m) => doorMaps.has(m))) out.push(`${id}: no path to a floor with a door`);
  }
  return out;
}

/** The site flags the site's maps read (S4): gates, transitions, patches, encounters, NPC presence, lever needs. */
export function siteReadFlags(maps: ReadonlyMap<string, MapData>): string[] {
  const out = new Set<string>();
  const add = (f: string | undefined): void => { if (f && SITE_FLAG.test(f)) out.add(f); };
  const flagged = (o: { requiredFlag?: string; requiredFlags?: string[] }): void => { add(o.requiredFlag); (o.requiredFlags ?? []).forEach(add); };
  const display = new Set([...maps.values()].flatMap((m) => [...(m.sequences ?? []).flatMap((q) => q.stepFlags ?? []),
    ...blinkFlagNames(m)]));                                   // CS-3: a warden's blink is drawing and a hazard, no gate
  for (const m of maps.values()) {
    (m.keyItemGates ?? []).forEach(flagged);
    m.transitions.forEach(flagged);
    (m.scriptedEncounters ?? []).forEach(flagged);
    (m.patches ?? []).forEach((p) => add(p.flag));
    m.npcs.forEach((n) => { add(n.showIf); add(n.hideIf); });
    (m.inspect ?? []).forEach((c) => add(c.requiredFlag));
    (m.conveyors ?? []).forEach((c) => add(c.requiredFlag));   // CS-3: the points
  }
  return [...out].filter((f) => !display.has(f)).sort();     // CS-2 fix2 (L26): a lit stone's flag is drawing only
}

