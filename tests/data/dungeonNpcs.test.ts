/**
 * CS-L330 (classic playtest 2026-12-12, rule 44; docs/CLASSIC_SITES_PLAN.md "Classic playtest fix (2026-12-12)"):
 * The original's dungeons are hostile places, so no NPC stands in a main-quest dungeon past its entryway. Every non-chest NPC
 * on the compiled dungeon maps the game plays must be on the allowlist below, with its kind and reason:
 * - `boss`: a scripted encounter's NPC on the same map (the fight starts on it);
 * - `robot` / `mermaid`: the user's exceptions (the Sky Castle's and the Waterfall's robots, the Sea Shrine's sea folk);
 * - `creature`: a beast, not a person (the Western Keep's bats);
 * - `object`: a talk-only thing (`sprite: none`: the bier, the ice shelf, the Mirage console;
 *   since CS-L341 the Evil Eye is a step fight with no NPC);
 * - `statue`: a stone figure that works a mechanism (the Citadel's steward, the Past temple's acolytes);
 * - `story`: an actor the quest needs (the captive princess, the false king, the time keeper, the earth crystal's
 *   shade);
 * - `entry`: a person in the dungeon's entry room, by the door (inside the rects of ENTRY_ROOMS).
 * Cardia Deep is a dragon village (excluded), but its warrens must hold nobody. Town-like maps (the Dwarf hall,
 * Matoya's and Sarda's caves, the Giant's tunnel) and the Classic optional sites are out of scope.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';
import type { MapData, MapNPC } from '../../src/types/index.js';

type Kind = 'boss' | 'robot' | 'mermaid' | 'creature' | 'object' | 'statue' | 'story' | 'entry';
type Rect = [number, number, number, number];

const range = (p: string, a: number, b: number): string[] => Array.from({ length: b - a + 1 }, (_, i) => `${p}${a + i}`);
const DUNGEON_MAPS = [
  'temple-of-fiends', ...range('marsh-cave-b', 1, 3), 'western-keep-1f', 'western-keep-2f',
  ...range('cavern-earth-b', 1, 5), ...range('gurgu-b', 1, 5), ...range('ice-cavern-b', 1, 3), 'waterfall-cave',
  ...range('sea-shrine-b', 1, 5), 'mirage-1f', 'mirage-2f', 'mirage-3f',
  ...['1f', '2f', '3f', '4f', '5f'].map((f) => `sky-castle-${f}`), ...range('past-temple-', 1, 5), 'past-chaos',
  'citadel-1f', 'citadel-2f', 'citadel-3f',
];

/** The entry room of a dungeon's ground floor: the cells by the door where a person may stand (inclusive rects). */
const ENTRY_ROOMS: Record<string, Rect[]> = {
  'marsh-cave-b1': [[22, 35, 41, 43], [31, 44, 32, 49]],     // the south bank and the bank up to the fens
  'cavern-earth-b1': [[15, 27, 32, 33], [22, 34, 25, 41]],   // the mouth hall and the mouth passage
  'ice-cavern-b1': [[15, 30, 24, 39]],                       // the clear ice before the mouth, and the mouth
};

const ALLOW: Record<string, [Kind, string]> = {
  'temple-of-fiends:garland': ['boss', 'Garland'],
  'temple-of-fiends:captive_princess': ['story', 'the princess Garland holds'],
  'temple-of-fiends:hour_keeper': ['story', 'the keeper who opens the time gate to the Temple of the Past (S29)'],
  'marsh-cave-b1:elf_d_fenwarden': ['entry', 'the fenwarden on the south bank, by the way in'],
  'marsh-cave-b3:elf_d_bier': ['boss', 'the crown on its bier wakes the keepers'],
  'western-keep-1f:keep_bat_courtyard': ['creature', 'a bat of the ruin'],
  'western-keep-1f:keep_bat_hall': ['creature', 'a bat of the ruin'],
  'western-keep-2f:keep_bat_west_gallery': ['creature', 'a bat of the ruin'],
  'western-keep-2f:keep_bat_east_gallery': ['creature', 'a bat of the ruin'],
  'western-keep-2f:false_king': ['story', 'Astos in his disguise (sheet false_king, CS-L340): he takes the crown'],
  'western-keep-2f:astos': ['boss', 'Astos: the crown cutscene\'s `fight: astos` starts his fight at once (CS-L340)'],
  'cavern-earth-b1:ert_d_prospector': ['entry', 'a prospector in the mouth hall'],
  'cavern-earth-b3:ert_d_vampire': ['boss', 'the Vampire'],
  'cavern-earth-b5:ert_d_lich': ['boss', 'the Rime Sovereign'],
  'cavern-earth-b5:ert_d_altar_shade': ['story', 'his shade gives the earth crystal back its light'],
  'gurgu-b5:ashen_queen': ['boss', 'the Ashen Queen'],
  'ice-cavern-b1:fir_d2_cutter': ['entry', 'Brannoc the ice-cutter, before the mouth: the shelf clue'],
  'ice-cavern-b2:fir_d2_shelf': ['object', 'the ice shelf, struck to open the hidden stair'],
  'waterfall-cave:automaton': ['robot', 'the robot who gives the cube'],
  'sea-shrine-b1:wat_d_elder': ['mermaid', 'the sea folk'],
  'sea-shrine-b1:wat_d_tide_hint': ['mermaid', 'the sea folk'],
  'sea-shrine-b1:wat_d_storm_hint': ['mermaid', 'the sea folk'],
  'sea-shrine-b1:wat_d_singer': ['mermaid', 'the sea folk'],
  'sea-shrine-b5:wat_d_sovereign': ['boss', 'the Drowned Sovereign'],
  'mirage-3f:mirage_console': ['object', 'the console that takes the cube'],
  'sky-castle-1f:wnd_sentry_hub': ['robot', 'a sentry robot'],
  'sky-castle-2f:wnd_sentry_east': ['robot', 'a sentry robot'],
  'sky-castle-3f:wnd_ancient_archive': ['robot', 'an ancient robot'],
  'sky-castle-4f:wnd_ancient_stoker': ['robot', 'an ancient robot'],
  'sky-castle-5f:hollow_seraph': ['boss', 'the Hollow Seraph'],
  'past-temple-1:past_lich': ['boss', 'the Rime Sovereign of the past'],
  'past-temple-2:ward_hub': ['statue', "a stone acolyte: its palms work the west arm's ward"],
  'past-temple-2:ward_west': ['statue', "a stone acolyte: it lifts the north arm's ward"],
  'past-temple-2:past_ashen_queen': ['boss', 'the Ashen Queen of the past'],
  'past-temple-3:past_drowned_sovereign': ['boss', 'the Drowned Sovereign of the past'],
  'past-temple-4:past_hollow_seraph': ['boss', 'the Hollow Seraph of the past'],
  'past-temple-5:past_death_eye': ['boss', 'the Death Eye'],
  'past-chaos:past_chaos': ['boss', 'Chaos'],
  'citadel-1f:stone_steward': ['statue', 'the stone steward whose crown wakes the throne'],
  'citadel-3f:trial_guardian': ['boss', "the citadel's guardian"],
};

const load = (id: string): MapData => parse(readFileSync(`assets/maps/ai/${id}.yaml`, 'utf-8')) as MapData;
const isChest = (n: MapNPC): boolean => n.sprite === 'chest' || n.chestItem !== undefined
  || (n as MapNPC & { chestGold?: number }).chestGold !== undefined;
const inRects = (x: number, y: number, rects: Rect[]): boolean =>
  rects.some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);

/** Why each non-chest NPC of the map breaks rule 44 against `allow`, '' for none. */
function offenders(map: MapData, allow: Record<string, [Kind, string]>, entry: Record<string, Rect[]>): string[] {
  const out: string[] = [];
  const bosses = new Set((map.scriptedEncounters ?? []).map((e) => e.npc).filter(Boolean));
  for (const n of map.npcs.filter((q) => !isChest(q))) {
    const key = `${map.id}:${n.id}`;
    const row = allow[key];
    if (!row) { out.push(`${key} (${n.sprite} at ${n.x},${n.y}): a person past the entryway`); continue; }
    const [kind] = row;
    const ok = kind === 'boss' ? bosses.has(n.id)
      : kind === 'robot' ? n.sprite.startsWith('robot_')
        : kind === 'mermaid' ? n.sprite === 'mermaid'
          : kind === 'creature' ? n.sprite === 'bat'
            : kind === 'object' ? n.sprite === 'none'
              : kind === 'entry' ? inRects(n.x, n.y, entry[map.id] ?? [])
                : true;   // statue, story: by review (the reasons above)
    if (!ok) out.push(`${key}: allowlisted as ${kind}, but is not one`);
  }
  return out;
}

describe('CS-L330: no NPCs past a dungeon\'s entryway', () => {
  const maps = DUNGEON_MAPS.map(load);

  for (const m of maps) {
    it(`${m.id}: every NPC is a boss, a robot, a mermaid, a creature, a thing, a statue, a story actor or by the door`, () => {
      expect(offenders(m, ALLOW, ENTRY_ROOMS)).toEqual([]);
    });
  }

  it('every allowlist row names an NPC that exists, with a reason', () => {
    const have = new Set(maps.flatMap((m) => m.npcs.map((n) => `${m.id}:${n.id}`)));
    for (const [k, [, why]] of Object.entries(ALLOW)) {
      expect(have.has(k), k).toBe(true);
      expect(why.length, k).toBeGreaterThan(3);
    }
  });

  it('Cardia Deep: nobody stands in the warrens (its village is a town)', () => {
    const cd = load('cardia-deep');
    const rects = (cd.encounterZones ?? []).find((z) => z.id === 'ord_deep_warrens')!.rects as Rect[];
    expect(rects.length).toBeGreaterThan(0);
    expect(cd.npcs.filter((n) => !isChest(n) && inRects(n.x, n.y, rects)).map((n) => n.id)).toEqual([]);
  });

  it('RED: a person deep in a dungeon, or an allowlisted one moved off its kind, is caught', () => {
    const m = load('marsh-cave-b2');
    const hermit = { id: 'hermit', sprite: 'old_man', x: 21, y: 27, dialog: ['Hello.'] } as MapNPC;
    expect(offenders({ ...m, npcs: [...m.npcs, hermit] }, ALLOW, ENTRY_ROOMS)).toEqual([
      'marsh-cave-b2:hermit (old_man at 21,27): a person past the entryway']);
    const b1 = load('marsh-cave-b1');
    const moved = b1.npcs.map((n) => (n.id === 'elf_d_fenwarden' ? { ...n, x: 7, y: 25 } : n));
    expect(offenders({ ...b1, npcs: moved }, ALLOW, ENTRY_ROOMS)).toEqual([
      'marsh-cave-b1:elf_d_fenwarden: allowlisted as entry, but is not one']);
  });
});
