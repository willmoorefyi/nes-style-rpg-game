import { walkCycleIndex } from '../rendering/SpriteAnimation.js';
import { Sprite, Texture } from 'pixi.js';
import { TILE_SIZE } from '../core/LayoutConstants.js';
import type { ConditionalDialog, NPCCutscene } from '../types/index.js';

export interface NPCData {
  id: string;
  x: number;
  y: number;
  sprite: string;
  dialog: string[] | ConditionalDialog[];
  shopId?: string;
  action?: string;
  chestItem?: string;
  chestFlag?: string;
  /** Pass CS M1: a gold chest's gold. */
  chestGold?: number;
  wander?: boolean;
  giftItem?: string;
  giftFlag?: string;
  cutscene?: NPCCutscene;
  /** A colour multiplied into the field sprite, "#rrggbb" (QUEST 4.2: new NPC kinds reuse a sheet with a tint). */
  tint?: string;
}

/** PT3-B3: the `sprite` of a talk-only NPC (the sleeping prince on his bed): no sprite is drawn, the cell blocks. */
export const NO_SPRITE = 'none';

/** Whether an NPC `sprite` name is drawn (and so needs a field sheet): every name but `none`. */
export function npcDrawsSprite(sprite: string | undefined): boolean {
  return sprite !== NO_SPRITE;
}

/** A valid `tint` ("#rrggbb"), else null (an invalid one is logged by the caller). */
export function npcTint(tint: string | undefined): string | null {
  return tint !== undefined && /^#[0-9a-fA-F]{6}$/.test(tint) ? tint : null;
}

// Direction offsets: up, down, left, right
const DIRECTION_OFFSETS = [
  { dx: 0, dy: -1 },
  { dx: 0, dy: 1 },
  { dx: -1, dy: 0 },
  { dx: 1, dy: 0 },
];

/** Optional animated art for an NPC: frames[row][col] with rows down/up/left/right. */
export interface NPCFrames {
  frames: Texture[][];
  /** On-screen frame height (after `scale`). */
  frameHeight: number;
  /** Sprite scale so one frame is one tile wide on screen (default 1). */
  scale?: number;
  /** Walk columns and frames per tile (default: the legacy [1, 0, 2, 0], 2 per tile). */
  walkSequence?: number[];
  walkPhases?: number;
  /** The sheet animates while standing (the keep's bats keep flapping; the atlas sheet's `idle: flap`). */
  idleAnim?: boolean;
}

const FACE_ROW = { down: 0, up: 1, left: 2, right: 3 } as const;
const WALK_CYCLE = [1, 0, 2, 0];
/** Chest art: the closed lid is column 0 of the first row, the opened chest column 1 (characters.py chest_cell). */
const CHEST_OPEN_COL = 1;
/** Frames per wander step (~300 ms at 60 fps); an idle flap runs at the same pace. */
const WALK_FRAMES = 18;
/** An opened chest with no opened frame is drawn dimmed instead. */
export const OPENED_CHEST_TINT = 0x707070;

export class NPC {
  readonly id: string;
  tileX: number;
  tileY: number;
  readonly sprite: Sprite;
  readonly dialog: string[] | ConditionalDialog[];
  readonly shopId?: string;
  readonly action?: string;
  readonly chestItem?: string;
  readonly chestFlag?: string;
  readonly chestGold?: number;
  readonly giftItem?: string;
  readonly giftFlag?: string;
  readonly cutscene?: NPCCutscene;
  readonly wander: boolean;
  /** `sprite: none`: talked to, never drawn (its sprite stays invisible). */
  readonly talkOnly: boolean;
  /** Where the NPC was placed; wandering stays near it. */
  readonly spawn: { readonly x: number; readonly y: number };
  private readonly rng: () => number;
  private stepsTaken = 0;
  /** Frames spent standing, for an `idleAnim` sheet's flap. */
  private idleTime = 0;
  private wanderTimer: number = 0;
  private wanderInterval: number = 120;
  private isMoving: boolean = false;
  private moveProgress: number = 0;
  private moveFromX: number = 0;
  private moveFromY: number = 0;
  private readonly art: NPCFrames | null;
  private readonly offsetY: number;
  private facing: keyof typeof FACE_ROW = 'down';
  private facingBeforeTalk: keyof typeof FACE_ROW | null = null;
  private openedChest = false;
  private stepFrames = WALK_FRAMES;   // frames a step: WALK_FRAMES, or a cutscene walk's pace (stepTo)

  constructor(data: NPCData, texture: Texture, art?: NPCFrames, rng: () => number = Math.random) {
    this.id = data.id;
    this.spawn = { x: data.x, y: data.y };
    this.rng = rng;
    this.tileX = data.x;
    this.tileY = data.y;
    this.dialog = data.dialog;
    this.shopId = data.shopId;
    this.action = data.action;
    this.chestItem = data.chestItem;
    this.chestFlag = data.chestFlag;
    this.chestGold = data.chestGold;
    this.giftItem = data.giftItem;
    this.giftFlag = data.giftFlag;
    this.cutscene = data.cutscene;
    this.talkOnly = !npcDrawsSprite(data.sprite);
    this.wander = !this.talkOnly && (data.wander ?? false);
    this.art = this.talkOnly ? null : art ?? null;
    this.offsetY = this.art ? TILE_SIZE - this.art.frameHeight : 0;
    this.sprite = new Sprite(this.art ? this.art.frames[FACE_ROW.down][0] : texture);
    this.sprite.visible = !this.talkOnly;
    if (art?.scale) this.sprite.scale.set(art.scale);
    const tint = npcTint(data.tint);
    if (tint) this.sprite.tint = tint;
    else if (data.tint !== undefined) console.error(`NPC ${data.id}: tint '${data.tint}' is not #rrggbb`);
    this.sprite.x = data.x * TILE_SIZE;
    this.sprite.y = data.y * TILE_SIZE + this.offsetY;
    this.updateDepth();
  }

  /** Sort by the feet so characters lower on screen draw over those behind them. */
  private updateDepth(): void {
    this.sprite.zIndex = this.sprite.y + (this.art?.frameHeight ?? TILE_SIZE);
  }

  /** A treasure chest (a chest item, or gold: pass CS M1): it never turns and shows as opened once looted. */
  get isChest(): boolean { return this.chestItem !== undefined || this.chestGold !== undefined; }

  get opened(): boolean { return this.openedChest; }

  /** Show the chest as opened (its opened frame, or dimmed when the art has none); set at map load and on looting. */
  setOpened(): void {
    if (!this.isChest || this.openedChest) return;
    this.openedChest = true;
    const open = this.art?.frames[FACE_ROW.down]?.[CHEST_OPEN_COL];
    if (open) this.sprite.texture = open;
    else this.sprite.tint = OPENED_CHEST_TINT;
  }

  /** Turn to face a tile (the hero talking to this NPC); the previous facing is kept for endTalk(). Chests don't. */
  faceToward(x: number, y: number): void {
    if (this.isChest) return;
    const dx = x - this.tileX;
    const dy = y - this.tileY;
    if (dx === 0 && dy === 0) return;
    this.facingBeforeTalk ??= this.facing;
    this.facing = Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : (dy < 0 ? 'up' : 'down');
    this.showFrame(0);
  }

  /** The conversation is over: turn back to the direction faced before it. */
  endTalk(): void {
    if (this.facingBeforeTalk === null) return;
    this.facing = this.facingBeforeTalk;
    this.facingBeforeTalk = null;
    this.showFrame(0);
  }

  get facingDirection(): 'down' | 'up' | 'left' | 'right' { return this.facing; }

  get moving(): boolean { return this.isMoving; }   // a step under way (a wander or stepTo)

  /** CS-L351: a cutscene steps this NPC to the 4-adjacent (x, y) over `frames` frames; update() animates it. */
  stepTo(x: number, y: number, frames = WALK_FRAMES): void {
    const dx = x - this.tileX, dy = y - this.tileY;
    if (Math.abs(dx) + Math.abs(dy) !== 1) { console.error(`NPC ${this.id}: stepTo ${x},${y} is not one cell away`); return; }
    this.facing = dx < 0 ? 'left' : dx > 0 ? 'right' : dy < 0 ? 'up' : 'down';
    [this.moveFromX, this.moveFromY, this.tileX, this.tileY] = [this.tileX, this.tileY, x, y];
    [this.stepFrames, this.isMoving, this.moveProgress] = [Math.max(1, frames), true, 0];
    this.showFrame(0);
  }

  /** An `idleAnim` sheet cycles its walk frames in place at walking pace (one step per WALK_FRAMES), as the original's bats do. */
  private idleFlap(dt: number): void {
    this.idleTime += dt;
    const step = Math.floor(this.idleTime / WALK_FRAMES);
    const seq = this.art?.walkSequence ?? WALK_CYCLE;
    this.showFrame(seq[walkCycleIndex(step, (this.idleTime % WALK_FRAMES) / WALK_FRAMES, this.art?.walkPhases ?? 2) % seq.length]);
  }

  private showFrame(col: number): void {
    const row = this.art?.frames[FACE_ROW[this.facing]];
    if (row) this.sprite.texture = row[col] ?? row[0];
  }

  /**
   * Wander one frame. `canStepTo` decides whether a chosen neighbour tile may be entered (see NpcWander); while
   * `hold` is set (the player is right beside the NPC) no new step starts, though a step under way finishes.
   */
  update(dt: number, canStepTo: (x: number, y: number) => boolean, hold = false): void {
    if (this.art?.idleAnim && !this.isMoving && !this.talkOnly) this.idleFlap(dt);
    if (!this.wander && !this.isMoving) return;

    if (this.isMoving) {
      // Animate sprite from old position to new position (~300ms = ~18 frames at 60fps)
      this.moveProgress += dt;
      const t = Math.min(this.moveProgress / this.stepFrames, 1);
      this.sprite.x = (this.moveFromX + (this.tileX - this.moveFromX) * t) * TILE_SIZE;
      this.sprite.y = (this.moveFromY + (this.tileY - this.moveFromY) * t) * TILE_SIZE + this.offsetY;
      this.updateDepth();
      const seq = this.art?.walkSequence ?? WALK_CYCLE;
      this.showFrame(t >= 1 ? 0 : seq[walkCycleIndex(this.stepsTaken, t, this.art?.walkPhases ?? 2) % seq.length]);
      if (t >= 1) {
        this.isMoving = false;
        this.stepsTaken++;
      }
      return;
    }
    if (hold) return;

    this.wanderTimer += dt;
    if (this.wanderTimer < this.wanderInterval) return;

    // Reset timer to random 120-180 frames (~2-3 seconds)
    this.wanderTimer = 0;
    this.wanderInterval = 120 + Math.floor(this.rng() * 61);

    // Pick random direction
    const dir = DIRECTION_OFFSETS[Math.min(3, Math.floor(this.rng() * 4))];
    const targetX = this.tileX + dir.dx;
    const targetY = this.tileY + dir.dy;

    if (this.art) {
      this.facing = dir.dx < 0 ? 'left' : dir.dx > 0 ? 'right' : dir.dy < 0 ? 'up' : 'down';
      this.showFrame(0);
    }
    if (canStepTo(targetX, targetY)) {
      [this.moveFromX, this.moveFromY, this.tileX, this.tileY] = [this.tileX, this.tileY, targetX, targetY];
      [this.stepFrames, this.isMoving, this.moveProgress] = [WALK_FRAMES, true, 0];
    }
  }
}
