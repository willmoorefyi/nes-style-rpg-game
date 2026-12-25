/**
 * Factory bead tf-dzs (2026-12-24): the muzzle flash of a fired gun. As a move's projectile leaves a weapon of one of
 * weapon-motion.yaml `projectiles.flash.families` (a musket, a pistol), the flash's glyph (battle-fx atlas, drawn by
 * assets-src/fx/glyphs_shots.py: its left edge at mid height is the muzzle) plays once at the point the projectile
 * left from, turned along the shot, each frame for `flash.frames` frames. Without the atlas's art nothing is drawn.
 */
import type { Container, Sprite } from 'pixi.js';
import type { ProjectilesData } from '../../../types/attackMoves.js';
import type { WeaponFamily } from '../../../types/weapons.js';
import type { FxAtlas } from '../fx/fxAtlas.js';
import { travelRotation, type Pt } from './moveProjectile.js';
import { glyphSprite } from './projectileSprite.js';

export const MUZZLE_LABEL = 'projectile.flash';

export class MuzzleFlash {
  private t = 0;

  private constructor(private readonly flash: Sprite, private readonly glyph: string, private readonly hold: number,
    private readonly atlas: FxAtlas) {}

  /** The flash of a shot leaving a weapon of `family` at `from` toward `to`, drawn in `layer`; null: no flash (the
   *  family has none, or no art). */
  static fire(data: ProjectilesData | undefined, family: WeaponFamily | null | undefined, atlas: FxAtlas | null | undefined,
    layer: Container, from: Pt, to: Pt): MuzzleFlash | null {
    const f = data?.flash;
    if (!f || !family || !atlas || !f.families.includes(family)) return null;
    const flash = glyphSprite(atlas, f.glyph);
    if (!flash) return null;
    flash.label = MUZZLE_LABEL;
    flash.anchor.set(0, 0.5);
    flash.position.set(from.x, from.y);
    flash.rotation = travelRotation(from, to);
    layer.addChild(flash);
    return new MuzzleFlash(flash, f.glyph, f.frames, atlas);
  }

  /** The frame shown now (tests). */
  get frame(): number { return Math.floor(this.t / this.hold); }

  /** Advance `dt` frames; false when the flash is over (and removed). */
  update(dt: number): boolean {
    this.t += dt;
    if (this.frame >= this.atlas.frameCount(this.glyph)) { this.end(); return false; }
    this.flash.texture = this.atlas.texture(this.glyph, this.frame) ?? this.flash.texture;
    return true;
  }

  end(): void {
    this.flash.parent?.removeChild(this.flash);
    this.flash.destroy();
  }
}
