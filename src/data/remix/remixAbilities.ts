/**
 * The Remix ability records (docs/REMIX_ABILITIES_PLAN.md 6.1): `assets/data/remix/abilities.yaml`, validated. A bad
 * file throws; `RemixWorld.install` logs it and the battle runs with no abilities.
 */
import type { AbilityEffect, AbilityTarget, RemixAbility } from '../../types/remix.js';

export const ABILITY_EFFECTS: readonly AbilityEffect[] = ['break', 'shout', 'cover', 'sentinel', 'rage', 'focus', 'burst', 'steal', 'assassinate', 'aim', 'barrage', 'steady', 'rounds'];
const TARGETS: readonly AbilityTarget[] = ['enemy', 'enemies', 'self', 'ally', 'allies'];
/** The numbers an effect reads, each positive when present. */
const NUMBERS = ['recovery', 'power', 'armour', 'stacks', 'hit', 'turns', 'fear', 'taken', 'threshold', 'chance', 'attack', 'start', 'bonus', 'most', 'strikes', 'cost'] as const;
export const ABILITY_NAME_MAX = 8;
/** The most abilities one class has (the menu's list). */
export const ABILITIES_PER_CLASS = 3;

export function validateAbilities(raw: unknown): RemixAbility[] {
  if (!Array.isArray(raw)) throw new Error('abilities.yaml: a list of records is expected');
  const ids = new Set<string>(), perClass = new Map<string, number>();
  return raw.map((r, i) => {
    const rec = r as Record<string, unknown>, where = `abilities.yaml record ${i} (${String(rec?.id)})`;
    const fail = (why: string): never => { throw new Error(`${where}: ${why}`); };
    if (typeof rec?.id !== 'string' || !rec.id) fail('no id');
    if (ids.has(rec.id as string)) fail('the id is used twice');
    ids.add(rec.id as string);
    if (typeof rec.name !== 'string' || !rec.name || rec.name.length > ABILITY_NAME_MAX) fail(`name: 1 to ${ABILITY_NAME_MAX} characters`);
    if (!Array.isArray(rec.classes) || rec.classes.length === 0 || rec.classes.some((c) => typeof c !== 'string')) fail('classes: a list of class ids');
    if (!ABILITY_EFFECTS.includes(rec.effect as AbilityEffect)) fail(`unknown effect ${String(rec.effect)}`);
    if (!TARGETS.includes(rec.target as AbilityTarget)) fail(`unknown target ${String(rec.target)}`);
    if (typeof rec.cooldown !== 'number' || rec.cooldown < 0 || !Number.isInteger(rec.cooldown)) fail('cooldown: a whole number of own turns, 0 or more');
    for (const k of NUMBERS) if (rec[k] !== undefined && (typeof rec[k] !== 'number' || (rec[k] as number) <= 0)) fail(`${k}: a positive number`);
    if (rec.passive !== undefined && typeof rec.passive !== 'boolean') fail('passive: true or false');
    if (rec.choices !== undefined && !(Array.isArray(rec.choices) && rec.choices.length > 0 && rec.choices.every((f) => typeof f === 'string'))) fail('choices: a list of ids');
    if (rec.families !== undefined && !(Array.isArray(rec.families) && rec.families.every((f) => typeof f === 'string'))) fail('families: a list of weapon family ids');
    for (const c of rec.classes as string[]) {
      perClass.set(c, (perClass.get(c) ?? 0) + 1);
      if ((perClass.get(c) ?? 0) > ABILITIES_PER_CLASS) fail(`${c} has more than ${ABILITIES_PER_CLASS} abilities`);
    }
    return rec as unknown as RemixAbility;
  });
}
