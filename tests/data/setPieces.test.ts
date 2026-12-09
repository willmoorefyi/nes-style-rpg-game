/**
 * Pass SPU (user ruling 2026-12-06): the 40 placed town-theme set pieces are the user's own ChatGPT renders
 * (assets-src/gen/user_art/setpieces/, decoded by assets-src/gen/setpiece_user.py, written over their cells by
 * town_theme_cut.py, which `--check` rebuilds byte for byte). Each theme sheet lists them under `user`; the Bedrock
 * sheets before SPU are archived in approved/_retired/theme_<town>_v1.
 */
import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';

interface UserPiece { source: string; pack: string; file: string; sha256: string; art_px: [number, number];
  approved: string }
interface Sheet { cells: (string | null)[][]; user?: Record<string, UserPiece>; sources: { superseded?: string }[] }

const DIR = 'assets-src/gen/approved/town';
const sheets = readdirSync(DIR).filter((f) => /^theme_.*\.json$/.test(f))
  .map((f) => [f, JSON.parse(readFileSync(`${DIR}/${f}`, 'utf-8')) as Sheet] as const);
const sha = (f: string) => createHash('sha256').update(readFileSync(f)).digest('hex');

describe('SPU: the user set pieces', () => {
  it('77 pieces across the theme sheets (SPU 40, BDU the 8 buildings, PVU the 12 Pravoka houses and its inn, town-houses: every house and inn of Cornelia, Elfheim, Melmond, Crescent, Onrac, Gaia and Lufenia; castles: the Elfheim castle and the five masses of Cornelia Castle), each from a tracked render matching its sha256', () => {
    const all = sheets.flatMap(([, s]) => Object.entries(s.user ?? {}));
    expect(all).toHaveLength(160);
    for (const [id, p] of all) {
      expect(p.source, id).toBe('user');
      expect(['2026-12-06', '2026-12-08'], id).toContain(p.approved);
      expect(p.file, id).toMatch(/^assets-src\/gen\/user_art\/setpieces\/(sp_[a-z_]+|bldg-[a-z-]+-v2|[a-z]+-houses-[a-e]|pravoka-inn|melmond-boarded|gaia-shuttered|[a-z]+-castle)\.png$/);
      expect(existsSync(p.file) && sha(p.file) === p.sha256, id).toBe(true);
    }
  });

  it('every user piece has all its cells on its sheet and fits them', () => {
    for (const [f, s] of sheets) {
      const cells = new Set(s.cells.flat().filter((c): c is string => !!c));
      for (const [id, p] of Object.entries(s.user ?? {})) {
        const mine = [...cells].filter((c) => new RegExp(`^${id}_\\d+_\\d+$`).test(c));
        const w = Math.max(...mine.map((c) => Number(c.split('_').slice(-1)[0]))) + 1;
        const h = Math.max(...mine.map((c) => Number(c.split('_').slice(-2)[0]))) + 1;
        expect(mine.length, `${f} ${id}`).toBe(w * h);
        expect(p.art_px[0] <= w * 48 && p.art_px[1] <= h * 48, `${f} ${id}`).toBe(true);   // BDU: a full-height building fits
      }
    }
  });

  it('the Bedrock sheets before SPU are archived', () => {
    for (const [f] of sheets) {
      const t = f.replace(/^theme_|\.json$/g, '');
      expect(existsSync(`assets-src/gen/approved/_retired/theme_${t}_v1/${f}`), f).toBe(true);
    }
  });
});
