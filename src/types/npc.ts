/** Map NPCs and their dialog (split out of types/index.ts by pass TD, docs/TECH_DEBT_PLAN.md W4; index.ts re-exports it). */
import type { ClassicNpcFields } from './classic.js';
import type { MapNPCQuestFields, RequiredFlagsField } from './quest.js';

/** Flag-conditional dialog entry: shows text when condition flag is set (or as default if no condition) */
export interface ConditionalDialog {
  condition?: string;  // GameFlag name, or `item:<id>` (an item held; W1-B) — if set, show this dialog
  text: string[];
}

export interface MapNPC extends MapNPCQuestFields, ClassicNpcFields {
  id: string;
  x: number;
  y: number;
  sprite: string;
  dialog: string[] | ConditionalDialog[];
  shopId?: string;
  action?: string;
  chestItem?: string;
  chestFlag?: string;
  wander?: boolean;
  /** Present only while this story flag is set (e.g. the princess after PRINCESS_RESCUED). */
  showIf?: string;
  /** Removed once this story flag is set (e.g. the captive princess in the temple). */
  hideIf?: string;
  /** Given once, after the NPC's dialog, the first time the player talks to them. */
  giftItem?: string;
  giftFlag?: string;
  /** Cutscene played once after talking (when `requiredFlag` is set and `onceFlag` is not; the script sets `onceFlag`). */
  cutscene?: NPCCutscene;
}

export interface NPCCutscene extends RequiredFlagsField {
  id: string; // in assets/data/cutscenes.yaml
  requiredFlag?: string;
  onceFlag: string;
  fight?: string; // CS-L340: the `scriptedEncounters[].npc` whose fight starts as the cutscene ends (the false king)
}

/** Whether a map NPC is present for the current story flags. */
export function npcPresent(npc: Pick<MapNPC, 'showIf' | 'hideIf'>, hasFlag: (flag: string) => boolean): boolean {
  if (npc.showIf && !hasFlag(npc.showIf)) return false;
  if (npc.hideIf && hasFlag(npc.hideIf)) return false;
  return true;
}

/**
 * Resolve NPC dialog based on current game flags.
 * Supports both simple string[] (backward compatible) and ConditionalDialog[].
 * For conditional: returns first entry whose condition flag is set, or first entry with no condition as default.
 */
export function resolveNPCDialog(
  dialog: string[] | ConditionalDialog[],
  hasFlag: (flag: string) => boolean
): string[] {
  if (dialog.length === 0) return [];
  // Simple string[] — backward compatible
  if (typeof dialog[0] === 'string') return dialog as string[];
  // ConditionalDialog[] — find first matching condition, or default (no condition)
  const entries = dialog as ConditionalDialog[];
  let defaultEntry: ConditionalDialog | undefined;
  for (const entry of entries) {
    if (entry.condition && hasFlag(entry.condition)) return entry.text;
    if (!entry.condition && !defaultEntry) defaultEntry = entry;
  }
  return defaultEntry?.text ?? [];
}
