/**
 * Pass W contract types (docs/WORLD_PLAN.md 5.1 W1-0a, docs/QUEST_PLAN.md 4.1 Q1-0): the map, NPC, save and quest
 * fields the world build-out adds. `types/index.ts` re-exports this module and its interfaces extend the `*Fields`
 * interfaces below, so the new fields cost index.ts no lines. W1-0a only declares them; the owners in the comments
 * implement them (W1-A vehicles and save, W1-B NPC and field rules, W1-C1 / W1-C2 the compiler, W1-H the verifier).
 */
import type { VehicleType } from './index.js';
import type { MapDataSiteFields, MapNPCSiteFields } from './sites.js';
import type { SaveDataRemixFields } from './remix.js';
export type { RemixItemFields, RemixShopFields } from './remix.js';
export * from './sites.js';

/** A cell as [x, y]. */
export type CellXY = [number, number];

/** The four field movement modes (`MovementMode.id`). */
export const FIELD_MODES = ['walking', 'canoe', 'ship', 'airship'] as const;
export type FieldMode = (typeof FIELD_MODES)[number];

/** Every flag of the list must be set (an AND gate, GAP-3). */
export interface RequiredFlagsField {
  requiredFlags?: string[];
}

/** A terrain override while `flag` is set (GAP-2: the north bridge, the canal). Implemented by W1-B. */
export interface MapPatch {
  id: string;
  flag: string;
  /** The patched cells, each taking `terrain` (a TerrainType value). */
  cells: CellXY[];
  terrain: number;
  /** CS-L146: drawn in cell by cell from `from` (a cell), the farthest cell of its flow group at `ms` (renderer only,
   *  src/rendering/patchFlow.ts; the rules change at once). */
  flow?: { from: CellXY; ms: number };
}

/** An ocean cell where the ship may disembark onto the adjacent land cell, and stays parked (QUEST 3.3; W1-A). */
export interface Dock {
  id: string;
  x: number;
  y: number;
  /** The basin the dock lies in (the composer's basin seeds, `world.basins`: `aldi` or `ocean`). */
  basin: string;
  /** PT3 R4: the harbour's other berths (Water cells along its quay and pier); (x, y) is the canonical berth, where
   *  the ship is parked and every verifier reader looks. Only the disembark rule reads these (fieldRules.dockFor). */
  berths?: [number, number][];
}

/** Cells that hurt each living member by `damage` per walking step, never below 1 HP (W1-B). */
export interface Hazard {
  id: string;
  rects: [number, number, number, number][];
  damage: number;
  /** CS-3: the hazard hurts only while this flag is held (a site warden's open eyes, a derived flag). */
  requiredFlag?: string;
}

/** Where the field spell EXIT (`field_exit`) leads from this map (W1-B). */
export interface MapExit {
  map: string;
  entrance: string;
}

/** A vehicle's parked position (save v2, the retry snapshot, debug scenarios; W1-A). */
export interface VehicleState {
  type: VehicleType;
  map: string;
  x: number;
  y: number;
}

/** A vehicle parked at a named spot of its map (`MapData.spots`), resolved to a cell when that map loads (NW-1). */
export interface SpotVehicle {
  type: VehicleType;
  map: string;
  at: string;
}

/** A parked vehicle as the game holds it: a cell, or a spot not resolved yet. A save stores cells only. */
export type ParkedVehicle = VehicleState | SpotVehicle;

/** `MapData.world`: the composer's records of the world map (pass NW has no act-1 frame: NATURAL_WORLD 3.6.5). */
export interface MapWorld {
  /** The basin seeds (the composer's, from `layouts/world_api.py`, written since NW-1): the verifier's proof (h). */
  basins?: Record<string, CellXY>;
  /** The composer's wall and barrier cuts by name (the mutation rows GT-13 / GT-35). */
  cuts?: Record<string, CellXY[]>;
  /** PT3 R2: the bridge cells the composer's `fords` line exempts (pinned bridges, jetty, quay, harbour piers). */
  fordExempt?: CellXY[];
}

/** The kinds of a spot: a walkable cell, a Water cell (a parked ship), a cell the airship lands on. */
export const SPOT_KINDS = ['land', 'dock', 'landing'] as const;
export type SpotKind = (typeof SPOT_KINDS)[number];

/** A named overworld place that quest.yaml, the scenarios and the cutscenes name (`at:`, `spot:`; NW-1, D-NW10). */
export interface MapSpot {
  at: CellXY;
  kind: SpotKind;
}

/** The fields pass W adds to `MapData`. */
export interface MapDataQuestFields extends MapDataSiteFields {
  docks?: Dock[];
  patches?: MapPatch[];
  hazards?: Hazard[];
  exit?: MapExit;
  world?: MapWorld;
  /** NW-1 (docs/NATURAL_WORLD_PLAN.md 5.2): `<prefix>_s_<name>` -> its cell and kind. */
  spots?: Record<string, MapSpot>;
}

/** The fields pass W adds to `MapNPC` (trades GAP-3, tint, class upgrade GAP-8, takeGold GAP-15, clinic GAP-16). */
export interface MapNPCQuestFields extends MapNPCSiteFields {
  /** Item the trade needs (`npcOutcome`). */
  requiredItem?: string;
  /** The trade takes `requiredItem` when true. */
  takeItem?: boolean;
  /** A PixiJS tint for the field sprite, "#rrggbb". */
  tint?: string;
  /** The flag `action: classUpgrade` needs (replaces the fixed EARTH_CRYSTAL_LIT rule). */
  actionFlag?: string;
  /** The trade needs at least this much gold and takes it (GAP-15). */
  takeGold?: number;
  /** `action: clinic`: gold per level of each fallen member revived (GAP-16). */
  clinicPrice?: number;
}

/** The fields pass W adds to `EncounterZone`. */
export interface EncounterZoneQuestFields {
  /** The modes the zone's table applies to; missing means walking and canoe. */
  modes?: FieldMode[];
  /** The bestiary habitat label. */
  name?: string;
}

/** The fields pass W adds to `SaveData` (version 2; W1-A). */
export interface SaveDataQuestFields extends SaveDataRemixFields {
  vehicles?: VehicleState[];
  mode?: FieldMode;
}

/** The fields pass W adds to `BakedMapArt`: patch overlay images by patch id (`patch_<pid>.png`). */
export interface BakedMapArtQuestFields {
  patches?: Record<string, string>;
}

/** Flags, items and vehicles a stage needs or grants. */
export interface QuestNeeds {
  flags: string[];
  items: string[];
  vehicles: string[];
}

/** A gate that may be removed without a verifier failure, with the reason (QUEST 2.4, WORLD 6.3). */
export interface QuestNonLoadBearing {
  map: string;
  kind: string;
  /** The element's cell; on the world map it comes from `ref` (resolved when the verifier loads the maps, NW-1). */
  at: CellXY;
  /** The element by name (the world map, NW-1): a dock, gate, NPC or patch id of `map`, else a spot. */
  ref?: string;
  reason: string;
  /** Matches only the element with this exact label (required for `kind: quest`, whose cell is always [0, 0]). */
  element?: string;
  /** Excuses the element only in a `--stage <stage>` run (a stage-scope blind spot the full run catches). */
  stage?: string;
}

/**
 * Where a stage's proofs start in assume mode (QUEST 5.1). On the world map the place is a spot (`at`) and so is
 * each vehicle's (NW-1, D-NW10: x / y are refused there); `resolveQuestPlaces` fills in their cells from the map's
 * `spots` when the verifier loads the maps, so the proofs only ever read cells.
 */
export interface QuestEntry {
  map: string;
  at?: string;
  x: number;
  y: number;
  mode?: FieldMode;
  vehicles?: Array<VehicleState & { at?: string }>;
}

export type QuestStatus = 'pending' | 'built';

/** One stage of `assets/data/quest.yaml` (QUEST 2.4 with WORLD 3.4's `optional` and `milestones`). */
export interface QuestStage {
  id: string;
  title: string;
  tranche: string;
  after: string[];
  requires: QuestNeeds;
  grants: QuestNeeds;
  boss: string[];
  band: [number, number] | null;
  kit: string | null;
  maps: string[];
  zones: string[];
  grind: number;
  walk: string[];
  entry?: QuestEntry;
  basins: Record<string, CellXY>;
  nonLoadBearing: QuestNonLoadBearing[];
  status: QuestStatus;
  /** Not in the goal's `after` closure (S19, S31). */
  optional?: boolean;
  /** An ordered list of the stage's own flags (D-W12). */
  milestones?: string[];
}

/** One shop town of `quest.yaml` `towns:` (WORLD 3.4, 3.5). */
export interface QuestTown {
  id: string;
  owner: string;
  maps: string[];
  opensAfter: string[];
  bandStage: string;
  kit: string;
  status: QuestStatus;
}

/** The whole of `assets/data/quest.yaml`. */
export interface QuestData {
  goal: string;
  stages: QuestStage[];
  towns: QuestTown[];
  /** Map globs explored by their clear tour, not every cell (pass S1, D-S5, variant M; questExploreTour.ts). */
  exploreTour?: string[];
}
