/**
 * Renamed flags (CS-L373, docs/CLASSIC_SITES_PLAN.md): flag ids that a save may hold under an older name, with the
 * name they carry now. Pure; `SaveManager.load` applies it to the saved flags, so a save made after the Waterfall
 * guardian fight under its first, local name does not face the fight again. No SAVE_VERSION bump: the rule is keyed
 * on the old ids, which no new save can hold.
 */

/** Old id -> new id. The Waterfall guardian's local flag became S21's grant. */
export const RENAMED_FLAGS: Readonly<Record<string, string>> = {
  WAT_O_FALLS_GUARD: 'WATERFALL_GUARD_DEFEATED',
};

type FlagValue = boolean | number | string;

/** The saved flags with every old id under its new name (a flag already set under the new name keeps its value). */
export function renameFlags(flags: Record<string, FlagValue>): Record<string, FlagValue> {
  let out: Record<string, FlagValue> | null = null;
  for (const [from, to] of Object.entries(RENAMED_FLAGS)) {
    if (!Object.prototype.hasOwnProperty.call(flags, from)) continue;
    out ??= { ...flags };
    if (!Object.prototype.hasOwnProperty.call(out, to)) out[to] = out[from];
    delete out[from];
  }
  return out ?? flags;
}
