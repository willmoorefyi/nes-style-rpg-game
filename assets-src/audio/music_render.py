"""The song renderer: a `music.Song` to a stereo buffer (whole-file loops, loops with an introduction, one-shots).

Split from music.py (the DSL and the song structure) by the engine tranche of docs/MUSIC_PLAN.md; `music.render_song`
still names it.
"""
from __future__ import annotations

import numpy as np

from . import instruments as I
from . import synth as S
from .music import KITS, Song, Track
from .synth import SR

SEAM_FADE = 0.03        # seconds of the cross-fade that hands an introduction over to the loop (render_song)


def _mix(song: Song, events, n: int, wrap: bool, origin: int, rng, energy: dict) -> np.ndarray:
    """One span of the song before the master stage: the events laid on the fx and dry buses (`origin` is the
    span's first sample), echo, reverb and the linear filters.  With `wrap` the span is circular (a loop)."""
    buses = {"fx": S.Bus(n, wrap), "dry": S.Bus(n, wrap)}
    seconds_at, beat_len = song.beat_clock()        # one tempo, or a tempo per section (Section.bpm)
    cache: dict = {}
    level = {si: sec.levels for si, sec in enumerate(song.sections)}

    def voice(tr: Track, midi: float, gate_s: float):
        key = (tr.name, midi, round(gate_s, 3))
        if key not in cache:
            fn = I.INSTRUMENTS[tr.inst]
            cache[key] = fn(S.hz(midi), gate_s, **tr.kw)
        return cache[key]

    drum_cache = {}
    for tr, t, e, si in events:
        gain = tr.gain * level[si].get(tr.name, 1.0)
        jitter = 0.0 if tr.inst in KITS or tr.humanize == 0 else rng.uniform(-tr.humanize, tr.humanize)
        start = int(round((seconds_at(t) + jitter) * SR)) - origin
        if tr.inst in KITS:
            lane = e.notes[0]
            fn, lpan, lg = KITS[tr.inst]()[lane]
            if lane not in drum_cache:
                drum_cache[lane] = fn(**tr.kw) if lane == "T" else fn()
            buses[tr.bus].add(start, drum_cache[lane], tr.pan + lpan, gain * lg * e.vel)
            energy[tr.name] = energy.get(tr.name, 0.0) + float(np.sum(drum_cache[lane] ** 2)) * (gain * lg * e.vel) ** 2
            continue
        vel = e.vel * (1.0 + rng.uniform(-0.05, 0.05))
        gate_s = max(0.04, e.dur * beat_len(t) * tr.gate)
        for m in e.notes:
            sig = voice(tr, m, gate_s)
            g = gain * vel / (len(e.notes) ** 0.5)
            buses[tr.bus].add(start, sig, tr.pan, g)
            energy[tr.name] = energy.get(tr.name, 0.0) + float(np.sum(sig ** 2)) * g * g

    fx = S.echo(buses["fx"].buf, **song.echo)
    fx = S.reverb(fx, **song.reverb)
    dry = S.reverb(buses["dry"].buf, wet=song.reverb["wet"] * 0.7, rt60=song.reverb["rt60"])
    mix = fx + dry
    mix = S.dc_highpass(mix)
    return S.tilt_eq(mix, song.eq_low, song.eq_high)


def _band(song: Song, mix: np.ndarray) -> np.ndarray:
    if song.band_limit:
        from .snes_voices import band_limit
        mix = band_limit(mix, song.band_limit)
    return mix


def render_song(song: Song, rng_seed: int = 7, stems: dict | None = None) -> np.ndarray:
    """Render to a stereo float array (2, n_samples), processed and normalised.
    If `stems` is a dict it is filled with per-track pre-fx RMS (dB re full scale, before master gain).

    A song with `intro_bars` (docs/MUSIC_PLAN.md 5.4) is rendered as two spans.  The body, from the loop start to
    the end, is circular in itself: its note tails, echo and reverb wrap to the loop start, so the jump from the
    last sample back to the loop start is as clean as a whole-file loop's.  The introduction is rendered straight,
    and its last SEAM_FADE seconds cross-fade into the body's own last SEAM_FADE seconds, so the first pass enters
    the loop exactly as every later pass does; what the introduction would still ring after the loop start is
    dropped (the tail of the body's last bar stands in its place, as it does on every later pass)."""
    energy: dict = {}
    S.reseed(1987)
    rng = np.random.default_rng(rng_seed)
    n = song.n_samples
    lead = song.loop_start_sample
    events = list(song.events())
    if lead:
        cut = song.intro_bars * song.bar_beats - 1e-9
        pad = int(4.0 * SR)
        intro = _band(song, _mix(song, [ev for ev in events if ev[1] < cut], lead + pad, False, 0, rng, energy))
        body = _band(song, _mix(song, [ev for ev in events if ev[1] >= cut], n - lead, True, lead, rng, energy))
        k = min(int(SEAM_FADE * SR), lead, n - lead)
        ramp = 0.5 - 0.5 * np.cos(np.pi * (np.arange(k) + 0.5) / k)
        intro = intro[:, :lead]
        intro[:, lead - k:] = intro[:, lead - k:] * (1.0 - ramp) + body[:, -k:] * ramp
        mix = np.concatenate([intro, body], axis=1)
    else:
        pad = 0 if song.loop else int(4.0 * SR)
        mix = _band(song, _mix(song, events, n + pad, song.loop, 0, rng, energy)[:, :n])
    if stems is not None:
        stems.update({k: 10 * np.log10(v / n + 1e-18) for k, v in energy.items()})
    mix = S.soft_clip(mix, song.drive)
    if not song.loop:
        mix = S.fade_in(mix, 0.002)
        mix = S.fade_out(mix, song.fade_out if song.fade_out else 0.35)
    return S.normalize(mix, song.peak_db)
