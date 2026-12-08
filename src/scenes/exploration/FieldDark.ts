/**
 * M7 in the field (docs/CLASSIC_SITES_PLAN.md 3.1, pass CS-2): the dark halls of a site map (`MapData.dark`). Every
 * dark cell beyond the light's radius round the hero is drawn black, and a one-cell rim past it half dark, above the
 * characters and the above layer, below the HUD and the dialog (FieldRooms' mask layer). The radius is `dark.radius`
 * while `dark.lightFlag` is set (the carried lamp) and `dark.radiusUnlit` otherwise; the view is the pure
 * `fieldRulesSites.darkView`, redrawn only when the hero's cell or the radius changes. Drawing only: the dark never
 * changes walking.
 */
import { Graphics, type Container } from 'pixi.js';
import type { MapData } from '../../types/index.js';
import { TILE_SIZE } from '../../core/LayoutConstants.js';
import { aboveZIndex } from '../../rendering/BakedMapRenderer.js';
import { darkView, lightRadius } from '../../systems/fieldRulesSites.js';

/** The rim's darkness (the cells just past the light). */
export const DARK_RIM_ALPHA = 0.55;

export class FieldDark {
  private map: MapData | null = null;
  private g: Graphics | null = null;
  private key = '';
  /** The last view drawn (tests): the radius and the hidden and dimmed cells. */
  view: ReturnType<typeof darkView> | null = null;

  /** A new map: its dark overlay in `world` (nothing when the map has no dark). */
  setMap(map: MapData | null, world: Container | null): void {
    this.clear();
    if (!map?.dark || !world) return;
    this.map = map;
    this.g = new Graphics();
    this.g.zIndex = aboveZIndex(map) + 1;
    world.addChild(this.g);
  }

  /** The hero on (x, y) with these flags: redraw the dark when the cell or the light's radius changed. */
  update(x: number, y: number, flags: ReadonlySet<string>): void {
    if (!this.map?.dark || !this.g) return;
    const key = `${x},${y},${lightRadius(this.map.dark, flags)}`;
    if (key === this.key) return;
    this.key = key;
    this.view = darkView(this.map, { x, y }, flags);
    const g = this.g.clear();
    const w = this.map.width;
    for (const [cells, alpha] of [[this.view.hidden, 1], [this.view.dim, DARK_RIM_ALPHA]] as const) {
      for (let y0 = 0; y0 < this.map.height; y0++) {
        let run = -1;                                   // each row's runs, one rect each
        for (let x0 = 0; x0 <= w; x0++) {
          const on = x0 < w && cells.has(y0 * w + x0);
          if (on && run < 0) run = x0;
          if (!on && run >= 0) { g.rect(run * TILE_SIZE, y0 * TILE_SIZE, (x0 - run) * TILE_SIZE, TILE_SIZE); run = -1; }
        }
      }
      g.fill({ color: 0x000000, alpha });
    }
  }

  get visible(): boolean { return this.g !== null; }

  clear(): void {
    this.g?.destroy();
    this.g = null;
    this.map = null;
    this.key = '';
    this.view = null;
  }
}
