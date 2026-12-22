/** What the stage plays for a resolved Remix action, and its hits (the stage's time grows with them); a leaf, so the
 *  ability functions and the action resolver share it without importing each other. */
import type { StageKind } from '../../types/remix.js';
import type { NextFill } from './AtbClock.js';

export interface Played { kind: StageKind; hits: number; next?: NextFill }
export const one = (kind: StageKind): Played => ({ kind, hits: 1 });
