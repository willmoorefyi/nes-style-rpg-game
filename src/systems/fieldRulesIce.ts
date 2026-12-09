/**
 * CS-4 (docs/CLASSIC_SITES_PLAN.md 3.1 M5, the FIRE wave's engine work): the glare ice of the Classic sites, pure
 * (no PixiJS). The scene (`FieldSites.ts`) and the site solver (`src/sites/siteGraph.ts`) call the same function; the
 * progression verifier never reaches it (site maps are skipped, plan 4.1).
 *
 * `MapData.slick` lists rects of glare ice ([x0, y0, x1, y1], inclusive). A finished step that ends on a slick cell
 * carries the party on in the same direction, cell by cell, while the field rules let it enter the next cell (walls,
 * props, chests and NPCs stop it in front); it stops on the first cell that is not slick. A transition on the way
 * ends the slide there and is taken. A key-item gate or a scripted encounter ahead stops the slide in front of it
 * (the party steps on by hand). A slide is one move: its cells never roll a random battle (`slickCells`).
 */
import { dueEncounter, fieldStep, gateAt, type FieldState } from './fieldRules.js';
import type { MapData, MapTransition } from '../types/index.js';

type Cell = { x: number; y: number };

/** A slide: the cells slid through after the step's own cell (the last is where the party stops, or the
 *  transition's), and the transition that ends it, if any. */
export interface Slide {
  cells: Cell[];
  transition?: MapTransition;
}

/** Whether a cell is glare ice. */
export function isSlick(map: Pick<MapData, 'slick'>, c: Cell): boolean {
  return (map.slick ?? []).some(([x0, y0, x1, y1]) => c.x >= x0 && c.x <= x1 && c.y >= y0 && c.y <= y1);
}

/** Every slick cell (`x,y`): where a step never rolls a random battle. */
export function slickCells(map: Pick<MapData, 'slick'>): Set<string> {
  const out = new Set<string>();
  for (const [x0, y0, x1, y1] of map.slick ?? []) {
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) out.add(`${x},${y}`);
  }
  return out;
}

/** The slide a finished step from `from` onto `to` starts, with `state` held; null when `to` is not slick, the step
 *  is not a single 4-neighbour step, or the party cannot move on from `to`. */
export function slideFrom(map: MapData, from: Cell, to: Cell, state: FieldState): Slide | null {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  if (Math.abs(dx) + Math.abs(dy) !== 1 || !isSlick(map, to) || dueEncounter(map, to, state)) return null;
  const cells: Cell[] = [];
  let cur = to;
  for (let guard = 0; isSlick(map, cur) && guard < map.width + map.height; guard++) {
    const next = { x: cur.x + dx, y: cur.y + dy };
    if (gateAt(map, next) || dueEncounter(map, next, state)) break;
    const r = fieldStep(map, cur, next, state);
    if (!r.ok) break;
    cells.push(next);
    if (r.transition) return { cells, transition: r.transition };
    cur = next;
  }
  return cells.length ? { cells } : null;
}
