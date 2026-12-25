/** Map records: transitions, encounters, terrain, vehicles, gates (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { EncounterOdds } from '../systems/encounterChance.js';
import type { AmbientEffect } from './ambient.js';
import type { BakedDepthArt } from './depth.js';
import type { ConditionalDialog, MapNPC } from './npc.js';
import type { BakedMapArtQuestFields, EncounterZoneQuestFields, MapDataQuestFields, MapInspectSiteFields,
  RequiredFlagsField } from './quest.js';
import type { BakedRoomArt, MapDataRoomFields } from './rooms.js';

/** A transition's screen effects, in the order the validator's message lists them (CS-L184: whiteout; CS-L205: warp). */
export const TRANSITION_EFFECTS = ['door', 'fade', 'whiteout', 'warp'] as const;
export type TransitionEffect = (typeof TRANSITION_EFFECTS)[number];

/** A transition lands either on fixed coordinates or on a named entrance of the target map (`MapData.entrances`). */
export type MapTransition = {
  x: number;
  y: number;
  targetMap: string;
  requiredFlag?: string;  // story flag required to use this transition
  requiredFlags?: string[];  // every one of these flags is required too
  /** Screen effect when taking this transition: a door opening, the plain fade, or (CS-L184) a whiteout of blown snow. */
  effect?: TransitionEffect;
} & ({ targetX: number; targetY: number; targetEntrance?: undefined }
  | { targetEntrance: string; targetX?: undefined; targetY?: undefined });

/** `count` enemies of one id in a formation, rolled in [min, max] (max defaults to min). */
export interface EncounterGroup {
  id: string;
  min: number;
  max?: number;
}

/** A weighted formation: a fixed `enemies` list (legacy) or rolled `groups`; at most 9 enemies in total. */
export type EncounterEntry = { weight: number } & (
  | { enemies: string[]; groups?: undefined }
  | { groups: EncounterGroup[]; enemies?: undefined });

export interface EncounterRate {
  min: number;
  max: number;
}

/** A region of a map with its own table (and optionally rate); rects are inclusive [x0, y0, x1, y1]. */
export interface EncounterZone extends EncounterZoneQuestFields, EncounterOdds {   // odds: pass S1's encounterChance
  id: string;
  rects: [number, number, number, number][];
  encounters: EncounterEntry[];
}

/** A one-time scripted encounter placed at a specific map tile */
export interface ScriptedEncounter extends RequiredFlagsField {
  x: number;
  y: number;
  enemyIds: string[];
  flag: string;           // story flag set after victory
  requiredFlag?: string;  // optional prerequisite flag
  isBoss: boolean;
  message?: string;       // pre-battle dialog
  /** A track (audio-manifest.json) played under the pre-fight lines: the `npc`'s dialog that leads to the fight and `message` (MUSIC_PLAN 14). */
  preBattleMusic?: string;
  postVictoryCutscene?: string;  // cutscene ID to play after victory
  /** Talking to this NPC (an `npcs[].id` of the same map) starts the encounter (B1). */
  npc?: string;
}

export interface MapData extends MapDataQuestFields, EncounterOdds, MapDataRoomFields {
  id: string;
  /** Display name for the field HUD (no label when missing). */
  name?: string;
  width: number;
  height: number;
  layers: number[][];
  tilesets: string[];
  collision: number[];
  npcs: MapNPC[];
  transitions: MapTransition[];
  encounters?: EncounterEntry[];
  /** Regional tables: the first zone containing the player's cell overrides `encounters` (and `encounterRate`). */
  encounterZones?: EncounterZone[];
  music?: string;
  canSave?: boolean;
  /** Tents and Cabins work here (the original: the world map only). Default false. */
  camp?: boolean;
  scriptedEncounters?: ScriptedEncounter[];
  vehicles?: VehicleSpawn[];
  keyItemGates?: KeyItemGate[];
  /** Battle stage background ids (assets/backgrounds/<id>.webp); `terrain` keys are lowercase TerrainType names;
   *  `zones` keys are `encounterZones` ids, each with its own default and terrain table. */
  battleBackgrounds?: {
    default?: string;
    terrain?: Record<string, string>;
    zones?: Record<string, { default?: string; terrain?: Record<string, string> }>;
  };
  /** Named arrival cells, e.g. `south_gate: [23, 34]` (targets of `targetEntrance`). */
  entrances?: Record<string, [number, number]>;
  /** Extra tiles wandering NPCs never step onto (single-file routes they would plug), as [x, y]. */
  noWander?: [number, number][];
  /** Cells that show text when the player faces one and presses confirm (a tomb, a sign). */
  inspect?: MapInspectCell[];
  /** Looping field effects (the volcano's smoke; types/ambient.ts). */
  ambient?: AmbientEffect[];
  /** Baked 2x art from assets-src/tools/build_map.py; when set, `layers` is empty. */
  art?: BakedMapArt;
  /** The map is a torus (pass WR: the world map; streamed baked maps only, src/systems/worldWrap.ts). */
  wrap?: boolean;
}

/** An inspectable map cell; `text` resolves like NPC dialog (plain lines, or conditional entries). */
export interface MapInspectCell extends MapInspectSiteFields {
  x: number;
  y: number;
  text: string[] | ConditionalDialog[];
}

/** Baked map chunks: `chunk` x `chunk` tiles of `tile` native px each, row-major; `above` is null where empty. */
export interface BakedMapArt extends BakedMapArtQuestFields, BakedRoomArt, BakedDepthArt {
  tile: number;
  chunk: number;
  below: string[];
  above: (string | null)[];
}


/** Terrain types for the collision/movement system */
export enum TerrainType {
  Grass = 0,
  Wall = 1,
  Water = 2,
  Mountain = 3,
  Forest = 4,
  Desert = 5,
  Swamp = 6,
  River = 7,
  Road = 8,
  Bridge = 9,
  Lake = 11, // 10 stays the compiler's counter value
  Taiga = 12, // NW2 (D-NW2-4; tundra before): walkable at forest's speed, no landing
  Snow = 13, // walkable, no landing
}

export const VEHICLE_TYPES = ['canoe', 'ship', 'airship'] as const;
export type VehicleType = (typeof VEHICLE_TYPES)[number];

/** Vehicle spawn point on a map */
export interface VehicleSpawn extends RequiredFlagsField {
  type: VehicleType;
  x: number;
  y: number;
  requiredFlag?: string;
}

/** Key item gate that blocks passage until the player has a required item */
export interface KeyItemGate extends RequiredFlagsField {
  id?: string; // NW-1: a name quest.yaml's nonLoadBearing `ref` can use (the bridge gates)
  x: number;
  y: number;
  /** Item that opens the gate; omit when the gate opens on a story flag (`requiredFlag`). */
  requiredItem?: string;
  /** Story flag that opens the gate (e.g. BRIDGE_BUILT). */
  requiredFlag?: string;
  flag?: string;
  /** Shown while blocked: plain text, or conditional entries resolved on the story flags (T1). */
  message: string | ConditionalDialog[];
  permanent: boolean;
}
