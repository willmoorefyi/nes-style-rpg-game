import type { Game } from '../core/Game.js';
import type { GameMode } from '../types/remix.js';
import type { Formation } from '../battle/remix/remixRows.js';
import { BattleTrigger, type BattleEndData } from './BattleTrigger.js';
import type { EnemyAiPatterns } from '../scenes/battle/BattleSceneTypes.js';
import type { StatusEffect } from '../battle/StatusEffects.js';
import { applyDebugParty, isStatus, type DebugMember } from './debugParty.js';
import type { FieldMode, ItemData, MapData, ParkedVehicle, VehicleState } from '../types/index.js';
import type { Direction } from '../rendering/SpriteAnimation.js';
import { fieldMapLoader } from './fieldTravel.js';
import { parseBoosts, type Boosts } from '../core/Boosts.js';
import { heroMotionPreview, setHeroAnim, type HeroAnimMode } from '../scenes/battle/weapon/heroMotionPreview.js';
import { PreviewWeapons } from '../data/PreviewWeapons.js';
import { RemixGear } from '../data/RemixGear.js';
import { weaponArt } from '../rendering/WeaponArt.js';
import { ItemRegistry } from '../data/ItemRegistry.js';
import { setDebugOffhands, setDebugShownWeapons } from '../scenes/battle/weapon/offhand.js';

export interface DebugScenario {
  id: string;
  name: string;
  party: DebugMember[];
  /** Story flags set on the fresh game before the party is built, e.g. `[GARLAND_DEFEATED]`. */
  flags?: string[];
  items: Record<string, number>;
  gold: number;
  enemies: string[];
  background?: string;
  /** Optional action patterns per enemy id, e.g. `{ lich: [{ type: magic, spellId: ice, weight: 1 }] }`. */
  enemyAi?: EnemyAiPatterns;
  /** Optional starting statuses per enemy index, e.g. `{ 0: [sleep], 1: [poison] }` (unknown ones are logged). */
  enemyStatus?: Record<number, string[]>;
  /** Optional start HP per enemy index as a fraction of its pool in (0, 1], e.g. `{ 0: 0.405 }` (CHAOS_FIX_PLAN C6-12b). */
  enemyHp?: Record<number, number>;
  /** 'battle' (default) starts a battle; 'field' drops the party onto `map` at `entrance`, at the spot `spot`
   *  (NW-1: `MapData.spots`) or at the `spawn` cell. */
  mode?: 'battle' | 'field';
  map?: string;
  spawn?: [number, number];
  entrance?: string;
  spot?: string;
  /** The hero's facing at a field start (PT3-B3: the prince previews start facing his bed); default down. */
  facing?: Direction;
  /** Parked vehicles and the party's field mode at the start (QUEST 4.1; W1-A); on the world map a vehicle names
   *  a spot (`at`, NW-1), resolved to its cell when the scenario starts. */
  vehicles?: ParkedVehicle[];
  fieldMode?: FieldMode;
  /** Boosts for a battle scenario (src/core/Boosts.ts), e.g. `{ alwaysEscape: true }` (run_away); the rest default. */
  boosts?: Partial<Boosts>;
  /** Pass HW P1: every redrawn hero loops its motions (`profiles`) or every weapon it can equip (`weapons`).
   *  Pass RA E9: `moves` loops every hero's attack moves with the preview weapons of its class families too. */
  heroAnim?: HeroAnimMode;
  /** Pass RP: the scenario runs in this game mode (default: `?gamemode=`, else classic). */
  gameMode?: GameMode;
  /** Ruling R5: a Remix battle scenario opens in this formation (`back`, `surrounded`, `flank`); an unknown one is logged. */
  formation?: Formation;
}

const FORMATIONS: readonly Formation[] = ['back', 'surrounded', 'flank'];
/** The scenario's formation when it names a known one (an unknown one logs `console.error` and is dropped). */
export function formationOf(scenario: Pick<DebugScenario, 'id' | 'formation'>): Formation | undefined {
  if (scenario.formation === undefined || FORMATIONS.includes(scenario.formation)) return scenario.formation;
  console.error(`debug scenario ${scenario.id}: unknown formation ${String(scenario.formation)}`);
  return undefined;
}

/** Choose a scenario by `?scenario=<id>` (dev URLs); falls back to the first scenario. */
export function pickScenario<T extends { id: string }>(scenarios: T[], search: string): T | undefined {
  const wanted = new URLSearchParams(search).get('scenario');
  return (wanted && scenarios.find((s) => s.id === wanted)) || scenarios[0];
}

/** The scenario's `enemyStatus` with only known statuses (an unknown one logs `console.error` and is dropped). */
export function enemyStatusOf(scenario: Pick<DebugScenario, 'id' | 'enemyStatus'>): Record<number, StatusEffect[]> | undefined {
  if (!scenario.enemyStatus) return undefined;
  const out: Record<number, StatusEffect[]> = {};
  for (const [index, statuses] of Object.entries(scenario.enemyStatus)) {
    const known: StatusEffect[] = [];
    for (const s of statuses ?? []) {
      if (isStatus(s)) known.push(s);
      else console.error(`Debug scenario ${scenario.id}: unknown status '${s}' for enemy ${index}`);
    }
    out[Number(index)] = known;
  }
  return out;
}

/** The scenario's `enemyHp` with only valid entries: an index outside `enemies` or a fraction outside (0, 1] logs
 *  `console.error` and is dropped; undefined when none is left. */
export function enemyHpOf(scenario: Pick<DebugScenario, 'id' | 'enemies' | 'enemyHp'>): Record<number, number> | undefined {
  const out: Record<number, number> = {};
  for (const [index, f] of Object.entries(scenario.enemyHp ?? {})) {
    const i = Number(index);
    if (!Number.isInteger(i) || i < 0 || i >= scenario.enemies.length) {
      console.error(`Debug scenario ${scenario.id}: enemyHp for enemy ${index}, but there are ${scenario.enemies.length}`);
    } else if (typeof f !== 'number' || !(f > 0 && f <= 1)) {
      console.error(`Debug scenario ${scenario.id}: enemyHp ${String(f)} for enemy ${index} is not a fraction in (0, 1]`);
    } else out[i] = f;
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

export class DebugScenarioLoader {
  private game: Game;

  constructor(game: Game) {
    this.game = game;
  }

  async loadScenarios(): Promise<DebugScenario[]> {
    return this.game.assets.loadYaml<DebugScenario[]>('assets/data/debug-scenarios.yaml');
  }

  /** Start the scenario in its mode. */
  async run(scenario: DebugScenario): Promise<void> {
    if (scenario.mode === 'field') return this.applyAndExplore(scenario);
    return this.applyAndBattle(scenario);
  }

  async applyAndExplore(scenario: DebugScenario): Promise<void> {
    if (!scenario.map || (!scenario.spawn && !scenario.entrance && !scenario.spot)) {
      throw new Error(`field scenario ${scenario.id} needs map and spawn, spot or entrance`);
    }
    const spots = await this.resolveSpots(scenario);    // NW-1: before the game changes, so a bad spot leaves it be
    this.applyParty(scenario);
    this.game.currentMapId = scenario.map;
    this.game.pendingEntrance = scenario.entrance ?? null;
    this.game.pendingFacing = scenario.facing ?? null;
    this.game.vehicles = spots.vehicles; // W1-A: parked vehicles (cells only), the field mode
    this.game.fieldMode = scenario.fieldMode ?? 'walking';
    if (spots.spawn) this.game.playerPosition = { x: spots.spawn[0], y: spots.spawn[1] };
    else if (scenario.spawn) this.game.playerPosition = { x: scenario.spawn[0], y: scenario.spawn[1] };
    this.game.scenes.switchTo('exploration');
  }

  /** NW-1 (docs/NATURAL_WORLD_PLAN.md 5.2): the `spot` spawn and every vehicle's `at` as cells, read from the maps
   *  they name (each loaded once); an unknown spot throws. */
  private async resolveSpots(scenario: DebugScenario): Promise<{ spawn?: [number, number]; vehicles: VehicleState[] }> {
    const load = fieldMapLoader(this.game.data);
    const maps = new Map<string, Promise<MapData>>();
    const cell = async (map: string, name: string): Promise<[number, number]> => {
      if (!maps.has(map)) maps.set(map, load(map));
      const s = (await maps.get(map)!).spots?.[name];
      if (!s) throw new Error(`Debug scenario ${scenario.id}: map ${map} has no spot ${name}`);
      return [s.at[0], s.at[1]];
    };
    const vehicles: VehicleState[] = [];
    for (const v of scenario.vehicles ?? []) {
      const [x, y] = 'at' in v ? await cell(v.map, v.at) : [v.x, v.y];
      vehicles.push({ type: v.type, map: v.map, x, y });
    }
    return { spawn: scenario.spot ? await cell(scenario.map ?? '', scenario.spot) : undefined, vehicles };
  }

  /** Pass RA E9: `heroAnim: moves` needs the preview weapons and the motion data (a party of old sheets has no
   *  weapon view to load it). A failure is logged: the loop then shows the class's own weapons, or nothing. */
  private async loadMovePreview(): Promise<void> {
    try {
      await Promise.all([PreviewWeapons.load(this.game.data), weaponArt.load()]);
    } catch (err) {
      console.error('Debug scenario: the move preview data failed to load', err);
    }
  }

  async applyAndBattle(scenario: DebugScenario): Promise<void> {
    this.applyParty(scenario);
    if (scenario.boosts) this.game.boosts = parseBoosts(scenario.boosts);
    setHeroAnim(scenario.heroAnim ?? null);
    heroMotionPreview.reset();
    if (scenario.heroAnim === 'moves' || scenario.party.some((m) => m.offhand || m.showWeapon)) await this.loadMovePreview();
    // pass RA E7: the off-hand items and the shown weapons of the scenario's party (an unknown id is logged and the
    // hand stays empty / the hero shows its own weapon)
    const named = (id: string | undefined, field: string): ItemData | null => {
      const item = id ? ItemRegistry.getItem(id) ?? PreviewWeapons.all().find((w) => w.id === id) ?? RemixGear.get(id) ?? null : null;
      if (id && !item) console.error(`Debug scenario ${scenario.id}: unknown ${field} item '${id}'`);
      return item;
    };
    // a Remix off-hand piece with a family (an instrument, a tome, a fan, a tool) is shown as the weapon
    const held = (i: ItemData | null): ItemData | null => (i && i.type !== 'weapon' && i.family ? { ...i, type: 'weapon' } : i);
    setDebugOffhands(scenario.party.map((m) => held(named(m.offhand, 'offhand'))));
    setDebugShownWeapons(scenario.party.map((m) => held(named(m.showWeapon, 'showWeapon'))));
    const trigger = new BattleTrigger(this.game);
    // no field scene listens over the title: end this battle here, once (victory / escape: pop back to the title;
    // defeat: Game Over, which offers Load and Title only as there is no map to retry on) (S6)
    const events = this.game.events;
    const onEnd = (data: BattleEndData): void => {
      events.off('battleEnd', onEnd);
      setHeroAnim(null);
      setDebugOffhands([]);
      setDebugShownWeapons([]);
      trigger.onBattleEnd(data);
    };
    events.on('battleEnd', onEnd);
    try {
      const enemyHp = enemyHpOf(scenario);
      await trigger.triggerBattle(scenario.enemies, undefined, scenario.background, scenario.enemyAi,
        enemyStatusOf(scenario), { ...(enemyHp ? { enemyHp } : {}), ...(formationOf(scenario) ? { formation: formationOf(scenario) } : {}) });
    } catch (e) {
      events.off('battleEnd', onEnd);
      throw e;
    }
  }

  private applyParty(scenario: DebugScenario): void {
    this.game.nextGameMode = scenario.gameMode ?? null;   // pass RP: taken by applyDebugParty's resetState (RP2: never a stale one)
    applyDebugParty(this.game, scenario);
  }
}
