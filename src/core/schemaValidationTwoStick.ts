/**
 * Validator of weapon-motion.yaml `twoStick` (D-HW45, the two-stick nunchaku): known families, a positive link step,
 * the hang's three distances, and per tuck class two angle indices on the 32-angle grid and two points in the cell.
 */
import { WEAPON_FAMILIES } from '../types/weapons.js';

const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);
const isPoint = (v: unknown): boolean => Array.isArray(v) && v.length === 2 && v.every((n) => isNum(n) && n >= 0 && n <= 160);
const isAngle = (v: unknown): boolean => Number.isInteger(v) && (v as number) >= 0 && (v as number) < 32;

export function validateTwoStick(t: unknown, need: (ok: boolean, msg: string) => void): void {
  need(isObj(t), 'twoStick: expected an object');
  const tt = t as Record<string, unknown>;
  for (const k of Object.keys(tt)) need(['families', 'coiled', 'step', 'hang', 'tuck', 'swing'].includes(k), `twoStick.${k}: unknown key`);
  need(Array.isArray(tt.families) && tt.families.every((f) => (WEAPON_FAMILIES as readonly unknown[]).includes(f)),
    'twoStick.families: expected known families');
  // pass RA E8: the chain families that show their coiled `rest` frame at the grip instead (the whip)
  need(tt.coiled === undefined || (Array.isArray(tt.coiled) && tt.coiled.every((f) => (WEAPON_FAMILIES as readonly unknown[]).includes(f))),
    'twoStick.coiled: expected known families');
  need(isNum(tt.step) && tt.step >= 1, 'twoStick.step: expected a number >= 1');
  const h = tt.hang;
  need(isObj(h) && ['forward', 'drop', 'clear'].every((k) => isNum(h[k]) && (h[k] as number) >= 0),
    'twoStick.hang: expected {forward, drop, clear}, numbers >= 0');
  const sw = tt.swing;
  need(sw === undefined || (isObj(sw) && isNum(sw.lag) && sw.lag >= 0 && sw.lag <= 16 && isNum(sw.sag) && sw.sag >= 0
    && isNum(sw.chain) && sw.chain >= 1 && isNum(sw.minTurn) && sw.minTurn >= 1),
    'twoStick.swing: expected {lag (0-16 angle steps), sag (>= 0), chain (px >= 1), minTurn (steps >= 1)}');
  const heads = isObj(sw) ? sw.heads : undefined;
  need(heads === undefined || (isObj(heads) && Object.values(heads).every((row) => isObj(row)
    && Object.entries(row).every(([f, a]) => /^mv_\w+_[kb]\d+$/.test(f) && Number.isInteger(a) && (a as number) >= 0 && (a as number) < 32))),
    'twoStick.swing.heads: expected {class: {move frame (mv_<move>_k<n> | _b<n>): angle index 0-31}}');
  if (tt.tuck === undefined) return;
  need(isObj(tt.tuck), 'twoStick.tuck: expected an object');
  const k = tt.tuck as Record<string, unknown>;
  need(Array.isArray(k.frames) && k.frames.every((f) => typeof f === 'string'), 'twoStick.tuck.frames: expected frame names');
  need(isObj(k.classes), 'twoStick.tuck.classes: expected an object');
  for (const [id, c] of Object.entries(k.classes as Record<string, unknown>)) {
    need(isObj(c) && isAngle(c.hold) && isAngle(c.a) && isPoint(c.pit) && isPoint(c.stick),
      `twoStick.tuck.classes.${id}: expected {hold, a} (angle indices 0-31) and {pit, stick} ([x, y] cell px)`);
  }
}
