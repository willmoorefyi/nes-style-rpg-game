/**
 * `npm run sites:walk [-- --only cs01,cs03] [--port 5199] [--url http://...] [--shots DIR]` (CS-1L, lesson L8;
 * docs/CLASSIC_SITES_PLAN.md 18): the fresh-save browser walkthrough of every site. Not a vitest test (it plays the
 * real game in Chromium, about a minute a site); it starts its own dev server on `--port` unless `--url` names one.
 *
 * Per site: the door scenario of debug-scenarios.yaml (a field start at the site's first door, holding no site flag:
 * checked in the scenario and in the game), the party raised and random fights off (the route, not the balance, is
 * under test). Then the solver's witness route (src/sites/siteRoute.ts), key by key, each step checked against the
 * cell, map and flags the solver expects: in at the door, every lever and plate, out on the world to another door
 * where the route needs it, the boss fight (paged through); a save in slot 1 and a load from the title after a page
 * reload, back on the same cell with the same flags; the route out through a door; back in, and EXIT (the field
 * spell's travel) lands on the map's `exit`. Prints one line per site; exit 1 when any step fails.
 */
import { mkdirSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';
import { createServer, type ViteDevServer } from 'vite';
import { canEnter, type FieldState } from '../src/systems/fieldRules.js';
import { SITE_FLAG } from '../src/core/GameFlags.js';
import { loadSiteRepo, solverInput, type SiteRepo } from '../src/sites/siteLoad.js';
import { siteRoute, type RouteStep } from '../src/sites/siteRoute.js';
import type { MapData, SiteData } from '../src/types/index.js';
import { StateDiff } from './sitesWalkState.js';
import { castExit, loadSlot1, now, openBrowser, ready, saveSlot1, settle, settleFlags, tap, title, until, walkBoosts, walkHeal, type FieldNow, type Page } from './sitesWalkBrowser.js';

const args = process.argv.slice(2);
const opt = (k: string): string | undefined => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const only = opt('--only') ? new Set(opt('--only')!.split(',')) : null;
const port = Number(opt('--port') ?? 5199);
const shots = opt('--shots');
const KEY: Record<string, string> = { '0,1': 'ArrowDown', '0,-1': 'ArrowUp', '-1,0': 'ArrowLeft', '1,0': 'ArrowRight' };
const DIRS = [[0, 1], [0, -1], [-1, 0], [1, 0]] as const;

class WalkError extends Error {}
/** CS-2 fix2 (L26): a site's display flags (a lit moon stone, CS-5's marked cracks): the game's, never a route's. */
const displayFlags = (repo: SiteRepo, site: { maps: { id: string }[] }): Set<string> => new Set(site.maps.flatMap((m) =>
  [...(repo.map(m.id)?.sequences ?? []).flatMap((q) => q.stepFlags ?? []), ...(repo.map(m.id)?.cracks ?? []).flatMap((k) => [...(k.flags ?? []), ...(k.brokenFlag ? [k.brokenFlag] : [])])]));
const siteFlags = (s: FieldNow): string[] => s.flags.filter((f) => SITE_FLAG.test(f)).sort();

/** The door scenario: a field start on the door's map at its spot or entrance, with no site flag. */
function doorScenario(site: SiteData, door: number): string {
  const d = site.doors[door];
  const all = parse(readFileSync('assets/data/debug-scenarios.yaml', 'utf-8')) as Array<Record<string, unknown>>;
  const s = all.find((x) => x.mode === 'field' && x.map === d.map && (x.spot === d.spot && d.spot !== undefined || x.entrance === d.entrance)
    && !((x.flags as string[] | undefined) ?? []).some((f) => SITE_FLAG.test(f)));
  if (!s) throw new WalkError(`no door scenario for ${site.id} at ${d.map}:${d.entrance}`);
  return String(s.id);
}

/** A walk outside the site (the world, a town) to `to` by the game's rules, carrying the site's `needs` (CS-6: oxyale). */
function plan(map: MapData, flags: string[], from: { x: number; y: number }, to: { x: number; y: number }, items: readonly string[] = []): string[] {
  const state: FieldState = { flags: new Set(flags), items: new Set(items), mode: 'walking', vehicles: [] };
  const warps = new Set(map.transitions.map((t) => `${t.x},${t.y}`));
  const prev = new Map<string, [string, string] | null>([[`${from.x},${from.y}`, null]]);
  const queue = [[from.x, from.y]];
  for (let i = 0; i < queue.length; i++) {
    const [x, y] = queue[i];
    if (x === to.x && y === to.y) break;
    for (const [dx, dy] of DIRS) {
      const k = `${x + dx},${y + dy}`;
      const goal = x + dx === to.x && y + dy === to.y;
      if (prev.has(k) || (warps.has(k) && !goal) || !canEnter(map, { x: x + dx, y: y + dy }, 'walking', state)) continue;
      prev.set(k, [`${x},${y}`, KEY[`${dx},${dy}`]]);
      queue.push([x + dx, y + dy]);
    }
  }
  const out: string[] = [];
  for (let k = `${to.x},${to.y}`, p = prev.get(k); p; k = p[0], p = prev.get(k)) out.unshift(p[1]);
  if (!prev.has(`${to.x},${to.y}`)) throw new WalkError(`no walk on ${map.id} from (${from.x},${from.y}) to (${to.x},${to.y})`);
  return out;
}

const moved = (a: FieldNow, b: FieldNow): boolean =>
  b.map !== a.map || b.dialog || b.scene !== 'exploration' || (b.cell !== null && (b.cell.x !== a.cell!.x || b.cell.y !== a.cell!.y));

/** Walks the keys on the current map, each step checked (retried while a hold-off eats it); the last may take a
 *  transition, open a dialog or start a fight. */
async function walkKeys(page: Page, keys: string[]): Promise<FieldNow> {
  let s = await now(page);
  for (const k of keys) {
    const before = s;
    for (let tries = 0; tries < 4 && s === before; tries++) {         // a press during a hold-off (a map entry) is lost
      await tap(page, k);
      const n = await until(page, (m) => moved(before, m), 1200);
      if (moved(before, n)) s = n;
    }
    if (s === before) throw new WalkError(`${k} from ${before.map} (${before.cell?.x},${before.cell?.y}) did nothing`);
  }
  return s;
}

/** Plays one route step (the party healed first) and checks the field ends where the solver says. */
async function play(page: Page, step: RouteStep, repo: SiteRepo, site: SiteData): Promise<void> {
  await walkHeal(page); let s = await now(page);                  // CS-3: a gaze lane drains HP (the walk tests routes)
  const a = step.act;
  if (a.kind === 'use') {
    await tap(page, KEY[`${a.dx},${a.dy}`]);                   // turn to the lever (its wall blocks the step)
    await until(page, () => false, 250);
    await page.keyboard.press('Enter');
    await until(page, (n) => n.dialog, 1500);
    s = (await settle(page)) ?? s;
  } else if (a.kind === 'step') {
    const before = s;
    s = await walkKeys(page, [KEY[`${a.dx},${a.dy}`]]);
    const jump = before.cell !== null && Math.abs(step.to.x - before.cell.x) + Math.abs(step.to.y - before.cell.y) !== 1;
    if (step.to.map !== before.map || s.map !== before.map || jump) {   // CS-2: a same-map transition reloads the map
      if (s.dialog) await settle(page); s = await until(page, (n) => n.map === step.to.map && n.scene === 'exploration' && n.cell !== null
        && n.cell.x === step.to.x && n.cell.y === step.to.y, 8000 + 200 * Math.abs(step.to.x - (before.cell?.x ?? 0)) + 200 * Math.abs(step.to.y - (before.cell?.y ?? 0)));   // a long slide
      await until(page, () => false, 300);
    }
    s = (await settle(page)) ?? s;
  } else {
    const from = s;
    await walkKeys(page, [KEY[`${a.from.x - from.cell!.x},${a.from.y - from.cell!.y}`]]);
    const d = site.doors[a.door];
    const out = await until(page, (n) => n.map === d.map && n.scene === 'exploration' && n.cell !== null, 8000);
    if (out.map !== d.map) throw new WalkError(`the way out at ${a.from.map} (${a.from.x},${a.from.y}) did not reach ${d.map}`);
    await until(page, () => false, 300);
    const map = repo.map(d.map)!;
    const here = (await settle(page))!;
    const door = map.transitions.find((t) => t.targetMap === d.target && t.targetEntrance === d.targetEntrance);
    if (!door) throw new WalkError(`no transition on ${out.map} into ${d.target}:${d.targetEntrance}`);
    await walkKeys(page, plan(map, here.flags, here.cell!, door, site.needs));
    s = await until(page, (n) => n.map === step.to.map && n.cell !== null && n.cell.x === step.to.x && n.cell.y === step.to.y, 8000);
    s = (await settle(page)) ?? s;
  }
  const want = step.to;
  if (!want.flags.every((f) => s.flags.includes(f))) s = await settleFlags(page, want.flags);   // a fight still starting
  const okCell = s.map === want.map && s.cell?.x === want.x && s.cell?.y === want.y;
  const shown = displayFlags(repo, site);
  const okFlags = want.flags.every((f) => s.flags.includes(f))
    && siteFlags(s).every((f) => want.flags.includes(f) || f.startsWith('CHEST_') || shown.has(f));
  if (!okCell || !okFlags) {
    throw new WalkError(`after ${a.kind} expected ${want.map} (${want.x},${want.y}) [${want.flags.join(' ')}], got ${s.map} `
      + `(${s.cell?.x},${s.cell?.y}) [${siteFlags(s).join(' ')}] in ${s.scene}`);
  }
}

async function shot(page: Page, site: string, name: string): Promise<void> {
  if (!shots) return;
  await until(page, () => false, 700);                         // past a fade
  mkdirSync(`${shots}/${site}`, { recursive: true });
  await page.screenshot({ path: `${shots}/${site}/${name}.png` });
}

async function walkSite(page: Page, base: string, repo: SiteRepo, site: SiteData, log: (m: string) => void): Promise<string> {
  const input = solverInput(repo, site);
  if (typeof input === 'string') throw new WalkError(input);
  const route = siteRoute(input);
  if (typeof route === 'string') throw new WalkError(route);
  const scenario = doorScenario(site, route.door);
  const url = `${base}/?mute=1&scenario=${scenario}`;
  await page.goto(`${base}/?mute=1`);                         // a fresh save: no slot, no stored settings
  await ready(page);
  await page.evaluate<void>(`localStorage.clear()`);
  await page.goto(url);
  await title(page, 'debug');
  let s = await until(page, (n) => n.scene === 'exploration' && n.cell !== null, 15000);
  if (siteFlags(s).length) throw new WalkError(`the scenario ${scenario} starts with site flags ${siteFlags(s).join(' ')}`);
  await walkBoosts(page);
  await shot(page, site.id, '00_door');
  const d = site.doors[route.door];
  const doorMap = repo.map(d.map)!;
  const door = doorMap.transitions.find((t) => t.targetMap === d.target && t.targetEntrance === d.targetEntrance)!;
  await walkKeys(page, plan(doorMap, s.flags, s.cell!, door, site.needs));
  s = await until(page, (n) => n.map === route.start.map && n.cell?.x === route.start.x && n.cell?.y === route.start.y, 8000);
  if (s.map !== route.start.map) throw new WalkError(`the door did not lead to ${route.start.map}`);
  let mechanics = 0;
  const diff = new StateDiff(site.maps.map((m) => m.id), siteFlags(await now(page)), displayFlags(repo, site));   // L4, L26
  for (const step of route.toBoss) {
    for (const f of await diff.play(page, step.to.flags, () => play(page, step, repo, site))) await shot(page, site.id, `05_${f.toLowerCase()}_lit`);
    if (step.act.kind === 'use') { mechanics++; await shot(page, site.id, `0${mechanics}_mechanic`); }
  }
  if (diff.same.length + diff.waiting.length) throw new WalkError(`flag-driven props unchanged on screen when their flag was set: ${[...diff.same, ...diff.waiting].join('; ')}`);
  await shot(page, site.id, '10_boss_beaten');
  const inside = await now(page);
  await saveSlot1(page);
  await loadSlot1(page, `${base}/?mute=1`);
  const loaded = await until(page, (n) => n.scene === 'exploration' && n.cell !== null, 15000);
  if (loaded.map !== inside.map || loaded.cell?.x !== inside.cell?.x || loaded.cell?.y !== inside.cell?.y
      || siteFlags(loaded).join() !== siteFlags(inside).join()) {
    throw new WalkError(`save/load: saved at ${inside.map} (${inside.cell?.x},${inside.cell?.y}), loaded ${loaded.map} (${loaded.cell?.x},${loaded.cell?.y})`);
  }
  await walkBoosts(page);
  await shot(page, site.id, '11_loaded');
  for (const step of route.toExit.slice(0, -1)) await play(page, step, repo, site);
  const last = route.toExit[route.toExit.length - 1];
  const exitT = input.maps.get(last.to.map)!.transitions.find((t) => t.x === last.to.x && t.y === last.to.y)!;
  const prior = await now(page);
  await walkKeys(page, [KEY[`${last.to.x - prior.cell!.x},${last.to.y - prior.cell!.y}`]]);
  const outMap = repo.map(exitT.targetMap)!;
  const arrive = outMap.entrances?.[exitT.targetEntrance ?? ''];
  s = await until(page, (n) => n.map === exitT.targetMap && !!arrive && n.cell?.x === arrive[0] && n.cell?.y === arrive[1], 8000);
  if (s.map !== exitT.targetMap) throw new WalkError(`the way out did not reach ${exitT.targetMap}`);
  await shot(page, site.id, '12_out');
  // back in through the door beside the arrival, then EXIT
  const back = outMap.transitions.find((t) => input.maps.has(t.targetMap) && arrive && Math.abs(t.x - arrive[0]) + Math.abs(t.y - arrive[1]) === 1);
  if (!back || !arrive) throw new WalkError(`no door beside ${exitT.targetMap}:${exitT.targetEntrance}`);
  await walkKeys(page, [KEY[`${back.x - arrive[0]},${back.y - arrive[1]}`]]);
  const inAgain = await until(page, (n) => n.map === back.targetMap && n.cell !== null, 8000);
  const exitTo = input.maps.get(inAgain.map)!.exit!;
  await until(page, () => false, 600);
  await castExit(page);
  const exitCell = repo.map(exitTo.map)?.entrances?.[exitTo.entrance];
  s = await until(page, (n) => n.map === exitTo.map && !!exitCell && n.cell?.x === exitCell[0] && n.cell?.y === exitCell[1], 10000);
  if (s.map !== exitTo.map || s.cell?.x !== exitCell?.[0] || s.cell?.y !== exitCell?.[1]) {
    throw new WalkError(`EXIT from ${inAgain.map} went to ${s.map} (${s.cell?.x},${s.cell?.y}), not ${exitTo.map}:${exitTo.entrance}`);
  }
  await shot(page, site.id, '13_exit');
  log(`  ${site.id}: ${scenario}; in at ${d.map}:${d.entrance}; ${route.toBoss.length} steps to the boss (${mechanics} levers pulled); `
    + `save/load at ${inside.map} (${inside.cell?.x},${inside.cell?.y}); ${route.toExit.length} steps out to ${exitT.targetMap}; `
    + `EXIT from ${inAgain.map} -> ${exitTo.map}:${exitTo.entrance}; state diff: ${diff.changed} props changed, ${diff.stepsLit} steps lit`
    + (diff.unseen.length ? `, ${diff.unseen.length} off screen (${diff.unseen.join('; ')})` : ''));
  return 'OK';
}

async function main(): Promise<void> {
  const repo = loadSiteRepo();
  let server: ViteDevServer | null = null;
  let base = opt('--url');
  if (!base) {
    server = await createServer({ server: { port, strictPort: true, host: '127.0.0.1' }, logLevel: 'error' });
    await server.listen();
    base = `http://127.0.0.1:${port}`;
  }
  const log = (m: string): void => console.log(m);
  const { browser, page } = await openBrowser(log);
  let bad = 0;
  try {
    for (const site of repo.sites.sites) {
      if (only && !only.has(site.id)) continue;
      const t0 = Date.now();
      try {
        await walkSite(page, base, repo, site, log);
        log(`${site.id} ${site.name}: OK (${Math.round((Date.now() - t0) / 1000)} s)`);
      } catch (e) {
        bad++;
        log(`${site.id} ${site.name}: FAIL (${(e as Error).message})`);
        await shot(page, site.id, 'fail');
      }
    }
  } finally {
    await browser.close();
    if (server) await server.close();
  }
  log(`sites:walk: ${repo.sites.sites.filter((s) => !only || only.has(s.id)).length} sites, ${bad} failing`);
  process.exitCode = bad ? 1 : 0;
}

main().catch((e: unknown) => { console.error(e); process.exitCode = 1; });
