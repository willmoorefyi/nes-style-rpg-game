import type { Game } from '../core/Game.js';
import { dropLines, rollDrop } from './remixDrops.js';
import { RemixWorld } from '../data/remix/RemixWorld.js';
import { newTypeHints, remixEnemy, remixRewards } from '../data/remix/remixBattle.js';
import type { EnemyData } from '../types/index.js';
import { BattleScene, type BattleSceneDeps, type BattleSceneConfig } from '../scenes/BattleScene.js';
import { GameOverScene } from '../scenes/GameOverScene.js';
import { RemixBattleScene } from '../scenes/battle/remix/RemixBattleScene.js';
import type { EnemyAiPatterns } from '../scenes/battle/BattleSceneTypes.js';
import type { StatusEffect } from '../battle/StatusEffects.js';
import { captureBattleSnapshot, type BossBattleConfig } from './BattleRetry.js';
import { seenFlag } from '../scenes/bestiary/bestiaryModel.js';
import { battleArt, monsterSpriteKey } from '../rendering/BattleArt.js';
import { formChain } from '../battle/bossForms.js';
import type { BattleConfig } from '../battle/BattleStateMachine.js';
import { battleBoosts } from '../core/Boosts.js';
import { openingFor } from '../battle/openingRound.js';
import { formationFor, type Formation } from '../battle/remix/remixRows.js';
import { battleMusic } from './battleMusic.js';
import { countBattleWon } from './brew.js';

/** Loads the monster atlas pages a formation needs (BattleArt; tests inject their own). Never rejects. */
export interface MonsterArtPreload {
  ensure(sprites: string[]): Promise<void>;
}

export interface BattleEndData {
  victory: boolean;
  /** The party ran away: no rewards and no Game Over. */
  escaped?: boolean;
  xpReward: number;
  goldReward: number;
}

export type { BossBattleConfig } from './BattleRetry.js';

/** How a battle went, for a caller that ends it itself (`TriggerOptions.onEnd`). */
export interface BattleOutcomeData extends BattleEndData {
  /** Rounds that reached the execution phase. */
  rounds: number;
}

export interface TriggerOptions {
  /**
   * End the battle here instead of `onBattleEnd` (the debug sandbox): called once for victory, escape and defeat,
   * with no rewards, no Game Over and no retry snapshot. The callback moves on to the next scene.
   */
  onEnd?: (data: BattleOutcomeData) => void;
  /** Debug scenarios (CHAOS_FIX_PLAN C6-12b): start HP per enemy index, as fractions of the pool. */
  enemyHp?: Record<number, number>;
  /** Pass CG-4: a random encounter, which may open with an ambush or a first strike (openingRound.ts). */
  random?: boolean;
  /** Debug scenarios (ruling R5): the Remix battle opens in this formation instead of the roll's. */
  formation?: Formation;
}

/** A battle scene that counts the rounds that reached execution (for `TriggerOptions.onEnd`). */
class RoundCountingBattleScene extends BattleScene {
  rounds = 0;

  update(dt: number): void {
    const before = this.battleState;
    super.update(dt);
    if (before !== 'execution' && this.battleState === 'execution') this.rounds++;
  }
}

/** The Remix scene, or null (and the classic scene opens) when the ATB rules file is broken: a battle always opens. */
function openRemixScene(...args: ConstructorParameters<typeof RemixBattleScene>): RemixBattleScene | null {
  try {
    return new RemixBattleScene(...args);
  } catch (err) {
    console.error('Remix battle: the ATB battle could not be built; this battle runs on the classic scene', err);
    return null;
  }
}

export class BattleTrigger {
  private game: Game;
  private enemyDataCache: Map<string, EnemyData> = new Map();
  private onBattleTriggered: (() => void) | null = null;
  /** Stored boss config for the current battle, cleared after battle ends */
  private currentBossConfig: BossBattleConfig | null = null;
  /** Plays a post-victory cutscene in the field (provided by the exploration scene). */
  private cutscenePlayer: ((id: string) => Promise<void>) | null = null;

  /** Pass RP: the monster kinds of the battle in progress (a Remix drop is rolled for them on a victory). */
  private battleEnemyIds: string[] = [];

  constructor(game: Game, private readonly art: MonsterArtPreload = battleArt,
              private readonly dropRng: () => number = Math.random,
              private readonly openingRng: () => number = Math.random) {
    this.game = game;
  }

  setOnBattleTriggered(callback: () => void): void {
    this.onBattleTriggered = callback;
  }

  setCutscenePlayer(player: (id: string) => Promise<void>): void {
    this.cutscenePlayer = player;
  }

  async triggerBattle(enemyIds: string[], bossConfig?: BossBattleConfig, background?: string,
                      enemyAi?: EnemyAiPatterns, enemyStatus?: Record<number, StatusEffect[]>,
                      options: TriggerOptions = {}): Promise<void> {
    const enemies = (await this.loadEnemyData(enemyIds)).map((e) => remixEnemy(e, RemixWorld.rules));   // RE1: copies
    if (enemies.length === 0) return;

    const party = [...this.game.party.all];
    if (party.length === 0) return;
    for (const e of enemies) this.game.gameFlags.set(seenFlag(e.id));   // the bestiary's seen marks (BS-2)
    // CHAOS_FORMS_PLAN 2.2: the form records load with the battle (Retry restarts from the root, D-U8)
    const forms = formChain(enemies, [...this.enemyDataCache.values()]).map((e) => remixEnemy(e, RemixWorld.rules));
    this.watchForms();

    const { onEnd, enemyHp, random } = options;
    // Game Over > Retry Battle puts the game back exactly as it is now (a caller-ended battle never retries)
    this.game.battleRetry = onEnd ? null : captureBattleSnapshot(this.game, { enemyIds, bossConfig, background, enemyAi });
    this.onBattleTriggered?.();
    this.currentBossConfig = bossConfig ?? null;
    this.battleEnemyIds = enemies.map((e) => e.id);

    const spells = await this.game.data.loadSpells('assets/data/spells.yaml');
    // FW-8: the formation's atlas pages load before the battle opens, so its art draws at once (a failed or slow page
    // still opens the battle: those sprites take the late-art path)
    await this.art.ensure(enemies.map(monsterSpriteKey));
    // audio: the battle scene plays the battle and victory tracks itself (IN-1)
    const deps: BattleSceneDeps = { input: this.game.input, events: this.game.events, audio: this.game.audio };
    const canRun = bossConfig?.canRun ?? forms.length === 0;   // no Run from a form chain (CHAOS_FIX_PLAN C6-14, D-C7-6)
    const leader = party[0]?.stats;
    const sceneConfig: BattleSceneConfig & Pick<BattleConfig, 'enemyHp' | 'opening'> = {
      party,
      enemies,
      inventory: this.game.inventory,
      canRun,
      opening: openingFor(!!random && !bossConfig && !onEnd, canRun, leader, enemies, this.openingRng),
      spells,
      background,
      typeHints: newTypeHints(enemies, RemixWorld.rules, this.game.gameFlags),
      enemyAi,
      enemyStatus,
      music: battleMusic(enemies, !!bossConfig?.isBoss),
      boosts: remixRewards(battleBoosts(this.game.boosts), RemixWorld.rules),
      ...(forms.length > 0 ? { forms } : {}),
      ...(enemyHp ? { enemyHp } : {}),
    };
    // Remix: the ATB battle (docs/REMIX_ATB_CORE_PLAN.md 3); since step B6 a fight with a form chain (Chaos) too
    const atb = RemixWorld.atb;
    const formation = atb ? options.formation ?? formationFor(sceneConfig.opening ?? 'normal', this.openingRng) : undefined;   // step B4
    const remix = atb ? openRemixScene(deps, { ...sceneConfig, atb, formation }) : null;
    const counting = !remix && onEnd ? new RoundCountingBattleScene(deps, sceneConfig) : null;
    const battleScene = remix ?? counting ?? new BattleScene(deps, sceneConfig);
    // Drop old scene references before creating new ones to prevent leaks
    this.game.scenes.unregister('battle');
    this.game.scenes.unregister('gameover');
    this.game.scenes.register('battle', battleScene);
    this.game.scenes.register('gameover', new GameOverScene(this.game));
    // a caller-ended battle reports its rounds; an ATB battle has none and reports its actions
    const stop = onEnd ? this.endWith(() => remix?.actions ?? counting?.rounds ?? 0, onEnd) : () => {};
    try {
      await this.game.scenes.push('battle');
    } catch (e) {
      stop();
      throw e;
    }
  }

  /**
   * For this battle's lifetime (R20), a boss form change (`battle:formChange`, emitted at the interlude's swap) marks
   * the new form seen in the bestiary; the subscription ends with the battle.
   */
  private watchForms(): void {
    const events = this.game.events;
    const onForm = ({ to }: { to: string }): void => this.game.gameFlags.set(seenFlag(to));
    const onEnd = (): void => {
      events.off('battle:formChange', onForm);
      events.off('battleEnd', onEnd);
    };
    events.on('battle:formChange', onForm);
    events.on('battleEnd', onEnd);
  }

  /** Listen for this battle's end once and hand it to `onEnd`; returns the unsubscribe. */
  private endWith(rounds: () => number, onEnd: (data: BattleOutcomeData) => void): () => void {
    const events = this.game.events;
    const handler = (data: BattleEndData): void => {
      events.off('battleEnd', handler);
      this.currentBossConfig = null;
      this.game.battleRetry = null;
      onEnd({ ...data, rounds: rounds() });
    };
    events.on('battleEnd', handler);
    return () => events.off('battleEnd', handler);
  }

  onBattleEnd(data: BattleEndData): void {
    if (data.escaped) {
      // back to the field where the battle started (boss battles never allow Run); nothing to retry
      this.currentBossConfig = null;
      this.game.battleRetry = null;
      this.game.scenes.pop();
      return;
    }
    if (!data.victory) {
      this.currentBossConfig = null;
      this.game.scenes.switchTo('gameover');
      return;
    }
    this.game.battleRetry = null;
    if (RemixWorld.brew) countBattleWon(this.game.gameFlags);   // the brew's count (Remix only)
    // C4: Track levels before XP distribution for level-up detection
    const levelsBefore = this.game.party.all.map(m => m.level);
    this.game.party.distributeXp(data.xpReward);
    this.game.party.addGold(data.goldReward);
    // Set story flag on boss victory
    if (this.currentBossConfig?.flag) {
      this.game.gameFlags.set(this.currentBossConfig.flag);
      this.game.events.emit('bossDefeated', { flag: this.currentBossConfig.flag });
    }
    // Level-up messages queue in the field dialog, ahead of any post-victory cutscene
    this.game.party.all.forEach((member, i) => {
      if (member.level > levelsBefore[i]) {
        this.game.events.emit('showDialog', { text: `${member.name} reached Level ${member.level}!`, onComplete: () => {} });
      }
    });
    // pass RP: a Remix drop (never in Classic: no table); RP2: the line names the monster, a full stack leaves it
    const drop = rollDrop(this.battleEnemyIds, RemixWorld.drops, this.dropRng);
    if (drop) {
      const carried = this.game.inventory.canAdd(drop.item);
      if (carried) this.game.inventory.add(drop.item);
      for (const text of dropLines(this.enemyDataCache.get(drop.enemyId)?.name ?? drop.enemyId, drop.item, carried)) {
        this.game.events.emit('showDialog', { text, onComplete: () => {} });
      }
    }
    const cutsceneId = this.currentBossConfig?.postVictoryCutscene;
    this.currentBossConfig = null;
    this.game.scenes.pop();
    if (cutsceneId) {
      if (this.cutscenePlayer) {
        this.cutscenePlayer(cutsceneId).catch((e) => console.error(`Cutscene ${cutsceneId} failed:`, e));
      } else {
        console.error(`No field scene to play post-victory cutscene ${cutsceneId}`);
      }
    }
  }

  private async loadEnemyData(ids: string[]): Promise<EnemyData[]> {
    const result: EnemyData[] = [];
    for (const id of ids) {
      let data = this.enemyDataCache.get(id);
      if (!data) {
        const enemies = await this.game.data.loadEnemies('assets/data/enemies.yaml');
        for (const e of enemies) this.enemyDataCache.set(e.id, e);
        data = this.enemyDataCache.get(id);
      }
      if (data) result.push(data);
    }
    return result;
  }
}
