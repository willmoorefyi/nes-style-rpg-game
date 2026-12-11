import { Container, TilingSprite, type Texture } from 'pixi.js';
import type { DepthArt } from '../types/index.js';
import { depthInView, depthOffset, depthRectPx } from './depthMath.js';

/**
 * The depth layers of a baked map (types/depth.ts, CS-L150): per rect, one tiling sprite per layer (far to near)
 * under the below chunks, whose clear void cells show them. `update` moves each layer's texture with its factor of
 * the camera's travel (depthMath.depthOffset, whole art px) and hides the rects out of view. A layer whose image did
 * not load is left out.
 */
export class DepthLayers {
  readonly container = new Container();
  private readonly sprites: { sprite: TilingSprite; factor: number; rect: [number, number, number, number] }[] = [];

  constructor(depth: DepthArt, textures: (Texture | null)[], tile: number, private readonly scale: number) {
    for (const r of depth.rects) {
      const rect = depthRectPx(r, tile);
      depth.layers.forEach((layer, i) => {
        const tex = textures[i];
        if (!tex) return;
        const sprite = new TilingSprite({ texture: tex, width: rect[2], height: rect[3] });
        sprite.position.set(rect[0], rect[1]);
        sprite.tileScale.set(scale);
        this.container.addChild(sprite);
        this.sprites.push({ sprite, factor: layer.factor, rect });
      });
    }
  }

  /** Place the layers for a view [x, y, w, h] in world px. */
  update(view: readonly [number, number, number, number]): void {
    const cx = view[0] + view[2] / 2;
    const cy = view[1] + view[3] / 2;
    for (const s of this.sprites) {
      const [x, y, w, h] = s.rect;
      s.sprite.visible = depthInView(s.rect, view);
      if (!s.sprite.visible) continue;
      s.sprite.tilePosition.set(depthOffset(cx, x + w / 2, s.factor, this.scale),
        depthOffset(cy, y + h / 2, s.factor, this.scale));
    }
  }

  get count(): number { return this.sprites.length; }
}
