/**
 * Playtest fix 4 (CS-L184): the whiteout's view, a full-screen overlay over the field (below the dialog), drawn from
 * `whiteoutFrame` (whiteoutMotion.ts) one frame a display frame: out to white, the map loaded under it, then in.
 */
import { Container, Graphics } from 'pixi.js';
import { GAME_HEIGHT, GAME_WIDTH } from '../../../core/LayoutConstants.js';
import { SNOW_COLORS, WHITEOUT_FRAMES, whiteoutFrame, whiteoutT } from './whiteoutMotion.js';

export class WhiteoutOverlay {
  readonly view = new Container();
  private readonly gfx = new Graphics();

  constructor(private readonly nextFrame: () => Promise<void> = () => new Promise<void>((r) => requestAnimationFrame(() => r()))) {
    this.view.addChild(this.gfx);
    this.view.visible = false;
  }

  /** Draws the frame at t (0 clear, 1 all white). */
  draw(t: number): void {
    const fr = whiteoutFrame(t, GAME_WIDTH, GAME_HEIGHT);
    const g = this.gfx.clear();
    for (const [x, y, s, c] of fr.flakes) g.rect(x, y, s, s).fill(SNOW_COLORS[c]);
    if (fr.veil > 0) g.rect(0, 0, GAME_WIDTH, GAME_HEIGHT).fill({ color: SNOW_COLORS[0], alpha: fr.veil });
    this.view.visible = t > 0;
  }

  /** Plays the whiteout out (to white) or in (from white), one frame a display frame. */
  async play(dir: 'out' | 'in'): Promise<void> {
    for (let f = 0; f <= WHITEOUT_FRAMES; f++) {
      this.draw(whiteoutT(f, dir));
      await this.nextFrame();
    }
  }

  destroy(): void {
    this.view.destroy({ children: true });
  }
}
