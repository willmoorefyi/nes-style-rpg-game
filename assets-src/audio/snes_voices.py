"""SNES-style sampled voices built in code (docs/MUSIC_PLAN.md 5.1).

A voice here is what a 16-bit cartridge held: one short looped "sample" per octave zone, played back at the
note's pitch through a 4-point Gaussian interpolator (the soft top end of the console), under a key-on / key-off
envelope.  The samples are not recordings: `_table` builds each one from a harmonic recipe (formants, a baked-in
ensemble beat for strings / choir / brass, a baked-in looped breath for the flute), band-limited to what a 32 kHz
sample can carry an octave above its zone.  Every voice is mono, respects its gate (one note = one channel) and is
deterministic: the only random numbers come from generators seeded by the patch name.

    fn(freq, dur, **kw) -> ndarray (n,)      registered in instruments.INSTRUMENTS as "s_<patch>"
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass

import numpy as np

from .synth import SR, TWO_PI, tgrid

ROM_RATE = 32000.0            # the notional rate of the samples and of the console's output
TOP_HZ = 14500.0              # no partial of a sample may pass this at the top of its zone
_SIGMA = 0.6                  # Gaussian interpolation width, in sample periods


def _bump(f, centre, width):
    return np.exp(-(((f - centre) / width) ** 2))


@dataclass(frozen=True)
class Patch:
    amps: object                      # fn(k, f) -> amplitude of harmonic k at frequency f (the loop's spectrum)
    soft: object = None               # second spectrum the note cross-fades to (plucked and struck voices)
    xfade: float = 0.0                # seconds of that cross-fade
    ratios: tuple = ()                # inharmonic partials instead of `amps`: ((ratio, amp), ...) in 1/cycles steps
    cycles: int = 1                   # periods in the loop (an ensemble or a breath needs many)
    detune: tuple = ()                # extra copies at (cycles + d) / cycles of the pitch: ((d, weight), ...)
    breath: float = 0.0               # level of the looped noise baked into the sample
    a: float = 0.01                   # envelope: linear attack (s)
    d: float = 0.15                   # decay towards `s` (s)
    s: float = 0.8                    # sustain level
    fall: float = 0.0                 # time constant of the sustain's own decay (0 = held)
    r: float = 0.15                   # release to -60 dB after key-off (s)
    vib: float = 0.0                  # vibrato depth (fraction of pitch), rate (Hz) and delay (s)
    vib_rate: float = 5.2
    vib_delay: float = 0.22
    scoop: float = 0.0                # cents the note starts off pitch (negative = from below)
    scoop_t: float = 0.04
    thump: float = 0.0                # level of the attack transient (chiff, bow, hammer, slap)
    thump_hz: tuple = (800.0, 5000.0)
    trem: float = 0.0                 # tremolo depth (0..1): the bow's fast re-strokes, a driver effect like vibrato
    trem_rate: float = 13.0
    gain: float = 1.0


def _rng(*key) -> np.random.Generator:
    return np.random.default_rng(zlib.crc32(repr(key).encode()))


_TABLES: dict = {}


def _table(name: str, which: str, zone: int) -> tuple[np.ndarray, float]:
    """The looped sample of a patch for the octave zone centred on MIDI note `zone`: (table, its pitch in Hz)."""
    key = (name, which, zone)
    if key in _TABLES:
        return _TABLES[key]
    p = PATCHES[name]
    period = max(8, int(round(ROM_RATE / (440.0 * 2.0 ** ((zone - 69) / 12.0)))))
    f0 = ROM_RATE / period
    length = period * p.cycles
    spec = np.zeros(length // 2 + 1, complex)
    rng = _rng(name, which, zone)
    kmax = int(min(TOP_HZ / (f0 * 2.0 ** 0.5), period / 2 - 1))
    if p.ratios and which == "main":
        for ratio, amp in p.ratios:
            b = int(round(ratio * p.cycles))
            if 0 < b < len(spec) and ratio * f0 * 2.0 ** 0.5 < TOP_HZ:
                spec[b] += amp * np.exp(1j * rng.uniform(0, TWO_PI))
    else:
        fn = p.amps if which == "main" else p.soft
        k = np.arange(1, kmax + 1)
        amp = np.asarray(fn(k.astype(float), k * f0), float)
        phase = np.exp(1j * rng.uniform(0, TWO_PI, len(k)))
        spec[k * p.cycles] += amp * phase
        for d, w in p.detune:
            b = k * (p.cycles + d)
            ok = b < len(spec)
            spec[b[ok]] += w * amp[ok] * np.exp(1j * rng.uniform(0, TWO_PI, len(k)))[ok]
    if p.breath and which == "main":
        f = np.arange(len(spec)) * ROM_RATE / length
        shape = _bump(f, 2600.0, 1900.0) * (f < TOP_HZ / 1.5)
        ref = np.sqrt(np.sum(np.abs(spec) ** 2))
        nz = (rng.standard_normal(len(spec)) + 1j * rng.standard_normal(len(spec))) * shape
        spec += nz * (p.breath * ref / max(np.sqrt(np.sum(np.abs(nz) ** 2)), 1e-12))
    tab = np.fft.irfft(spec, length)
    tab /= max(np.sqrt(np.mean(tab ** 2)), 1e-12) * 3.0          # equal loudness across zones (RMS 1/3)
    _TABLES[key] = (tab, f0)
    return _TABLES[key]


def _play(tab: np.ndarray, pos: np.ndarray) -> np.ndarray:
    """Read the loop at fractional positions with the console's 4-point Gaussian interpolation."""
    i = np.floor(pos).astype(np.int64)
    fr = pos - i
    n = len(tab)
    out = np.zeros(len(pos))
    wsum = np.zeros(len(pos))
    for j in (-1, 0, 1, 2):
        w = np.exp(-((j - fr) ** 2) / (2.0 * _SIGMA ** 2))
        out += w * tab[(i + j) % n]
        wsum += w
    return out / wsum


def envelope(n: int, dur: float, p: Patch) -> np.ndarray:
    """Key-on / key-off envelope: linear attack, exponential decay to the sustain level (which may itself fall),
    exponential release from wherever the note was at key-off."""
    t = tgrid(n)
    a = max(p.a, 1e-4)

    def held(x):
        body = p.s + (1.0 - p.s) * np.exp(-np.maximum(x - a, 0.0) / max(p.d / 3.0, 1e-4))
        if p.fall:
            body = body * np.exp(-np.maximum(x - a, 0.0) / p.fall)
        return np.minimum(x / a, 1.0) * body

    env = np.where(t < dur, held(t), held(np.array([dur]))[0] * np.exp(-(t - dur) * 6.9 / max(p.r, 1e-3)))
    k = min(int(0.003 * SR), n)
    env[-k:] *= np.linspace(1.0, 0.0, k)
    return env


_THUMPS: dict = {}


def _thump(name: str) -> np.ndarray:
    """The patch's attack transient: 50 ms of band-passed noise, the same for every note (as a sample's is)."""
    if name not in _THUMPS:
        p = PATCHES[name]
        n = int(0.05 * SR)
        spec = np.fft.rfft(_rng(name, "thump").standard_normal(n))
        f = np.fft.rfftfreq(n, 1.0 / SR)
        lo, hi = p.thump_hz
        spec *= (f > lo) * (f < hi)
        x = np.fft.irfft(spec, n)
        x *= np.exp(-tgrid(n) / 0.012) / max(np.max(np.abs(x)), 1e-12)
        _THUMPS[name] = x
    return _THUMPS[name]


def voice(name: str):
    p = PATCHES[name]

    def fn(freq, dur, **_kw):
        n = int((dur + p.r) * SR)
        t = tgrid(n)
        midi = 69.0 + 12.0 * np.log2(freq / 440.0)
        zone = int(round(midi / 12.0)) * 12              # one sample an octave, split at F#
        tab, f0 = _table(name, "main", zone)
        f = np.full(n, float(freq))
        if p.vib:
            f = f * (1.0 + p.vib * np.clip((t - p.vib_delay) / 0.3, 0.0, 1.0) * np.sin(TWO_PI * p.vib_rate * t))
        if p.scoop:
            f = f * 2.0 ** (p.scoop / 1200.0 * np.exp(-t / p.scoop_t))
        pos = np.cumsum(f / f0 * (ROM_RATE / SR))
        sig = _play(tab, pos)
        if p.soft is not None:
            soft, _ = _table(name, "soft", zone)
            m = 1.0 - np.exp(-t / max(p.xfade, 1e-3))
            sig = sig * (1.0 - m) + _play(soft, pos) * m
        sig = sig * envelope(n, dur, p)
        if p.trem:
            sig = sig * (1.0 - p.trem * (0.5 - 0.5 * np.cos(TWO_PI * p.trem_rate * t)) ** 2)
        if p.thump:
            th = _thump(name)
            k = min(len(th), n)
            sig[:k] += p.thump * th[:k]
        return sig * p.gain

    fn.__name__ = f"s_{name}"
    return fn


def band_limit(x: np.ndarray, top: float = ROM_RATE / 2.0) -> np.ndarray:
    """The console's output band: nothing above `top` Hz (circular, so a loop stays seamless)."""
    n = x.shape[1]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    h = 1.0 / np.sqrt(1.0 + (f / (top * 0.94)) ** 24)
    h[f > top] = 0.0
    return np.fft.irfft(np.fft.rfft(x, axis=1) * h, n, axis=1)


def _roll(f, fc, order=4):
    return 1.0 / np.sqrt(1.0 + (f / fc) ** order)


PATCHES = {
    # bowed and blown: a held loop
    "strings": Patch(lambda k, f: k ** -1.05 * (1 + 1.5 * _bump(f, 2800, 900)) * _roll(f, 5200), cycles=128,
                     detune=((-1, 0.8), (1, 0.8)), a=0.11, d=0.2, s=0.88, r=0.32, vib=0.003, vib_delay=0.25,
                     thump=0.05, thump_hz=(1500.0, 6000.0)),
    "brass": Patch(lambda k, f: k ** -0.8 * (1 + 2 * _bump(f, 1300, 500) + _bump(f, 2600, 700)) * _roll(f, 4200, 6),
                   cycles=128, detune=((1, 0.55),), a=0.028, d=0.14, s=0.8, r=0.11, vib=0.003, vib_rate=5.4,
                   vib_delay=0.3, scoop=-28.0, thump=0.08, thump_hz=(600.0, 3000.0), gain=0.9),
    "trumpet": Patch(lambda k, f: k ** -0.7 * (1 + 2.2 * _bump(f, 1500, 550) + _bump(f, 2900, 700)) * _roll(f, 4800, 6),
                     a=0.022, d=0.12, s=0.82, r=0.1, vib=0.0045, vib_rate=5.6, vib_delay=0.2, scoop=-22.0,
                     thump=0.07, thump_hz=(700.0, 3500.0), gain=0.9),
    "horn": Patch(lambda k, f: k ** -1.6 * (1 + 2 * _bump(f, 450, 250)), cycles=128, detune=((1, 0.4),), a=0.07,
                  d=0.2, s=0.85, r=0.2, vib=0.002, scoop=-15.0, scoop_t=0.06),
    "flute": Patch(lambda k, f: np.where(k <= 5, np.array([1, .3, .1, .04, .02])[np.minimum(k.astype(int), 5) - 1], 0),
                   cycles=32, breath=0.07, a=0.055, d=0.1, s=0.88, r=0.14, vib=0.005, vib_rate=5.0, vib_delay=0.2,
                   thump=0.1, thump_hz=(1400.0, 6500.0)),
    "oboe": Patch(lambda k, f: _bump(f, 1200, 900) + 0.5 * _bump(f, 3000, 600) + 0.15 / k, a=0.035, d=0.1, s=0.85,
                  r=0.1, vib=0.004, vib_rate=5.4, vib_delay=0.25, gain=0.85),
    "organ": Patch(lambda k, f: np.select([k == 1, k == 2, k == 3, k == 4, k == 6, k == 8], [1, .8, .6, .5, .3, .25], 0),
                   a=0.012, d=0.05, s=1.0, r=0.08, vib=0.002, vib_rate=6.5, vib_delay=0.0),
    "choir": Patch(lambda k, f: k ** -1.2 * (0.25 + _bump(f, 650, 180) + 0.8 * _bump(f, 1100, 220)
                                              + 0.5 * _bump(f, 2700, 350)),
                   cycles=128, detune=((-1, 0.8), (1, 0.8)), a=0.22, d=0.2, s=0.9, r=0.5, vib=0.004, vib_rate=4.8),
    # the patches of the engine tranche (MUSIC_PLAN 8, task 0)
    "tremolo": Patch(lambda k, f: k ** -1.0 * (1 + 1.8 * _bump(f, 2800, 900)) * _roll(f, 5600), cycles=128,
                     detune=((-1, 0.8), (1, 0.8)), a=0.05, d=0.2, s=0.9, r=0.22, trem=0.72, trem_rate=13.0,
                     thump=0.06, thump_hz=(1500.0, 6000.0)),
    "pipeorgan": Patch(lambda k, f: np.select([k == 1, k == 2, k == 3, k == 4, k == 5, k == 6, k == 8, k == 12, k == 16],
                                              [1, .9, .45, .7, .2, .35, .45, .2, .15], 0) * _roll(f, 6000),
                       cycles=128, detune=((1, 0.3),), a=0.035, d=0.05, s=1.0, r=0.16, thump=0.2,
                       thump_hz=(1100.0, 5200.0)),
    "clarinet": Patch(lambda k, f: np.where(k % 2 == 1, k ** -1.15, 0.07 * k ** -1.0) * (1 + _bump(f, 1500, 600))
                      * _roll(f, 3600), a=0.045, d=0.1, s=0.88, r=0.11, vib=0.003, vib_rate=5.0, vib_delay=0.3,
                      thump=0.03, thump_hz=(900.0, 3000.0), gain=0.9),
    "glock": Patch(None, ratios=((1.0, 1.0), (2.75, 0.5), (5.375, 0.22), (8.875, 0.1)),
                   soft=lambda k, f: (k == 1) * 1.0, xfade=0.12, cycles=8, a=0.001, d=0.02, s=1.0, fall=0.45, r=0.3,
                   thump=0.07, thump_hz=(3000.0, 9000.0), gain=0.85),
    # plucked and struck: a bright loop that fades into a dull one, under a falling envelope
    "harp": Patch(lambda k, f: k ** -1.0, soft=lambda k, f: k ** -1.6, xfade=0.35, a=0.002, d=0.02, s=1.0, fall=0.85,
                  r=0.28, thump=0.05, thump_hz=(1500.0, 5000.0)),
    "pizz": Patch(lambda k, f: k ** -0.9 * _roll(f, 4500), soft=lambda k, f: k ** -2.0, xfade=0.05, a=0.002, d=0.02,
                  s=1.0, fall=0.13, r=0.1, thump=0.06, thump_hz=(900.0, 3500.0)),
    "piano": Patch(lambda k, f: k ** -1.1 * (1 + _bump(f, 2000, 1500)), soft=lambda k, f: k ** -1.5, xfade=0.4,
                   a=0.002, d=0.02, s=1.0, fall=1.2, r=0.22, thump=0.08, thump_hz=(1200.0, 5000.0)),
    "musicbox": Patch(None, ratios=((1.0, 1.0), (4.0, 0.45), (6.25, 0.2)), soft=lambda k, f: (k == 1) * 1.0 + (k == 4) * 0.15,
                      xfade=0.4, cycles=8, a=0.001, d=0.02, s=1.0, fall=0.6, r=0.35, gain=0.9),
    "timpani": Patch(None, ratios=((1.0, 1.0), (1.5, 0.45), (2.0, 0.3), (2.5, 0.15)),
                     soft=lambda k, f: (k == 1) * 1.0 + (k == 2) * 0.2, xfade=0.15, cycles=8, a=0.002, d=0.02, s=1.0,
                     fall=0.5, r=0.4, scoop=35.0, scoop_t=0.05, thump=0.3, thump_hz=(80.0, 900.0)),
    # basses
    "slap": Patch(lambda k, f: k ** -0.7 * (1 + 2 * _bump(f, 900, 500)) * _roll(f, 3200), soft=lambda k, f: k ** -1.2 * _roll(f, 2200),
                  xfade=0.15, a=0.002, d=0.1, s=0.6, fall=1.4, r=0.06, thump=0.25, thump_hz=(1500.0, 4500.0)),
    "fretless": Patch(lambda k, f: k ** -1.7 * (1 + 1.5 * _bump(f, 700, 300)), a=0.01, d=0.15, s=0.85, r=0.09,
                      vib=0.006, vib_rate=5.0, vib_delay=0.3, scoop=-60.0, scoop_t=0.05),
}

SNES = {f"s_{name}": voice(name) for name in PATCHES}
