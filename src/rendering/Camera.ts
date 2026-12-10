import { Container } from 'pixi.js';
import { TILE_SIZE as _TILE_SIZE, GAME_WIDTH, GAME_HEIGHT } from '../core/LayoutConstants.js';
import { CameraShake } from './cameraShake.js';

export const TILE_SIZE = _TILE_SIZE;
export const VIEWPORT_WIDTH = GAME_WIDTH;
export const VIEWPORT_HEIGHT = GAME_HEIGHT;

export interface CameraTarget {
  x: number;
  y: number;
}

export class Camera {
  private _x = 0;
  private _y = 0;
  private mapWidth = 0;
  private mapHeight = 0;
  /** WR: the map is a torus, so the view never clamps (docs/WORLD_WRAP_PLAN.md 4). */
  private wrap = false;
  private target: CameraTarget | null = null;
  /** Screen pixels at the bottom covered by UI (the field HUD's party strip, M12). */
  private insetBottom = 0;
  readonly container: Container;
  smooth = false;
  smoothSpeed = 0.1;
  /** A short shake of the view (a blast): an offset on the container only, the camera's position is unchanged. */
  private readonly jolt = new CameraShake();

  constructor(container: Container, private readonly clock: () => number = () => (typeof performance !== 'undefined' ? performance.now() : Date.now())) {
    this.container = container;
  }

  /** Shake the view for `ms` (default 0.6 s) by up to `px`; it plays out on the following `update()`s. */
  shake(ms?: number, px?: number): void {
    this.jolt.begin(this.clock(), ms, px);
    this.applyTransform();
  }

  /** Whether a shake is playing. */
  get shaking(): boolean {
    return this.jolt.active;
  }

  setMapBounds(widthTiles: number, heightTiles: number, wrap = false): void {
    this.mapWidth = widthTiles * TILE_SIZE;
    this.mapHeight = heightTiles * TILE_SIZE;
    this.wrap = wrap;
  }

  /**
   * Keep the view's bottom `bottom` pixels for UI: targets are centred in the band above it, the map scrolls far
   * enough that its last row clears it, and a map shorter than the band is centred inside the band (M12).
   */
  setViewInsets(insets: { bottom?: number }): void {
    this.insetBottom = Math.max(0, Math.min(insets.bottom ?? 0, VIEWPORT_HEIGHT));
  }

  /** The height of the view above the bottom inset. */
  private get usableHeight(): number {
    return VIEWPORT_HEIGHT - this.insetBottom;
  }

  follow(target: CameraTarget): void {
    this.target = target;
  }

  stopFollowing(): void {
    this.target = null;
  }

  setPosition(x: number, y: number): void {
    this._x = this.clampX(x);
    this._y = this.clampY(y);
    this.applyTransform();
  }

  update(): void {
    if (!this.target) return;

    const targetX = this.target.x - VIEWPORT_WIDTH / 2;
    const targetY = this.target.y - this.usableHeight / 2;

    if (this.smooth) {
      if (this.wrap) { // the hero's step-end jump by a period: move the camera by whole periods first
        this._x += this.mapWidth * Math.round((targetX - this._x) / this.mapWidth);
        this._y += this.mapHeight * Math.round((targetY - this._y) / this.mapHeight);
      }
      this._x += (this.clampX(targetX) - this._x) * this.smoothSpeed;
      this._y += (this.clampY(targetY) - this._y) * this.smoothSpeed;
    } else {
      this._x = this.clampX(targetX);
      this._y = this.clampY(targetY);
    }

    this.applyTransform();
  }

  private clampX(x: number): number {
    if (this.wrap) return x;
    return Camera.clampAxis(x, this.mapWidth, VIEWPORT_WIDTH);
  }

  private clampY(y: number): number {
    if (this.wrap) return y;
    return Camera.clampAxis(y, this.mapHeight, this.usableHeight);
  }

  /**
   * Keep the view inside the map. An axis on which the map is smaller than the viewport is centred instead (a
   * negative camera offset), so a small room sits in the middle of the screen, not in its top-left corner (IN-2).
   */
  private static clampAxis(pos: number, mapSize: number, viewSize: number): number {
    if (mapSize < viewSize) return -(viewSize - mapSize) / 2;
    return Math.max(0, Math.min(pos, mapSize - viewSize));
  }

  private applyTransform(): void {
    const j = this.jolt.active ? this.jolt.offset(this.clock()) : { dx: 0, dy: 0 };
    this.container.x = -Math.round(this._x) + j.dx;
    this.container.y = -Math.round(this._y) + j.dy;
  }

  worldToScreen(worldX: number, worldY: number): { x: number; y: number } {
    return { x: worldX - this._x, y: worldY - this._y };
  }

  screenToWorld(screenX: number, screenY: number): { x: number; y: number } {
    return { x: screenX + this._x, y: screenY + this._y };
  }

  get x(): number { return this._x; }
  get y(): number { return this._y; }
  /** WR: the map's period in px per axis (0 on a flat map). */
  get period(): { x: number; y: number } {
    return this.wrap ? { x: this.mapWidth, y: this.mapHeight } : { x: 0, y: 0 };
  }

  getVisibleTileBounds(): { startX: number; startY: number; endX: number; endY: number } {
    const startX = Math.floor(this._x / TILE_SIZE);
    const startY = Math.floor(this._y / TILE_SIZE);
    const endX = Math.ceil((this._x + VIEWPORT_WIDTH) / TILE_SIZE);
    const endY = Math.ceil((this._y + VIEWPORT_HEIGHT) / TILE_SIZE);
    return { startX, startY, endX, endY };
  }
}
