/**
 * Validator of `weapon-motion.yaml` `sharedRod` (the user's ruling, 2026-12-21): how a weapon of a hold group is held
 * at a class's one base rod when the group has no drawn copy. Per group: `mid` (the fist's place along the weapon, 0
 * to 1), `upright` / `level` (animations of `weaponHands.animations`; none in both), `copy` (families of that group
 * whose holders keep a drawn copy on sheets A, W, D). The importer applies it (assets-src/gen/hero_hw_newgroups.py);
 * tests/data/sharedRod.test.ts holds the atlas to it.
 */
import { HOLD_GROUPS } from '../types/weapons.js';

type Need = (ok: boolean, msg: string) => void;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const KEYS = ['mid', 'upright', 'level', 'copy'];

export function validateSharedRod(s: unknown, groups: Record<string, string[]> | undefined,
  animations: Record<string, unknown> | undefined, need: Need): void {
  need(isObj(s), 'sharedRod: expected an object');
  for (const [name, row] of Object.entries(s as Record<string, unknown>)) {
    const at = `sharedRod.${name}`;
    need(HOLD_GROUPS.includes(name as typeof HOLD_GROUPS[number]), `${at}: unknown hold group`);
    need(isObj(row), `${at}: expected an object`);
    const r = row as Record<string, unknown>;
    for (const k of Object.keys(r)) need(KEYS.includes(k), `${at}.${k}: unknown key`);
    if (r.mid !== undefined) need(typeof r.mid === 'number' && r.mid >= 0 && r.mid <= 1, `${at}.mid: expected a number from 0 to 1`);
    const turned = new Set<string>();
    for (const k of ['upright', 'level'] as const) {
      if (r[k] === undefined) continue;
      need(Array.isArray(r[k]) && (r[k] as unknown[]).length > 0, `${at}.${k}: expected a list of animations`);
      for (const a of r[k] as unknown[]) {
        need(typeof a === 'string' && animations !== undefined && Object.prototype.hasOwnProperty.call(animations, a),
          `${at}.${k}: ${String(a)} is no animation of weaponHands.animations`);
        need(!turned.has(a as string), `${at}: ${String(a)} is both upright and level`);
        turned.add(a as string);
      }
    }
    if (r.copy !== undefined) {
      need(Array.isArray(r.copy) && (r.copy as unknown[]).length > 0, `${at}.copy: expected a list of families`);
      for (const f of r.copy as unknown[]) {
        need(typeof f === 'string' && (groups?.[name] ?? []).includes(f), `${at}.copy: ${String(f)} is no family of the ${name} group`);
      }
    }
  }
}
