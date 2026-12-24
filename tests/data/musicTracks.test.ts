/**
 * The SNES-route music tracks (docs/MUSIC_PLAN.md 5.6, 7): every song that sets `max_voices` passes the score check
 * of `assets-src/audio/check_tracks.py` (eight notes at most at once, a loop of 60 s or more, no stray melody note),
 * and the demo tracks are built beside the live ones but named in no manifest, so the game never loads them. The
 * decoded checks (seam, clipping, band, byte-stable builds) need ffmpeg and a render: `check_tracks.py --built --twice`.
 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';

interface Row { ok: boolean; problems: string[]; voices: number; seconds: number; loop: boolean }

const DEMOS = ['demo_battle', 'demo_town', 'demo_title'];
const manifest = JSON.parse(readFileSync('assets/data/audio-manifest.json', 'utf-8')) as { music: Record<string, string> };

function scoreCheck(): Record<string, Row> {
  try {
    return JSON.parse(execFileSync('python3', ['-I', 'assets-src/audio/check_tracks.py'], { encoding: 'utf-8', timeout: 120_000 })) as Record<string, Row>;
  } catch (e) {
    const out = (e as { stdout?: string }).stdout;
    if (!out) throw e;
    return JSON.parse(out) as Record<string, Row>;   // exit 1: the report still names the problems
  }
}

describe('SNES-route music tracks (MUSIC_PLAN 5.6)', () => {
  const report = scoreCheck();

  it('checks the three demo tracks', () => {
    for (const id of DEMOS) expect(Object.keys(report), id).toContain(id);
  });

  it.each(Object.entries(report))('%s: eight voices at most, a full loop, no stray note', (_id, row) => {
    expect(row.problems).toEqual([]);
    expect(row.voices).toBeLessThanOrEqual(8);
    if (row.loop) expect(row.seconds).toBeGreaterThanOrEqual(60);
  });

  it.each(DEMOS)('%s is built and in no manifest', (id) => {
    expect(existsSync(`assets/audio/music/${id}.ogg`)).toBe(true);
    expect(Object.keys(manifest.music)).not.toContain(id);
    expect(Object.values(manifest.music).join(' ')).not.toContain(id);
  });
});
