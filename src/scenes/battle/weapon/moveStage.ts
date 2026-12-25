/**
 * Pass RA (docs/REMIX_ATTACK_PLAN.md 5.2, E4 to E6): what a move shows beside the hero's frames while it plays in
 * battle: the overlay state of each step, the projectile, and each hit effect on its step. The party attack timeline
 * tells it which step has started (`step`), when the action resolved (`resolved`) and when the hero stands at READY
 * again (`ready`); the projectile flies on the battle layers' frame clock.
 * - Overlay: a step shows its `overlay` state (none named: `shown`); before the first step and from READY on the
 *   class's `rest` state applies (partySpriteView `overlayOf`).
 * - Projectile: it leaves as its `fromStep` starts (moveProjectile.ts `launchPoint`) and flies to the middle of the
 *   target. The weapon's own sprite (`weapon`) hides the hero's overlay while it is away; with `returns` it flies
 *   back to where it left the hand and the overlay shows again, else the overlay stays hidden until READY.
 *   RA3 `blink` (the void walker): no travel; the weapon stands at the target for the flight's frames, then is gone
 *   until READY, so it is never drawn between the hero and the target.
 * - Effects: each is drawn over every enemy the attack damaged, on its step, or as the projectile arrives
 *   (moveHits.ts). None is drawn before the action has resolved (those wait for it) and none on a miss.
 * - Pass RA-F: `showKey` names the move's key the hero shows now, so the party view shows a key beyond the third by
 *   its frame name; the timeline tells it with every frame, the stage itself while it plays the steps after the hit.
 *   The action is computed as the hit step starts (`resolved`), so those steps and their effects play at once,
 *   whether the action is presented then or on a later `resolve` step.
 * - Factory bead tf-dzs: an arrow, a bolt and a shot are drawn sprites of the battle-fx atlas (projectileSprite.ts;
 *   the weapon's family may name its own, `projectiles.families`), and a gun's shot leaves a flash at the muzzle
 *   (muzzleFlash.ts).
 * A class without attack moves never reaches this file (the timeline has no move).
 */
import { Graphics, type Container } from 'pixi.js';
import type { DamageEvent } from '../../../battle/BattleStateMachine.js';
import { WEAPON_SPRITE, type MoveEffect, type MoveKey, type OverlayState, type ProjectilesData } from '../../../types/attackMoves.js';
import { hitStep, type ResolvedMove } from '../../../data/attackMoves.js';
import type { WeaponFrames } from '../../../rendering/WeaponArt.js';
import type { BattleLayers } from '../BattleLayers.js';
import type { BattleEffects } from '../BattleEffects.js';
import type { PartySpriteView } from '../partySpriteView.js';
import { heroRect } from '../heroBody.js';
import { layerFor } from '../fieldMirror.js';
import { keyPose, movePostPlayed, moveStepAt } from './moveChoreography.js';
import type { BattlePose } from '../../../rendering/CharacterAtlas.js';
import { landEffect, targetBox } from './moveHits.js';
import { centreOf, flightAt, flightFrames, launchPoint, type Pt } from './moveProjectile.js';
import { aimProjectile, buildProjectile, drawTether, projectileName } from './projectileSprite.js';
import { MuzzleFlash } from './muzzleFlash.js';
import { fxSource } from '../fx/fxSource.js';
import type { FxAtlas } from '../fx/fxAtlas.js';

export { HIT_EFFECT_FRAMES } from './moveHits.js';

export interface StageDisplay {
  party?: PartySpriteView; enemySprites: Container[]; partySprites: Container[];
  setActorPose?(sprite: Container, pose: BattlePose | null): void;
}

interface Flight { shot: Container; line: Graphics | null; frames: WeaponFrames | null; from: Pt; to: Pt; t: number; back: boolean; home: Pt; blink: boolean }
interface Run {
  i: number; actor: Container; target: Container | null; move: ResolvedMove;
  step: number; resolved: boolean; hits: Container[]; pending: MoveEffect[]; flight: Flight | null; away: boolean;
  /** Frames since the action resolved, while the stage plays the steps after the hit (`handed`: the timeline took over). */
  since: number; handed: boolean; flash: MuzzleFlash | null;
}

export class MoveStage {
  private run: Run | null = null;

  constructor(private readonly layers: BattleLayers, private readonly display: StageDisplay, private readonly effects: BattleEffects,
    private readonly atlas: FxAtlas = fxSource.atlas) {
    layers.onUpdate((dt) => this.update(dt));
  }

  private get data(): ProjectilesData | undefined { return this.display.party?.motion?.projectiles; }
  /** True while a projectile is in the air (tests, previews). */
  get flying(): boolean { return !!this.run?.flight; }
  /** The projectile in the air, or null. */
  get projectile(): Container | null { return this.run?.flight?.shot ?? null; }

  /** A Fight with a move starts. */
  begin(actor: Container, target: Container | null, move: ResolvedMove): void {
    this.end();
    this.run = { i: this.display.partySprites.indexOf(actor), actor, target, move, step: 0, resolved: false, hits: [], pending: [], flight: null, away: false, since: 0, handed: false, flash: null };
  }

  /** Frames the projectile will fly (measured from where the hero stands now; 0: no projectile, target or data). */
  get flightFrames(): number {
    const r = this.run;
    const data = this.data;
    const p = r?.move.projectile;
    if (!r || !p || !data || !r.target) return 0;
    const to = centreOf(targetBox(r.target));
    return flightFrames(data, this.leaveFrom(r, p.fromStep, to), to);
  }

  private leaveFrom(r: Run, step: number, to: Pt): Pt {
    const key = r.move.move.sequence[step - 1]?.key ?? 2;
    return launchPoint(r.move.projectile?.sprite === WEAPON_SPRITE, this.display.party?.weaponRect(r.i, keyPose(key), key) ?? null, heroRect(r.actor), to);
  }

  /** Step `n` of the sequence has started (and every one before it): its overlay state, its projectile, its effects. */
  step(n: number): void {
    const r = this.run;
    if (!r) return;
    for (let k = r.step + 1; k <= Math.min(n, r.move.move.sequence.length); k++) {
      r.step = k;
      if (r.move.move.projectile?.fromStep === k) this.launch(r);   // bare hands: no projectile, its effects land at once
      this.setOverlay(r);
      for (const e of r.move.move.effects) if (e.step === k) this.land(r, e);
    }
  }

  /** The move's key the hero shows now (undefined: none, a bridge or the way back): the party view shows it by name. */
  showKey(key: MoveKey | undefined): void {
    const r = this.run;
    if (!r) return;
    if (key === undefined) this.display.party?.keyOverride.delete(r.i); else this.display.party?.keyOverride.set(r.i, key);
  }

  private setOverlay(r: Run): void {
    const s = r.move.move.sequence[r.step - 1];
    const own: OverlayState = s?.overlay ?? 'shown';
    const party = this.display.party;
    party?.overlayOverride.set(r.i, r.away ? 'hidden' : own);
    if (s?.frame && own === 'named') party?.namedOverride.set(r.i, s.frame); else party?.namedOverride.delete(r.i);
  }

  private launch(r: Run): void {
    const p = r.move.projectile;
    const data = this.data;
    if (!p || !data || !r.target) return this.arrive(r);   // nothing to fly: its effects land at once
    const to = centreOf(targetBox(r.target));
    const from = this.leaveFrom(r, r.step, to);
    const weapon = p.sprite === WEAPON_SPRITE ? this.display.party?.weaponOf(r.i) ?? null : null;
    const frames = weapon ? this.display.party?.weaponFrames(r.i) ?? null : null;
    const family = this.display.party?.weaponOf(r.i)?.family;
    const sprite = buildProjectile(projectileName(p.sprite, data, family), data, frames, this.atlas);
    const line = p.tether ? new Graphics() : null;
    const layer = layerFor(r.actor, this.layers.fx.spell);   // R5: a mirrored hero's shot flies in its own space
    if (line) { line.label = 'projectile.tether'; layer.addChild(line); }
    layer.addChild(sprite);
    r.flight = { shot: sprite, line, frames, from, to, t: 0, back: false, home: { x: r.actor.x, y: r.actor.y }, blink: !!p.blink };
    r.away = p.sprite === WEAPON_SPRITE;
    r.flash?.end();
    r.flash = r.away ? null : MuzzleFlash.fire(data, family, this.atlas, layer, from, to);
    this.place(r, r.flight);
  }

  /** The hand's point now: where the projectile left it, moved with the hero since. */
  private hand(r: Run, f: Flight): Pt {
    return { x: f.from.x + r.actor.x - f.home.x, y: f.from.y + r.actor.y - f.home.y };
  }

  private place(r: Run, f: Flight): void {
    const a = f.back ? f.to : f.from;
    const b = f.back ? this.hand(r, f) : f.to;
    // RA3 blink: no travel, the weapon stands at the target for the flight's frames
    const at = f.blink ? f.to : flightAt(a, b, f.t, this.flightOf(f));
    aimProjectile(f.shot, f.frames, at, a, b);
    const t = this.data?.tether;
    if (f.line && t) {
      drawTether(f.line, t, this.hand(r, f), at);
    }
  }

  private flightOf(f: Flight): number {
    const d = this.data;
    return d ? flightFrames(d, f.from, f.to) : 0;
  }

  private update(dt: number): void {
    const r = this.run;
    if (!r || dt <= 0) return;
    if (r.resolved && !r.handed) this.after(r, dt);
    if (r.flash && !r.flash.update(dt)) r.flash = null;
    const f = r.flight;
    if (!f) return;
    f.t += dt;
    this.place(r, f);
    if (f.t < this.flightOf(f)) return;
    if (f.back) this.caught(r); else this.arrive(r);
  }

  /** While the result is shown: the hit step for its own frames, then each later step as its time comes (its key,
   *  its overlay state, its effects), where the hero stands; the last one holds until the hero goes back. */
  private after(r: Run, dt: number): void {
    r.since += dt;
    const m = r.move.move;
    const hit = hitStep(m);
    const due = r.since < m.sequence[hit - 1].frames ? hit : moveStepAt(m, 'return', movePostPlayed(m, r.since));
    if (due <= r.step) return;
    this.step(due);
    const key = r.move.move.sequence[due - 1].key;
    this.showKey(key);
    this.display.setActorPose?.(r.actor, keyPose(key));
  }

  /** The hero starts back: the timeline plays what is left of the steps after the hit. Returns the frames of them
   *  already played. */
  handOver(): number {
    const r = this.run;
    if (!r) return 0;
    r.handed = true;
    return r.resolved ? movePostPlayed(r.move.move, r.since) : 0;
  }

  /** The projectile reaches the target: its `arrival` effects; then it flies back, or is gone. */
  private arrive(r: Run): void {
    for (const e of r.move.move.effects) if (e.step === 'arrival') this.land(r, e);
    const f = r.flight;
    if (!f) return;
    if (r.move.projectile?.returns) { f.back = true; f.t = 0; this.place(r, f); } else this.drop(r);
  }

  /** A returning projectile is back in the hand: the overlay shows the step's state again. */
  private caught(r: Run): void {
    this.drop(r);
    r.away = false;
    this.setOverlay(r);
    this.display.party?.reshow(r.i);
  }

  private drop(r: Run): void {
    const f = r.flight;
    if (!f) return;
    for (const c of [f.shot, f.line]) if (c) { c.parent?.removeChild(c); c.destroy(); }
    r.flight = null;
  }

  private land(r: Run, e: MoveEffect): void {
    if (r.resolved) landEffect(this.effects, this.display.party, r.i, r.move, e, r.hits); else r.pending.push(e);
  }

  /** The action has resolved: a projectile still on its way out arrives now; the effects that were waiting are drawn
   *  over every enemy it damaged. */
  resolved(events: readonly DamageEvent[]): void {
    const r = this.run;
    if (!r || r.resolved) return;
    r.resolved = true;
    // an enemy struck twice (plan E13: the off hand's own damage event) is one place to draw each effect
    r.hits = [...new Set(events.filter((e) => e.targetId.startsWith('enemy_') && !e.isHeal)
      .flatMap((e) => this.display.enemySprites[parseInt(e.targetId.split('_')[1], 10)] ?? []))];
    if (r.flight && !r.flight.back) this.arrive(r);
    for (const e of r.pending.splice(0)) this.land(r, e);
  }

  /** The hero stands at READY again: the move is over, the class's `rest` state applies (a thrown weapon is back). */
  ready(): void {
    const r = this.run;
    if (!r) return;
    this.drop(r);
    r.flash?.end();
    r.flash = null;
    r.away = false;
    this.display.party?.overlayOverride.delete(r.i);
    this.display.party?.namedOverride.delete(r.i);
    this.display.party?.keyOverride.delete(r.i);
  }

  /** The action is over (or another starts). */
  end(): void {
    this.ready();
    this.run = null;
  }
}
