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
import { scaleReward } from '../../core/Boosts.js';
import type { AIBehavior } from '../AIBehavior.js';
import type { BattleMessage } from '../ActionResolution.js';
import type { BattleCommand } from '../BattleCommands.js';
import type { BattleOutcome, BattleResult } from '../BattleStateMachine.js';
import { partyId } from '../battleIds.js';
import { dataDrivenAI } from '../enemyAiPattern.js';
import { applyStartHp, setEnemyHp } from '../enemyHp.js';
import { makeEnemyInstances } from '../enemyInstances.js';
import { xpShare } from '../Rewards.js';
import { SpellExecutor } from '../SpellExecutor.js';
import { losesTurn, type TickSubject } from '../StatusTick.js';
import type { BattleView, EnemyInstance, NextActionInfo } from '../types.js';
import { AtbClock, type ClockUnit } from './AtbClock.js';
import { changeForm } from './remixForms.js';
import { rageCommand } from './abilities/rage.js';
import { abilityBlock } from './remixAbilities.js';
import { AbilityState } from './remixAbilityState.js';
import { ItemCooldowns } from './remixCooldowns.js';
import { BattleMarks } from './remixMarks.js';
import { Staggers } from './remixStagger.js';
import { actionInfo } from './remixInfo.js';
import { enemyPace, heroPace } from './atbRules.js';
import { remixHealOf, remixSpellOn, remixSpellOnHero } from './remixFight.js';
import { spellPotency } from './remixPotency.js';
import { applyOpening, endFirstStrike } from './remixOpening.js';
import { BattleRows, formationOpening, type RemixBattleConfig } from './remixRows.js';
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
  private readonly readyList: string[] = []; private readonly queue: QueueEntry[] = [];
  /** Combatants whose full gauge is already spoken for (ready, queued or on stage). */
  private readonly waiting = new Set<string>();
  private readonly held = new Map<string, number>();
  private onStage: { action: StagedAction; left: number } | null = null;
  private pending: BattleOutcome | null = null; private firstStrike = new Set<string>();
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
    const say = (text: string): void => { this.log.messages.push({ text }); };
    const damage: TurnHost['actions']['damage'] = (e) => { this.log.damageEvents.push(e); };
    const partyIds = this.party.map((_, i) => partyId(i));
    const isAlive = (id: string): boolean => (this.partyById.get(id)?.currentHp ?? this.enemies.find((e) => e.id === id)?.currentHp ?? 0) > 0;
    const executor = new SpellExecutor({ party: this.party, enemies: this.enemies, rng, addMessage: say, livingParty: () => this.livingParty,
      livingEnemies: () => this.livingEnemies, partyById: this.partyById, addDamageEvent: damage,
      enemySpellDamage: (cmd, spell, enemy) => (battle ? remixSpellOn(battle, cmd, spell, this.partyById.get(cmd.actorId), enemy, rng, say) : undefined),
      heroSpellDamage: (cmd, spell, hero, resisted) => (battle ? remixSpellOnHero(battle, spell, this.enemies.find((e) => e.id === cmd.actorId), hero, resisted, rng) : undefined),
      healAmount: (cmd, spell) => (battle ? remixHealOf(battle, spell, cmd.viaItem ? battle.itemInt : this.partyById.get(cmd.actorId)?.stats.intelligence, rng, spellPotency(this.partyById.get(cmd.actorId), cmd.viaItem)) : undefined),
      heroTaken: (hero) => this.marks.taken(partyId(this.party.indexOf(hero))) }, spells);
    this.host = {
      rules, rng, party: this.party, enemies: this.enemies, bossPatterns: config.bossPatterns ?? new Map(), log: this.log, turns: new Map(),
      targets: { partyIds, livingEnemyIds: () => this.livingEnemies.map((e) => e.id), isAlive, spells, rng },
      actions: {
        party: this.party, enemies: this.enemies, partyById: this.partyById, spells, inventory: config.inventory, rng, clock: this.clock, rules, battle, executor, rows: this.rows, marks: this.marks, cooldowns: this.cooldowns, abilities: this.abilities,
        stagger: (id) => this.stagger(id),
        dual: config.dualFight ? (id) => config.dualFight?.(partyIds.indexOf(id)) ?? true : undefined,
        hit: { rng, enemies: this.enemies, partyMember: (id) => this.partyById.get(id), partyIds, say, damage, missed: () => { this.log.missed = true; } },
        canRun: config.canRun ?? true, runCertain: () => !!config.boosts?.alwaysEscape || this.firstStrike.size > 0 || config.formation === 'flank',
        escape: () => { this.pending = 'escaped'; }, say, damage, missed: () => this.log.missed, lines: () => this.log.messages.map((m) => m.text),
      },
      subject: (id, isEnemy) => this.subject(id, isEnemy),
      decided: () => this.pending !== null || this.livingEnemies.length === 0 || this.livingParty.length === 0,
    };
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
  get ready(): readonly string[] { return this.readyList; }
  /** The actions waiting for the stage, the next first. */
  get waitingActions(): readonly QueueEntry[] { return this.queue; }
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
    this.firstStrike = applyOpening(this.clock, formationOpening(this.config).opening, [...this.partyById.keys()], this.enemies.map((e) => e.id),
      this.rules.openingMax, this.rng);
    this.settle();
  }

  /** Advance battle time by `dt` seconds; returns the action that took the stage in this step, if one did. */
  update(dt: number): StagedAction | null {
    if (this._state !== 'running' || this.paused) return null;
    if (!this.listOpen) this.clock.advance(dt);
    if (this.onStage) {
      this.onStage.left -= dt;
      if (this.onStage.left > EPSILON) { this.settle(); return null; }   // a gauge that fills meanwhile joins the lists now, in fill order
      this.endStage();
      if (this.isOver) return null;
    }
    this.settle();
    return this.listOpen ? null : this.startNext();
  }

  /** Seconds to the next thing the machine will do by itself (the headless harness steps by this). */
  untilNext(): number {
    return Math.max(1e-4, Math.min(this.onStage ? this.onStage.left : this.queue.length ? 0 : Infinity, this.clock.untilNext(), this.staggers.untilNext()));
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
    const at = this.readyList.indexOf(command.actorId);
    if (this._state !== 'running' || at < 0 || this.cooldowns.blocks(command)) return false;
    if (command.type === 'ability' && this.abilityBlock(command.actorId, command.abilityId ?? '') !== null) return false;
    if (command.type === 'item' && command.itemId) {
      if (this.freeItems(command.itemId) <= 0) return false;
      this.held.set(command.itemId, (this.held.get(command.itemId) ?? 0) + 1);
    }
    this.readyList.splice(at, 1);
    this.queue.push({ id: command.actorId, isEnemy: false, command });
    return true;
  }

  /** Cancel at the root menu: the hero goes to the end of the ready list (the gauge stays full). */
  defer(heroId: string): void {
    const at = this.readyList.indexOf(heroId);
    if (at >= 0) this.readyList.push(...this.readyList.splice(at, 1));
  }

  /** Units of `itemId` no waiting command holds. */
  freeItems(itemId: string): number {
    return (this.config.inventory?.getQuantity(itemId) ?? 0) - (this.held.get(itemId) ?? 0);
  }

  private release(entry: QueueEntry): void {
    const id = entry.command?.type === 'item' ? entry.command.itemId : undefined;
    if (id) this.held.set(id, Math.max(0, (this.held.get(id) ?? 0) - 1));
  }

  /** Bring the lists in line with the field: the fallen and the stone leave them, the helpless lose their menu, full gauges join. */
  private settle(): void {
    const acting = this.onStage?.action.actorId;
    const out = (id: string): boolean => this.clock.fillSeconds(id) === Infinity;
    for (const id of [...this.partyById.keys(), ...this.enemies.map((e) => e.id)]) {
      if (!out(id) || id === acting) continue;
      const hero = this.partyById.get(id);
      if (!hero || hero.currentHp <= 0) { this.clock.reset(id); this.clock.clearSpeed(id); this.marks.fell(id); this.abilities.drop(id); }
      this.waiting.delete(id);
      this.staggers.drop(id);
      this.firstStrike.delete(id);
    }
    for (const id of this.staggers.due()) this.queue.push({ id, isEnemy: true });   // a stagger's delay is over: the queue's end
    for (let i = this.readyList.length - 1; i >= 0; i--) {
      const id = this.readyList[i];
      const helpless = !out(id) && losesTurn(this.subject(id, false)!);
      if (out(id) || helpless) this.readyList.splice(i, 1);
      if (helpless) this.queue.push({ id, isEnemy: false });
    }
    for (let i = this.queue.length - 1; i >= 0; i--) if (out(this.queue[i].id)) this.release(this.queue.splice(i, 1)[0]);
    for (const id of [...this.partyById.keys(), ...this.enemies.map((e) => e.id)]) {
      if (out(id) || !this.clock.isFull(id) || this.waiting.has(id)) continue;
      this.waiting.add(id);
      const hero = this.partyById.get(id);
      // abilities step A4b: a raging hero has no menu; its Fight is queued as a lost turn is
      const raged = hero && this.marks.isRaging(id) && !losesTurn(this.subject(id, false)!) ? rageCommand(id, this.enemies, this.rng) : null;
      if (raged) this.queue.push({ id, isEnemy: false, command: raged });
      else if (hero && !losesTurn(this.subject(id, false)!)) this.readyList.push(id);
      else this.queue.push({ id, isEnemy: !hero });
    }
    if (this.firstStrike.size === 0) endFirstStrike(this.clock, this.enemies.map((e) => e.id));
  }

  /** The stage takes the queue's head: the turn boundary. */
  private startNext(): StagedAction | null {
    for (let entry = this.queue.shift(); entry; entry = this.queue.shift()) {
      // a lost turn whose hero was cured while it waited: the hero is ready instead
      if (!entry.isEnemy && !entry.command && !losesTurn(this.subject(entry.id, false)!)) { this.readyList.push(entry.id); continue; }
      this.release(entry);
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
      this.settle();
      return action;
    }
    return null;
  }

  /** The action ends: its actor's gauge starts again from empty, and a decided battle finishes. */
  private endStage(): void {
    const action = this.onStage?.action;
    this.onStage = null;
    // an actor that is waiting again (a form's arrival turn, step B6) keeps its full gauge and its place
    if (action && !this.queue.some((q) => q.id === action.actorId)) { this.clock.reset(action.actorId, action.nextFill); this.waiting.delete(action.actorId); }
    if (this.pending) this.finish(this.pending);
  }

  /**
   * Step B6: a form reached by this action changes now (the classic rule). The new form takes its own pace, loses
   * Haste, Slow and a stagger's mark, and with an arrival turn goes to the head of the queue with a full gauge.
   */
  private changeForm(action: StagedAction): void {
    const say = (text: string): void => { action.messages.push({ text }); };
    const fc = this.livingParty.length > 0 ? changeForm(this.forms, this.config.spells ?? [], this.party, this.enemies, this.host.turns.get(action.actorId) ?? 1, this.rng, say) : null;
    if (!fc) return;
    const id = fc.enemy.id, unit = this.units.find((u) => u.id === id);
    action.formChange = fc.change;
    if (unit) unit.pace = enemyPace(fc.enemy.data, this.rules);
    this.clock.clearSpeed(id);
    if (this.staggers.drop(id)) this.waiting.delete(id);
    this.abilities.drop(id);   // a new form: Break's stacks do not carry over
    if (!fc.arrival) return;
    const at = this.queue.findIndex((q) => q.id === id);
    if (at >= 0) this.queue.splice(at, 1);
    this.clock.set(id, 1);
    this.waiting.add(id);
    this.staggers.protect(id);   // an arrival turn cannot be staggered
    this.queue.unshift({ id, isEnemy: true });
  }

  /** A key strike staggers `id` (remixStagger.ts); an enemy that was waiting for the stage loses its place. Returns whether it did. */
  private stagger(id: string): boolean {
    const enemy = this.enemies.find((e) => e.id === id);
    if (!this.staggers.open(enemy, this.onStage?.action.actorId === id)) return false;
    const at = this.queue.findIndex((q) => q.id === id);
    if (at >= 0) this.queue.splice(at, 1);
    this.staggers.apply(enemy, at >= 0);
    return true;
  }

  private subject(id: string, isEnemy: boolean): TickSubject | null {
    if (isEnemy) {
      const e = this.enemies.find((x) => x.id === id);
      return e ? { name: e.displayName, maxHp: e.data.stats.hp, tracker: e.status, fallText: 'defeated!', poisonCap: e.data.poisonCap,
        getHp: () => e.currentHp, setHp: (hp) => setEnemyHp(e, hp) } : null;
    }
    const c = this.partyById.get(id);
    return c ? { name: c.name, maxHp: c.maxHp, tracker: c.statusTracker, fallText: 'fell!', isParty: true,
      getHp: () => c.currentHp, setHp: (hp) => { c.currentHp = hp; } } : null;
  }

  /** The one place a Remix battle ends: the outcome, the rewards, the lists emptied, the battle-only state cleared. */
  private finish(outcome: BattleOutcome): void {
    if (this.isOver) return;
    this._state = outcome;
    this.queue.length = 0;
    this.readyList.length = 0;
    this.held.clear();
    this.staggers.clear();
    this.marks.clear();
    this.cooldowns.clear();
    this.abilities.clear();
    const boosts = this.config.boosts ?? { gold: 1, xp: 1 };
    if (outcome === 'victory') {
      const xp = scaleReward(this.enemies.reduce((s, e) => s + e.data.xpReward, 0), boosts.xp);
      const gold = scaleReward(this.enemies.reduce((s, e) => s + e.data.goldReward, 0), boosts.gold);
      const share = xpShare(xp, this.livingParty.length);
      this.result = { victory: true, xpReward: xp, xpPerMember: share, goldReward: gold };
      this.messages = [{ text: `Victory! ${share} XP each, ${gold} Gold.` }];
    } else {
      this.result = { victory: false, escaped: outcome === 'escaped', xpReward: 0, xpPerMember: 0, goldReward: 0 };
      this.messages = outcome === 'defeat' ? [{ text: 'Game Over...' }] : [];
    }
    for (const c of this.party) c.clearBattleState();
    for (const c of this.party) c.statusTracker.leaveBattle(c.currentHp <= 0);
  }
}
