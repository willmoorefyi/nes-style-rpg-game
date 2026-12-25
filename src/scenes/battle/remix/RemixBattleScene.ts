/**
 * The Remix battle scene (docs/REMIX_ATB_CORE_PLAN.md 3): the ATB battle on screen. Its own frame loop (clock, stage,
 * input) over the classic display pieces: the sprites and panels, the target cursor, the lists, the numbers and
 * effects. A menu takes input while an action plays; battle time stops only in a list or on a cursor, during the
 * intro, a boss's phase line, a hero's fall, the end sequence and Pause (`start`).
 */
import { Container, type BitmapText } from 'pixi.js';
import type { Scene, SpellData } from '../../../types/index.js';
import { BossAI } from '../../../battle/BossAI.js';
import { readAtbRules } from '../../../battle/remix/atbRules.js';
import { RemixBattleMachine } from '../../../battle/remix/RemixBattleMachine.js';
import { GAME_WIDTH } from '../../../core/LayoutConstants.js';
import type { AtbRules } from '../../../types/remix.js';
import { Window } from '../../../ui/Window.js';
import { ActiveHeroMarker } from '../ActiveHeroMarker.js';
import { drawBattleBackground } from './remixBackground.js';
import { ActionNumbers } from '../actionNumbers.js';
import { createBattleDevClock, type BattleDevClock } from '../battleDevClock.js';
import { BattleDisplayManager } from '../BattleDisplayManager.js';
import { BattleEffects } from '../BattleEffects.js';
import { BattleFieldTargeting } from '../BattleFieldTargeting.js';
import { BattleLayers } from '../BattleLayers.js';
import { createPromptIndicator, destroyPromptIndicator } from '../battleMessageUtils.js';
import { BATTLE_MESSAGE_HEIGHT, COMMAND_WINDOW, ENEMY_WINDOW, STRIP_HEIGHT, STRIP_Y, type BattleSceneConfig, type BattleSceneDeps } from '../BattleSceneTypes.js';
import { BATTLE_MESSAGE_FRAMES, INTRO_FRAMES, holdFrames } from '../battleTiming.js';
import { createActionFx, createStatusFx } from '../fx/index.js';
import { diffStatuses, statusSets } from '../presentedState.js';
import { RunAwayView } from '../RunAwayView.js';
import { RemixGauges, type GaugeView } from './remixGauges.js';
import { RemixTimeline } from './remixTimeline.js';
import { getSettings } from '../../../core/Settings.js';
import { HINT_FRAMES, RemixLog, logLine } from './remixLog.js';
import { RemixMenus } from './remixMenus.js';
import { RemixStage } from './remixStage.js';
import { RemixRowView, rowViewHost } from './remixRowView.js';
import { RemixFieldView } from './remixField.js';
import { RemixInterludes } from './remixInterludes.js';
import type { BattleMessage } from '../../../battle/ActionResolution.js';
import type { RemixBattleConfig } from '../../../battle/remix/remixRows.js';

export type RemixPhase = 'intro' | 'battle' | 'escaping' | 'end';
/** Frames battle time stops for when a hero falls. */
export const KO_HOLD_FRAMES = 30;
type Config = BattleSceneConfig & Pick<RemixBattleConfig, 'enemyHp' | 'formation'> & { atb: AtbRules };

export class RemixBattleScene implements Scene {
  readonly container = new Container();
  readonly battle: RemixBattleMachine;
  /** Actions that took the stage (the debug runner's count). */
  actions = 0;
  private readonly spells: SpellData[];
  private layers!: BattleLayers;
  private display!: BattleDisplayManager;
  private effects!: BattleEffects;
  private stage!: RemixStage;
  private menus!: RemixMenus;
  private gauges!: RemixGauges;
  private timeline!: RemixTimeline;
  private log!: RemixLog;
  private messageWindow!: Window;
  private runAway!: RunAwayView;
  private activeHero!: ActiveHeroMarker;
  private interludes!: RemixInterludes;
  private field!: RemixFieldView;
  private rowView!: RemixRowView;
  private devClock: BattleDevClock | null = null;
  private phase: RemixPhase = 'intro';
  private timer = 0;
  /** Frames battle time is stopped for (a boss's phase line, a hero's fall); the phase lines waiting; the one up. */
  private hold = 0;
  private phaseLines: BattleMessage[] = [];
  private introLines: string[] = [];
  private phaseLine: string | null = null;
  private notice: string | null = null;
  private endPrompt: BitmapText | null = null;
  private marksShown = '';

  constructor(private readonly deps: BattleSceneDeps, private readonly config: Config) {
    this.spells = config.spells ?? [];
    this.battle = new RemixBattleMachine({ ...config, spells: this.spells, dualFight: (i) => this.dualFight(i) }, readAtbRules(config.atb), config.rng);
    config.enemies.forEach((data, i) => {   // a debug scenario's action pattern, as the classic scene attaches it
      const actions = config.enemyAi?.[data.id];
      if (actions?.length) this.battle.setEnemyAI(i, new BossAI({ actions }, this.spells));
    });
  }

  /** Plan E13: member i's Fight plays a `place: dual` move (the off hand strikes). A member whose move is not known
   *  (no motion data loaded) counts as dual, so the numbers never depend on the art. */
  private dualFight(i: number): boolean {
    const move = this.display?.party?.moveOf(i);
    return !move || move.move.place === 'dual';
  }

  enter(): void {
    const { deps, config, battle } = this;
    void deps.audio?.playMusic(config.music ?? 'battle_remix');   // music tranche 1: Remix mode's own battle theme (a boss keeps its config's track)
    this.layers = BattleLayers.of(this.container);
    this.devClock = createBattleDevClock();
    drawBattleBackground(this.layers.bg, config.background);
    const enemyWindow = new Window({ x: ENEMY_WINDOW.x, y: STRIP_Y, width: ENEMY_WINDOW.width, height: STRIP_HEIGHT });
    const commandWindow = new Window({ x: COMMAND_WINDOW.x, y: STRIP_Y, width: COMMAND_WINDOW.width, height: STRIP_HEIGHT });
    this.layers.ui.addChild(enemyWindow, commandWindow);
    this.messageWindow = new Window({ x: 0, y: 0, width: GAME_WIDTH, height: BATTLE_MESSAGE_HEIGHT });
    this.layers.hud.addChild(this.messageWindow);
    this.log = new RemixLog(this.messageWindow.contentWidth);
    this.log.container.position.set(this.messageWindow.contentX, this.messageWindow.contentY);
    this.messageWindow.addChild(this.log.container);

    this.display = new BattleDisplayManager(this.container, battle, config, enemyWindow);
    this.activeHero = new ActiveHeroMarker(this.layers.hud);
    this.field = new RemixFieldView(config.formation, this.layers, this.display, battle);   // R5: a Back Attack mirrored, Surrounded two-sided
    const rowView = this.rowView = new RemixRowView(battle.rows, rowViewHost(this.display));
    this.display.onSpriteSwap = (old, next) => { this.field.swapped(next); rowView.swapped(next); this.activeHero.replace(old, next); };
    this.display.createEnemySprites();
    this.display.createPartySprites();
    this.display.updatePartyDisplay();
    this.field.arrange();
    rowView.sync();
    this.display.partyPanel.mark = (i) => battle.marks.tag(battle.getPartyId(i));
    this.runAway = new RunAwayView(this.display, battle, this.field.runLayer());
    const emit = (event: 'cursorMove' | 'cursorSelect' | 'cursorCancel' | 'battleHit' | 'battleMiss' | 'spellCast'): void => { deps.events.emit(event, {}); };
    const targeting = new BattleFieldTargeting(this.layers.hud, battle, this.display, deps.input, emit);
    targeting.sides = this.field.targetSides;
    this.effects = new BattleEffects(this.container, () => this.display.enemySprites);
    const fx = createActionFx(this.layers, this.display);
    if (this.display.enemyView) this.display.enemyView.onCue = (_i, cue, sprite, at) => fx.playCue(cue === 'hold' ? 'glint' : 'impact_dust', sprite, at);
    this.stage = new RemixStage({
      battle, display: this.display, effects: this.effects, numbers: new ActionNumbers(battle, this.display, this.effects), fx,
      statusFx: createStatusFx(this.layers, this.display, battle), spells: this.spells, emit, layers: this.layers,
      onStage: (info) => this.field.aim(info),
      onPresent: (info, result) => {
        rowView.sync(true);   // a Row command: the hero walks to its new row inside the action's stage time
        this.log.add(logLine(info, result.messages, this.log.widthPx));
        if (result.messages.some((m) => battle.allParty.some((c) => m.text === `${c.name} fell!`))) this.hold = Math.max(this.hold, KO_HOLD_FRAMES);
      },
    });
    this.menus = new RemixMenus({ machine: battle, config, spells: this.spells, events: deps.events, input: deps.input, commandWindow,
      listWindow: enemyWindow, display: this.display, targeting, activeHero: this.activeHero,
      notice: (text) => { this.notice = text; this.showBanner(); }, look: (hero, target, last) => this.field.look(hero, target, last) });
    this.interludes = new RemixInterludes({ battle, display: this.display, events: deps.events, input: deps.input,
      setMessage: (text) => { this.phaseLine = text || null; this.showBanner(); }, music: (id) => { void deps.audio?.playMusic(id); } });
    this.gauges = new RemixGauges(this.display.partyPanel);
    this.timeline = new RemixTimeline(battle, this.layers.hud, this.messageWindow.contentX);

    battle.startBattle();
    for (const [index, statuses] of Object.entries(config.enemyStatus ?? {})) {
      const enemy = battle.allEnemies[Number(index)];
      if (!enemy) { console.error(`Remix battle: enemyStatus for enemy ${index}, but there are ${battle.allEnemies.length}`); continue; }
      for (const status of statuses) enemy.status.apply(status);
    }
    this.display.capturePresented();
    this.phase = 'intro';
    this.timer = holdFrames(INTRO_FRAMES);
    this.introLines = [battle.currentMessages[0]?.text ?? '', ...(config.typeHints ?? [])];
    this.log.setBanner(this.introLines.shift() ?? '');
  }

  update(dt: number): void {
    dt = this.devClock?.frameDt(dt) ?? dt;
    dt *= this.config.boosts?.speed ?? 1;   // the Battle speed boost scales the stage and the gauges together
    this.layers.update(dt);
    this.display.update(dt);
    this.effects.updateFloatingTexts(dt);
    this.effects.updateDyingEnemies(dt);
    this.effects.updateSpellFlashes(dt);
    this.activeHero.update(dt);
    this.display.partyPanel.update(dt);
    const input = this.deps.input;
    if (this.phase === 'intro') {
      this.timer -= dt;
      if (this.timer <= 0 || input.isJustPressed('confirm')) {
        const hint = this.introLines.shift();   // step B3b: a type met for the first time is explained before the gauges start
        if (hint !== undefined) { this.log.setBanner(hint); this.timer = holdFrames(HINT_FRAMES); }
        else { this.battle.begin(); this.phase = 'battle'; this.showBanner(); }
      }
    } else if (this.phase === 'battle') this.updateBattle(dt);
    else if (this.phase === 'escaping') {
      if (this.runAway.update(dt, input.isJustPressed('confirm'))) this.showEnd();
    } else {
      this.timer += dt;
      if (this.endPrompt) this.endPrompt.visible = Math.floor(this.timer / 20) % 2 === 0;
      if (input.isJustPressed('confirm')) this.endBattle();
    }
    this.gauges.update(this.gaugeViews());
    this.timeline.update(this.phase === 'battle');
  }

  private updateBattle(dt: number): void {
    const { battle } = this;
    if (this.deps.input.isJustPressed('start')) { battle.paused = !battle.paused; this.showBanner(); }
    if (battle.paused) return;
    // step B6: a form change waits for its action's last frame, a fall's hold and the phase lines; its interlude holds the battle
    const due = this.interludes.pending && this.hold <= 0 && this.phaseLines.length === 0 && (!battle.stage || battle.stage.left <= dt / 60 || !this.stage.playing);
    if (due) this.stage.finish();
    if (this.interludes.update(dt, this.deps.input.isJustPressed('confirm'), due)) { /* the battle waits */ } else if (this.hold > 0) {
      this.hold -= dt;
      if (this.hold <= 0 && this.phaseLine !== null) { this.phaseLine = null; this.showBanner(); }
    } else if (this.phaseLines.length > 0 && this.stage.presented) {   // shown once its action is presented
      const line = this.phaseLines.shift();
      if (line && !this.interludes.line(line)) {   // a line that names a script (the crack) plays it instead
        this.phaseLine = line.text;
        this.hold = holdFrames(BATTLE_MESSAGE_FRAMES);
        this.showBanner();
      }
    } else {
      this.menus.update(dt);
      battle.listOpen = this.menus.stopsTime && getSettings().battleMode === 'wait';   // Active: no list stops time (13.1)
      const before = statusSets(battle);
      const action = battle.update(dt / 60);
      if (action) {
        this.actions++;
        this.stage.play(action, diffStatuses(before, statusSets(battle)));
        this.phaseLines.push(...action.phase.filter((m) => m.text || m.interlude));
        this.interludes.note(action);
      }
    }
    this.stage.update(dt);
    this.rowView.update(dt);
    const marks = battle.allParty.map((_, i) => battle.marks.tag(battle.getPartyId(i))).join();
    if (marks !== this.marksShown) { this.marksShown = marks; this.display.partyPanel.refresh(); }   // a mark that ended with a filled gauge
    if (battle.isOver && !this.stage.playing && !this.interludes.playing) this.finish();
  }

  /** The banner on screen: Pause, a boss's phase line, a menu's notice; else the log. */
  private showBanner(): void {
    this.log.setBanner(this.battle.paused ? 'PAUSED' : this.phaseLine ?? this.notice);
  }

  private finish(): void {
    const { battle, deps } = this;
    this.menus.close();
    this.display.colossus.clearSky();   // the forms' sky dim ends with the battle
    this.display.updatePartyDisplay();
    this.display.updateEnemySprites(this.effects.dyingEnemies);
    this.display.updatePartySprites();
    if (battle.outcome === 'escaped') this.field.gather();
    if (battle.outcome === 'escaped' && this.runAway.start()) { this.phase = 'escaping'; return; }
    if (battle.outcome === 'victory') {
      deps.events.emit('battleVictory', {});
      this.display.setVictory();
      void deps.audio?.playMusic('victory', false);
    }
    this.showEnd();
  }

  private showEnd(): void {
    this.phase = 'end';
    this.timer = 0;
    this.log.setBanner(this.battle.currentMessages[0]?.text ?? (this.battle.outcome === 'escaped' ? 'Escaped!' : ''));
    if (!this.endPrompt) this.endPrompt = createPromptIndicator(this.messageWindow);
  }

  private endBattle(): void {
    const result = this.battle.battleResult;
    if (result) this.deps.events.emit('battleEnd', { victory: result.victory, escaped: this.battle.outcome === 'escaped',
      xpReward: result.xpReward, goldReward: result.goldReward });
  }

  private gaugeViews(): GaugeView[] {
    const { battle } = this;
    const acting = battle.stage?.action.actorId;
    return battle.allParty.map((c, i) => {
      const id = battle.getPartyId(i);
      const out = c.currentHp <= 0 || c.statusTracker.has('stone');
      const queued = id === acting || battle.waitingActions.some((q) => q.id === id);
      return { share: Math.max(0, battle.clock.gauge(id)) / 100, speed: battle.clock.speedOf(id),
        state: out ? 'out' : battle.ready.includes(id) ? 'ready' : queued ? 'queued' : 'filling' };
    });
  }

  /** Read-only views for tests and tools. */
  get uiPhase(): RemixPhase { return this.phase; }
  get outcome(): 'victory' | 'defeat' | 'escaped' | null { return this.battle.outcome; }
  get menu(): RemixMenus { return this.menus; }
  get logLines(): readonly string[] { return this.log.shown; }
  get banner(): string | null { return this.log.banner; }
  get logView(): RemixLog { return this.log; }
  get gaugeBars(): RemixGauges { return this.gauges; }
  get timelineRow(): RemixTimeline { return this.timeline; }
  get presenter(): RemixStage { return this.stage; }
  get partySprites(): readonly Container[] { return this.display.partySprites; }
  get partyPanel(): BattleDisplayManager['partyPanel'] { return this.display.partyPanel; }
  get enemySprites(): readonly Container[] { return this.display.enemySprites; }
  get fieldView(): RemixFieldView { return this.field; }

  onPause(): void {} onResume(): void {}

  exit(): void {
    this.display?.enemyView?.release();
    this.display?.colossus.dispose();
    this.devClock?.dispose(); this.devClock = null;
    this.layers?.clearUpdaters();
    destroyPromptIndicator(this.endPrompt, this.messageWindow);
    this.endPrompt = null;
    this.activeHero?.hide();
    this.menus?.close();
    this.container.removeChildren();
  }
}
