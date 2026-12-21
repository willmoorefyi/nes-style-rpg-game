/**
 * Pass RP (docs/REMIX_PLACEMENT_PLAN.md): the game mode and the Remix world overlays (assets/data/remix/). The fields
 * the shared records gain live here, so `src/types/index.ts` (at its ceiling) only names these interfaces.
 */
export type GameMode = 'classic' | 'remix';
export const GAME_MODES: readonly GameMode[] = ['classic', 'remix'];

export function isGameMode(v: unknown): v is GameMode {
  return v === 'classic' || v === 'remix';
}

/** The save's game mode (absent: classic). Named `gameMode`: `SaveData.mode` is the party's field mode. */
export interface SaveDataRemixFields {
  gameMode?: GameMode;
}

/** The fields of a Remix item record (remix/items.yaml). */
export interface RemixItemFields {
  /** D-RP12: `usableBy` names the classes themselves (their own ids), not FF1's twelve through the copy rule. */
  ownClass?: true;
  /** Gear stage G1..G8 (docs/REMIX_GEAR_PLAN.md 4). */
  stage?: number;
  /** The armour line (docs/REMIX_GEAR_PLAN.md 6.2). */
  line?: string;
  /** Plain words until the Remix engine gives the trait fields (D-RP9: not wired). */
  trait?: string;
}

/** A Remix shop record's extra field: what the keeper says (the shops Classic leaves closed open in Remix). */
export interface RemixShopFields {
  greeting?: string[];
}

/** remix/access.yaml: who may equip the Remix gear. */
export interface RemixAccessRow {
  lines?: string[];
  promoted?: string[];
  all?: boolean;
  hit?: number;
  crit?: number;
}
export interface RemixAccess {
  /** line -> [base class id, promoted class id] */
  lines: Record<string, [string, string]>;
  families: Record<string, RemixAccessRow>;
  armour: Record<string, RemixAccessRow>;
}

/** remix/drops.yaml: a won battle rolls 1 in `chance` for each listed monster kind of the formation. */
export interface RemixDrops {
  chance: number;
  drops: Record<string, string>;
}

/** remix/treasure.yaml: chest flag -> what the chest holds in Remix. */
export type RemixTreasure = Record<string, { item: string }>;
