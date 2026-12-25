/**
 * The brewer's record (the user's ruling of 2026-12-24): `assets/data/remix/brew.yaml`, validated. A bad file throws;
 * `RemixWorld.install` logs it and nobody brews.
 */
import type { RemixBrew } from '../../types/remix.js';

const whole = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v) && v > 0;
const text = (v: unknown): v is string => typeof v === 'string' && v.length > 0;

export function validateBrew(raw: unknown): RemixBrew {
  const rec = raw as Record<string, unknown> | null;
  const fail = (why: string): never => { throw new Error(`brew.yaml: ${why}`); };
  if (!rec || typeof rec !== 'object' || Array.isArray(rec)) return fail('one record is expected');
  for (const k of ['map', 'npc', 'keeper', 'gives'] as const) if (!text(rec[k])) fail(`${k}: an id is expected`);
  if (rec.requires !== undefined && !text(rec.requires)) fail('requires: a flag name');
  const takes = rec.takes as Record<string, unknown> | undefined;
  if (!takes || !text(takes.item)) fail('takes.item: an item id');
  if (!whole(takes?.count) || !whole(takes?.gold)) fail('takes.count and takes.gold: whole numbers above 0');
  if (!whole(rec.batch) || !whole(rec.battles)) fail('batch and battles: whole numbers above 0');
  return rec as unknown as RemixBrew;
}

/** The brewer's record, or null (logged) when the file is absent or bad. */
export function readBrew(raw: unknown): RemixBrew | null {
  if (raw === undefined) return null;
  try {
    return validateBrew(raw);
  } catch (err) {
    console.error('Remix world: brew.yaml is malformed; nobody brews', err);
    return null;
  }
}
