/**
 * `npm run travel [-- --json FILE] [--only id,id]` (docs/STEPS_ORIG_PLAN.md 3.2): every leg and dungeon row of
 * `assets/data/orig-travel.yaml` with the original's figure, its window, the game's value and OK / OUT (an enforced OUT row
 * exits 1).
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { loadQuestWorld } from '../src/progression/questData.js';
import { createQuestContext } from '../src/progression/questProofs.js';
import { loadTravelTargets, travelRows } from '../src/progression/travelTargets.js';

const args = process.argv.slice(2);
const flag = (name: string): string | undefined => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};
const root = resolve(process.cwd());
const ctx = createQuestContext(loadQuestWorld({ root }));
const targets = loadTravelTargets(root);
const only = flag('--only') ? new Set(flag('--only')!.split(',')) : undefined;
const rows = travelRows(ctx, targets, only);
const win = (w: [number, number]): string => (w[1] === Infinity ? `>= ${w[0]}` : `${w[0]}-${w[1]}`);
for (const r of rows) {
  const ratio = r.value !== null && r.orig ? (r.value / r.orig).toFixed(2) : '-';
  const state = r.exempt ? 'EXEMPT' : r.ok ? 'OK' : r.enforce ? 'OUT' : 'out (not enforced)';
  const btl = r.battles !== undefined ? ` battles ${r.battles.toFixed(2)}` : '';
  console.log(`${r.kind.padEnd(6)} ${r.id.padEnd(24)} orig ${String(r.orig).padStart(5)} window ${win(r.window).padEnd(10)} ` +
    `game ${String(r.value ?? 'none').padStart(5)} (${ratio}x) ${state}${btl}${r.detail ? `  ${r.detail}` : ''}`);
}
const json = flag('--json');
if (json) {
  mkdirSync(dirname(json), { recursive: true });
  writeFileSync(json, `${JSON.stringify(rows, null, 2)}\n`);
}
const bad = rows.filter((r) => r.enforce && !r.ok);
console.log(`travel: ${rows.length} rows, ${rows.filter((r) => r.ok).length} in window, ${bad.length} enforced OUT`);
process.exitCode = bad.length ? 1 : 0;
