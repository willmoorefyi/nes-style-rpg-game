/**
 * Pass HW, D-HW42 / D-HW42b: the classes imported from rod copies. Their sheet has no sword hold table of its own
 * (`bladeHold.families` empty, every family a hold group read from the drawn rods), so the rules of the solved holds
 * (midGrip angles, carryGrip, the staff arc) do not bind them.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

interface Sheet { bladeHold?: { families: string[] } }

export function rodClasses(root = process.cwd()): string[] {
  const a = JSON.parse(readFileSync(join(root, 'assets/sprites/battle-characters-ai.json'), 'utf8')) as { sheets: Record<string, Sheet> };
  return Object.keys(a.sheets).filter((k) => k.endsWith('@hw') && a.sheets[k].bladeHold?.families.length === 0)
    .map((k) => k.slice(0, -3));
}

export const isRodClass = (cls: string): boolean => rodClasses().includes(cls);
