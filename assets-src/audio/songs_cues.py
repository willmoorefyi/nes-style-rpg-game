"""Music tranche 9, the story cues (docs/MUSIC_PLAN.md 4, 8, 14): sad, tension, crystal.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  Cutscenes call them with a `music` step
(assets/data/cutscenes.yaml); `crystal` is also a sacred place's field track (assets/data/music-map.yaml).
See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Ev, P, Pad, Pattern, Section, Song, Track
from .songs_demo import CRYSTAL, SNES, Fig
from .songs_field import NAT_MINOR, PHRYGIAN, mode

LYDIAN = (0, 2, 4, 6, 7, 9, 11)


def times(p: Pattern, n: int) -> Pattern:
    """`p` played `n` times in a row."""
    out = p
    for _ in range(n - 1):
        out = out + p
    return out


# =========================================================================== SAD
def sad() -> Song:
    """A minor, 66 bpm, 3/4: a death, a loss, a tender scene.  The loss motif (MUSIC_PLAN 3.5) in 3/4: two quarters
    after a breath and a dotted half (C B, up to E | D C, down to A), then the same a fourth up, hanging on the
    dominant.  A piano alone states it over its own broken chords and a bass that steps down the scale (A G F E,
    D C B E); the oboe takes it over strings and a held fretless bass; then the oboe sings a falling line with the
    strings a third and a sixth below and comes back to the motif, which ends on the dominant's fifth and hands
    back to the piano.  No percussion.  Form: A 8 (piano alone), A' 8 (oboe, strings), B 8 = 24 bars, 65.5 s."""
    scale = tuple(sorted(set(mode(9, NAT_MINOR)) | {8}))             # A minor with the leading note G#
    tracks = [
        Track("tune", "s_piano", pan=0.1, gain=0.85, check=True),
        Track("piano", "s_piano", pan=0.25, gain=0.6, humanize=0.006),
        Track("left", "s_piano", pan=-0.1, gain=0.85),
        Track("oboe", "s_oboe", pan=-0.1, gain=0.62, check=True),
        Track("violins", "s_strings", pan=0.2, gain=0.44, check=True),
        Track("strings", "s_strings", pan=-0.2, gain=0.36),
        Track("bass", "s_fretless", gain=0.44),
    ]
    A = P("r:4 C5:4 B4:4  E5:2.  r:4 D5:4 C5:4  A4:2.  r:4 F5:4 E5:4  A5:2.  r:4 D5:4 F5:4  E5:2.")
    A2 = P("r:4 C5:4 B4:4  E5:2 D5:8 E5:8  r:4 D5:4 C5:4  A4:2.  r:4 F5:4 E5:4  A5:2 G5:4  F5:4 D5:4 B4:4  C5:4 B4:2")
    B = P("C6:2 A5:4  B5:2 G5:4  B5:4 G5:4 E5:4  A5:2.  r:4 F5:4 E5:4  A5:2.  r:4 D5:4 C5:4  B4:2.")
    B_UNDER = P("A5:2 F5:4  G5:2 D5:4  G5:4 E5:4 B4:4  E5:2.  r:4 D5:4 A4:4  E5:2.  r:4 B4:4 A4:4  G#4:2.")
    A_CH = "Am:2. Am/G:2. Dm/F:2. Am/E:2. Dm:2. Am/C:2. Bm7b5:2. E:2."
    B_CH = "F:2. G:2. Em:2. Am:2. Dm:2. Am/C:2. Bm7b5:2. E:2."
    piano = Arp([0, 1, 2, 3, 2, 1], step=0.5, lo=45, span=4, vel=0.55)
    left = Bass([(0, 2.9, "r")], unit=3.0, lo=40, vel=0.7)
    bass = Bass([(0, 2.9, "r")], unit=3.0, lo=40)
    pad = Pad(lo=57, count=2, vel=0.7)
    secs = [
        Section(8, A_CH, dict(tune=A, piano=piano, left=left)),
        Section(8, A_CH, dict(oboe=A2, piano=piano, strings=pad, bass=bass), levels={"piano": 0.85}),
        Section(8, B_CH, dict(oboe=B, violins=B_UNDER, piano=piano, strings=pad, bass=bass), levels={"piano": 0.85}),
    ]
    return Song("sad", 66, 3, "A minor", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.44, wet=0.34, damp=2800.0),
                reverb=dict(wet=0.18, rt60=2.0), drive=0.6,
                motif="loss motif (piano alone, then oboe; a fourth up in each answer)", **SNES)


# =========================================================================== TENSION
C_SHARP = 49                                                         # C#3: the pedal, and the first cell's root


def _unmaking_head(root: int, octaves=(0,)) -> Pattern:
    """One bar: the fiend motif's first three notes (MUSIC_PLAN 3.3: 1, up a tritone to b5, down to 4) from `root`
    in the motif's own dotted rhythm.  Marked deliberate: the cells leave the key by semitones."""
    def at(semis):
        return tuple(root + semis + 12 * o for o in octaves)
    return Pattern([Ev(0.0, 1.5, at(0), 0.85, True), Ev(1.5, 0.5, at(6), 0.8, True), Ev(2.0, 2.0, at(5), 0.85, True)], 4.0)


def _unmaking_long(root: int) -> Pattern:
    """Four bars: the same three notes as long tremolo notes (a bar, a bar, two bars)."""
    return Pattern([Ev(0.0, 4.0, (root,), 0.8, True), Ev(4.0, 4.0, (root + 6,), 0.8, True),
                    Ev(8.0, 8.0, (root + 5,), 0.85, True)], 16.0)


def tension() -> Song:
    """A C# pedal, 100 bpm, 4/4: a threat before a fight.  A timpani pulse in quarters on C# and a low piano
    ostinato in eighths (C# and its octave, the Phrygian D once a bar) run alone for two bars and never stop.  Over
    them a cell of four bars: the low piano strikes the fiend motif's first three notes (1, up a tritone, down to
    4) twice in the motif's dotted rhythm, and from the second cell tremolo strings hold the same three notes a
    bar each.  Every cell is a semitone higher (C#, D, Eb, E, F, F#) and a layer fuller: an open fifth under the
    first three, a diminished chord under the last three, the tremolo an octave up from the fourth, doubled by
    plain strings from the fifth, the piano in octaves and a timpani roll in the sixth.  Then the loop drops back
    to the pulse alone.  No tune, no kit.  Form: pulse 2, six cells of 4 = 26 bars, 62.4 s."""
    scale = mode(1, PHRYGIAN)
    tracks = [
        Track("line", "s_tremolo", pan=0.2, gain=0.5, check=True),
        Track("under", "s_strings", pan=-0.25, gain=0.4, check=True),
        Track("pad", "s_tremolo", pan=-0.1, gain=0.34),
        Track("low", "s_piano", pan=0.0, gain=0.9, check=True),
        Track("ost", "s_piano", pan=0.12, gain=0.45, humanize=0.002),
        Track("timp", "s_timpani", bus="dry", gain=1.1, humanize=0.002),
    ]
    PULSE = P("C#2:4@0.9 C#2:4@0.55 C#2:4@0.7 C#2:4@0.55")
    ROLL = Pattern([Ev(i * 0.25, 0.22, (37,), 0.4 + 0.04 * i) for i in range(16)], 4.0)
    OST = P("C#2:8 C#2:8 C#3:8 C#2:8 D2:8 C#2:8 C#3:8 C#2:8", 0.7)
    REST = Pattern([], 4.0)
    OPEN, DIM = "C#5:1 C#5:1 C#5:1 C#5:1", "C#dim:1 C#dim:1 C#dim:1 C#dim:1"
    pad = Pad(lo=49, count=2, vel=0.7)

    def cell(step, chords, line=None, under=None, octaves=(0,), roll=False, **levels):
        root = C_SHARP + step
        head = _unmaking_head(root, octaves)
        timp = times(PULSE, 3) + ROLL if roll else times(PULSE, 4)
        parts = dict(low=head + REST + head + REST, ost=times(OST, 4), timp=timp, pad=pad)
        if line is not None:
            parts["line"] = _unmaking_long(root + line)
        if under is not None:
            parts["under"] = _unmaking_long(root + under)
        return Section(4, chords, parts, levels=levels)

    secs = [
        Section(2, "C#5:1 C#5:1", dict(ost=times(OST, 2), timp=times(PULSE, 2)), levels={"timp": 0.7, "ost": 0.9}),
        cell(0, OPEN, timp=0.7, pad=0.6),
        cell(1, OPEN, line=12, timp=0.8, pad=0.7),
        cell(2, OPEN, line=12, timp=0.85, pad=0.85),
        cell(3, DIM, line=24, timp=0.9),
        cell(4, DIM, line=24, under=12, timp=0.95),
        cell(5, DIM, line=24, under=12, octaves=(-1, 0), roll=True),
    ]
    return Song("tension", 100, 4, "C# pedal (Phrygian, chromatic)", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.4, wet=0.3, damp=3000.0),
                reverb=dict(wet=0.14, rt60=1.6), drive=0.8,
                motif="fiend motif, first three notes, a semitone higher in every cell (low piano; tremolo strings)",
                **SNES)


# =========================================================================== CRYSTAL
def crystal() -> Song:
    """C Lydian, 60 bpm, 4/4: a crystal's chamber, a shrine.  The harp plays the crystal figure (MUSIC_PLAN 3.4:
    root, fifth, ninth, third, never the closed 1-2-3-5 run) in sixteenths, a bar a chord, over a choir pad and a
    held bass; the Lydian fourth is the D chord over the tonic.  A music box sings the main theme's first cell at
    twice its length (3 2 1, up to 5: E D | C, G), then a step higher on the supertonic as the theme does (F# E |
    D, A), and comes down.  In the second half the choir carries a slow line and the music box answers with the
    cell.  The longest echo of the score.  Form: A 8, B 8 = 16 bars, 64.0 s."""
    scale = mode(0, LYDIAN)
    tracks = [
        Track("harp", "s_harp", pan=-0.2, gain=0.5, humanize=0.003),
        # a music box keeps mechanical time: with no jitter its first note starts on the loop point, never just
        # before it (jittered early it wrapped to the file's last samples: a seam step of 0.94 of an ordinary one)
        Track("box", "s_musicbox", pan=0.3, gain=0.8, check=True, humanize=0.0),
        Track("voice", "s_choir", pan=0.1, gain=0.44, check=True),
        Track("choir", "s_choir", pan=-0.1, gain=0.3),
        Track("bass", "s_fretless", gain=0.4),
    ]
    CELL = "E6:2. D6:4  C6:2 G6:2"                                     # the theme's cell, augmented
    CELL_UP = "F#6:2. E6:4  D6:2 A6:2"                                 # and a step higher, as the theme's bars 3 and 4
    BOX_A = P(CELL + "  " + CELL_UP + "  G6:2. E6:4  B5:2 E6:2  D6:2. B5:4  A5:1")
    BOX_B = P("r:1  r:1  " + CELL + "  r:1  r:1  " + CELL_UP)
    VOICE = P("C5:2 E5:2  G5:2. F#5:4  F#5:1  E5:1  C5:2 E5:2  B4:2 D5:2  F#5:1  F#5:2 A5:2")
    A_CH = "C:1 C:1 D/C:1 D/C:1 Am:1 Em:1 G:1 D:1"
    B_CH = "Am:1 Em:1 D/C:1 C:1 Am:1 G:1 D/C:1 D:1"
    harp = Fig(CRYSTAL, step=0.25, lo=40, vel=0.62)
    bass = Bass([(0, 3.8, "r")], lo=36)
    secs = [
        Section(8, A_CH, dict(harp=harp, box=BOX_A, choir=Pad(lo=55, count=3, vel=0.6), bass=bass)),
        Section(8, B_CH, dict(harp=harp, voice=VOICE, box=BOX_B, choir=Pad(lo=55, count=2, vel=0.6), bass=bass),
                levels={"box": 0.85}),
    ]
    return Song("crystal", 60, 4, "C Lydian", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.5, wet=0.4, damp=2800.0),
                reverb=dict(wet=0.22, rt60=2.6), drive=0.6,
                motif="crystal figure (harp); main theme cell, augmented (music box)", **SNES)


ALL = dict(sad=sad, tension=tension, crystal=crystal)
