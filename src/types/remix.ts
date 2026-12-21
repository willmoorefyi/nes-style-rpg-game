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
  /** Pass RP2: one of a kind (one chest, never sold or dropped); it cannot be sold. */
  unique?: boolean;
  /** Pass RP2: the pickup line's article when not "a" / "an": `the`, or none (`''`: "You found Iron Knuckles!"). */
  article?: 'the' | '';
  /** Pass RP2: not placed anywhere until its trait is wired (an off-hand piece with no stat). */
  pending?: string;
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
  /** With `all`: the lines left out (D-RG19: the barbarian's hands take rings only). */
  except?: string[];
}
export interface RemixAccess {
  /** line -> [base class id, promoted class id] */
  lines: Record<string, [string, string]>;
  families: Record<string, RemixAccessRow>;
  armour: Record<string, RemixAccessRow>;
  /** Pass RP2: a classic armour piece's line (RG 6.3a); `only`: exactly these classes; `also`: extra lines. */
  classic: Record<string, { line: string; only?: string[]; also?: string[] }>;
  /** The lines that keep the monk's unarmed rule in Remix. */
  unarmed: string[];
  /** RG's Remix retunes of classic pieces. */
  retune?: Record<string, RemixRetune>;
}

/** A classic piece's Remix numbers; `description` replaces the help line where numbers alone do not do. */
export interface RemixRetune { attack?: number; defense?: number; hit?: number; crit?: number; description?: string }

/** remix/drops.yaml: a won battle rolls 1 in `chance` for each listed monster kind of the formation. */
export interface RemixDrops {
  chance: number;
  drops: Record<string, string>;
}

/** remix/treasure.yaml: chest flag -> what the chest holds in Remix. */
export type RemixTreasure = Record<string, { item: string }>;
/** remix/treasure.yaml as a file: the chests, and the ids of the one-of-a-kind items. */
export interface RemixTreasureFile {
  chests: RemixTreasure;
  unique?: string[];
}
