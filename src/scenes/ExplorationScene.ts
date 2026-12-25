import { stepPoison } from '../systems/fieldPoison.js';
import { FieldMusic } from './exploration/fieldMusic.js';
import { playPreBattleCue } from './exploration/preBattleCue.js';
import { Container } from 'pixi.js';
import { fieldBattleBackground } from './exploration/BattleBackdrop.js';
import { FieldRooms } from './exploration/FieldRooms.js';
import { FieldGateRefusal } from './exploration/FieldGateRefusal.js';
import { FieldNpcPresence } from './exploration/FieldNpcPresence.js';
import type { MapData, MapNPC, Scene, ScriptedEncounter } from '../types/index.js';
import type { Game } from '../core/Game.js';
import { Camera } from '../rendering/Camera.js';
import type { PlayerController } from '../entities/PlayerController.js';
import { MapTransitionSystem, entrancePosition, restoredSpawn } from '../systems/MapTransition.js';
import { NPCInteractionSystem } from '../systems/NPCInteraction.js';
import { EncounterSystem } from '../systems/EncounterSystem.js';
import { encounterProbability } from '../systems/encounterChance.js';
import { DialogBox } from '../ui/DialogBox.js';
import { ErrorDisplay } from '../ui/ErrorDisplay.js';
import { PlaceholderTextures } from '../rendering/PlaceholderTextures.js';
import { battleArt } from '../rendering/BattleArt.js';
import { loadFightMoves } from './fightPreview.js';
import { MapLoader } from '../systems/MapLoader.js';
import { DialogManager, DIALOG_CLOSE_HOLDOFF_FRAMES } from '../systems/DialogManager.js';
import { BattleTrigger, type BattleEndData } from '../systems/BattleTrigger.js';
import { fieldStep, modeAfterStep } from '../systems/fieldRules.js';
import { WalkingMode } from '../entities/WalkingMode.js';
import type { MovementMode } from '../entities/MovementMode.js';
import type { NPC } from '../entities/NPC.js';
import { FieldHUD, HUD_BOTTOM_BAND } from '../ui/FieldHUD.js';
import { FieldTransition } from './exploration/FieldTransition.js';
import { applyPendingFacing, createFieldPlayer, leaderClassId, recordPlayer, type FieldPlayer } from './exploration/FieldPlayer.js';
import { ControlsHint } from '../ui/ControlsHint.js';
import { FadeOverlay } from '../rendering/FadeOverlay.js';
import { WhiteoutOverlay } from './exploration/whiteout/WhiteoutOverlay.js';
import { WarpOverlay } from './exploration/warp/WarpOverlay.js';
import { EndCard } from './exploration/EndCard.js';
import { BattleFlashEffect } from './exploration/BattleFlashEffect.js';
import { FieldSites } from './exploration/FieldSites.js';
import { FieldVehicles, fieldModeOf } from './exploration/FieldVehicles.js';
import { FieldNpcActions } from './exploration/FieldNpcActions.js';
import { FieldAmbient } from './exploration/FieldAmbient.js';
import { GAZE_GREEN, hazardStep } from './exploration/FieldHazard.js';
import { playFieldCutscene } from './exploration/ExplorationCutscenes.js';
import { FieldActors } from './exploration/FieldActors.js';
import { cleanupTempScenes } from './exploration/NpcPresence.js';
import { noWanderTiles, updateWanderers } from './exploration/NpcWander.js';
import { encounterStepFilter } from './exploration/FieldTiles.js';
import { FlightView } from './exploration/mode7/FlightView.js';
import { WrapImages } from '../rendering/wrapImages.js';
import { setVehicleWrapOffset, vehicleParts } from './exploration/FieldVehicleSprites.js';
import { nearestImage } from '../systems/worldWrap.js';
import { publishFieldProbe } from './exploration/fieldProbe.js';
import { VIEWPORT_HEIGHT, VIEWPORT_WIDTH } from '../rendering/Camera.js';

export class ExplorationScene implements Scene {
  readonly container = new Container();
  private game: Game;
  private worldContainer = new Container();
  private uiContainer = new Container();
  private camera: Camera;
  private tilemap: import('../rendering/MapRenderer.js').MapRenderer | null = null;
  private player: PlayerController | null = null;
  private mapTransition: MapTransitionSystem;
  private npcInteraction: NPCInteractionSystem;
  private encounterSystem: EncounterSystem;
  private errorDisplay: ErrorDisplay;
  private placeholders: PlaceholderTextures;
  private currentMapId: string = '';
  private battleBackgrounds: MapData['battleBackgrounds'];
  private currentMapData: import('../types/index.js').MapData | null = null;
  /** A field cutscene is playing: the player can't move, talk, open the menu or meet monsters. */
  private cutsceneRunning = false;
  /** enter() is still loading the map (S1). */
  private loading = false;
  /** The class whose art the field sprite wears (E10). */
  private leaderClassId = '';
  private mapLoader: MapLoader;
  private dialogManager: DialogManager;
  private battleTrigger: BattleTrigger;
  private paused = false;
  /** Where the current step began (the step's origin for the field rules). */
  private stepOrigin = { x: 0, y: 0 };
  private vehicles: FieldVehicles;
  private ambient = new FieldAmbient(); // the volcano's smoke (LM-INT)
  private rooms = new FieldRooms(); // PT3-R1: rooms with doors (roofs, the inside mask)
  private sites = new FieldSites(() => this.game.gameFlags, { player: () => this.player, hurt: (d) => hazardStep(this.container, this.game.party.all, d, GAZE_GREEN), // pass CS: levers (M2), sequences (M3), CS-3 rails and gaze
    transition: (t) => { this.fieldTransition.run(t).catch((e) => console.error('Map transition failed:', e)); }, say: (l) => this.dialogManager.start(l), sayThen: (l, done) => this.dialogManager.start(l, done), shake: (ms) => this.camera.shake(ms) });
  private actors = new FieldActors({ world: () => this.worldContainer, npcs: () => this.npcs, tilemap: () => this.tilemap, shake: (ms, px) => this.camera.shake(ms, px), // CS-L351: cutscene staging
    make: (id, sprite, x, y) => this.mapLoader.createNpc({ id, sprite, x, y, dialog: [] }) });
  private gates: FieldGateRefusal; // PT3-R1: a shut gate refuses the step in place
  private npcActions: FieldNpcActions;
  private flight: FlightView; // the Mode 7 airship view (docs/MODE7_PLAN.md)
  private walkingMode: MovementMode = new WalkingMode();
  private wrapImages = new WrapImages(); // WR: world objects at their image nearest the camera (docs/WORLD_WRAP_PLAN.md 5)
  /** NPC in conversation (faces the heroes until the dialog closes). */
  private talkingNpc: NPC | null = null;
  private fieldHUD: FieldHUD;
  private controlsHint: ControlsHint;
  private battleFlash = new BattleFlashEffect(this.container);
  private fadeOverlay: FadeOverlay;
  private whiteout = new WhiteoutOverlay();
  private warp = new WarpOverlay(() => this.heroOnScreen());   // T0, CS-L205: a teleport pad's shimmer
  private endCard = new EndCard();
  private readonly music: FieldMusic;   // pass CG-5
  private fieldTransition: FieldTransition;
  private npcs: NPC[] = [];
  /** Every NPC def of the map (flag-hidden ones too) and which of the flagged ones were present at the last refresh. */
  private npcDefs: MapNPC[] = [];
  private readonly presence = new FieldNpcPresence({ map: () => this.currentMapData, defs: () => this.npcDefs,
    npcs: () => this.npcs, hasFlag: (f) => this.game.gameFlags.has(f), createNpc: (d) => this.mapLoader.createNpc(d, (f) => this.game.gameFlags.has(f)),
    heroCells: () => (this.player ? [{ x: this.player.gridX, y: this.player.gridY }, this.player.targetTile] : []), world: () => this.worldContainer,
    setNpcs: (npcs) => { this.npcs = npcs; this.npcInteraction.setNPCs(npcs); this.player?.setNPCPositions(npcs.map((n) => ({ x: n.tileX, y: n.tileY }))); } });
  private collisionMap: import('../rendering/CollisionMap.js').CollisionMap | null = null;
  /** Tiles wandering NPCs never enter on this map (doors, warps, gates, entrances, the map's noWander list). */
  private wanderForbidden: ReadonlySet<string> = new Set();
  // Stored reference for cleanup in exit() to prevent listener leaks
  private handleBattleEnd = (data: BattleEndData) => this.battleTrigger.onBattleEnd(data);
  private handleShowDialog = (data: { text: string; onComplete: () => void }) => {
    this.dialogManager.enqueue([data.text], data.onComplete);
  };

  constructor(game: Game) {
    this.game = game;
    this.music = new FieldMusic({ play: (id) => game.audio.playMusic(id), playOnce: (id) => game.audio.playMusic(id, false), loadYaml: game.assets?.loadYaml?.bind(game.assets), inScene: () => this.cutsceneRunning });
    this.camera = new Camera(this.worldContainer);
    this.mapTransition = new MapTransitionSystem(game.data);
    this.npcInteraction = new NPCInteractionSystem();
    this.encounterSystem = new EncounterSystem(game.events);
    this.errorDisplay = new ErrorDisplay();
    this.placeholders = new PlaceholderTextures({ app: game.app });
    const dialogBox = new DialogBox({ onComplete: () => this.dialogManager.advance() });
    dialogBox.visible = false;
    this.dialogManager = new DialogManager(dialogBox, { closeHoldOffFrames: DIALOG_CLOSE_HOLDOFF_FRAMES });
    this.mapLoader = new MapLoader(game.data, this.placeholders);
    this.vehicles = new FieldVehicles(game, this.worldContainer);
    this.npcActions = new FieldNpcActions({ game, dialog: this.dialogManager, map: () => this.currentMapData,
      playCutscene: (id) => this.playCutscene(id), startEncounter: (e) => this.triggerScriptedEncounter(e), goldChanged: () => this.fieldHUD.setGold(game.party.gold) });
    this.battleTrigger = new BattleTrigger(game);
    this.gates = new FieldGateRefusal({ map: () => this.currentMapData, say: (m) => this.dialogManager.start(Array.isArray(m) ? m : [m]), input: game.input,
      hero: () => this.player && { x: this.player.gridX, y: this.player.gridY, state: this.vehicles.fieldState(fieldModeOf(this.player.currentMode)) } });
    this.battleTrigger.setCutscenePlayer((id) => this.playCutscene(id));
    this.battleTrigger.setOnBattleTriggered(() => {
      this.encounterSystem.stop();
      this.battleFlash.start();
    });
    this.bindGameState();
    this.container.addChild(this.worldContainer);
    this.flight = new FlightView({ game, world: this.worldContainer, parent: this.container, at: 1, player: () => this.player, tilemap: () => this.tilemap, camera: this.camera, vehicles: this.vehicles, npcs: () => this.npcs });
    this.container.addChild(this.uiContainer);
    this.fieldHUD = new FieldHUD(game.party);
    this.container.addChild(this.fieldHUD.container);
    this.controlsHint = new ControlsHint();
    this.container.addChild(this.controlsHint.container);
    this.fadeOverlay = new FadeOverlay();
    this.container.addChild(this.fadeOverlay.overlay, this.whiteout.view, this.warp.view);   // CS-L184, CS-L205
    this.container.addChild(this.endCard.container);
    // Dialog must be ABOVE fade overlay so cutscene dialog is visible on black screen
    this.container.addChild(dialogBox);
    this.uiContainer.addChild(this.errorDisplay.container);
    // M12: rooms scroll and centre above the HUD's party strip, so the hero and the exits stay visible
    this.camera.setViewInsets({ bottom: HUD_BOTTOM_BAND });
    this.fieldTransition = new FieldTransition({
      world: this.worldContainer, fade: this.fadeOverlay, walkingMode: this.walkingMode, encounters: this.encounterSystem,
      player: () => this.player, mapData: () => this.currentMapData, loadMap: (id) => this.loadMap(id),
      setPaused: (p) => { this.paused = p; }, redraw: () => this.redraw(),
      viewReady: () => this.tilemap?.ready?.() ?? Promise.resolve(), whiteout: this.whiteout, warp: this.warp,
    });
    this.encounterSystem.setOnEncounter((enemies) => this.battleTrigger.triggerBattle(enemies, undefined, this.battleBackground(),
      undefined, undefined, { random: true }));   // pass CG-4: a random battle may open with an ambush
  }

  /** Game.restoreState / resetState replace the flags (load, retry, new game): the vehicles rebind on every enter. */
  private bindGameState(): void {
    this.vehicles.rebind();
  }

  /**
   * The scene is created once and reused, so every enter starts it fresh: it may come back from a switchTo while it was
   * still paused and hidden under a battle (Game Over > Load / Retry, Field > Load), with a dialog or flash left over.
   */
  private resetForEnter(): void {
    this.paused = false;
    this.container.visible = true;
    // black until the map is loaded; fadeInOnEnter reveals it
    this.fadeOverlay.overlay.alpha = 1;
    this.cutsceneRunning = false;
    // S1: no update until enter() has placed the player; the last map's hero must not write its tile meanwhile
    this.loading = true;
    this.player = null;
    this.battleFlash.finish();
    this.dialogManager.clear();
    this.talkingNpc = null;
    this.npcActions.clear();
    this.game.events.off('battleEnd', this.handleBattleEnd);
    this.game.events.off('showDialog', this.handleShowDialog);
    this.game.events.on('battleEnd', this.handleBattleEnd);
    this.game.events.on('showDialog', this.handleShowDialog);
    this.bindGameState();
  }

  async enter(): Promise<void> {
    this.resetForEnter();
    await this.placeholders.loadArt();
    await this.music.init();
    await Promise.all([battleArt.load(), loadFightMoves()]);   // the Equip and shop numbers read a Fight's move
    this.encounterSystem.start();
    // the saved / retried / scenario map, or a new game: Cornelia's south gate
    const mapId = this.game.currentMapId || 'cornelia';
    const entrance = this.game.currentMapId ? this.game.pendingEntrance : 'south_gate';
    this.game.pendingEntrance = null;
    await this.loadMap(mapId);
    if (this.currentMapData) {
      const map = this.currentMapData;
      const hasEntrance = entrance !== null && map.entrances?.[entrance] !== undefined;
      if (entrance !== null && !hasEntrance) console.warn(`map ${map.id} has no entrance '${entrance}'; using the saved position`);
      const pos = hasEntrance ? entrancePosition(map, entrance) : restoredSpawn(map, this.game); // the saved mode (W1-A)
      this.player?.setPosition(pos.x, pos.y);
      applyPendingFacing(this.game, this.player); // Retry / Return to Field: facing as when the battle began
      this.redraw();
    }
    this.loading = false;
    this.fadeInOnEnter();
    // Game Over > Retry Battle: the same fight again, from where it started
    const retry = this.game.pendingBattle;
    this.game.pendingBattle = null;
    if (retry && this.currentMapData) {
      this.battleTrigger.triggerBattle(retry.enemyIds, retry.bossConfig, retry.background, retry.enemyAi)
        .catch((e) => console.error('Retry battle failed to start:', e));
    }
  }

  /** Every arrival in the field (new game, load, retry) fades in from black. */
  private fadeInOnEnter(): void {
    if (typeof requestAnimationFrame === 'undefined') {
      this.fadeOverlay.overlay.alpha = 0;
      return;
    }
    this.fadeOverlay.overlay.alpha = 1;
    this.fadeOverlay.fadeIn(400).catch((e) => console.error('Fade-in failed:', e));
  }

  /** Play a field cutscene with the player frozen; afterwards NPCs that the new flags remove leave the map. */
  async playCutscene(id: string): Promise<void> {
    this.cutsceneRunning = true;
    try {
      await playFieldCutscene(id, {
        dialog: this.dialogManager,
        fadeOut: (ms) => this.fadeOverlay.fadeOut(ms),
        fadeIn: (ms) => this.fadeOverlay.fadeIn(ms),
        flags: this.game.gameFlags,
        party: this.game.party.all,
        onFlagSet: () => this.refreshNpcPresence(),
        warp: (w) => this.fieldTransition.warp(w),
        onHeal: () => this.game.events.emit('partyHealed', {}),
        inventory: this.game.inventory, showCard: (t) => { this.music.override('ending'); return this.endCard.show(t); }, music: (t) => this.music.override(t), endGame: () => this.game.scenes.switchTo('title'), // W1-B (GAP-13)
        setVehicle: (v) => this.vehicles.setVehicle(v), // W1-A
        stage: this.actors.deps(), // CS-L351
      });
    } finally {
      this.cutsceneRunning = false;
      this.actors.clear();
      this.refreshNpcPresence();
      // a step that threw (e.g. a failed warp) must not leave the field behind the black fade
      if (this.fadeOverlay.overlay.alpha > 0) this.fadeInOnEnter();
    }
  }

  /** The ids of the NPCs on the map now (tests, the browser check). */
  get npcIds(): string[] {
    return this.npcs.map((n) => n.id);
  }

  /** How black the field fade is (0 = clear, 1 = black); for tests and debugging. */
  get fadeAlpha(): number {
    return this.fadeOverlay.overlay.alpha;
  }

  /** NPCs follow their showIf / hideIf as flags change (P3-03); under a dialog only the patch-bound ones (CS-L151). */
  private refreshNpcPresence(inDialog = false): void { this.presence.refresh(inDialog); }

  async loadMap(mapId: string): Promise<void> {
    this.worldContainer.removeChildren();
    this.errorDisplay.hide();
    this.currentMapId = mapId;
    this.game.currentMapId = mapId;
    let result;
    try {
      result = await this.mapLoader.loadMap(mapId, (flag) => this.sites.has(flag), (m) => this.sites.placeHerd(m, this.game.playerPosition));   // CS-3: the blinks' flags; CS-7: the herd
    } catch (e) {
      console.error(`Failed to load map: ${mapId}`, e);
      this.errorDisplay.show(`Failed to load map: ${mapId}`);
      return;
    }
    const { mapData, tilemap, collisionMap, npcs } = result;
    this.currentMapData = mapData;
    this.npcs = npcs;
    this.npcDefs = result.npcDefs ?? mapData.npcs;
    this.presence.reset();
    this.collisionMap = collisionMap;
    this.battleBackgrounds = mapData.battleBackgrounds;
    this.wanderForbidden = noWanderTiles(mapData, (x, y) => collisionMap.isWalkable(x, y, this.walkingMode));
    this.playMapMusic();
    // no random battle on a warp, gate or scripted-battle tile (EB-2)
    this.encounterSystem.setStepFilter(this.sites.encounterFilter(encounterStepFilter(mapData)));   // CS-5: a push rolls at its end
    // the zone of a step is the one of the mode it ends in (P2-01)
    this.encounterSystem.setStepModeResolver((x, y) => this.player && this.currentMapData
      ? modeAfterStep(this.currentMapData, this.stepOrigin, { x, y },
        this.vehicles.fieldState(fieldModeOf(this.player.currentMode)))
      : null);
    this.encounterSystem.setChance(encounterProbability(mapData)); // pass S1: per-step rolls (encounterChance / 256)
    // a map without an encounter table has no random battles (towns, castles, interiors); never keep the last map's
    this.encounterSystem.setEncounters(mapData.encounters ?? []);
    this.encounterSystem.setZones(mapData.encounterZones ?? []);
    this.worldContainer.sortableChildren = true;
    this.worldContainer.addChild(tilemap.container);
    if (tilemap.aboveContainer) this.worldContainer.addChild(tilemap.aboveContainer);
    this.camera.setMapBounds(mapData.width, mapData.height, mapData.wrap === true);
    const cam = this.camera;
    setVehicleWrapOffset(mapData.wrap ? (x, y) => ({ dx: nearestImage(x, cam.x + VIEWPORT_WIDTH / 2, cam.period.x) - x,
      dy: nearestImage(y, cam.y + VIEWPORT_HEIGHT / 2, cam.period.y) - y }) : null);
    tilemap.setCamera(this.camera);
    this.tilemap = tilemap;
    for (const npc of npcs) this.worldContainer.addChild(npc.sprite);
    this.npcInteraction.setNPCs(npcs);
    this.adoptPlayer(createFieldPlayer(this.game, this.placeholders, collisionMap, mapData.width > 1 ? 1 : 0, mapData.height > 1 ? 1 : 0));
    this.npcInteraction.setCounterCheck((x, y) => collisionMap.isCounter(x, y));
    this.sites.setMap(mapData, this.worldContainer); // pass CS: M7's dark overlay is drawn in the world
    this.npcInteraction.setInspectCheck((x, y) => this.sites.inspect(x, y)); // pass CS M2: a lever's flags apply here
    this.npcInteraction.setInput(this.game.input);
    this.npcInteraction.setMap(mapData);
    this.mapTransition.setTransitions(mapData.transitions);
    this.vehicles.setMap(mapData);
    this.flight.setMap(mapData);
    this.ambient.setFlagSource((f) => this.game.gameFlags.has(f)); this.ambient.setMap(mapData, this.worldContainer);
    this.rooms.setMap(mapData, this.worldContainer, tilemap.roomTextures ?? null, (x, y) => collisionMap.isWalkable(x, y, this.walkingMode), this.ambient);
    this.camera.update();
    tilemap.render();
    // B5: Update HUD with map name and gold
    this.fieldHUD.setMapName(mapData.name ?? '');
    this.fieldHUD.setGold(this.game.party.gold);
  }

  /** Make `built` the field hero: its sprite in the world, followed by the camera, known to NPC interaction. */
  private adoptPlayer(built: FieldPlayer): void {
    if (this.player) this.worldContainer.removeChild(this.player.animation.sprite);
    this.player = built.player;
    this.leaderClassId = built.leaderClassId;
    this.worldContainer.addChild(built.player.animation.sprite);
    built.player.moveGuard = (to, blocked) => (blocked ? this.gates.blocked(to) : this.gates.refuse(to)); // CS-L172
    this.camera.follow(built.player);
    built.player.setNPCPositions(this.npcs.map(n => ({ x: n.tileX, y: n.tileY })));
    this.npcInteraction.setPlayer(built.player);
  }

  /** The party was reordered in the menu: the new leader's art at once, same tile, facing and mode (E10). */
  private refreshLeader(): void {
    const p = this.player;
    if (!p || !this.collisionMap || leaderClassId(this.game) === this.leaderClassId) return;
    this.adoptPlayer(createFieldPlayer(this.game, this.placeholders, this.collisionMap, p.gridX, p.gridY, p.direction, p.currentMode));
    this.redraw();
  }

  /** After the player was placed: the saved tile, the camera and the tilemap. */
  private redraw(): void {
    if (this.player) recordPlayer(this.game, this.player);
    if (this.player) this.rooms.update({ x: this.player.gridX, y: this.player.gridY }, [], this.npcs);   // a load inside a room
    this.camera.update();
    this.tilemap?.render();
  }

  /** T0 (CS-L205): the hero's feet on screen, where a pad's warp light stands (the screen centre without a hero). */
  private heroOnScreen(): { x: number; y: number } {
    const s = this.player?.animation.sprite;
    const p = s ? this.container.toLocal(s.getGlobalPosition()) : { x: 960, y: 540 };
    return s ? { x: Math.round(p.x + s.width / 2), y: Math.round(p.y + s.height) } : p;
  }

  /** Loading, changing maps or in a cutscene: no walking, talking, menu or monsters (S1, S2). */
  private get fieldBusy(): boolean {
    return this.loading || this.fieldTransition.active || this.cutsceneRunning || this.flight.busy;
  }

  /** WR: the shifted images are undone before the frame's logic and put back after it, just before Pixi renders. */
  update(dt: number): void {
    this.wrapImages.restore();
    try { this.step(dt); } finally { this.applyWrap(); }
  }

  private applyWrap(): void {
    const tm = this.tilemap;
    this.wrapImages.apply(this.worldContainer, { x: this.camera.x, y: this.camera.y, width: VIEWPORT_WIDTH,
      height: VIEWPORT_HEIGHT }, this.camera.period, (c) => c === tm?.container || c === tm?.aboveContainer || vehicleParts.has(c));
    const p = this.player;
    publishFieldProbe(() => p && { cell: { x: p.gridX, y: p.gridY }, mode: fieldModeOf(p.currentMode),
      zone: this.encounterSystem.zoneAt(p.gridX, p.gridY)?.id ?? null });
  }

  private step(dt: number): void {
    if (this.paused || this.loading) return;
    this.ambient.update(dt); // loops under dialogs and the battle flash too
    this.music.tick(this.game.inventory);   // music tranche 5: the key-item fanfare, under a dialog or a cutscene too
    // C5: Battle flash animation
    if (this.battleFlash.active) {
      this.battleFlash.update();
      return;
    }
    // C1: the controls hint overlay. Any key (or 5 s) dismisses it, and the key still acts this frame: the hint used
    // to swallow the first press of a fresh browser, so the first confirm after a load never landed the airship (P3-R1)
    if (!this.controlsHint.isDismissed) this.controlsHint.update(this.game.input);
    if (this.endCard.active) { this.endCard.update(this.game.input); return; }
    // B5: Update HUD each frame
    this.fieldHUD.update(this.game.party);
    this.flight.update(dt);
    if (this.dialogManager.isActive) {
      this.fieldHUD.container.visible = false;
      this.dialogManager.update(dt, this.game.input);
      this.refreshNpcPresence(true);   // CS-L151: a lever's patch-bound chest changes with its water, under its dialog
      this.camera.update();     // NW-5: the field still draws under a dialog (the reset notice on arrival: the
      this.tilemap?.render();   // world map streamed in only once it closed)
      return;
    }
    if (this.fieldBusy) { if (this.cutsceneRunning) { this.actors.update(dt); this.camera.update(); this.tilemap?.render(); } return; }   // CS-L351
    this.fieldHUD.container.visible = true;
    // the conversation box was dismissed: the NPC may turn back
    if (this.talkingNpc) {
      this.talkingNpc.endTalk();
      this.talkingNpc = null;
    }
    // Handle pending NPC actions after dialog completes
    if (this.npcActions.runPending()) return;
    if (this.game.input.isJustPressed('cancel')) {
      this.game.scenes.push('fieldMenu');
      return;
    }
    if (!this.player) return;

    this.music.frame(this.game.currentMapId, fieldModeOf(this.player.currentMode), this.currentMapData?.music);   // CG-5
    this.refreshNpcPresence(); // a flag set anywhere (an NPC's gift, a step, a battle) shows or hides its NPCs (P3-03)
    // the movement mode's encounter rate times the Encounters boost (0 = Off); the Walk speed boost (src/core/Boosts.ts)
    this.encounterSystem.setRateMultiplier(this.player.encounterRateMultiplier * this.game.boosts.encounters);
    this.player.speedBoost = this.game.boosts.walkSpeed;
    this.encounterSystem.setMode(fieldModeOf(this.player.currentMode)); // zone `modes` (W1-B)
    // Check vehicle boarding on confirm key (when not moving)
    if (this.vehicles.tryBoard(this.player)) return;
    const bank = this.vehicles.bankHint(this.player); // a step onto River or Lake without a canoe (P3-11)
    if (bank) {
      this.dialogManager.start([bank]);
      return;
    }

    const wasMoving = this.player.isMoving;
    if (!wasMoving) this.stepOrigin = { x: this.player.gridX, y: this.player.gridY };
    this.gates.frame();
    this.player.update(dt);
    // Wandering NPCs: near home, on foot-walkable ground, off doors and warps, still while the player is beside them
    const collision = this.collisionMap;
    updateWanderers(this.npcs, dt, {
      isWalkable: (x, y) => collision?.isWalkable(x, y, this.walkingMode) ?? false,
      forbidden: this.wanderForbidden,
      playerTiles: [{ x: this.player.gridX, y: this.player.gridY }, this.player.targetTile],
    });
    this.player.setNPCPositions(this.npcs.map(n => ({ x: n.tileX, y: n.tileY })));
    recordPlayer(this.game, this.player);
    this.rooms.update({ x: this.player.gridX, y: this.player.gridY }, [this.player.targetTile], this.npcs);
    this.sites.update(this.player.gridX, this.player.gridY); // pass CS M7: the dark follows the hero
    this.player.setOverMask(this.rooms.headZ([{ x: this.player.gridX, y: this.player.gridY }]));
    const hit = this.npcInteraction.interact();
    if (hit?.kind === 'inspect') {
      this.dialogManager.start(hit.lines);
      return;
    }
    const npc = hit?.npc ?? null;
    if (npc) {
      // the NPC turns to face the heroes and keeps facing them until the conversation box is dismissed
      npc.faceToward(this.player.gridX, this.player.gridY);
      this.talkingNpc = npc;
      if (this.npcActions.talk(npc)) { playPreBattleCue(this.currentMapData, npc.id, this.game, (t) => this.music.override(t)); return; }
    }
    if (wasMoving && !this.player.isMoving && this.currentMapData && !this.sites.rideDone()) {   // CS-3: a ride's end is FieldSites'
      // the field rules decide the step just taken: a gate, a transition, a scripted encounter (fieldRules.fieldStep)
      const here = { x: this.player.gridX, y: this.player.gridY };
      const step = fieldStep(this.currentMapData, this.stepOrigin, here,
        this.vehicles.fieldState(fieldModeOf(this.player.currentMode)));
      for (const flag of step.setFlags) this.game.gameFlags.set(flag);
      if (!step.ok) { // a safety net: FieldGateRefusal refuses every shut gate before the move starts (PT3-R1)
        this.player.setPosition(this.stepOrigin.x, this.stepOrigin.y);
        recordPlayer(this.game, this.player);
        return;
      }
      this.vehicles.afterStep(this.player, this.stepOrigin, step); // boarding, canoe, docks (W1-A)
      if (step.hazard) hazardStep(this.container, this.game.party.all, step.hazard); // lava, peat (W1-B)
      const plate = step.transition ? [] : this.sites.afterStep(here.x, here.y, this.stepOrigin); if (plate.length) this.dialogManager.start(plate); // pass CS M3
      stepPoison(this.game.party.all, this.game.currentMapId === 'overworld', fieldModeOf(this.player.currentMode));   // CG-6
      if (step.transition) {
        this.fieldTransition.run(step.transition).catch((e) => console.error('Map transition failed:', e));
        return;
      }
      if (step.encounter) {
        this.triggerScriptedEncounter(step.encounter);
        return;
      }
    }
    this.camera.update();
    this.tilemap?.render();
  }

  /** Backdrop for a battle here (see BattleBackdrop.ts). */
  private battleBackground(): string | undefined {
    return fieldBattleBackground(this.battleBackgrounds, this.collisionMap, this.player && { x: this.player.gridX,
      y: this.player.gridY }, (x, y) => this.encounterSystem.zoneAt(x, y)?.id ?? null);
  }

  /** Trigger a scripted encounter: show message, then start battle */
  private triggerScriptedEncounter(encounter: ScriptedEncounter): void {
    const startBattle = () => {
      this.battleTrigger.triggerBattle(encounter.enemyIds, {
        canRun: !encounter.isBoss,
        flag: encounter.flag,
        isBoss: encounter.isBoss,
        postVictoryCutscene: encounter.postVictoryCutscene,
      }, this.battleBackground());
    };

    if (!encounter.message) return startBattle();
    if (encounter.preBattleMusic) this.music.override(encounter.preBattleMusic);   // kept if the NPC's talk started it
    this.dialogManager.start([encounter.message], startBattle);
  }

  exit(): void {
    this.encounterSystem.stop();
    this.game.events.off('battleEnd', this.handleBattleEnd);
    this.game.events.off('showDialog', this.handleShowDialog);
    this.ambient.clear();
    this.rooms.clear(); this.sites.clear(); this.actors.clear();
    this.flight.clear();
    this.worldContainer.removeChildren();
    // pass TD: what the next enter resets anyway, done when the scene is left (a guard fight's listener, the wrap hook)
    this.dialogManager.clear(); this.npcActions.clear(); setVehicleWrapOffset(null);
  }

  onPause(): void {
    this.paused = true;
    this.encounterSystem.stop();
  }

  /** The current map's track (overworld when it names none); playMusic keeps a track that is already playing. */
  private playMapMusic(): void {   // pass CG-5: by place and vehicle (fieldMusic.ts); the next free frame re-checks
    this.music.reset();
    this.music.frame(this.game.currentMapId, this.game.fieldMode, this.currentMapData?.music);
  }

  onResume(): void {
    this.paused = false;
    // BA-13: the battle was pushed mid-flash; don't replay its last frames on the field
    this.battleFlash.finish();
    this.encounterSystem.start();
    // back from a battle (battle / victory music) or a menu: the map's own track again
    this.playMapMusic();
    this.refreshNpcPresence();
    this.refreshLeader();
    // Cleanup temp shop scenes on resume
    cleanupTempScenes(this.game.scenes, this.currentMapData);
  }

  setPlayerPosition(x: number, y: number): void {
    this.player?.setPosition(x, y);
  }

  getMapId(): string {
    return this.currentMapId;
  }

  /** The current map's display name (the field menu's location line). */
  getMapName(): string {
    return this.currentMapData?.name ?? '';
  }

  canSave(): boolean {
    return this.currentMapData?.canSave ?? true;
  }

  /** Tents and Cabins work only where the map allows camping (MS-8). */
  canCamp(): boolean {
    return this.currentMapData?.camp ?? false;
  }
}
