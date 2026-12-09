/**
 * Pass MSR (docs/MONSTER_REGEN_PLAN.md): every monster sprite is redrawn ATB-ready from a ChatGPT render (G-R,
 * `mode: redraw`) or, for a user sheet, gains its missing keys (G-A, `mode: add`, approved/<id>/msr_keys.json).
 * This pins plan 2.1-2.3 (which keys each sprite has, from its enemy records) and 2.4 (which atlas frames those keys
 * feed). The four sprites that need nothing (plan 1) and any sprite kept on its parent after two failed fixes
 * (MSR_KEPT, each with its reason) are listed here.
 */
import { describe, it, expect } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { parse } from 'yaml';

const read = <T>(f: string): T => parse(readFileSync(f, 'utf-8')) as T;
interface Rec { id: string; sprite?: string; spells?: unknown[]; specials?: unknown[]; attackAnim?: string }
const ENEMIES = read<Rec[]>('assets/data/enemies.yaml');
const MONSTERS = read<Array<{ id: string }>>('assets-src/gen/monsters.yaml');
const USER = read<Record<string, unknown>>('assets-src/gen/monster_user.yaml') ?? {};
const ATLAS = JSON.parse(readFileSync('assets/sprites/monsters-ai.json', 'utf-8')) as {
  sheets: Record<string, { frames: Record<string, unknown> }> };

const MAIN_BOSSES = ['garland', 'lich', 'ashen_queen', 'drowned_sovereign', 'hollow_seraph', 'astos', 'warmech',
  'death_eye', 'chaos', 'piscodemon', 'vampire', 'evil_eye', 'dragon_zombie'];
const SITE_BASES = ['pirate', 'mummy', 'gr_wolf', 'tarantula', 'gargoyle', 'wraith', 'hyenadon', 'wight',
  'dark_wizard', 'basilisk', 'clay_golem'];
const STRONG = new Set([...MAIN_BOSSES, ...SITE_BASES, 'dragon', 'blue_dragon', 'green_dragon', 'white_dragon',
  'hydra', 'fire_hydra', 'hill_gigas', 'fire_gigas', 'ice_gigas', 'tyrannosaur', 'iron_golem', 'sand_worm',
  'purple_worm']);
/** Plan 1: no spell, no special, not on the strong list, not a boss base. */
const NEED_NOTHING = ['buccaneer', 'piranha', 'king_mummy', 'black_knight'];
/** Plan 5: sprites kept on their parent after two failed fixes, with the reason. */
const MSR_KEPT: Record<string, string> = {};

/** Approved pose name of each key (RAISE keeps today's `attack_raise`). */
const POSE: Record<string, string> = { IDLE: 'idle', WIND: 'wind', RAISE: 'attack_raise', SWING: 'swing',
  ATTACK: 'attack', FOLLOW: 'follow', CAST: 'cast', SPECIAL: 'special', CHARGE: 'charge', HURT: 'hurt' };
/** Plan 2.4: the atlas frames a key feeds. */
const FRAMES: Record<string, string[]> = {
  IDLE: ['idle', 'idle_b'], ATTACK: ['attack', 'atk_wind1', 'atk_wind2', 'atk_mid', 'atk_follow', 'atk_recover'],
  HURT: ['hurt', 'hurt_in1', 'hurt_in2', 'daze', 'daze_b'], KNEEL: ['kneel', 'kneel_in1', 'kneel_in2', 'kneel_b'],
  CAST: ['cast_gather', 'cast_rise', 'cast', 'cast_release'], SPECIAL: ['spc_wind', 'special', 'spc_release', 'spc_recover'],
  WIND: ['atk_wind2'], SWING: ['atk_mid'], FOLLOW: ['atk_follow'],
  CHARGE: ['charge', 'charge_b'], RAISE: ['atk_raise_in', 'attack_raise', 'atk_raise_b', 'atk_swing', 'atk_swing2'],
};

const has = (x: unknown[] | undefined): boolean => Array.isArray(x) && x.length > 0;
function keysFor(sid: string): Set<string> {
  const recs = ENEMIES.filter((e) => (e.sprite ?? e.id) === sid);
  const k = new Set(['IDLE', 'ATTACK', 'HURT', 'KNEEL']);
  if (!(sid in USER)) k.add('WIND');
  if (recs.some((e) => has(e.spells))) k.add('CAST');
  if (recs.some((e) => has(e.specials))) k.add('SPECIAL');
  if (STRONG.has(sid)) k.add('CHARGE');
  if (MAIN_BOSSES.includes(sid) || SITE_BASES.includes(sid)) ['WIND', 'SWING', 'FOLLOW'].forEach((x) => k.add(x));
  if (recs.some((e) => e.attackAnim === 'heavy')) k.add('RAISE');
  return k;
}
interface Meta { msr?: boolean; mode?: string; poses?: string[] }
function sheetMeta(sid: string): Meta | null {
  const add = `assets-src/gen/approved/${sid}/msr_keys.json`;
  if (existsSync(add)) return JSON.parse(readFileSync(add, 'utf-8')) as Meta;
  for (const f of ['monster_boss', 'monster_large', 'monster_small', 'monster_huge']) {
    const p = `assets-src/gen/approved/${sid}/${f}.json`;
    if (existsSync(p)) return JSON.parse(readFileSync(p, 'utf-8')) as Meta;
  }
  return null;
}

const SPRITES = MONSTERS.map((m) => m.id).filter((id) => !NEED_NOTHING.includes(id) && !(id in MSR_KEPT));

describe('pass MSR sheets (plan 2.1-2.4)', () => {
  it('the exclusions are real sprites, each kept one with a reason', () => {
    const ids = new Set(MONSTERS.map((m) => m.id));
    for (const id of [...NEED_NOTHING, ...Object.keys(MSR_KEPT)]) expect(ids.has(id), id).toBe(true);
    for (const [id, why] of Object.entries(MSR_KEPT)) expect(why.length, id).toBeGreaterThan(10);
    for (const id of NEED_NOTHING) expect(keysFor(id).size, `${id} needs only the base keys`).toBe(4);
  });

  for (const sid of SPRITES) {
    it(`${sid}: its drawn keys are the plan's and the atlas has their frames`, () => {
      const meta = sheetMeta(sid);
      expect(meta?.msr, `${sid} has an MSR sheet`).toBe(true);
      const want = keysFor(sid);
      const user = sid in USER;
      expect(meta!.mode, sid).toBe(user ? 'add' : 'redraw');
      // G-A sheets keep their approved IDLE / ATTACK / HURT / KNEEL; the drawn sheet holds the rest
      const drawn = [...want].filter((k) => k !== 'KNEEL' && !(user && ['IDLE', 'ATTACK', 'HURT'].includes(k)));
      expect([...(meta!.poses ?? [])].sort(), sid).toEqual(drawn.map((k) => POSE[k]).sort());
      const frames = ATLAS.sheets[sid]?.frames ?? {};
      const missing = [...want].flatMap((k) => FRAMES[k]).filter((f) => !(f in frames));
      expect(missing, `${sid} atlas frames`).toEqual([]);
    });
  }
});
