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
 * - Effects: each is drawn over every enemy the attack damaged, on its step, or as the projectile arrives. None is
 *   drawn before the action has resolved (those wait for it) and none on a miss.
 * A class without attack moves never reaches this file (the timeline has no move).
 */
import { Container, Graphics, Sprite } from 'pixi.js';
import type { DamageEvent } from '../../../battle/BattleStateMachine.js';
import { hexColour, WEAPON_SPRITE, type OverlayState, type ProjectilesData } from '../../../types/attackMoves.js';
import type { HitEffectName } from '../../../types/weapons.js';
import type { ResolvedMove } from '../../../data/attackMoves.js';
import { WEAPON_SCALE, type WeaponFrames } from '../../../rendering/WeaponArt.js';
import type { BattleLayers } from '../BattleLayers.js';
import type { BattleEffects } from '../BattleEffects.js';
import type { PartySpriteView } from '../partySpriteView.js';
import { heroRect } from '../heroBody.js';
import { colossusAt } from '../colossus/colossusProxy.js';
import { keyPose } from './moveChoreography.js';
import { hitEffect } from './hitEffects.js';
import { effectTint } from './profileEffects.js';
import { centreOf, flightAt, flightFrames, launchPoint, travelAngleIndex, travelRotation, type Pt } from './moveProjectile.js';

/** Frames a hit effect stays (the classic slash's). */
export const HIT_EFFECT_FRAMES = 12;

export interface StageDisplay { party?: PartySpriteView; enemySprites: Container[]; partySprites: Container[] }

interface Flight { shot: Container; line: Graphics | null; frames: WeaponFrames | null; from: Pt; to: Pt; t: number; back: boolean; home: Pt }
interface Run {
  i: number; actor: Container; target: Container | null; move: ResolvedMove;
  step: number; resolved: boolean; hits: Container[]; pending: HitEffectName[]; flight: Flight | null; away: boolean;
}

const targetBox = (s: Container) => colossusAt(s)?.slashBox() ?? heroRect(s);

export class MoveStage {
  private run: Run | null = null;

  constructor(private readonly layers: BattleLayers, private readonly display: StageDisplay, private readonly effects: BattleEffects) {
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
    this.run = { i: this.display.partySprites.indexOf(actor), actor, target, move, step: 0, resolved: false, hits: [], pending: [], flight: null, away: false };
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
    return launchPoint(r.move.projectile?.sprite === WEAPON_SPRITE, this.display.party?.weaponRect(r.i, keyPose(key)) ?? null, heroRect(r.actor), to);
  }

  /** Step `n` of the sequence has started (and every one before it): its overlay state, its projectile, its effects. */
  step(n: number): void {
    const r = this.run;
    if (!r) return;
    for (let k = r.step + 1; k <= Math.min(n, r.move.move.sequence.length); k++) {
      r.step = k;
      if (r.move.move.projectile?.fromStep === k) this.launch(r);   // bare hands: no projectile, its effects land at once
      this.setOverlay(r);
      for (const e of r.move.move.effects) if (e.step === k) this.land(r, e.effect);
    }
  }

  private setOverlay(r: Run): void {
    const own: OverlayState = r.move.move.sequence[r.step - 1]?.overlay ?? 'shown';
    this.display.party?.overlayOverride.set(r.i, r.away ? 'hidden' : own);
  }

  private launch(r: Run): void {
    const p = r.move.projectile;
    const data = this.data;
    if (!p || !data || !r.target) return this.arrive(r);   // nothing to fly: its effects land at once
    const to = centreOf(targetBox(r.target));
    const from = this.leaveFrom(r, r.step, to);
    const weapon = p.sprite === WEAPON_SPRITE ? this.display.party?.weaponOf(r.i) ?? null : null;
    const frames = weapon ? this.display.party?.weaponFrames(r.i) ?? null : null;
    const spec = data.sprites[p.sprite];
    let sprite: Container;
    if (frames) {
      sprite = new Sprite();
    } else {
      // an arrow or a shot (and a weapon whose art is not loaded: the first drawn sprite stands in)
      const s = spec ?? Object.values(data.sprites)[0];
      const k = WEAPON_SCALE;
      const g = new Graphics();
      if (s) {
        g.rect(-s.length * k / 2, -s.width * k / 2, (s.length - s.head) * k, s.width * k).fill(hexColour(s.colours[0]));
        g.rect((s.length / 2 - s.head) * k, -s.width * k / 2, s.head * k, s.width * k).fill(hexColour(s.colours[1]));
      }
      sprite = g;
    }
    sprite.label = `projectile.${p.sprite}`;
    const line = p.tether ? new Graphics() : null;
    if (line) { line.label = 'projectile.tether'; this.layers.fx.spell.addChild(line); }
    this.layers.fx.spell.addChild(sprite);
    r.flight = { shot: sprite, line, frames, from, to, t: 0, back: false, home: { x: r.actor.x, y: r.actor.y } };
    r.away = p.sprite === WEAPON_SPRITE;
    this.place(r, r.flight);
  }

  /** The hand's point now: where the projectile left it, moved with the hero since. */
  private hand(r: Run, f: Flight): Pt {
    return { x: f.from.x + r.actor.x - f.home.x, y: f.from.y + r.actor.y - f.home.y };
  }

  private place(r: Run, f: Flight): void {
    const a = f.back ? f.to : f.from;
    const b = f.back ? this.hand(r, f) : f.to;
    const at = flightAt(a, b, f.t, this.flightOf(f));
    if (f.shot instanceof Sprite && f.frames) {
      const i = travelAngleIndex(a, b);
      const [, , w, h] = f.frames.frames[i] ?? [0, 0, 0, 0];
      f.shot.texture = f.frames.textures[i] ?? f.shot.texture;
      f.shot.position.set(at.x - (w * WEAPON_SCALE) / 2, at.y - (h * WEAPON_SCALE) / 2);
    } else {
      f.shot.position.set(at.x, at.y);
      f.shot.rotation = travelRotation(a, b);
    }
    const t = this.data?.tether;
    if (f.line && t) {
      const hand = this.hand(r, f);
      f.line.clear().moveTo(hand.x, hand.y).lineTo(at.x, at.y).stroke({ width: t.width * WEAPON_SCALE, color: hexColour(t.colour) });
    }
  }

  private flightOf(f: Flight): number {
    const d = this.data;
    return d ? flightFrames(d, f.from, f.to) : 0;
  }

  private update(dt: number): void {
    const r = this.run;
    const f = r?.flight;
    if (!r || !f || dt <= 0) return;
    f.t += dt;
    this.place(r, f);
    if (f.t < this.flightOf(f)) return;
    if (f.back) this.caught(r); else this.arrive(r);
  }

  /** The projectile reaches the target: its `arrival` effects; then it flies back, or is gone. */
  private arrive(r: Run): void {
    for (const e of r.move.move.effects) if (e.step === 'arrival') this.land(r, e.effect);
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

  private land(r: Run, effect: HitEffectName): void {
    if (!r.resolved) { r.pending.push(effect); return; }
    const tint = effectTint(this.display.party?.weaponOf(r.i) ?? null);
    for (const s of r.hits) this.effects.addFlash(hitEffect(effect, targetBox(s), tint), HIT_EFFECT_FRAMES);
  }

  /** The action has resolved: a projectile still on its way out arrives now; the effects that were waiting are drawn
   *  over every enemy it damaged. */
  resolved(events: readonly DamageEvent[]): void {
    const r = this.run;
    if (!r || r.resolved) return;
    r.resolved = true;
    r.hits = events.filter((e) => e.targetId.startsWith('enemy_') && !e.isHeal)
      .flatMap((e) => this.display.enemySprites[parseInt(e.targetId.split('_')[1], 10)] ?? []);
    if (r.flight && !r.flight.back) this.arrive(r);
    for (const e of r.pending.splice(0)) this.land(r, e);
  }

  /** The hero stands at READY again: the move is over, the class's `rest` state applies (a thrown weapon is back). */
  ready(): void {
    const r = this.run;
    if (!r) return;
    this.drop(r);
    r.away = false;
    this.display.party?.overlayOverride.delete(r.i);
  }

  /** The action is over (or another starts). */
  end(): void {
    this.ready();
    this.run = null;
  }
}
