import { BitmapText, Container, Graphics, Sprite } from 'pixi.js';
import type { InputManager } from '../../core/InputManager.js';
import type { BattleView } from '../../battle/types.js';
import type { BattleDisplayManager } from './BattleDisplayManager.js';
import type { Character } from '../../entities/Character.js';
import { mostHurtIndex } from '../../entities/partyTargets.js';
import { NES_FONT } from '../../ui/NESFont.js';
import { PANEL_FONT } from './BattleSceneTypes.js';
import { glyphWidth } from './battleMessageUtils.js';
import { iconsFor, tagsFor, type StatusVisuals } from './fx/statusRules.js';
import { enemyIconRowTop } from './fx/statusIcons.js';
import { headOf } from './fx/texturePixels.js';
import { stoneTextures } from './fx/stoneTextures.js';
import { isMirrored, screenRect } from './fieldMirror.js';
import type { HeroBox } from './heroBody.js';
import { artRect, clearSpot } from './targetLabelPlace.js';
import { acrossIndex, bySide, type TargetSides } from './targetSides.js';
import { colossusArrowAt, colossusIconRowTop, drawColossusBracket, labelFloor, plateColossusLabel } from './colossus/colossusCursor.js';
import { partyId } from '../../battle/battleIds.js';

/** B10: the target arrow is yellow, so it never reads as the active hero's white arrow. */
const TARGET_ARROW = 0xffff00;
/** Px from an enemy's box to a label put under it (targetLabelPlace.ts). */
const LABEL_UNDER = 6;
/** Frames per blink of the target row's cursor in the party panel. */
const BLINK_FRAMES = 15;

/** The enemy target line beside the arrow: the enemy's name and its presented status tags ("Goblin B SLP PSN"). */
export function targetLine(name: string, statuses: readonly string[], visuals: StatusVisuals): string {
  return [name, ...tagsFor(statuses, visuals)].join(' ');
}

export type TargetingSound = 'cursorMove' | 'cursorSelect' | 'cursorCancel';

/** B10: where a party-target cursor starts: the most hurt living member (lowest HP / max), by battle id. */
export function mostHurtMemberId(party: readonly Character[]): string | undefined {
  const i = mostHurtIndex(party);
  return i >= 0 ? partyId(i) : undefined;
}

export class BattleFieldTargeting {
  fieldTargetIndex: number = 0;
  /** The id under the cursor: the cursor stays on it when the target list changes under it (a Remix battle in Active mode). */
  private fieldTargetId: string | null = null;
  fieldTargetIsParty: boolean = false;
  fieldTargetCallback: ((targetId: string) => void) | null = null;
  fieldTargetCancelCallback: (() => void) | null = null;
  fieldTargetRevive: boolean = false;
  targetArrow: Graphics | null = null;
  /** The enemy target line (name and status tags) beside the arrow. */
  targetLabel: BitmapText | null = null;
  /** What the arrow points at: its sprite, the side, and whether status icons sit over the head. */
  private arrowOn: { sprite: Container; isParty: boolean; iconed: boolean } | null = null;
  // L3: Outline around hovered target sprite
  targetOutline: Graphics | null = null;
  // L4: Shared flash timer for target selection effects
  targetFlashTimer: number = 0;
  /** R5: a two-sided field (Surrounded): the cursor runs down one side, then the other; left / right cross over. */
  sides: TargetSides | null = null;
  /** BA-7: true from `enterFieldTargeting` until confirm, cancel or no targets; the visuals draw only while set. */
  private active = false;

  constructor(
    private readonly mainContainer: Container,
    private readonly battle: BattleView,
    private readonly display: BattleDisplayManager,
    private readonly input: InputManager,
    /** I3: cursor sounds while choosing a target. */
    private readonly emit: (event: TargetingSound) => void = () => {},
  ) {}

  /** The id under the cursor (null: no cursor is up). */
  get targetId(): string | null { return this.active ? this.fieldTargetId : null; }

  /** Start choosing a target; the cursor starts on `initialId` when it is a valid target (B10), else on the first. */
  enterFieldTargeting(isParty: boolean, revive: boolean, onConfirm: (targetId: string) => void, onCancel: () => void,
    initialId?: string): boolean {
    this.fieldTargetIsParty = isParty;
    this.fieldTargetRevive = revive;
    this.fieldTargetCallback = onConfirm;
    this.fieldTargetCancelCallback = onCancel;

    const targets = this.getFieldTargets();
    if (targets.length === 0) {
      this.active = false;
      onCancel();
      return false;
    }
    this.fieldTargetIndex = Math.max(0, targets.findIndex(t => t.id === initialId));
    this.fieldTargetId = targets[this.fieldTargetIndex].id;

    this.active = true;
    this.updateTargetArrow([], isParty, this.fieldTargetIndex);
    return true;
  }

  getFieldTargets(): Array<{ id: string; spriteIndex: number }> {
    if (this.fieldTargetIsParty) {
      const party = this.battle.allParty;
      return party
        .map((c, i) => ({ id: partyId(i), hp: c.currentHp, spriteIndex: i }))
        .filter(t => this.fieldTargetRevive ? t.hp <= 0 : t.hp > 0);
    }
    const allEnemies = this.battle.allEnemies;
    return bySide(this.battle.livingEnemies.map(e => ({
      id: e.id,
      spriteIndex: allEnemies.indexOf(e),
    })), this.sides);
  }

  updateFieldTargeting(): void {
    const targets = this.getFieldTargets();
    if (targets.length === 0) {
      this.active = false;
      this.fieldTargetCancelCallback?.();
      this.clearTargetArrow();
      return;
    }
    // the list changed under the cursor (a target fell, an ally rose): stay on the same one, else on the nearest left
    const at = targets.findIndex(t => t.id === this.fieldTargetId);
    const index = at >= 0 ? at : Math.min(this.fieldTargetIndex, targets.length - 1);
    if (index !== this.fieldTargetIndex || at < 0) {
      this.fieldTargetIndex = index;
      this.updateTargetArrow([], this.fieldTargetIsParty, index);
    }
    this.fieldTargetId = targets[index].id;

    if (this.input.isJustPressed('up')) {
      this.fieldTargetIndex = (this.fieldTargetIndex - 1 + targets.length) % targets.length;
      this.fieldTargetId = targets[this.fieldTargetIndex].id;
      this.updateTargetArrow([], this.fieldTargetIsParty, this.fieldTargetIndex);
      this.emit('cursorMove');
    } else if (this.input.isJustPressed('down')) {
      this.fieldTargetIndex = (this.fieldTargetIndex + 1) % targets.length;
      this.fieldTargetId = targets[this.fieldTargetIndex].id;
      this.updateTargetArrow([], this.fieldTargetIsParty, this.fieldTargetIndex);
      this.emit('cursorMove');
    } else if (this.sides && !this.fieldTargetIsParty && (this.input.isJustPressed('left') || this.input.isJustPressed('right'))) {
      const next = acrossIndex(targets, this.fieldTargetIndex, this.input.isJustPressed('left') ? 'left' : 'right', this.sides,
        (i) => { const s = this.display.enemySprites[i]; return s ? s.y + s.height : 0; });   // the feet line
      if (next !== this.fieldTargetIndex) {
        this.fieldTargetIndex = next;
        this.fieldTargetId = targets[next].id;
        this.updateTargetArrow([], false, next);
        this.emit('cursorMove');
      }
    } else if (this.input.isJustPressed('confirm')) {
      const target = targets[this.fieldTargetIndex];
      if (target) {
        this.emit('cursorSelect');
        this.active = false;
        this.clearTargetArrow();
        this.fieldTargetCallback?.(target.id);
        this.fieldTargetCallback = null;
        this.fieldTargetCancelCallback = null;
      }
    } else if (this.input.isJustPressed('cancel')) {
      this.emit('cursorCancel');
      this.active = false;
      this.clearTargetArrow();
      this.fieldTargetCancelCallback?.();
      this.fieldTargetCallback = null;
      this.fieldTargetCancelCallback = null;
    }
  }

  /** Show/update an arrow above the currently highlighted target sprite */
  updateTargetArrow(_ids: string[], isParty: boolean, selectedIndex: number): void {
    this.clearTargetArrow();
    if (selectedIndex < 0) return;
    const targets = this.getFieldTargets();
    const target = targets[selectedIndex];
    if (!target) return;
    const sprites = isParty ? this.display.partySprites : this.display.enemySprites;
    const sprite = sprites[target.spriteIndex];
    if (!sprite) return;
    const arrow = new Graphics();
    arrow.poly([0, 0, 16, 0, 8, 12]).fill(TARGET_ARROW);
    this.mainContainer.addChild(arrow);
    this.targetArrow = arrow;
    const enemy = isParty ? undefined : this.battle.allEnemies[target.spriteIndex];
    const statuses = this.display.presented?.enemies[target.spriteIndex]?.statuses ?? [];
    const visuals = this.display.statusVisuals?.() ?? {};
    this.arrowOn = { sprite, isParty, iconed: !!enemy && iconsFor(statuses, visuals).length > 0 };
    if (enemy) {
      const label = new BitmapText({ text: targetLine(`${enemy.displayName ?? enemy.data.name}${enemy.data.typeWord ? `: ${enemy.data.typeWord}` : ''}`, statuses, visuals),
        style: { fontFamily: NES_FONT, fontSize: PANEL_FONT, fill: TARGET_ARROW } });
      this.mainContainer.addChild(label);
      this.targetLabel = label;
    }
    this.placeArrow();
    if (this.targetLabel) plateColossusLabel(this.targetLabel, sprite);   // C6-8: a dark plate on a colossus
  }

  /** Put the arrow and the label at their target as it stands now (the target may be moving: an ATB battle's cursor
   *  opens while actions play). */
  private placeArrow(): void {
    const { targetArrow: arrow, targetLabel: label, arrowOn } = this;
    if (!arrow || !arrowOn) return;
    const { sprite, isParty, iconed } = arrowOn;
    const offsetX = isParty ? 24 : 40;
    const at = screenRect(sprite);                   // pass CL: an oversize hero's body, not its cell (R5: on screen)
    const flipped = isMirrored(sprite);              // R5: a mirrored actor's arrow and label sit at its other shoulder
    arrow.position.set(...(colossusArrowAt(sprite) ?? [flipped ? at.x + at.width - offsetX - 16 : at.x + offsetX, at.y - 20]));
    if (!label) return;
    // play-test item 5: with status icons above the head, the label (and its arrow) sit above the icon row
    const iconTop = iconed ? this.iconRowTop(sprite) : Infinity;
    const labelY = Math.max(labelFloor(sprite), Math.min(Math.round(arrow.y - 10), Math.floor(iconTop - 4 - PANEL_FONT)));
    arrow.y = labelY + 10;
    const width = label.text.length * glyphWidth(PANEL_FONT);
    const above = { x: Math.round(flipped ? arrow.x - 8 - width : arrow.x + 24), y: labelY, width, height: PANEL_FONT };
    const spot = this.crowded(sprite) ? clearSpot([above, { ...above, y: Math.round(at.y + at.height + LABEL_UNDER) }], this.otherEnemies(sprite)) : above;
    label.position.set(spot.x, spot.y);
  }

  /** R5: a field with a mirrored enemy (a Back Attack, Surrounded) packs its sides: there the label keeps off the others. */
  private crowded(sprite: Container): boolean {
    return !colossusArrowAt(sprite) && this.display.enemySprites.some((s) => isMirrored(s));
  }

  /** The drawings of the other enemies that stand, in this container's space. */
  private otherEnemies(sprite: Container): HeroBox[] {
    return this.display.enemySprites.filter((s, i) => s !== sprite && s.visible && (this.battle.allEnemies[i]?.currentHp ?? 0) > 0)
      .map((s) => artRect(s, this.mainContainer));
  }

  /** The top of an enemy's status icon row in this container's space (the head as statusFx finds it). */
  private iconRowTop(sprite: Container): number {
    const top = colossusIconRowTop(sprite);
    if (top !== null) return top;
    const h = sprite instanceof Sprite ? headOf(stoneTextures.coloured(sprite.texture)) : null;
    const b = sprite.getBounds();
    const head = h ? this.mainContainer.toLocal(sprite.toGlobal(h)).y : this.mainContainer.toLocal({ x: b.x, y: b.y }).y + b.height * 0.33;
    return enemyIconRowTop(head);
  }

  clearTargetArrow(): void {
    this.arrowOn = null;
    if (this.targetArrow) {
      this.mainContainer.removeChild(this.targetArrow);
      this.targetArrow = null;
    }
    if (this.targetLabel) {
      this.mainContainer.removeChild(this.targetLabel);
      this.targetLabel.destroy();
      this.targetLabel = null;
    }
    // L3: Clear outline
    if (this.targetOutline) {
      this.mainContainer.removeChild(this.targetOutline);
      this.targetOutline = null;
    }
    // L4: Reset flash timer and tints
    this.targetFlashTimer = 0;
    for (const t of this.display.enemyListTexts) t.tint = 0xffffff;
    this.display.updateEnemyListDeadTints();
    this.display.partyPanel.setTarget(-1);
  }

  /** Update target outline and flash effects during target selection */
  updateTargetVisuals(): void {
    // BA-7: after confirm or cancel in the same frame, drawing would leave an outline that nothing removes
    if (!this.active) return;
    this.targetFlashTimer++;
    const targets = this.getFieldTargets();
    const target = targets[this.fieldTargetIndex];
    if (target) {
      const sprites = this.fieldTargetIsParty ? this.display.partySprites : this.display.enemySprites;
      const sprite = sprites[target.spriteIndex];
      if (sprite) {
        if (!this.targetOutline) {
          this.targetOutline = new Graphics();
          this.mainContainer.addChild(this.targetOutline);
        }
        if (!colossusArrowAt(sprite)) this.placeArrow();   // the arrow and the label follow a target that moves
        this.targetOutline.clear();
        if (!drawColossusBracket(this.targetOutline, sprite)) {   // a colossus: the bracket, never an off-screen outline
          const r = screenRect(sprite);                  // pass CL: the body box (R5: on screen)
          this.targetOutline.rect(-3, -3, r.width + 6, r.height + 6).stroke({ width: 2, color: 0xffffff });
          this.targetOutline.position.set(r.x, r.y);
        }
        this.targetOutline.alpha = 0.3 + 0.7 * Math.abs(Math.sin(this.targetFlashTimer * 0.12));
      }
    }
    // L4: Flash the enemy list line; a party target lights its row in the party panel (cursor + highlight)
    const sinVal = Math.sin(this.targetFlashTimer * 0.12);
    if (target && this.fieldTargetIsParty) {
      if (this.display.partyPanel.targetIndex !== target.spriteIndex) this.display.partyPanel.setTarget(target.spriteIndex);
      this.display.partyPanel.blinkTarget(Math.floor(this.targetFlashTimer / BLINK_FRAMES) % 2 === 0);
    } else if (target && !this.fieldTargetIsParty) {
      const enemy = this.battle.allEnemies[target.spriteIndex];
      if (enemy) {
        const listIdx = this.display.listIndexFor(enemy);
        if (listIdx !== undefined) {
          // Reset all list tints first
          for (let i = 0; i < this.display.enemyListTexts.length; i++) {
            const e = this.display.enemyListTexts[i];
            // Preserve gray for all-dead groups
            e.tint = 0xffffff;
          }
          this.display.updateEnemyListDeadTints();
          // Pulse selected between white and yellow
          const t = this.display.enemyListTexts[listIdx];
          if (t) t.tint = sinVal > 0 ? 0xffff00 : 0xffffff;
        }
      }
    }
  }
}
