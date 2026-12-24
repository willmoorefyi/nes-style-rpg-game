"""Music tranche 3, front of house (docs/MUSIC_PLAN.md 4, 8): shop, and the inn's jingle.

Original compositions on the SNES route (snes_voices.py, eight notes at most at once, a 16 kHz band).  The shop
song this id played before is kept, unregistered, in songs_legacy_front.py.  See songs_field.py for the notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Ev, P, Pad, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import MAJOR, mode


class Swing:
    """Percussion on a swung grid, which `Drums` (four even steps a beat) cannot write: {lane: [(beat, velocity)]},
    the same every bar; a swung off-beat is two thirds into its beat."""

    def __init__(self, lanes):
        self.lanes = lanes

    def gen(self, ctx):
        bars = int(round(ctx.length / ctx.bar_beats))
        return [Ev(b * ctx.bar_beats + beat, 0.2, (lane,), vel)
                for b in range(bars) for lane, hits in self.lanes.items() for beat, vel in hits]


# =========================================================================== SHOP
def shop() -> Song:
    """C major, 126 bpm, 4/4, swung: a comic two-beat.  The oboe's tune takes only the rhythm of the party motif
    (two eighths, a quarter, a half; the eighths swung), never its notes; slap bass on one and three, pizzicato on
    two and four, a II7 - V7 turn (D7, G7).  The music box doubles it, then takes the middle over a bass that rises
    by semitones (F, F#dim, C/G) while the oboe holds long notes.
    Form: A 8, A' 8, B 8, A'' 8 = 32 bars, 61.0 s, the whole file loops."""
    scale = mode(0, MAJOR)
    tracks = [
        Track("oboe", "s_oboe", pan=-0.1, gain=0.58, check=True),
        Track("box", "s_musicbox", pan=0.3, gain=0.62, check=True),
        Track("pizz", "s_pizz", pan=0.25, gain=0.8, gate=0.8),
        Track("bass", "s_slap", gain=0.8, humanize=0.002),
        Track("perc", "kit", bus="dry", gain=0.9),
    ]
    A = P("E5:4t G5:8t C6:4 A5:2  C5:4t E5:8t A5:4 E5:2  D5:4t F#5:8t A5:4 C6:2  B5:4 A5:4t G5:8t F5:4 D5:4  "
          "E5:4t G5:8t C6:4 A5:2  C6:4t B5:8t A5:4 E5:2  F#5:4t A5:8t D6:4 B5:4t D6:8t F5:4  E5:4 C5:4 r:2")
    B = P("F5:4t A5:8t C6:4 A5:2  F#5:4t A5:8t C6:4 A5:2  G5:4t C6:8t E6:4 C6:2  E6:4 C#6:4 A5:4 G5:4  "
          "F5:4t A5:8t D6:4 A5:2  F#5:4t A5:8t D6:4 C6:2  B5:4 D6:4 F6:4 D6:4  B5:4t A5:8t G5:4 r:2")
    B_OBOE = P("C5:1  C5:1  E5:1  E5:2 C#5:2  D5:1  C5:1  B4:1  D5:2 r:2")
    A_CH = "C:1 Am:1 D7:1 G7:1 C:1 Am:1 D7:2 G7:2 C:1"
    B_CH = "F:1 F#dim:1 C/G:2 C:2 A7:1 Dm:1 D7:1 G7:1 G7:1"
    bass = Bass([(0, .9, "r"), (2, .9, "5")], lo=36)
    off = Stab([(1, .4), (3, .4)], lo=60, count=2, vel=0.72)
    perc = Swing(dict(h=[(0, .5), (1, .8), (1 + 2 / 3, .4), (2, .5), (3, .8), (3 + 2 / 3, .4)],
                      r=[(1, .6), (3, .7)]))
    secs = [
        Section(8, A_CH, dict(oboe=A, pizz=off, bass=bass, perc=perc)),
        Section(8, A_CH, dict(oboe=A, box=A.transpose(12), pizz=off, bass=bass, perc=perc), levels={"box": 0.7}),
        Section(8, B_CH, dict(box=B, oboe=B_OBOE, pizz=off, bass=bass, perc=perc), levels={"oboe": 0.7}),
        Section(8, A_CH, dict(oboe=A, box=A.transpose(12), pizz=off, bass=bass, perc=perc), levels={"box": 0.8}),
    ]
    return Song("shop", 126, 4, "C major", scale, tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.2, damp=3600.0),
                reverb=dict(wet=0.08, rt60=0.9), drive=0.8,
                motif="party motif's rhythm only (two eighths, a quarter, a half)", **SNES)


# =========================================================================== INN (one-shot)
def inn() -> Song:
    """F major, 80 bpm, 4/4: the inn's jingle, played once while the party rests.  The party motif twice as a full
    cadence: on the supertonic (G A D Bb, over Gm7 and C7, the Bb being the dominant's seventh) and home on the
    tonic (F G C A), on the music box over a harp and a string pad.  2 bars and a ringing tail, 7.2 s."""
    scale = mode(5, MAJOR)
    tracks = [
        Track("box", "s_musicbox", pan=0.2, gain=0.8, check=True),
        Track("harp", "s_harp", pan=-0.25, gain=0.5),
        Track("pad", "s_strings", pan=0.0, gain=0.36),
    ]
    sec = Section(2, "Gm7:2 C7:2 F:1", dict(
        box=P("G5:8 A5:8 D6:4 Bb5:2  F5:8 G5:8 C6:4 A5:2"),
        harp=Arp([0, 1, 2, 3, 4, 5, 6, 7], step=0.5, lo=53, span=8, vel=0.55),
        pad=Pad(lo=53, count=3, vel=0.7),
    ))
    return Song("inn", 80, 4, "F major", scale, tracks, [sec],
                echo=dict(delays=(0.24, 0.24), fb=0.4, wet=0.32, damp=2800.0),
                reverb=dict(wet=0.2, rt60=1.8), drive=0.6, loop=False, tail=1.2, fade_out=1.4,
                motif="party motif as a cadence (music box)", **SNES)


ALL = dict(shop=shop, inn=inn)
