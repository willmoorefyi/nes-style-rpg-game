/**
 * Pass HW (docs/HERO_WEAPON_PLAN.md 2.9 "Flags"): the weapon overlay switch. P1-P2: off by default, on with
 * `?weapons=1`; `&weapon=<id>` forces one weapon on every hero. Tests set it with `setWeaponOverlay`.
 */
let forced: boolean | null = null;

const search = (): string => (typeof location === 'undefined' ? '' : location.search);

/** Whether redrawn `<class>@hw` sheets and the weapon overlay are used. */
export function weaponOverlayOn(s: string = search()): boolean {
  if (forced !== null) return forced;
  return new URLSearchParams(s).get('weapons') === '1';
}

/** `&weapon=<item id>`: the weapon every hero shows (null: each hero's own). */
export function forcedWeapon(s: string = search()): string | null {
  return new URLSearchParams(s).get('weapon');
}

/** Tests and previews: force the switch (null: read the URL again). */
export function setWeaponOverlay(on: boolean | null): void {
  forced = on;
}
