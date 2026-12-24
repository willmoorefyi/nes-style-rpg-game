/**
 * Pass RA E7 (docs/REMIX_ATTACK_PLAN.md 5.2): the off-hand weapon of a `dual` class. In Remix it is what the member
 * wears in its off-hand slot (task T2: the shield slot of a two-weapon class, access.yaml `offhand`; read by
 * partySpriteView.ts `offhandOf`). A debug scenario's party member may still name an `offhand` item (previews, and
 * Classic, which has no such slot): the scenario loader sets it here and it wins over the worn one. With neither the
 * off hand shows the hero's own drawn fist and no overlay.
 * Beside it, the weapon a scenario's member SHOWS in battle in place of its equipped one (`showWeapon`): the way a
 * normal debug battle draws a preview-weapons.yaml item, which no inventory can hold. Only the view reads it (the
 * overlay and the move its family resolves to); the battle maths stays on the equipped weapon.
 */
import type { ItemData } from '../../../types/index.js';

let items: readonly (ItemData | null)[] = [];

/** The scenario's off-hand items by party index (null: an empty hand); an empty list clears them. */
export function setDebugOffhands(list: readonly (ItemData | null)[]): void { items = list; }

export function debugOffhand(i: number): ItemData | null { return items[i] ?? null; }

let shown: readonly (ItemData | null)[] = [];

/** The scenario's shown weapons by party index (null: the member's own); an empty list clears them. */
export function setDebugShownWeapons(list: readonly (ItemData | null)[]): void { shown = list; }

export function debugShownWeapon(i: number): ItemData | null { return shown[i] ?? null; }
