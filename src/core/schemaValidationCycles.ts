/**
 * Validator of weapon-motion.yaml `cycles` (D-HW48): the walk's and the run's frame time (whole 60 fps frames a key)
 * and `runFromWalk`, the share of the walk's frame time a run played on the walk keys takes (a sheet with no run
 * key; src/scenes/battle/weapon/heroCycles.ts). The aliased run must come out faster than the walk.
 */
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isFrames = (v: unknown): v is number => Number.isInteger(v) && (v as number) > 0;

export function validateCycles(c: unknown, need: (ok: boolean, msg: string) => void): void {
  need(isObj(c), 'cycles: expected an object');
  const cc = c as Record<string, unknown>;
  for (const k of Object.keys(cc)) need(['walk', 'run', 'runFromWalk'].includes(k), `cycles.${k}: unknown key`);
  need(isFrames(cc.walk), 'cycles.walk: expected a positive whole number of frames');
  need(isFrames(cc.run), 'cycles.run: expected a positive whole number of frames');
  const r = cc.runFromWalk;
  need(typeof r === 'number' && r > 0 && r < 1, 'cycles.runFromWalk: expected a number in (0, 1)');
  need(Math.max(1, Math.round((cc.walk as number) * (r as number))) < (cc.walk as number),
    'cycles.runFromWalk: the run played on the walk keys must be faster than the walk');
}
