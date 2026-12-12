/**
 * Classic pass T0 (CS-L205): the warp's view, a full-screen overlay over the field (below the dialog), drawn from
 * `warpFrame` (warpMotion.ts) round the hero's screen point, one frame a display frame: out into light, the map placed
 * under the veil, then in over the hero's new point.
 */
import { Container, Graphics } from 'pixi.js';
import { GAME_HEIGHT, GAME_WIDTH } from '../../../core/LayoutConstants.js';
import { WARP_COLORS, WARP_FRAMES, warpFrame, warpT } from './warpMotion.js';

export class WarpOverlay {
  readonly view = new Container();
  private readonly gfx = new Graphics();

  /** `hero`: the hero's feet on screen (px), read at the start of each play. */
  constructor(private readonly hero: () => { x: number; y: number } = () => ({ x: GAME_WIDTH / 2, y: GAME_HEIGHT / 2 }),
    private readonly nextFrame: () => Promise<void> = () => new Promise<void>((r) => requestAnimationFrame(() => r()))) {
    this.view.addChild(this.gfx);
    this.view.visible = false;
  }

  /** Draws the frame at t (0 clear, 1 gone in light) round (cx, cy). */
  draw(t: number, cx: number, cy: number): void {
    const fr = warpFrame(t, cx, cy, GAME_HEIGHT);
    const g = this.gfx.clear();
    const [px, py, pw, ph, pa] = fr.pillar;
    if (pa > 0) g.rect(px, py, pw, ph).fill({ color: WARP_COLORS[1], alpha: pa });
    const [kx, ky, kw, kh, ka] = fr.core;
    if (ka > 0) g.rect(kx, ky, kw, kh).fill({ color: WARP_COLORS[0], alpha: ka });
    for (const [x, y, s, c] of fr.sparks) g.rect(x - s / 2, y - s / 2, s, s).fill(WARP_COLORS[c]);
    if (fr.veil > 0) g.rect(0, 0, GAME_WIDTH, GAME_HEIGHT).fill({ color: WARP_COLORS[1], alpha: fr.veil });
    this.view.visible = t > 0;
  }

  /** Plays the warp out (into light) or in (out of light), one frame a display frame. */
  async play(dir: 'out' | 'in'): Promise<void> {
    const at = this.hero();
    for (let f = 0; f <= WARP_FRAMES; f++) {
      this.draw(warpT(f, dir), at.x, at.y);
      await this.nextFrame();
    }
  }

  destroy(): void {
    this.view.destroy({ children: true });
  }
}
