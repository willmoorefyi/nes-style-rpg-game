"""Music tranche 6, the depths (docs/MUSIC_PLAN.md 4, 8, 12): dungeon, cave.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The volcano and the temple are songs_lairs.py; the
songs these ids played before are kept, unregistered, in songs_legacy_depths.py (its LEGACY).  See songs_field.py for the note
notation.
"""
from __future__ import annotations

from functools import reduce

from .music import Drums, Ev, P, Pad, Pattern, Section, Song, Stab, Track
from .songs_demo import SNES, Fig
from .songs_field import DORIAN, PHRYGIAN, mode
from .songs_front import Held


def times(p: Pattern, n: int) -> Pattern:
    """`p` played n times in a row (an ostinato written once)."""
    return reduce(lambda a, b: a + b, [p] * n)


# =========================================================================== DUNGEON
# The two-bar ostinato.  Its first bar is the fiend motif's first bar (MUSIC_PLAN 3.3: 1, up a tritone to b5, down
# to 4; a dotted quarter, an eighth, a half) on C; its second rocks on the fifth and the minor sixth and stops on
# the fifth, so the figure never comes home.  The motif's own second bar is not used.
OSTINATO = P("C2:4. Gb2:8 F2:2  C2:4 G2:4 Ab2:4. G2:8")


def dungeon() -> Song:
    """C minor with the Phrygian second, 92 bpm, 4/4.  A fretless bass repeats a two-bar ostinato whose first bar
    is the fiend motif's first bar; it is a pedal, the same under every chord.  Tremolo strings hold two low
    notes, pizzicato plucks the off-beats, a low tom answers every second bar.  The oboe enters late in each
    phrase, sings a few long notes and leaves; its last phrase hangs on the Phrygian second (Db).
    Form: ostinato 4, A 8, B 8, A' 4 = 24 bars, 62.6 s, the whole file loops."""
    scale = mode(0, PHRYGIAN)
    tracks = [
        Track("oboe", "s_oboe", pan=0.1, gain=0.6, check=True),
        Track("trem", "s_tremolo", pan=-0.25, gain=0.3),
        Track("pizz", "s_pizz", pan=0.35, gain=0.75),
        Track("bass", "s_fretless", gain=0.5, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.38),
    ]
    A = P("r:1  r:2. G4:4  C5:2. Eb5:4  Db5:2. r:4  r:4 G4:4 C5:4 Eb5:4  F5:2. Eb5:8 Db5:8  Db5:4. Bb4:8 Bb4:2  C5:2 r:2")
    B = P("r:2 Ab5:2  G5:4 F5:4 C5:2  Db5:2. F5:4  Eb5:2 r:2  r:2 Ab5:2  Bb5:4 G5:4 Db5:2  C5:1  r:1")
    A2 = P("r:2. G4:4  C5:2. Eb5:4  Db5:1  r:1")
    A_CH = "Cm:1 Cm:1 Cm:1 Db:1 Cm:1 Cm:1 Bbm:1 Cm:1"
    B_CH = "Fm:1 Fm:1 Db:1 Cm:1 Fm:1 Gm7b5:1 Cm:1 Cm:1"
    bass = lambda bars: times(OSTINATO, bars // 2)  # noqa: E731
    trem = Pad(lo=48, count=2, vel=0.7)
    pizz = Stab([(1.5, .3), (3.5, .3)], lo=60, count=2, vel=0.6)
    pizz_b = Stab([(0.5, .3), (1.5, .3), (3.5, .3)], lo=63, count=2, vel=0.6)
    tom = Drums({}, fill={"3": "........o...x..."}, fill_every=2)
    secs = [
        Section(2, "Cm:1 Cm:1", dict(bass=bass(2), drums=tom)),
        Section(2, "Cm:1 Cm:1", dict(bass=bass(2), trem=trem, pizz=pizz, drums=tom)),
        Section(8, A_CH, dict(oboe=A, bass=bass(8), trem=trem, pizz=pizz, drums=tom)),
        Section(8, B_CH, dict(oboe=B, bass=bass(8), trem=trem, pizz=pizz_b, drums=tom), levels={"trem": 1.2}),
        Section(4, "Cm:1 Cm:1 Db:1 Cm:1", dict(oboe=A2, bass=bass(4), trem=trem, pizz=pizz, drums=tom)),
    ]
    return Song("dungeon", 92, 4, "C minor (Phrygian second)", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.48, wet=0.36, damp=2600.0),
                reverb=dict(wet=0.18, rt60=2.2), drive=0.6,
                motif="fiend motif, first bar only, as the first bar of the fretless ostinato", **SNES)


# =========================================================================== CAVE
# The crystal figure (MUSIC_PLAN 3.4) in 6/8, two bars a chord: its first six notes rising (root, fifth, ninth,
# third, fifth, ninth) and the same falling from the third above.  On a minor chord the third is minor.  Never the
# closed 1-2-3-5 run.
CRYSTAL_68 = [(0, "r"), (0, "5"), (1, "2"), (1, "3"), (1, "5"), (2, "2"),
              (2, "3"), (2, "2"), (1, "5"), (1, "3"), (1, "2"), (0, "5")]


class Drips:
    """Single high notes on a chord's own degrees: `hits` is [(beat, octave, degree)] from the start of the chord,
    the degrees those of `Fig` ('r', '2', '3', '5')."""

    def __init__(self, hits, lo=76, vel=0.5):
        self.hits, self.lo, self.vel = hits, lo, vel

    def gen(self, ctx):
        out = []
        for s, d, c in ctx.chords:
            root = self.lo + ((c.root - self.lo) % 12)
            semis = {"r": 0, "2": 2, "3": c.intervals[1], "5": 7}
            out += [Ev(s + beat, 1.0, (root + 12 * octave + semis[deg],), self.vel)
                    for beat, octave, deg in self.hits if beat < d - 1e-9]
        return out


def cave() -> Song:
    """E minor with the Dorian sixth, 6/8 at a dotted quarter of 76 (written as 3/4 at 228: an eighth is `:8`, a
    dotted quarter `:4.`, a bar `:2.`, two bars `:1.`).  The harp plays the crystal figure in the minor, two bars
    a chord, from the low E: it is the bass.  A music box drips two or three high notes a chord.  The flute comes in
    after sixteen bars, sings two strains and half of a third, and leaves the harp alone again.  No percussion.
    Form: harp 16, A 16, B 16, A' 16, close 16 = 80 bars, 63.2 s, the whole file loops."""
    scale = mode(4, DORIAN)
    tracks = [
        Track("flute", "s_flute", pan=0.1, gain=0.56, check=True),
        Track("harp", "s_harp", pan=-0.15, gain=0.62, humanize=0.003),
        Track("box", "s_musicbox", pan=0.35, gain=0.5),
    ]
    two = lambda names: " ".join(f"{n}:2. {n}:2." for n in names.split())  # noqa: E731
    A_CH = two("Em A Em D Em A G Bm")
    B_CH = two("G D A Em G D Bm Bm")
    C_CH = two("Em D A Em Em A Em Bm")
    A = P("B4:4. E5:4.  F#5:2.  E5:4. C#5:4.  E5:2.  G5:4. F#5:4.  E5:4. B4:4.  A4:4. D5:4.  F#5:2.  "
          "G5:4. F#5:4.  E5:2.  C#5:4. E5:4.  A5:2.  B5:4. A5:4.  G5:4. D5:4.  E5:4. D5:4.  B4:2.")
    B = P("D5:4. G5:4.  B5:2.  A5:4. F#5:4.  D5:2.  E5:4. A5:4.  C#6:2.  B5:4. G5:4.  E5:2.  "
          "D5:4. G5:4.  D6:2.  C#6:4. A5:4.  F#5:2.  G5:4. F#5:4.  D5:4. B4:4.  C#5:2.  B4:2.")
    CLOSE = P("B5:4. G5:4.  E5:2.  A5:4. F#5:4.  D5:2.  E5:4. C#5:4.  A4:2.  B4:1.  r:1. r:1. r:1. r:1.")
    harp = Held(Fig(CRYSTAL_68, step=0.5, lo=40, vel=0.62, accent=1.0))
    drip = Held(Drips([(2.0, 0, "5"), (4.5, 0, "2")]))
    drip_b = Held(Drips([(1.0, 1, "r"), (2.5, 0, "5"), (5.0, 0, "3")]))
    secs = [
        Section(8, two("Em A Em D"), dict(harp=harp), levels={"harp": 1.1}),
        Section(8, two("Em A G Bm"), dict(harp=harp, box=drip), levels={"harp": 1.1}),
        Section(16, A_CH, dict(flute=A, harp=harp, box=drip)),
        Section(16, B_CH, dict(flute=B, harp=harp, box=drip_b)),
        Section(16, A_CH, dict(flute=A, harp=harp, box=drip_b)),
        Section(16, C_CH, dict(flute=CLOSE, harp=harp, box=drip)),
    ]
    return Song("cave", 228, 3, "E minor (Dorian; 6/8)", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.5, wet=0.4, damp=2800.0),
                reverb=dict(wet=0.2, rt60=2.4), drive=0.6,
                motif="crystal figure in the minor, in 6/8 (harp)", **SNES)


ALL = dict(dungeon=dungeon, cave=cave)
