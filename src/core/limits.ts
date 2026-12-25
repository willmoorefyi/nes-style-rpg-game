/**
 * Limits that both a rule and its data validator read (pass TD, docs/TECH_DEBT_PLAN.md W3): a leaf of constants, so
 * that the validators of core/ need not import the systems that apply them. The systems re-export them.
 */

/** Most enemies in one battle (the original). Rolled formations are cut from the end to this size. */
export const MAX_FORMATION = 9;

/** The most cells one crack of a site may span. */
export const MAX_CRACK_CELLS = 6;
/** CS-L180: the longest drift a gust may carry the party (a step's worth of wind, never a shove). */
export const MAX_GUST_CELLS = 2;
