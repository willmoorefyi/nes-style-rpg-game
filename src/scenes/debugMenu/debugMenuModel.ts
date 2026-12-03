/**
 * The dev-only debug menu's list (QOL debug, user request 2026-12-03): the battle sandbox first, then every scenario
 * of `assets/data/debug-scenarios.yaml` in file order. Pure: no PixiJS, so the list, paging and name fit are tested
 * on their own.
 */

/** The sandbox row's id (no scenario has it: scenario ids are snake_case words). */
export const SANDBOX_ID = '__sandbox';
/** Rows a left / right press moves. */
export const PAGE = 10;
/** The longest name a row shows (the 24 px font is about 14.5 px a char: 7 + 100 chars fit the 1800 px window). */
export const NAME_WIDTH = 100;

export type DebugTag = 'SANDBOX' | 'FIELD' | 'BATTLE';

export interface DebugRow {
  kind: 'sandbox' | 'scenario';
  id: string;
  name: string;
  tag: DebugTag;
}

/** What the list reads of a scenario. */
export interface ScenarioEntry { id: string; name: string; mode?: string }

/** The rows: the sandbox, then each scenario in its order (a scenario without `mode: field` is a battle). */
export function debugRows(scenarios: readonly ScenarioEntry[]): DebugRow[] {
  const rows: DebugRow[] = [{ kind: 'sandbox', id: SANDBOX_ID, name: 'Battle sandbox', tag: 'SANDBOX' }];
  for (const s of scenarios) {
    rows.push({ kind: 'scenario', id: s.id, name: String(s.name ?? s.id), tag: s.mode === 'field' ? 'FIELD' : 'BATTLE' });
  }
  return rows;
}

/** `name` cut to `width` chars, its last char an ellipsis when it was cut. */
export function fitName(name: string, width = NAME_WIDTH): string {
  return name.length <= width ? name : `${name.slice(0, Math.max(0, width - 1))}…`;
}

/** A row's text: the sandbox by name, a scenario as its tag (padded to 6) and its fitted name. */
export function rowLabel(row: DebugRow): string {
  if (row.kind === 'sandbox') return row.name;
  return `${row.tag.padEnd(6)} ${fitName(row.name)}`;
}

/**
 * The row a page move lands on: `dir` x PAGE rows on, stopping at the first or last row; a page from the row already
 * at that end wraps to the other end (as a plain up / down step wraps).
 */
export function pageIndex(index: number, dir: -1 | 1, count: number, page = PAGE): number {
  if (count <= 0) return 0;
  const last = count - 1;
  if (dir > 0) return index >= last ? 0 : Math.min(last, index + page);
  return index <= 0 ? last : Math.max(0, index - page);
}

/** The help window's two lines for the selected row: its id and mode, then its full name. */
export function helpLines(row: DebugRow): [string, string] {
  if (row.kind === 'sandbox') return ['Battle sandbox: pick a party, a kit and a formation', 'Opens the sandbox screen'];
  return [`${row.id} (${row.tag.toLowerCase()})`, row.name];
}

/** This page load's state: the last row picked, where the menu reopens. */
export interface DebugMenuSession { lastIndex: number }

export const debugMenuSession: DebugMenuSession = { lastIndex: 0 };
