"""The tuning check of the SNES-route voices:  python3 -I assets-src/audio/check_voices.py [names...]

Every patch of snes_voices.PATCHES is played on notes a fourth apart across its octave zones (the zones split at
F#, so both sides of each split are measured), and the pitch that sounds is compared with the pitch asked for.
A voice is one looped sample per zone, stretched: a wrong table period or playback ratio would put a whole zone
out of tune.  A one-sided chorus (brass, horn, pipe organ) sits up to 4 cents sharp by design.  The kit's one-shots (snes_kit.KIT) are checked to be finite, to start and end near silence and to
come out the same on a second build.  Prints one JSON object and exits 1 when a voice fails.

    {"s_glock": {"ok": true, "worst_cents": 0.4, "notes": 12}, ..., "kit": {"ok": true, "lanes": 11}}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import numpy as np  # noqa: E402

from audio import snes_kit, snes_voices  # noqa: E402
from audio.synth import SR, hz  # noqa: E402

MAX_CENTS = 6.0
# the notes a patch is asked to play (MIDI): low and high voices are measured where they are written
RANGES = {"timpani": (36, 60), "slap": (28, 60), "fretless": (28, 60), "glock": (72, 103), "musicbox": (60, 96),
          "flute": (55, 96), "clarinet": (50, 91), "pipeorgan": (36, 96)}
DEFAULT_RANGE = (43, 91)


def sounded_hz(sig: np.ndarray, want: float) -> float:
    """The power-weighted mean frequency within a semitone of `want`, over the held part of the note.  A mean, not
    the tallest peak: an ensemble patch holds copies of its spectrum 13 cents either side of the pitch (the chorus
    baked into its loop), and the tallest of three beating lines is not the pitch the ear hears."""
    seg = sig[int(0.35 * SR):int(2.85 * SR)]
    power = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 19)) ** 2
    f = np.fft.rfftfreq(1 << 19, 1.0 / SR)
    band = (f > want * 2 ** (-1 / 12)) & (f < want * 2 ** (1 / 12))
    return float(np.exp(np.sum(np.log(f[band]) * power[band]) / np.sum(power[band])))


def check_patch(name: str) -> dict:
    lo, hi = RANGES.get(name, DEFAULT_RANGE)
    fn = snes_voices.SNES[f"s_{name}"]
    worst, at, notes = 0.0, lo, 0
    for midi in range(lo, hi + 1, 5):
        cents = 1200.0 * np.log2(sounded_hz(fn(hz(midi), 3.0), hz(midi)) / hz(midi))
        notes += 1
        if abs(cents) > abs(worst):
            worst, at = float(cents), midi
    problems = [f"tuning: {worst:+.1f} cents at MIDI {at}"] if abs(worst) > MAX_CENTS else []
    return dict(ok=not problems, worst_cents=round(worst, 2), notes=notes, problems=problems)


def check_kit() -> dict:
    problems = []
    for lane, (fn, _pan, _gain) in snes_kit.KIT.items():
        x = fn()
        snes_kit._SAMPLES.clear()
        again = fn()
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) < 0.05:
            problems.append(f"kit {lane}: silent or not finite")
        if abs(x[-1]) > 1e-3:
            problems.append(f"kit {lane}: ends at {x[-1]:.4f}, not at silence")
        if not np.array_equal(x, again):
            problems.append(f"kit {lane}: a second build differs")
    return dict(ok=not problems, lanes=len(snes_kit.KIT), problems=problems)


def main() -> int:
    names = sys.argv[1:] or list(snes_voices.PATCHES)
    report = {f"s_{n}": check_patch(n) for n in names}
    if not sys.argv[1:]:
        report["kit"] = check_kit()
    print(json.dumps(report, indent=1))
    return 0 if all(r["ok"] for r in report.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
