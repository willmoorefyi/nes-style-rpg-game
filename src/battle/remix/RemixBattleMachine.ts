/**
 * The Remix battle (docs/REMIX_ATB_CORE_PLAN.md 1.2, 2): gauges fill in battle time, a ready hero is given a command,
 * and one action at a time takes the stage. Headless: `update(dt)` advances the clock and the stage; a scene (or the
 * balance harness) feeds it time and commands. The classic machine is untouched; the formulas, statuses, spells, AI and
 * rewards are the classic functions, called at the turn boundary (remixTurn.ts).
 */
import type { Character } from '../../entities/Character.js';
import type { EnemyData } from '../../types/index.js';
import type { AtbRules, RemixBattleRules } from '../../types/remix.js';
import { RemixWorld } from '../../data/remix/RemixWorld.js';
import type { AIBehavior } from '../AIBehavior.js';
import type { BattleMessage } from '../ActionResolution.js';
import type { BattleCommand } from '../BattleCommands.js';
import type { BattleOutcome, BattleResult } from '../BattleStateMachine.js';
import { partyId } from '../battleIds.js';
import { dataDrivenAI } from '../enemyAiPattern.js';
import { applyStartHp } from '../enemyHp.js';
import { makeEnemyInstances } from '../enemyInstances.js';
import { losesTurn, type TickSubject } from '../StatusTick.js';
import type { BattleView, EnemyInstance, NextActionInfo } from '../types.js';
import { AtbClock, type ClockUnit } from './AtbClock.js';
import { formTurn } from './remixForms.js';
import { abilityBlock } from './remixAbilities.js';
import { AbilityState } from './remixAbilityState.js';
import { ItemCooldowns } from './remixCooldowns.js';
import { BattleMarks } from './remixMarks.js';
import { Staggers } from './remixStagger.js';
import { actionInfo } from './remixInfo.js';
import { enemyPace, heroPace } from './atbRules.js';
import { battleEnd } from './remixEnd.js';
import { makeTurnHost } from './remixHost.js';
import { TurnLists } from './remixLists.js';
import { applyOpening } from './remixOpening.js';
import { BattleRows, formationOpening, type RemixBattleConfig } from './remixRows.js';
import { tickSubject } from './remixSubject.js';
import { playTurn, type QueueEntry, type StagedAction, type TurnHost, type TurnLog } from './remixTurn.js';

export type RemixState = 'intro' | 'running' | BattleOutcome;
const EPSILON = 1e-9;

export class RemixBattleMachine implements BattleView {
  readonly clock: AtbClock;
  /** Set by the view: a list or a target cursor is open (gauges and the stage's next start wait), or Pause. */
  listOpen = false; paused = false;
  private _state: RemixState = 'intro';
  private readonly party: Character[];
  private readonly enemies: EnemyInstance[];
  private readonly partyById: Map<string, Character>;
  /** The ready list, the action queue and the held items (remixLists.ts). */
  private readonly lists: TurnLists;
  private onStage: { action: StagedAction; left: number } | null = null;
  private pending: BattleOutcome | null = null; private readonly firstStrike = new Set<string>();
  private result: BattleResult | null = null; private messages: BattleMessage[] = [];
  private readonly log: TurnLog = { messages: [], damageEvents: [], missed: false };
  private readonly host: TurnHost;
  /** Step B4: where everybody stands. */
  readonly rows: BattleRows;
  /** Stagger's book (abilities step A1b): who may be staggered, who is held out of the queue. */
  private readonly staggers: Staggers;
  /** Abilities step A1: the heroes' marks (Defend). */
  readonly marks: BattleMarks;
  private readonly cooldowns: ItemCooldowns;
  /** Abilities step A4: cooldowns and marks (`abilitiesOf`, `abilityTurnsLeft` for the menu). */
  readonly abilities: AbilityState;
  /** Step B6: the form records this battle can reach; the clock's units (a new form takes its own pace). */
  private readonly forms: ReadonlyMap<string, EnemyData>;
  private readonly units: ClockUnit[];

  constructor(private readonly config: RemixBattleConfig, readonly rules: AtbRules, private readonly rng: () => number = Math.random,
    battle: RemixBattleRules | undefined = RemixWorld.rules?.battle) {
    const spells = config.spells ?? [];
    this.party = config.party;
    this.partyById = new Map(config.party.map((c, i) => [partyId(i), c]));
    this.enemies = makeEnemyInstances(config.enemies);
    applyStartHp(this.enemies, config.enemyHp);
    this.marks = new BattleMarks(battle);
    this.cooldowns = new ItemCooldowns(battle?.items, () => this.clock.time);
    this.abilities = new AbilityState(battle?.abilities ?? [], battle?.abilityVerbs);
    this.rows = new BattleRows(battle?.rows, this.partyById, this.enemies, config.formation);
    for (const e of this.enemies) if (e.data.ai) e.aiBehavior = dataDrivenAI(e.data.ai, spells) ?? undefined;
    this.forms = new Map((config.forms ?? []).map((f) => [f.id, f]));
    this.units = [
      ...config.party.map((c, i) => ({ id: partyId(i), pace: heroPace(c.stats.agility, rules), active: () => c.currentHp > 0 && !c.statusTracker.has('stone') })),
      ...this.enemies.map((e) => ({ id: e.id, pace: enemyPace(e.data, rules), active: () => e.currentHp > 0 })),
    ];
    this.clock = new AtbClock(rules, this.units);
    this.staggers = new Staggers(battle?.stagger, this.clock);
    const subject = (id: string, isEnemy: boolean): TickSubject | null => this.subject(id, isEnemy);
    this.lists = new TurnLists({ clock: this.clock, partyById: this.partyById, enemies: this.enemies, marks: this.marks, abilities: this.abilities,
      staggers: this.staggers, inventory: config.inventory, rng, firstStrike: this.firstStrike, acting: () => this.onStage?.action.actorId, subject });
    this.host = makeTurnHost({ config, rules, battle, rng, party: this.party, enemies: this.enemies, partyById: this.partyById, clock: this.clock,
      rows: this.rows, marks: this.marks, cooldowns: this.cooldowns, abilities: this.abilities, log: this.log, subject,
      firstStrikeOpen: () => this.firstStrike.size > 0, stagger: (id) => this.stagger(id), escape: () => { this.pending = 'escaped'; }, pending: () => this.pending !== null });
  }

  get state(): RemixState { return this._state; }
  get outcome(): BattleOutcome | null { return this._state === 'intro' || this._state === 'running' ? null : this._state; }
  get isOver(): boolean { return this.outcome !== null; }
  get battleResult(): BattleResult | null { return this.result; }
  /** The opening line, then the end line. */
  get currentMessages(): BattleMessage[] { return this.messages; }
  get allParty(): Character[] { return this.party; } get allEnemies(): EnemyInstance[] { return this.enemies; }
  get livingParty(): Character[] { return this.party.filter((c) => c.currentHp > 0); }
  get livingEnemies(): EnemyInstance[] { return this.enemies.filter((e) => e.currentHp > 0); }
  /** The heroes waiting for a command, in fill order (battle ids). */
  get ready(): readonly string[] { return this.lists.ready; }
  /** The actions waiting for the stage, the next first. */
  get waitingActions(): readonly QueueEntry[] { return this.lists.queue; }
  /** The action on stage and the seconds it has left, or null. */
  get stage(): { action: StagedAction; left: number } | null { return this.onStage; }
  /** A first strike's window is open (the enemies wait; Run cannot fail). */
  get firstStrikeOpen(): boolean { return this.firstStrike.size > 0; }
  getPartyId(index: number): string { return partyId(index); }
  /** The display manager's question (the colossus view's cast kind): the action on stage. */
  peekNextAction(): NextActionInfo | null { return this.onStage ? actionInfo(this.onStage.action, this, this.config.spells ?? []) : null; }
  setEnemyAI(index: number, ai: AIBehavior): void { if (this.enemies[index]) this.enemies[index].aiBehavior = ai; }

  startBattle(): void {
    const { line } = formationOpening(this.config);
    this.messages = [{ text: `${this.enemies.map((e) => e.displayName).join(', ')} appeared!${line ? ` ${line}` : ''}` }];
  }

  /** Leave the intro: the gauges take their opening values and time runs. */
  begin(): void {
    if (this._state !== 'intro') return;
    this._state = 'running';
    this.messages = [];
    for (const id of applyOpening(this.clock, formationOpening(this.config).opening, [...this.partyById.keys()], this.enemies.map((e) => e.id),
      this.rules.openingMax, this.rng)) this.firstStrike.add(id);
    this.lists.settle();
  }

  /** Advance battle time by `dt` seconds; returns the action that took the stage in this step, if one did. */
  update(dt: number): StagedAction | null {
    if (this._state !== 'running' || this.paused) return null;
    if (!this.listOpen) this.clock.advance(dt);
    if (this.onStage) {
      this.onStage.left -= dt;
      if (this.onStage.left > EPSILON) { this.lists.settle(); return null; }   // a gauge that fills meanwhile joins the lists now, in fill order
      this.endStage();
      if (this.isOver) return null;
    }
    this.lists.settle();
    return this.listOpen ? null : this.startNext();
  }

  /** Seconds to the next thing the machine will do by itself (the headless harness steps by this). */
  untilNext(): number {
    return Math.max(1e-4, Math.min(this.onStage ? this.onStage.left : this.lists.queue.length ? 0 : Infinity, this.clock.untilNext(), this.staggers.untilNext()));
  }

  /** The battle second a staggered enemy may join the queue again, or null (the timeline, tests). */
  staggerHeldUntil(id: string): number | null { return this.staggers.heldUntil(id); }

  /** Why the hero cannot use the ability now ("2T", "-"; the menu's grey row), or null: it can. */
  abilityBlock(heroId: string, abilityId: string): string | null {
    const a = this.abilities.byId(abilityId);
    return a ? abilityBlock({ abilities: this.abilities, marks: this.marks, partyById: this.partyById }, heroId, a) : null;   // an unknown id is not blocked: the resolver loses the turn
  }

  /** Battle seconds until the party may use `itemId` again (abilities step A3; 0: ready). */
  itemReadyIn(itemId: string): number { return this.cooldowns.readyIn(itemId); }

  /** A ready hero's command joins the queue; false when the hero is not ready, the item has no free unit or it is cooling. */
  submit(command: BattleCommand): boolean {
    const at = this.lists.ready.indexOf(command.actorId);
    if (this._state !== 'running' || at < 0 || this.cooldowns.blocks(command)) return false;
    if (command.type === 'ability' && this.abilityBlock(command.actorId, command.abilityId ?? '') !== null) return false;
    return this.lists.enqueue(at, command);
  }

  /** Cancel at the root menu: the hero goes to the end of the ready list (the gauge stays full). */
  defer(heroId: string): void { this.lists.defer(heroId); }

  /** Units of `itemId` no waiting command holds. */
  freeItems(itemId: string): number { return this.lists.freeItems(itemId); }

  /** The stage takes the queue's head: the turn boundary. */
  private startNext(): StagedAction | null {
    for (let entry = this.lists.queue.shift(); entry; entry = this.lists.queue.shift()) {
      // a lost turn whose hero was cured while it waited: the hero is ready instead
      if (!entry.isEnemy && !entry.command && !losesTurn(this.subject(entry.id, false)!)) { this.lists.ready.push(entry.id); continue; }
      this.lists.release(entry);
      this.marks.turnStarts(entry.id);
      this.abilities.turnStarts(entry.id);
      const action = playTurn(this.host, entry);
      // an enemy's hit that takes HP empties a banked Focus (a hero's own poison is not one)
      if (action.isEnemy) for (const e of action.damageEvents) if (!e.isHeal && e.damage > 0) this.marks.hurt(e.targetId);
      this.staggers.turnStarts(entry.id);
      this.firstStrike.delete(entry.id);
      this.onStage = { action, left: action.seconds };
      this.changeForm(action);
      if (!this.pending && this.livingEnemies.length === 0) this.pending = 'victory';
      else if (!this.pending && this.livingParty.every((c) => c.statusTracker.has('stone'))) this.pending = 'defeat';
      this.lists.settle();
      return action;
    }
    return null;
  }

  /** The action ends: its actor's gauge starts again from empty, and a decided battle finishes. */
  private endStage(): void {
    const action = this.onStage?.action;
    this.onStage = null;
    // an actor that is waiting again (a form's arrival turn, step B6) keeps its full gauge and its place
    if (action && !this.lists.queue.some((q) => q.id === action.actorId)) { this.clock.reset(action.actorId, action.nextFill); this.lists.waiting.delete(action.actorId); }
    if (this.pending) this.finish(this.pending);
  }

  /** Step B6: a form reached by this action changes now (remixForms.ts `formTurn`). */
  private changeForm(action: StagedAction): void {
    if (this.livingParty.length === 0) return;
    formTurn({ forms: this.forms, spells: this.config.spells ?? [], party: this.party, enemies: this.enemies, rng: this.rng, rules: this.rules,
      units: this.units, clock: this.clock, staggers: this.staggers, abilities: this.abilities, lists: this.lists }, action, this.host.turns.get(action.actorId) ?? 1);
  }

  /** A key strike staggers `id` (remixStagger.ts); an enemy that was waiting for the stage loses its place. Returns whether it did. */
  private stagger(id: string): boolean {
    const enemy = this.enemies.find((e) => e.id === id);
    if (!this.staggers.open(enemy, this.onStage?.action.actorId === id)) return false;
    this.staggers.apply(enemy, this.lists.pull(id));
    return true;
  }

  private subject(id: string, isEnemy: boolean): TickSubject | null { return tickSubject(this.partyById, this.enemies, id, isEnemy); }

  /** The one place a Remix battle ends: the outcome, the rewards, the lists emptied, the battle-only state cleared. */
  private finish(outcome: BattleOutcome): void {
    if (this.isOver) return;
    this._state = outcome;
    this.lists.clear();
    this.staggers.clear();
    this.marks.clear();
    this.cooldowns.clear();
    this.abilities.clear();
    ({ result: this.result, messages: this.messages } = battleEnd(outcome, this.enemies, this.livingParty.length, this.config.boosts));
    for (const c of this.party) c.clearBattleState();
    for (const c of this.party) c.statusTracker.leaveBattle(c.currentHp <= 0);
  }
}
