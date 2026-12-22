/**
 * The turn boundary of a Remix battle (docs/REMIX_ATB_CORE_PLAN.md 1.2): what happens when the stage takes the head of
 * the action queue. The actor's start-of-turn tick runs; an enemy chooses now, with live targets and its own count of
 * turns (after the confusion roll); a hero's stored command is re-aimed if its target fell; the action resolves;
 * end-of-turn poison applies; the bosses' phases are checked. Pure logic on the battle's objects.
 */
import type { FormChangeResult } from '../bossForms.js';
import type { NextFill } from './AtbClock.js';
import type { Character } from '../../entities/Character.js';
import type { AtbRules, StageKind } from '../../types/remix.js';
import { checkBossPhases, resolveActionTarget, type BattleMessage, type TargetContext } from '../ActionResolution.js';
import type { BattleCommand } from '../BattleCommands.js';
import type { BossPattern } from '../BossAI.js';
import { partyId } from '../battleIds.js';
import { confusedCommand } from '../confusion.js';
import { selectTarget } from '../EnemyAI.js';
import { endTurn, startTurn, type TickSubject } from '../StatusTick.js';
import type { DamageEvent, EnemyInstance, QueuedAction } from '../types.js';
import { stageSeconds } from './atbRules.js';
import { resolveCommand, type ActionDeps, type Played } from './remixActions.js';

/** One waiting action: a hero's confirmed command, a hero's lost turn (no command), or "the enemy acts". */
export interface QueueEntry { id: string; isEnemy: boolean; command?: BattleCommand }

/** What the stage plays: the action as resolved, and its time. */
export interface StagedAction {
  actorId: string;
  isEnemy: boolean;
  kind: StageKind;
  /** An `ability` action's menu name (the log and the presenter read it). */
  abilityName?: string;
  /** Stage time in battle seconds. */
  seconds: number;
  /** The command that ran; null when the turn was lost (asleep, stunned, afraid, came to its senses). */
  command: BattleCommand | null;
  messages: BattleMessage[];
  damageEvents: DamageEvent[];
  /** A Fight whose every hit missed. */
  missed: boolean;
  /** The boss phase lines this action brought on (also the last of `messages`): the view shows each with time stopped. */
  phase: BattleMessage[];
  /** Step B6: the form change this action brought on (the view plays its interlude once the action is shown). */
  formChange?: FormChangeResult;
  /** Step B2: the fill that follows this action when it is not the actor's usual one (a recovery, a reload). */
  nextFill?: NextFill;
}

/** The lines and numbers of the action being resolved; the machine's deps write into it. */
export interface TurnLog { messages: BattleMessage[]; damageEvents: DamageEvent[]; missed: boolean }

export interface TurnHost {
  rules: AtbRules;
  rng: () => number;
  party: readonly Character[];
  enemies: readonly EnemyInstance[];
  bossPatterns: Map<string, BossPattern>;
  targets: TargetContext;
  actions: ActionDeps;
  log: TurnLog;
  /** Each enemy's count of its own turn boundaries. */
  turns: Map<string, number>;
  subject(id: string, isEnemy: boolean): TickSubject | null;
  /** The battle is decided (an escape, or one side is down): no end-of-turn poison then. */
  decided(): boolean;
}

export function playTurn(h: TurnHost, entry: QueueEntry): StagedAction {
  h.log.messages = [];
  h.log.damageEvents = [];
  h.log.missed = false;
  const say = (text: string): void => { h.log.messages.push({ text }); };
  const subject = h.subject(entry.id, entry.isEnemy);
  let played: Played = { kind: 'lost', hits: 1 };
  let command: BattleCommand | null = null;
  if (subject && subject.getHp() > 0) {
    if (entry.isEnemy) h.turns.set(entry.id, (h.turns.get(entry.id) ?? 0) + 1);
    const start = startTurn(subject, h.rng, say);
    if (start.canAct) {
      const chosen = entry.isEnemy ? enemyCommand(h, entry.id, say) : heroCommand(h, entry);
      if (chosen && !chosen.skip) {
        command = chosen;
        played = resolveCommand(h.actions, chosen, entry.isEnemy);
      }
    }
    if (!h.decided()) endTurn(subject, start, say);
  }
  const phase: BattleMessage[] = [];
  for (const e of h.enemies) if (e.currentHp > 0) checkBossPhases(e, h.bossPatterns, (line) => { h.log.messages.push(line); phase.push(line); });
  return { actorId: entry.id, isEnemy: entry.isEnemy, kind: played.kind, seconds: stageSeconds(h.rules, played.kind, played.hits),
    command, messages: [...h.log.messages], damageEvents: [...h.log.damageEvents], missed: h.log.missed, phase,
    ...(played.next ? { nextFill: played.next } : {}),
    ...(command?.abilityId ? { abilityName: h.actions.abilities.byId(command.abilityId)?.name } : {}) };
}

/** A hero's stored command, moved to a living target if its own fell while it waited. */
function heroCommand(h: TurnHost, entry: QueueEntry): BattleCommand | null {
  if (!entry.command) return null;
  const action: QueuedAction = { combatantId: entry.id, command: entry.command, isEnemy: false };
  resolveActionTarget(action, h.targets);
  // an ability aimed at an enemy that fell while it waited moves to a living one, as a Fight does
  const cmd = action.command, foes = h.enemies.filter((e) => e.currentHp > 0);
  if (cmd.type === 'ability' && cmd.targetId && !cmd.targetId.startsWith('party_') && foes.length > 0 && !foes.some((e) => e.id === cmd.targetId)) {
    return { ...cmd, targetId: foes[Math.floor(h.rng() * foes.length)].id };
  }
  return cmd;
}

/** The enemy chooses now: a confused one rolls its recovery, an AI picks with the enemy's own turn count, else Fight. */
function enemyCommand(h: TurnHost, id: string, say: (text: string) => void): BattleCommand | null {
  const enemy = h.enemies.find((e) => e.id === id);
  if (!enemy) return null;
  const living = h.enemies.filter((e) => e.currentHp > 0);
  if (enemy.status.has('confuse')) return confusedCommand(enemy, living, h.rng, say);
  // step B4: a hero is picked by its row's weight (front 2, rear 1), not by its slot
  const rows = h.actions.rows;
  const ids = h.party.map((_, i) => partyId(i));
  const pick = (): string | undefined => selectTarget(h.party.map((c, i) => ({ id: ids[i], isAlive: c.currentHp > 0 })), h.rng,
    rows.on ? rows.weights(ids) : undefined)?.id;
  if (enemy.aiBehavior) {
    const cmd = enemy.aiBehavior.selectAction(enemy, [...h.party], living, h.turns.get(id) ?? 1, h.rng);
    // the AI picked by slot: its single hero target is drawn again by the rows
    return cmd && rows.on && cmd.targetId && ids.includes(cmd.targetId) ? { ...cmd, targetId: pick() ?? cmd.targetId } : cmd;
  }
  const target = pick();
  return target ? { type: 'fight', actorId: id, targetId: target } : null;
}
