/**
 * Pass RA E7 (docs/REMIX_ATTACK_PLAN.md 5.2): the off-hand weapon of a `dual` class. There is no off-hand equipment
 * slot yet (E10, a Remix phase): a debug scenario's party member may name an `offhand` item, which the scenario
 * loader sets here for the battle view to read (partySpriteView.ts). With none set the off hand shows the hero's own
 * drawn fist and no overlay.
 */
import type { ItemData } from '../../../types/index.js';

let items: readonly (ItemData | null)[] = [];

/** The scenario's off-hand items by party index (null: an empty hand); an empty list clears them. */
export function setDebugOffhands(list: readonly (ItemData | null)[]): void { items = list; }

export function debugOffhand(i: number): ItemData | null { return items[i] ?? null; }
