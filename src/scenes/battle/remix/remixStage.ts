/**
 * The Remix battle's presenter (docs/REMIX_ATB_CORE_PLAN.md 1.4, 3): plays one staged action with the classic
 * choreography pieces, inside the action's stage time. No announce hold and no result hold: the hero lunges or casts,
 * the numbers land on the contact frame (or the effect's impact), the hero returns in the last frames; an enemy plays
 * its own attack or cast motion. A lost turn shows a word over the actor. The action was resolved by the machine when
 * it took the stage; the display shows its outcome only when the presenter presents it.
 */
import type { Container } from 'pixi.js';
import type { ActionResult, BattleView, DamageEvent, NextActionInfo } from '../../../battle/types.js';
import { actionInfo, actionResult } from '../../../battle/remix/remixInfo.js';
import type { StagedAction } from '../../../battle/remix/remixTurn.js';
import type { SpellData } from '../../../types/index.js';
import { emitActionSounds, measureReach, type ActionSound } from '../actionHelpers.js';
import type { ActionNumbers, PlacedNumber } from '../actionNumbers.js';
import { advanceAt, advanceFrames, castAt, castReturnAt, CAST_FRAMES, pickAttackStyle, returnAt, RETURN_FRAMES, type AttackFrame,
  type AttackReach, type AttackStyle } from '../attackChoreography.js';
import type { BattleDisplayManager } from '../BattleDisplayManager.js';
import type { BattleEffects } from '../BattleEffects.js';
import type { BattleLayers } from '../BattleLayers.js';
import type { ActionFx, StatusFx } from '../fx/index.js';
import { clampHeroY } from '../heroBody.js';
import { actionTargetIds, type StatusDiff, type TargetSource } from '../presentedState.js';
import { compactResult } from '../TurnList.js';
import { MoveStage } from '../weapon/moveStage.js';
import { RemixMovePlayer } from './remixMovePlayer.js';
import { FRAMES_PER_SECOND } from '../../../battle/remix/atbRules.js';

export interface StageHost {
  battle: BattleView;
  display: BattleDisplayManager;
  effects: BattleEffects;
  numbers: ActionNumbers;
  fx: ActionFx;
  statusFx: StatusFx;
  spells: readonly SpellData[];
  emit(event: ActionSound): void;
  /** An action takes the stage, before anything of it is measured or moved (R5: the heroes turn to it). */
  onStage?(info: NextActionInfo): void;
  /** The action is presented: its line goes to the log. */
  onPresent(info: NextActionInfo, result: ActionResult): void;
  /** Where a move draws its projectile and effects (none: a move shows the hero's frames only). */
  layers?: BattleLayers;
  /** The random source of the hero's attack style. */
  rng?: () => number;
}

type Motion = 'melee' | 'cast' | 'enemy' | 'none';
interface Playing {
  action: StagedAction; info: NextActionInfo; result: ActionResult; diff: StatusDiff;
  motion: Motion; t: number; total: number;
  actor: Container | null; home: { x: number; y: number }; target: Container | null; targetIds: string[];
  style: AttackStyle; reach: AttackReach; advance: number; last: AttackFrame;
  /** The frame the outcome is presented at (null: not known yet: an effect's impact, an enemy's contact). */
  presentAt: number | null; presented: boolean; enemyIndex: number; fxStarted: boolean;
  /** The hero plays its class's attack move (pass RA): the move draws its own effects, not the slash. */
  moved: boolean;
  /** Plan E13: the move swings each hand on its own step, so the main hand's events are shown as its step starts. */
  hands: boolean;
  /** The events shown before the action was presented (the main hand's), and their numbers on screen. */
  early: DamageEvent[]; earlyNumbers: PlacedNumber[];
}

/** Frames an enemy with no pose art waits before its blow lands. */
export const PLAIN_ENEMY_CONTACT = 12;
/** The motion of a missed Fight (the stage gives it 30 frames): straight in, straight back. */
const MISS_STYLE: AttackStyle = 'dash';

/**
 * Who is alive as the screen shows it. The machine resolved the action before it took the stage, so the live state
 * already has its dead: a target the action kills is still standing on screen and still gets the action's effect.
 */
function shownAlive(display: BattleDisplayManager): TargetSource {
  const hp = (list: readonly { hp: number }[]): { currentHp: number }[] => list.map((a) => ({ currentHp: a.hp }));
  return { allParty: hp(display.presented.party), allEnemies: hp(display.presented.enemies) };
}

export class RemixStage {
  private now: Playing | null = null;
  private readonly moves: RemixMovePlayer;
  constructor(private readonly host: StageHost) {
    this.moves = new RemixMovePlayer(host.layers ? new MoveStage(host.layers, host.display, host.effects) : null);
  }

  /** An action is on stage and not yet over. */
  get playing(): boolean { return this.now !== null; }
  /** The action on stage has been presented (its numbers and state are on screen). */
  get presented(): boolean { return this.now?.presented ?? true; }
  /** Frames into the action on stage. */
  get frame(): number { return this.now?.t ?? 0; }

  /** Start `action` (already resolved); `diff` is what it did to statuses. The one before is finished first. */
  play(action: StagedAction, diff: StatusDiff): void {
    this.finish();
    const { battle, display, spells } = this.host;
    const info = actionInfo(action, battle, spells);
    this.host.onStage?.(info);
    const sprite = (id: string | undefined): Container | null => {
      const i = Number(id?.split('_')[1]);
      return (id?.startsWith('party_') ? display.partySprites[i] : id ? display.enemySprites[i] : null) ?? null;
    };
    const actor = sprite(action.actorId), target = sprite(info.targetId);
    const type = action.command?.type;
    const motion: Motion = !action.command || !actor || type === 'run' || (action.kind === 'lost' && !action.missed) ? 'none'
      : action.isEnemy ? 'enemy' : type === 'fight' || (type === 'ability' && (action.kind === 'heroFight' || action.missed)) ? 'melee' : 'cast';
    const total = Math.round(action.seconds * FRAMES_PER_SECOND);
    const style: AttackStyle = motion !== 'melee' ? 'lunge' : display.rangedActor(actor) ? 'ranged' : action.missed ? MISS_STYLE
      : pickAttackStyle(this.host.rng);
    const advance = Math.min(advanceFrames(style), Math.max(1, total - RETURN_FRAMES));
    // pass RA: a class with attack moves plays its weapon's move, a miss too (the party view knows it)
    const move = motion === 'melee' && actor ? display.party?.moveOf(display.partySprites.indexOf(actor)) ?? null : null;
    const moved = !!move && !!actor && this.moves.begin(actor, target, move, total);
    this.now = {
      action, info, result: actionResult(action), diff, motion, t: 0, total, actor, target, style, advance,
      home: { x: actor?.x ?? 0, y: actor?.y ?? 0 }, last: { dx: 0, dy: 0, pose: 'ready' },
      targetIds: actionTargetIds(info, shownAlive(display), spells.find((s) => s.id === info.spellId)?.targeting),
      reach: motion === 'melee' && actor ? measureReach(actor, target) : { dx: 0, dy: 0 },
      presentAt: motion === 'none' ? 0 : null, presented: false,
      enemyIndex: action.isEnemy && actor ? display.enemySprites.indexOf(actor) : -1, fxStarted: false, moved,
      hands: moved && !!move?.move.effects.some((e) => e.hand === 'off'), early: [], earlyNumbers: [],
    };
    if (motion === 'cast' && actor) display.setActorPose(actor, 'cast_gather');
    if (motion === 'enemy') this.startEnemy(this.now);
    this.step(this.now);
  }

  update(dt: number): void {
    const p = this.now;
    if (!p || dt <= 0) return;
    p.t += dt;
    this.step(p);
    if (p.t >= p.total) this.finish();
  }

  /** End the action on stage now: present it if it was not, put its actor back in line. */
  finish(): void {
    const p = this.now;
    if (!p) return;
    if (!p.presented) this.present(p);
    if (p.actor && !p.action.isEnemy) {
      // an action with no motion never moved its actor: a Row command's walk (remixRowView.ts) keeps the place it gave
      if (p.motion !== 'none') p.actor.position.set(p.home.x, p.home.y);
      this.host.display.setActorPose(p.actor, null);
      this.host.display.throwWeapon(p.actor, null);
    }
    this.moves.end();
    this.now = null;
  }

  private step(p: Playing): void {
    if (p.motion === 'melee') this.stepMelee(p);
    else if (p.motion === 'cast') this.stepCast(p);
    else if (p.motion === 'enemy') this.stepEnemy(p);
    if (!p.presented && p.presentAt !== null && p.t >= p.presentAt) this.present(p);
  }

  private stepMelee(p: Playing): void {
    if (p.moved) return this.stepMove(p);
    const back = p.total - RETURN_FRAMES;
    if (p.t >= p.advance && !p.fxStarted) this.startFx(p);   // the contact frame: a ranged shot's effect, else at once
    if (p.t < p.advance) this.place(p, advanceAt(p.style, (p.t / p.advance) * advanceFrames(p.style), p.reach, { rise: this.host.display.isRising(p.actor) }));
    else if (p.t < back) this.place(p, advanceAt(p.style, advanceFrames(p.style), p.reach));
    else this.place(p, returnAt(p.last, p.t - back, p.style), false);
  }

  /** A move: the hero's frames from the move's own timeline; the action is presented as its `resolve` step starts.
   *  Plan E13: on a move that swings each hand on its own step, the main hand's events are shown as the hit step
   *  starts (`presentMain`), the rest with the action. */
  private stepMove(p: Playing): void {
    const { frame, arrived } = this.moves.at(p.t, { rise: this.host.display.isRising(p.actor) }, () => {
      this.startFx(p);
      const wait = this.moves.resolved(p.result.missed ? [] : p.result.damageEvents);
      p.presentAt = Math.min(Math.max(p.presentAt ?? 0, p.t + wait), Math.max(p.t, p.total - 1));
      if (p.hands && wait > 0 && !p.result.missed) this.presentMain(p);
    });
    this.place(p, frame, !arrived);
  }

  private stepCast(p: Playing): void {
    if (p.t < CAST_FRAMES) return this.place(p, castAt(p.t, { rise: this.host.display.isRising(p.actor) }));
    if (!p.fxStarted) this.startFx(p);
    // the caster's return starts at the effect's impact
    if (p.presentAt !== null && p.t >= p.presentAt) this.place(p, castReturnAt(p.last, p.t - p.presentAt), false);
  }

  private startEnemy(p: Playing): void {
    const view = this.host.display.enemyView;
    const type = p.action.command?.type;
    if (!view || p.enemyIndex < 0) return;
    if (type === 'magic') view.poses.playCast(p.enemyIndex); else view.playAttack(p.enemyIndex, p.target);
  }

  private stepEnemy(p: Playing): void {
    if (p.fxStarted) return;
    const poses = this.host.display.enemyView?.poses;
    const out = poses && p.enemyIndex >= 0 ? poses.attackOutDone(p.enemyIndex) : p.t >= PLAIN_ENEMY_CONTACT;
    // the stage's time is the limit: an attack motion longer than it still lands inside it
    if (out || p.t >= p.total - 1) this.startFx(p);
  }

  /** Start the action's effect (a spell, an item, a ranged shot); the outcome is presented at its impact frame. */
  private startFx(p: Playing): void {
    p.fxStarted = true;
    const targets = p.targetIds.flatMap((id) => {
      const i = Number(id.split('_')[1]);
      return (id.startsWith('party_') ? this.host.display.partySprites[i] : this.host.display.enemySprites[i]) ?? [];
    });
    const impact = this.host.fx.play(p.info, p.result, { targetIds: p.targetIds, targets, actor: p.actor, diff: p.diff });
    p.presentAt = Math.min(p.t + impact, Math.max(p.t, p.total - 1));
  }

  /** Plan E13: the main hand's strike of a two-weapon Fight, as its slash lands: its number, the enemy's hurt pose
   *  and the hit sound. The panels, the sprites' state and the log line wait for the action's presentation. */
  private presentMain(p: Playing): void {
    p.early = p.result.damageEvents.filter((e) => e.hand === 'main');
    if (p.early.length === 0) return;
    const later = p.result.damageEvents.some((e) => e.hand !== 'main' && !e.isHeal && e.damage > 0);
    p.earlyNumbers = this.host.numbers.spawn(p.early, { final: !later });
    emitActionSounds(p.info, { ...p.result, damageEvents: p.early }, (event) => this.host.emit(event));
  }

  /** The outcome on screen: numbers, the slash, sounds, panels and sprites, status overlays, the log line. Events
   *  shown before (`presentMain`) are not shown again: the rest land beside their numbers. */
  private present(p: Playing): void {
    const { display, numbers, effects } = this.host;
    p.presented = true;
    const rest = p.early.length ? p.result.damageEvents.filter((e) => !p.early.includes(e)) : p.result.damageEvents;
    numbers.spawn(rest, { beside: p.earlyNumbers });
    if (p.result.missed && p.target) numbers.addFloat('Miss', 'miss', p.target);
    if (!p.action.command && p.actor) {
      const word = compactResult(p.result.messages, p.info.actorName).split(' ')[0];   // "Asleep", "Stunned"
      if (word) numbers.addFloat(word, 'miss', p.actor);
    }
    if (p.motion === 'melee' && !p.moved) numbers.slashTargets(p.result.damageEvents);
    emitActionSounds(p.info, p.early.length ? { ...p.result, damageEvents: rest } : p.result, (event) => this.host.emit(event));
    display.holds = [];
    display.updatePartyDisplay();
    display.updateEnemySprites(effects.dyingEnemies);
    display.updatePartySprites();
    this.host.statusFx.sync(p.diff);
    this.host.onPresent(p.info, p.result);
  }

  private place(p: Playing, f: AttackFrame, remember = true): void {
    if (!p.actor) return;
    p.actor.position.set(p.home.x + f.dx, clampHeroY(p.actor, p.home.y + f.dy));
    this.host.display.setActorPose(p.actor, f.pose);
    this.host.display.throwWeapon(p.actor, f.thrown ?? null);
    if (remember) p.last = f;
  }
}
