/**
 * Pass RA, RA-I-116 (docs/REMIX_ATTACK_OPEN_ISSUES.md): a new class's sheet in the battle atlas holds the moves the
 * class plays and no other. A move a ruling takes from a class is named in its recipe's `unplayed`
 * (assets-src/gen/hero_hw.yaml; gen/hero_hw_newmoves.py `drop_unplayed`), so its keys and bridges leave the approved
 * sheet and the atlas while the renders keep the figures (the beastmaster's and the summoner's `cut`, ruling of
 * 2026-12-22).
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

interface Sheet { moves?: string[]; poses: string[] }

const atlas = JSON.parse(readFileSync('assets/sprites/battle-characters-ai.json', 'utf8')) as { sheets: Record<string, Sheet> };
const motion = parse(readFileSync('assets/data/weapon-motion.yaml', 'utf8')) as {
  attackMoves: Record<string, { moves: Record<string, unknown> }>;
  weaponHands: Record<string, Record<string, Record<string, unknown>>>;
};
const moveSheets = Object.entries(atlas.sheets).filter(([k, s]) => k.endsWith('@hw') && s.moves !== undefined);

describe('RA-I-116: a sheet of moves holds what its class plays', () => {
  it('every move a sheet draws is a move of the class, and every move of the class is drawn', () => {
    expect(moveSheets.length).toBeGreaterThan(40);
    const off = moveSheets
      .map(([k, s]) => [k, [...(s.moves ?? [])].sort(), Object.keys(motion.attackMoves[k.slice(0, -3)]?.moves ?? {}).sort()] as const)
      .filter(([, drawn, played]) => drawn.join() !== played.join());
    expect(off).toEqual([]);
  });

  it('no sheet holds a frame of a move it does not list', () => {
    const stray = moveSheets.flatMap(([k, s]) => s.poses
      .filter((p) => /^mv_.+_[kb][1-6]$/.test(p) && !(s.moves ?? []).includes(p.replace(/^mv_(.+)_[kb][1-6]$/, '$1')))
      .map((p) => `${k}/${p}`));
    expect(stray).toEqual([]);
  });

  it('the beastmaster pair has no cut: not in the atlas, and no weapon-hand row of it', () => {
    for (const cls of ['beastmaster', 'summoner']) {
      expect(atlas.sheets[`${cls}@hw`].poses.filter((p) => p.startsWith('mv_cut_'))).toEqual([]);
      const rows = Object.values(motion.weaponHands).map((t) => t[cls]).filter((r) => r !== undefined);
      expect(rows.some((r) => 'attack_mv_cut' in r)).toBe(false);
    }
  });
});
