/**
 * PT3-B4 (docs/PLAYTEST_PT3_PLAN.md R6, "Hint audit"): every step of the herb chain has a pointer line, on the
 * compiled maps: the crown (Marsh Cave) -> the Western Keep's king -> the crystal eye -> Matoya -> the herb -> the
 * sleeping prince. Each line is found by map, NPC id and dialog condition (`default` = the unconditioned entry), or
 * in a cutscene's dialog steps. KEEP (playtest 2026-12-03): the Western Keep is a ruin with no residents, so the
 * keep's pointer is the false king's own line (the crown); since CS-L342 (rule 45) Astos's defeat names no next step:
 * Elfheim's people and Matoya herself point the eye to her.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

type Dialog = { condition?: string; text: string[] };
type Npc = { id: string; dialog?: Dialog[]; requiredItem?: string };
const DIR = 'assets/maps/ai';
const CUTSCENES = parse(readFileSync('assets/data/cutscenes.yaml', 'utf-8')) as Array<{
  id: string; steps: Array<{ type: string; text?: string }> }>;

function npc(map: string, id: string): Npc {
  const npcs = (parse(readFileSync(`${DIR}/${map}.yaml`, 'utf-8')) as { npcs?: Npc[] }).npcs ?? [];
  const found = npcs.find((n) => n.id === id);
  if (!found) throw new Error(`${map}: no NPC ${id}`);
  return found;
}

/** the text of one dialog entry, joined */
function line(map: string, id: string, condition: string): string {
  const entry = (npc(map, id).dialog ?? []).find((d) => (d.condition ?? 'default') === condition);
  if (!entry) throw new Error(`${map}:${id}: no dialog entry '${condition}'`);
  return entry.text.join(' ');
}

/** the dialog steps of one cutscene, joined */
function scene(id: string): string {
  const found = CUTSCENES.find((c) => c.id === id);
  if (!found) throw new Error(`no cutscene ${id}`);
  return found.steps.filter((s) => s.type === 'dialog').map((s) => s.text ?? '').join(' ');
}

/** [step, map, npc, condition, the patterns its line must hold] */
const HINTS: [string, string, string, string, RegExp[]][] = [
  ['the crown -> the keep (Elfheim)', 'elfheim', 'elfheim_marsh_hint', 'default', [/Western Keep/, /crown/, /Marsh Cave/]],
  ['the crown found -> the keep (Elfheim)', 'elfheim', 'elfheim_marsh_hint', 'MARSH_GUARD_DEFEATED', [/Western Keep/]],
  ['the keep king asks for the crown', 'western-keep-2f', 'false_king', 'default', [/crown/, /Marsh Cave/]],
  ['the eye -> Matoya (Elfheim)', 'elfheim', 'elfheim_matoya_hint', 'item:crystal_eye', [/eye/, /Matoya/]],
  ['Matoya: her crystal eye was stolen', 'matoya-cave', 'matoya', 'default', [/eye/, /thief|stole/]],
  ['Matoya: the herb -> the prince', 'matoya-cave', 'matoya', 'A1_O_HERB_GIVEN', [/prince/, /herb/]],
  ['the chamber nurse: Matoya\'s herb', 'elfheim-castle-chamber', 'elfheim_nurse', 'default', [/herb/, /Matoya/]],
];

describe('PT3-B4: the herb chain has a pointer at every step', () => {
  for (const [step, map, id, condition, patterns] of HINTS) {
    it(`${step} (${map}:${id}, ${condition})`, () => {
      const text = line(map, id, condition);
      for (const p of patterns) expect(text, `${map}:${id} ${condition}`).toMatch(p);
    });
  }

  // CS-L331 (classic playtest 2026-12-12, rule 45): no explicit next step after a boss. Astos's scene shows the eye
  // and says nothing of Matoya; Elfheim's line (above, item:crystal_eye) and Matoya's own stolen eye point the way.
  it('the eye at the keep: Astos\'s postVictoryCutscene shows the eye and does not name Matoya', () => {
    const text = scene('elf_astos_unmasked');
    expect(text).toMatch(/eye/);
    expect(text).not.toMatch(/Matoya|Cornelia/);
  });

  it('each hand-over takes its item (crown, eye, herb)', () => {
    expect(npc('western-keep-2f', 'false_king').requiredItem).toBe('crown');
    expect(npc('matoya-cave', 'matoya').requiredItem).toBe('crystal_eye');
    expect(npc('elfheim-castle-chamber', 'elfheim_prince').requiredItem).toBe('herb');
  });
});
