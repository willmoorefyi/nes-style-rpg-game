"""The track check of docs/MUSIC_PLAN.md 5.6:  python3 -I assets-src/audio/check_tracks.py [ids...] [--built] [--twice]

With no ids it checks the SNES-route tracks (every song that sets `max_voices`).  Prints one JSON object
{id: {ok, problems, ...}} and exits 1 when a track fails.

  score (always, no rendering, under a second):
    voices     at most `max_voices` notes at once by their written gates
    length     a looping track's loop (the file less its introduction) runs 60 s or more; its sample count is a
               multiple of 256 (the Vorbis block)
    theory     no melody note outside the scale and the chord without its '!' mark
  --built (decodes assets/audio/music/<id>.ogg with ffmpeg):
    file       the length of the decoded file is the score's, to 50 ms
    clipping   the decoded peak stays under -2.5 dBFS
    seam       the jump across the loop point (from the last sample to the loop start: sample 0, or the end of the
               introduction of a song with `intro_bars`) is no larger than the track's own ordinary sample steps,
               and the last 10 ms are not a hole (within 18 dB of the median level)
    loop       the loop start the build recorded (the manifest's `loopStart`, or loop-starts.json for a track in
               no manifest) is the score's; the entry into the loop from the introduction is as smooth as the seam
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
MANIFEST = HERE.parent.parent / "assets" / "data" / "audio-manifest.json"
MIN_LOOP_S = 60.0


def check_score(song) -> dict:
    problems = []
    peak, at = voice_report(song)
    if song.max_voices and peak > song.max_voices:
        problems.append(f"voices: {peak} at beat {at:g}, limit {song.max_voices}")
    seconds = song.n_samples / SR
    looped = seconds - song.loop_start
    if song.loop and looped < MIN_LOOP_S:
        problems.append(f"length: the loop is {looped:.1f} s, a loop needs {MIN_LOOP_S:g}")
    if song.loop and song.n_samples % 256:
        problems.append("length: not a multiple of 256 samples")
    bad, _ = theory_report(song)
    problems += [f"theory: {b}" for b in bad]
    return dict(voices=peak, seconds=round(seconds, 2), loop_start=song.loop_start, bpm=song.bpm, key=song.key,
                loop=song.loop, problems=problems)


def recorded_loop_start(name: str) -> float:
    """The loop start the build wrote for `name`: the manifest's, else the side file's, else 0.0."""
    entry = json.loads(MANIFEST.read_text())["music"].get(name)
    if entry is not None:
        return 0.0 if isinstance(entry, str) else float(entry.get("loopStart", 0.0))
    side = MUSIC / audio.LOOP_SIDE_FILE
    return float(json.loads(side.read_text()).get(name, 0.0)) if side.exists() else 0.0


def check_built(song, path: Path) -> dict:
    problems = []
    if not path.exists():
        return dict(problems=[f"file: {path.name} is not built"])
    x = verify.decode_ogg(path)
    lead = song.loop_start_sample
    a = verify.analyze(x, song.loop, lead)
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
        if recorded_loop_start(song.name) != song.loop_start:
            problems.append(f"loop: the recorded loop start is {recorded_loop_start(song.name)} s, the score's "
                            f"{song.loop_start} s (rebuild the track)")
    if lead:
        # the first pass enters the loop over a cross-fade: the steps round the loop start must be ordinary ones
        step = np.max(np.abs(np.diff(x[:, lead - 64:lead + 64], axis=1)))
        out["entry"] = round(float(step / max(np.percentile(np.abs(np.diff(x, axis=1)), 99.9), 1e-9)), 2)
        if out["entry"] >= 2.0:
            problems.append(f"loop: a step {out['entry']:.2f} times the ordinary one where the introduction enters the loop")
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


def check(name: str, built: bool = False, twice: bool = False, path: Path | None = None) -> dict:
    """The whole row of one track.  `path` is the built file (default: the one under assets/); a test phrase,
    which the audio stage never builds into assets/, is built into a temporary folder for the --built part."""
    song = audio.song_registry()[name]()
    row = check_score(song)
    extras = []
    if built:
        if path is None and name in audio.PHRASE_NAMES:
            with tempfile.TemporaryDirectory() as tmp:
                audio.build(tmp, only=[name])
                extras.append(check_built(song, Path(tmp) / "audio" / "music" / f"{name}.ogg"))
        else:
            extras.append(check_built(song, path or MUSIC / f"{name}.ogg"))
    if twice:
        extras.append(check_twice(name, MUSIC / f"{name}.ogg"))
    for extra in extras:
        row["problems"] += extra.pop("problems")
        row.update(extra)
    row["ok"] = not row["problems"]
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--built", action="store_true")
    ap.add_argument("--twice", action="store_true")
    args = ap.parse_args()
    reg = audio.song_registry()
    ids = args.ids or [n for n, fn in reg.items() if fn().max_voices]
    report = {name: check(name, args.built, args.twice) for name in ids}
    print(json.dumps(report, indent=1))
    return 0 if all(r["ok"] for r in report.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
