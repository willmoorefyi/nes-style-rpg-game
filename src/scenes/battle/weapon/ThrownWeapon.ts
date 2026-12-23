/**
 * Pass RG (docs/REMIX_GEAR_PLAN.md 11): a weapon in the air (the chakram). One sprite, a sibling of the hero's body:
 * it starts at the centre of the weapon's box in the hand and is drawn at the choreography's offset from there
 * (rangedChoreography.ts `thrown`), turning through the weapon's 32 angle frames. The hero's own weapon and fist
 * sprites are hidden meanwhile (HeroWeaponView `away`). A `shot` (an arrow, a ball, an orb's bolt) is a small pale
 * streak from the weapon's leading edge instead; the weapon stays in the hand.
 */
import { Sprite, Texture } from 'pixi.js';
import type { WeaponFrames } from '../../../rendering/WeaponArt.js';
import type { Box } from './gripPlacement.js';

/** Angle frames the weapon turns each shown frame. */
export const SPIN_STEP = 3;
/** A shot's streak: its size in the body's local px, and its colour. */
export const SHOT_SIZE = [48, 6] as const;
export const SHOT_TINT = 0xffffff;

/** The point (the body's parent space) of local px `(x, y)` of a body sprite. */
export function bodyPoint(b: { x: number; y: number; pivot: { x: number; y: number }; scale: { x: number; y: number } },
  x: number, y: number): { x: number; y: number } {
  return { x: b.x + (x - b.pivot.x) * b.scale.x, y: b.y + (y - b.pivot.y) * b.scale.y };
}

export class ThrownWeapon {
  readonly piece = new Sprite(Texture.EMPTY);
  private from: { x: number; y: number } | null = null;
  private tick = 0;

  constructor() {
    this.piece.anchor.set(0.5);
    this.piece.visible = false;
    this.piece.label = 'thrownWeapon';
  }

  get flying(): boolean { return this.from !== null; }

  /** Draw the weapon `off` px from where it left the hand (`box`: its box in the body's local px at the release);
   *  `wf` null: a shot, drawn as a streak from the box's leading (left) edge. */
  show(body: Sprite, box: Box, wf: WeaponFrames | null, off: { dx: number; dy: number }): void {
    if (!body.parent || wf?.textures.length === 0) return;
    this.from ??= bodyPoint(body, box.x + (wf ? box.width / 2 : 0), box.y + box.height / 2);
    if (this.piece.parent !== body.parent) body.parent.addChild(this.piece);
    this.piece.texture = wf ? wf.textures[(this.tick * SPIN_STEP) % wf.textures.length] : Texture.WHITE;
    this.tick += 1;
    const k = wf ? [1, 1] : [SHOT_SIZE[0] / Texture.WHITE.width, SHOT_SIZE[1] / Texture.WHITE.height];
    this.piece.tint = wf ? 0xffffff : SHOT_TINT;
    this.piece.scale.set(Math.abs(body.scale.x) * k[0], Math.abs(body.scale.y) * k[1]);
    this.piece.position.set(this.from.x + off.dx, this.from.y + off.dy);
    this.piece.visible = true;
  }

  hide(): void {
    this.from = null;
    this.tick = 0;
    this.piece.visible = false;
  }

  destroy(): void {
    this.piece.destroy();
  }
}
