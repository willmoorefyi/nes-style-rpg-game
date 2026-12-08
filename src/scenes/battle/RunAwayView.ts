/**
 * The escape run on screen (runAwayChoreography.ts is the timing): the runners stand up in the ready pose, turn by a
 * horizontal mirror about their body's centre and scurry off the right edge with a quick bob, kicking up dust at each
 * footfall (user ruling 2026-12-07: the later games' run, docs/RUN_AWAY.md). The battle logic is untouched;
 * BattleScene starts this after a successful Run and ends the battle when `update` says it is done (confirm skips).
 */
import { Graphics, type Container } from 'pixi.js';
import type { BattleStateMachine } from '../../battle/BattleStateMachine.js';
import type { BattleDisplayManager } from './BattleDisplayManager.js';
import { GAME_WIDTH } from '../../core/LayoutConstants.js';
import { heroLocalBox } from './heroBody.js';
import { dustPuffs, runAwayPlan, runnerFrame, type RunMember, type RunPlan } from './runAwayChoreography.js';

/** Dust in the house style (15-bit colours, binary alpha): a tan cluster with a darker rim that swells to DUST_R
 *  over the first third of its life, then shrinks away; positions snapped to the 2x art grid. */
const DUST_COLOR = 0xd6c69c;   // 15-bit: (26, 24, 19) x 8
const DUST_RIM = 0x8c7b5a;     // 15-bit: (17, 15, 11) x 8
const DUST_R = 14;
const DUST_LIFT = 12;
/** The cluster: offsets and sizes of its three lobes, as fractions of its radius (the trailing lobe lower and back). */
const LOBES: readonly [number, number, number][] = [[0, 0, 1], [-0.9, 0.25, 0.75], [-0.35, -0.65, 0.65]];
const snap = (v: number): number => Math.round(v / 2) * 2;

interface Runner { sprite: Container; x: number; y: number; scale: number; mirrorDx: number; footX: number; footY: number }

export class RunAwayView {
  private plan: RunPlan = { runners: [], total: 0 };
  private runners = new Map<number, Runner>();
  private t = 0;
  private active = false;
  private readonly dust = new Graphics();

  /** `layer`: where the dust is drawn (the scene's fx layer, over the actors). */
  constructor(private readonly display: Pick<BattleDisplayManager, 'partySprites' | 'setActorPose'>,
    private readonly battle: Pick<BattleStateMachine, 'allParty'>, layer?: Container) {
    layer?.addChild(this.dust);
  }

  /** True while the run plays. */
  get running(): boolean { return this.active; }
  /** The indices of the party members who run (tests, tools). */
  get runnerIndices(): number[] { return this.plan.runners.map(r => r.index); }

  /** Plan and start the run; false when nobody can run (the scene ends the battle at once). */
  start(): boolean {
    const members: RunMember[] = [];
    this.runners.clear();
    this.display.partySprites.forEach((sprite, index) => {
      const char = this.battle.allParty[index];
      if (!sprite || !char) return;
      const scale = sprite.scale.x || 1;
      const box = heroLocalBox(sprite);
      const local = box ?? sprite.getLocalBounds();
      const centre = local.x + local.width / 2;
      const mirrorDx = 2 * scale * centre;          // keeps the body's centre in place when scale.x flips
      const left = Math.min(sprite.x, sprite.x + mirrorDx - scale * (local.x + local.width));
      // the dust rises behind the body's centre, on its feet row
      const footX = sprite.x + scale * (local.x + local.width * 0.3);
      const footY = sprite.y + scale * (local.y + local.height) - DUST_R / 2;
      this.runners.set(index, { sprite, x: sprite.x, y: sprite.y, scale, mirrorDx, footX, footY });
      members.push({ index, hp: char.currentHp, stone: char.statusTracker.has('stone'), distancePx: GAME_WIDTH - left });
    });
    this.plan = runAwayPlan(members);
    this.t = 0;
    this.active = this.plan.runners.length > 0 && this.plan.total > 0;
    if (this.active) for (const r of this.plan.runners) this.display.setActorPose(this.runners.get(r.index)!.sprite, 'ready');
    return this.active;
  }

  /** Advance by `dt` (the scene's boosted frames); `skip` jumps to the end. True once the run is over. */
  update(dt: number, skip: boolean): boolean {
    if (!this.active) return true;
    this.t = skip ? this.plan.total : this.t + dt;
    this.dust.clear();
    for (const plan of this.plan.runners) {
      const r = this.runners.get(plan.index)!;
      const f = runnerFrame(plan, this.t, this.plan.total);
      r.sprite.scale.x = f.turned ? -r.scale : r.scale;
      r.sprite.position.set(r.x + (f.turned ? r.mirrorDx : 0) + f.dx, r.y + f.dy);
      r.sprite.visible = !f.gone;
      for (const p of dustPuffs(plan, this.t, this.plan.total)) this.drawPuff(r.footX + p.dx, r.footY - DUST_LIFT * p.life, p.life);
    }
    if (this.t >= this.plan.total) { this.active = false; this.dust.clear(); }
    return !this.active;
  }

  private drawPuff(x: number, y: number, life: number): void {
    const size = DUST_R * (life < 1 / 3 ? 0.6 + 1.2 * life : 1.5 * (1 - life));
    if (size < 2) return;
    for (const [color, grow] of [[DUST_RIM, 2], [DUST_COLOR, 0]] as const) {
      for (const [ox, oy, k] of LOBES) this.dust.circle(snap(x + ox * size), snap(y + oy * size), snap(k * size) + grow);
      this.dust.fill({ color });
    }
  }

  /** The dust puffs drawn now (tests). */
  get dustDrawn(): Graphics { return this.dust; }
}
