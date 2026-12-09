/**
 * CS-1L, lesson L8 (docs/CLASSIC_SITES_PLAN.md 18): the browser half of `npm run sites:walk` (scripts/sites-walk.ts):
 * Playwright and Chromium found on this machine, the dev server, and the page actions the walk is made of (read the
 * field state, press a key and wait for its effect, page through dialogs and battles, save and load through the real
 * menus, cast EXIT through the field-travel code the spell uses). The game is read through the dev-only
 * `window.__game`; nothing here changes a flag.
 */
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

/** The parts of a Playwright page the walk uses. */
export interface Page {
  goto(url: string): Promise<unknown>;
  reload(): Promise<unknown>;
  waitForTimeout(ms: number): Promise<void>;
  evaluate<T>(expr: string): Promise<T>;
  keyboard: { down(k: string): Promise<void>; up(k: string): Promise<void>; press(k: string): Promise<void> };
  screenshot(o: { path: string }): Promise<unknown>;
  on(event: 'console', cb: (m: { type(): string; text(): string }) => void): void;
}
interface Browser { newPage(o: { viewport: { width: number; height: number } }): Promise<Page>; close(): Promise<void> }
interface Chromium { launch(o: { executablePath?: string; headless?: boolean }): Promise<Browser> }

const NPX = join(homedir(), '.npm', '_npx');
const BROWSERS = join(homedir(), 'Library', 'Caches', 'ms-playwright');

/** Playwright's chromium: the project's own `playwright` / `playwright-core` if installed, else PLAYWRIGHT_MODULE (a
 *  path to its index.mjs), else the newest copy in the npx cache (`npx playwright install chromium` puts one there). */
async function chromium(): Promise<Chromium> {
  const tries: string[] = ['playwright', 'playwright-core'];
  if (process.env.PLAYWRIGHT_MODULE) tries.unshift(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
  if (existsSync(NPX)) {
    for (const d of readdirSync(NPX).sort().reverse()) {
      const p = join(NPX, d, 'node_modules', 'playwright', 'index.mjs');
      if (existsSync(p)) tries.push(pathToFileURL(p).href);
    }
  }
  const errors: string[] = [];
  for (const t of tries) {
    try {
      const m = (await import(t)) as { chromium?: Chromium; default?: { chromium?: Chromium } };
      const c = m.chromium ?? m.default?.chromium;
      if (c) return c;
    } catch (e) {
      errors.push(`${t}: ${(e as Error).message.split('\n')[0]}`);
    }
  }
  throw new Error(`sites:walk needs Playwright (npx playwright install chromium, or PLAYWRIGHT_MODULE):\n  ${errors.join('\n  ')}`);
}

/** CHROME_PATH, else the newest Chromium Playwright has installed (null: Playwright's own default). */
function chromePath(): string | undefined {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  if (!existsSync(BROWSERS)) return undefined;
  for (const d of readdirSync(BROWSERS).filter((n) => /^chromium-\d+$/.test(n)).sort().reverse()) {
    const app = join(BROWSERS, d, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing');
    if (existsSync(app)) return app;
  }
  return undefined;
}

export async function openBrowser(log: (m: string) => void): Promise<{ browser: Browser; page: Page }> {
  const browser = await (await chromium()).launch({ executablePath: chromePath(), headless: true });
  const page = await browser.newPage({ viewport: { width: 1200, height: 953 } });
  page.on('console', (m) => { if (m.type() === 'error') log(`  console error: ${m.text()}`); });
  return { browser, page };
}

export interface FieldNow {
  map: string;
  scene: string | null;
  cell: { x: number; y: number } | null;
  flags: string[];
  dialog: boolean;
}

/** The field as the game sees it (the hero's grid cell, the scene, the flags, an open dialog). `dialog` also holds
 *  while a fight is starting: BattleTrigger awaits the formation's art pages before it pushes the battle, and in that
 *  gap the field shows no dialog and no battle, only the battle flash (int-cs2: settle returned there, before the
 *  boss fight, and the walk failed at random on the boss flag). */
export const now = (page: Page): Promise<FieldNow> => page.evaluate<FieldNow>(`(() => {
  const g = window.__game, sc = g.scenes.currentScene, p = sc && sc.player;
  const starting = !!(sc && sc.battleFlash && sc.battleFlash.active);
  return { map: g.currentMapId, scene: g.scenes.currentName, cell: p ? { x: p.gridX, y: p.gridY } : null,
    flags: Object.keys(g.gameFlags.getAll()),
    dialog: starting || !!(sc && sc.dialogManager && sc.dialogManager.isActive) };
})()`);

const sleep = (page: Page, ms: number): Promise<void> => page.waitForTimeout(ms);

/** A short press: one step (or one turn, toward a blocked cell). */
export async function tap(page: Page, key: string): Promise<void> {
  await page.keyboard.down(key);
  await sleep(page, 70);
  await page.keyboard.up(key);
}

/** Waits until `done` holds of the field (polling), or the timeout; returns the last state. */
export async function until(page: Page, done: (s: FieldNow) => boolean, ms = 4000): Promise<FieldNow> {
  const t0 = Date.now();
  let s = await now(page);
  while (!done(s) && Date.now() - t0 < ms) {
    await sleep(page, 40);
    s = await now(page);
  }
  return s;
}

/** Pages through dialogs and fights (confirm, again and again) until the field is free; null when it never is. */
export async function settle(page: Page, ms = 90000): Promise<FieldNow | null> {
  const t0 = Date.now();
  for (;;) {
    const s = await now(page);
    if (s.scene === 'exploration' && s.cell && !s.dialog) return s;
    if (Date.now() - t0 > ms) return null;
    await page.keyboard.press('Enter');
    await sleep(page, 220);
  }
}

/** After a step whose flags are not set yet: a fight may still be running past settle's timeout (a lost boss fight
 *  and its Retry), or still starting (BattleTrigger awaits the formation's art pages before it pushes the battle, and
 *  the field is free meanwhile). Waits up to 10 s for the flags, a dialog or the fight, then pages through it. */
export async function settleFlags(page: Page, flags: string[]): Promise<FieldNow> {
  const n = await until(page, (m) => m.scene !== 'exploration' || m.dialog || flags.every((f) => m.flags.includes(f)), 10000);
  return n.scene === 'exploration' && !n.dialog ? n : (await settle(page)) ?? n;
}

/** Waits for the game to boot to its title screen. */
export async function ready(page: Page, ms = 30000): Promise<void> {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const name = await page.evaluate<string | null>(`(window.__game && window.__game.scenes.currentName) || null`);
    if (name === 'title') { await sleep(page, 400); return; }
    await sleep(page, 100);
  }
  throw new Error('the game did not reach its title screen');
}

/** The title screen: Debug (or Continue) by its row; the scenario named in the URL runs from Debug. */
export async function title(page: Page, row: 'debug' | 'continue'): Promise<void> {
  await ready(page);
  const items = await page.evaluate<string[]>(`(() => { const sc = window.__game.scenes.currentScene;
    const m = sc && (sc.menu || sc.titleMenu); return m && m.items ? m.items.map((i) => i.label ?? String(i)) : []; })()`);
  const want = row === 'debug' ? /debug/i : /continue|load/i;
  const at = items.findIndex((l) => want.test(l));
  const steps = at >= 0 ? at : (row === 'debug' ? 2 : 1);
  for (let i = 0; i < steps; i++) { await page.keyboard.press('ArrowDown'); await sleep(page, 200); }
  await page.keyboard.press('Enter');
}

/** Raises the party and turns random fights off (the walk tests the route, not the balance; L9 is the fight test).
 *  150000 XP (about L23; int-cs2): at 40000 (L15) the Barrow King's stun touch wiped the party in 2 of 4 walks. */
export const walkBoosts = (page: Page): Promise<void> => page.evaluate<void>(`(() => {
  const g = window.__game; g.boosts.encounters = 0; g.boosts.battleSpeed = 4;
  for (const c of g.party.all) { c.addXp(150000); c.currentHp = c.maxHp ?? c.currentHp; }
})()`);

/** CS-3: back to full HP before a route step (a gaze lane walked without waiting in cover leaves the party at 1 HP;
 *  the walk tests the route and the rules, L9 the fights). */
export const walkHeal = (page: Page): Promise<void> => page.evaluate<void>(`(() => {
  for (const c of window.__game.party.all) if (c.currentHp > 0) c.currentHp = c.maxHp ?? c.currentHp; })()`);

/** Saves in slot 1 through the save menu (overwriting asks: Yes), back to the field. */
export async function saveSlot1(page: Page): Promise<void> {
  await page.evaluate<void>(`window.__game.scenes.push('saveMenu')`);
  await sleep(page, 1200);
  await page.keyboard.press('Enter');
  await sleep(page, 500);
  const prompt = await page.evaluate<string>(`(window.__game.scenes.currentScene.confirmPrompt ?? '')`);
  if (prompt) { await page.keyboard.press('ArrowUp'); await sleep(page, 300); await page.keyboard.press('Enter'); await sleep(page, 500); }
  await page.keyboard.press('Enter');
  await sleep(page, 600);
  await page.evaluate<void>(`(() => { const sc = window.__game.scenes; while (sc.currentName !== 'exploration' && sc.sceneStack.length) sc.pop(); })()`);
  await sleep(page, 600);
}

/** Reloads the page and loads slot 1 from the title (Continue, the slot, Yes). */
export async function loadSlot1(page: Page, url: string): Promise<void> {
  await page.goto(url);
  await title(page, 'continue');
  await sleep(page, 1200);
  await page.keyboard.press('Enter');
  await sleep(page, 600);
  await page.keyboard.press('Enter');
  await sleep(page, 2500);
}

/** Casts EXIT the way the field menu does (fieldTravel: the map's `exit`, then a fresh field there). */
export const castExit = (page: Page): Promise<string | null> => page.evaluate<string | null>(`(async () => {
  const m = await import('/src/systems/fieldTravel.ts'); const g = window.__game;
  const t = await m.travelTarget('field_exit', g.currentMapId, m.fieldMapLoader(g.data));
  if (!t) return null; await m.travelTo(g, t); return JSON.stringify(t);
})()`);
