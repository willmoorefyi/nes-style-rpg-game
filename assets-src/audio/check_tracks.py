"""The track check of docs/MUSIC_PLAN.md 5.6:  python3 -I assets-src/audio/check_tracks.py [ids...] [--built] [--twice]

With no ids it checks the SNES-route tracks (every song that sets `max_voices`).  Prints one JSON object
{id: {ok, problems, ...}} and exits 1 when a track fails.

  score (always, no rendering, under a second):
    voices     at most `max_voices` notes at once by their written gates
    length     a looping track runs 60 s or more; its sample count is a multiple of 256 (the Vorbis block)
    theory     no melody note outside the scale and the chord without its '!' mark
  --built (decodes assets/audio/music/<id>.ogg with ffmpeg):
    file       the length of the decoded file is the score's, to 50 ms
    clipping   the decoded peak stays under -2.5 dBFS
    seam       the jump across the loop point is no larger than the track's own ordinary sample steps, and the
               last 10 ms are not a hole (within 18 dB of the median level)
    band       nothing above 16.5 kHz (the 32 kHz console's band)
    loudness   RMS between -21 and -14 dBFS
  --twice (builds each track twice into a temporary folder):
    stable     both builds have the same bytes, and the same bytes as the committed file
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np  # noqa: E402

import audio  # noqa: E402
from audio import verify  # noqa: E402
from audio.music import theory_report, voice_report  # noqa: E402
from audio.synth import SR, db  # noqa: E402

MUSIC = HERE.parent.parent / "assets" / "audio" / "music"
MIN_LOOP_S = 60.0


def check_score(song) -> dict:
    problems = []
    peak, at = voice_report(song)
    if song.max_voices and peak > song.max_voices:
        problems.append(f"voices: {peak} at beat {at:g}, limit {song.max_voices}")
    seconds = song.n_samples / SR
    if song.loop and seconds < MIN_LOOP_S:
        problems.append(f"length: {seconds:.1f} s, a loop needs {MIN_LOOP_S:g}")
    if song.loop and song.n_samples % 256:
        problems.append("length: not a multiple of 256 samples")
    bad, _ = theory_report(song)
    problems += [f"theory: {b}" for b in bad]
    return dict(voices=peak, seconds=round(seconds, 2), bpm=song.bpm, key=song.key, loop=song.loop, problems=problems)


def check_built(song, path: Path) -> dict:
    problems = []
    if not path.exists():
        return dict(problems=[f"file: {path.name} is not built"])
    x = verify.decode_ogg(path)
    a = verify.analyze(x, song.loop)
    if abs(a["dur"] - song.n_samples / SR) > 0.05:
        problems.append(f"file: {a['dur']:.2f} s decoded, the score is {song.n_samples / SR:.2f} s")
    if a["peak"] > -2.5:
        problems.append(f"clipping: peak {a['peak']:.1f} dBFS")
    if not -21.0 <= a["rms"] <= -14.0:
        problems.append(f"loudness: RMS {a['rms']:.1f} dBFS")
    out = dict(peak=round(a["peak"], 1), rms=round(a["rms"], 1))
    if song.loop:
        out.update(seam=round(a["seam_ratio"], 2), seam_level=round(a["seam_hole_db"], 1))
        if a["seam_ratio"] >= 1.0:
            problems.append(f"seam: jump {a['seam_ratio']:.2f} of the ordinary step")
        if a["seam_hole_db"] < -18.0:
            problems.append(f"seam: the last 10 ms are {a['seam_hole_db']:.1f} dB under the median")
    if song.band_limit:
        spec = np.abs(np.fft.rfft(x.mean(axis=0))) ** 2
        f = np.fft.rfftfreq(x.shape[1], 1.0 / SR)
        over = db(np.sqrt(spec[f > song.band_limit + 500.0].sum() / (spec.sum() + 1e-30)))
        out["over_band_db"] = round(over, 1)
        if over > -50.0:
            problems.append(f"band: {over:.1f} dB above {song.band_limit + 500:g} Hz")
    out["problems"] = problems
    return out


def check_twice(name: str, committed: Path) -> dict:
    sums = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            audio.build(tmp, only=[name])
            sums.append(hashlib.sha256((Path(tmp) / "audio" / "music" / f"{name}.ogg").read_bytes()).hexdigest())
    problems = []
    if sums[0] != sums[1]:
        problems.append("stable: two builds differ")
    if committed.exists() and hashlib.sha256(committed.read_bytes()).hexdigest() != sums[0]:
        problems.append("stable: the committed file is not what the build gives")
    return dict(sha256=sums[0][:16], problems=problems)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--built", action="store_true")
    ap.add_argument("--twice", action="store_true")
    args = ap.parse_args()
    reg = audio.song_registry()
    ids = args.ids or [n for n, fn in reg.items() if fn().max_voices]
    report = {}
    for name in ids:
        song = reg[name]()
        row = check_score(song)
        for extra in ([check_built(song, MUSIC / f"{name}.ogg")] if args.built else []) + \
                     ([check_twice(name, MUSIC / f"{name}.ogg")] if args.twice else []):
            row["problems"] += extra.pop("problems")
            row.update(extra)
        row["ok"] = not row["problems"]
        report[name] = row
    print(json.dumps(report, indent=1))
    return 0 if all(r["ok"] for r in report.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
