"""The SNES route's drum kit: one-shot samples played through the console's interpolator (docs/MUSIC_PLAN.md 5.1).

A cartridge's kit was a handful of short recordings at the console's rate, each played once from its start at
whatever pitch the sequence asked for: three toms are one tom sample at three pitches, and everything is dulled
by the 4-point Gaussian interpolator.  The samples here are not recordings: `_sample` builds each from sines and
shaped noise at the notional 32 kHz, seeded by the sample's name, and `_once` plays it at a pitch ratio.

    KIT = {lane: (fn, pan, gain)}      the lane table of a Track whose inst is "kit" (music.KITS)

The lanes of instruments.DRUMS keep their letters (k s h H 1 2 3 T C), so a `Drums` pattern plays on either
kit; the hand percussion is new: `t` tambourine, `r` rim.  The live tracks stay on instruments.DRUMS.
"""
from __future__ import annotations

import numpy as np

from .snes_voices import ROM_RATE, _SIGMA, _rng
from .synth import SR, TWO_PI


def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * ROM_RATE)) / ROM_RATE


def _noise(name: str, t: np.ndarray, lo: float, hi: float, slope: float = 0.0) -> np.ndarray:
    """Seeded noise between `lo` and `hi` Hz (soft edges), tilted by `slope` dB per octave; peak 1."""
    n = len(t)
    spec = np.fft.rfft(_rng("kit", name).standard_normal(n))
    f = np.maximum(np.fft.rfftfreq(n, 1.0 / ROM_RATE), 1.0)
    shape = 1.0 / np.sqrt((1.0 + (lo / f) ** 8) * (1.0 + (f / hi) ** 8))
    x = np.fft.irfft(spec * shape * (f / 1000.0) ** (slope / 6.02), n)
    return x / max(np.max(np.abs(x)), 1e-12)


def _sweep(t: np.ndarray, f_end: float, f_add: float, tau: float) -> np.ndarray:
    """A sine that falls from f_end + f_add to f_end (a drum head settling)."""
    return np.sin(TWO_PI * np.cumsum(f_end + f_add * np.exp(-t / tau)) / ROM_RATE)


def _kick():
    t = _t(0.3)
    return 1.1 * _sweep(t, 46.0, 120.0, 0.028) * np.exp(-t / 0.11) + 0.5 * _noise("kick", t, 200, 2500) * np.exp(-t / 0.004)


def _snare():
    t = _t(0.26)
    return (0.75 * _noise("snare", t, 1300, 9000) * np.exp(-t / 0.07)
            + 0.55 * _sweep(t, 200.0, 60.0, 0.02) * np.exp(-t / 0.05))


def _hat():
    t = _t(0.07)
    return 0.55 * _noise("hat", t, 7000, 13000) * np.exp(-t / 0.016)


def _hat_open():
    t = _t(0.36)
    return 0.45 * _noise("hat_open", t, 6500, 13000) * np.exp(-t / 0.11)


def _tom():
    t = _t(0.42)
    return _sweep(t, 140.0, 98.0, 0.035) * np.exp(-t / 0.15) + 0.25 * _noise("tom", t, 150, 3000) * np.exp(-t / 0.01)


def _timpani():
    t = _t(1.2)
    ph = np.cumsum(73.4 * (1.0 + 0.25 * np.exp(-t / 0.05))) / ROM_RATE
    return (np.sin(TWO_PI * ph) * np.exp(-t / 0.45) + 0.35 * np.sin(TWO_PI * ph * 1.5) * np.exp(-t / 0.25)
            + 0.4 * _noise("timpani", t, 60, 900) * np.exp(-t / 0.012))


def _crash():
    t = _t(1.5)
    return 0.5 * _noise("crash", t, 4200, 13500) * np.exp(-t / 0.5) * (1.0 - np.exp(-t / 0.002))


def _tambourine():
    """Jingles: bright noise with a few clashing metal partials, struck and then shaken once more, softer."""
    t = _t(0.2)
    rng = _rng("kit", "tambourine", "jingles")
    ring = sum(a * np.sin(TWO_PI * (f * t + rng.uniform())) for f, a in
               ((5300.0, 1.0), (6850.0, 0.8), (8120.0, 0.7), (9700.0, 0.5), (11400.0, 0.4)))
    body = 0.8 * _noise("tambourine", t, 5000, 13000, slope=3.0) + 0.12 * ring
    hits = np.exp(-t / 0.035) + 0.45 * np.where(t > 0.045, np.exp(-(t - 0.045) / 0.04), 0.0)
    return 0.5 * body * hits


def _rim():
    """A stick on the snare's rim: a dry wooden click, two short partials and a tick of noise."""
    t = _t(0.08)
    return (0.7 * np.sin(TWO_PI * 1720.0 * t) * np.exp(-t / 0.009) + 0.45 * np.sin(TWO_PI * 480.0 * t) * np.exp(-t / 0.014)
            + 0.5 * _noise("rim", t, 1500, 8000) * np.exp(-t / 0.003))


_BUILD = dict(kick=_kick, snare=_snare, hat=_hat, hat_open=_hat_open, tom=_tom, timpani=_timpani, crash=_crash,
              tambourine=_tambourine, rim=_rim)
_SAMPLES: dict = {}


def _sample(name: str) -> np.ndarray:
    """The one-shot of `name` at ROM_RATE, its last 4 ms faded to nothing (a sample ends, it does not loop)."""
    if name not in _SAMPLES:
        x = np.array(_BUILD[name](), float)
        k = int(0.004 * ROM_RATE)
        x[-k:] *= np.linspace(1.0, 0.0, k)
        _SAMPLES[name] = x
    return _SAMPLES[name]


def _once(tab: np.ndarray, ratio: float) -> np.ndarray:
    """Play a one-shot from its start to its end at `ratio` times its pitch, through the 4-point Gaussian
    interpolator of snes_voices (read past either end as silence)."""
    pos = np.arange(int(len(tab) / (ratio * ROM_RATE / SR))) * (ratio * ROM_RATE / SR)
    i = np.floor(pos).astype(np.int64)
    fr = pos - i
    padded = np.concatenate([[0.0], tab, [0.0, 0.0, 0.0]])
    out = np.zeros(len(pos))
    wsum = np.zeros(len(pos))
    for j in (-1, 0, 1, 2):
        w = np.exp(-((j - fr) ** 2) / (2.0 * _SIGMA ** 2))
        out += w * padded[np.minimum(i + j + 1, len(padded) - 1)]
        wsum += w
    return out / wsum


def hit(name: str, ratio: float = 1.0):
    def fn():
        return _once(_sample(name), ratio)
    fn.__name__ = f"kit_{name}"
    return fn


def timpani(f0: float = 73.4):
    """The timpani one-shot at the pitch of `f0` Hz (a Track's kw, as instruments.timpani takes it)."""
    return _once(_sample("timpani"), f0 / 73.4)


KIT = {
    "k": (hit("kick"), 0.0, 1.0),
    "s": (hit("snare"), 0.0, 0.9),
    "h": (hit("hat"), 0.3, 0.7),
    "H": (hit("hat_open"), 0.3, 0.7),
    "1": (hit("tom", 190.0 / 140.0), -0.35, 0.9),
    "2": (hit("tom"), 0.0, 0.9),
    "3": (hit("tom", 100.0 / 140.0), 0.35, 0.95),
    "T": (timpani, 0.0, 1.0),
    "C": (hit("crash"), 0.0, 0.7),
    "t": (hit("tambourine"), -0.25, 0.8),
    "r": (hit("rim"), 0.15, 0.8),
}
