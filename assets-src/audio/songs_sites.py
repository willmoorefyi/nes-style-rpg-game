"""Music tranche 8 (docs/MUSIC_PLAN.md 4, 8 and 13), the Classic sites: site_grave (crypts, barrows, the haunted
castle), site_wild (woods, mires, oases, eyries) and site_works (mines, mills, towers, vaults, wrecks).

Original compositions on the plan's motifs (MUSIC_PLAN 3), on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  Which site plays which is the table of the plan's
section 13 and the rows of assets/data/music-map.yaml.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, Ev, P, Pad, Section, Song, Stab, Track
from .songs_caves import DORIAN
from .songs_demo import SNES
from .songs_field import NAT_MINOR, mode
from .songs_front import Held


# =========================================================================== SITE_GRAVE
def site_grave() -> Song:
    """G minor, 80 bpm, 3/4: a slow, bare waltz for the dead.  A pipe organ states the loss motif (MUSIC_PLAN 3.5:
    Bb A, up to D | C Bb, down to G; in 3/4 each of its bars is two) over a plucked bass on the downbeat and
    pizzicato on two and three.  The second time a pizzicato line takes the motif an octave up over the organ's
    falling long notes and the choir.  In the middle the organ leaps the fiend motif's tritone (G up to Db, sinking
    to C).  The close is the motif alone, plucked, and it does not reach home: it stops a step above the tonic on
    the dominant, and the loop begins it again.  No percussion.
    Form: A 8, A' 8, B 8, close 4 = 28 bars, 63.0 s, the whole file loops."""
    scale = mode(7, NAT_MINOR)
    tracks = [
        Track("organ", "s_pipeorgan", pan=-0.1, gain=0.5, check=True),
        Track("tune", "s_pizz", pan=0.2, gain=1.2, check=True),
        Track("choir", "s_choir", pan=0.0, gain=0.44),
        Track("pizz", "s_pizz", pan=0.3, gain=0.95),
        Track("bass", "s_pizz", pan=-0.15, gain=1.1),
    ]
    A = P("Bb4:2 A4:4  D5:2.  C5:2 Bb4:4  G4:2.  G4:4 Bb4:4 Eb5:4  D5:2 C5:4  A4:2 F#4:4  D5:2.")
    A2 = P("Bb5:4 A5:4 G5:8 A5:8  D6:2 Bb5:4  C6:4 Bb5:4 G5:8 Eb5:8  G5:2.  "
           "G5:4 Bb5:4 Eb6:4  D6:4 C6:4 G5:4  A5:4 F#5:4 A5:4  G5:2.")
    UNDER = P("G4:2.  F4:2.  Eb4:2.  D4:2.  Eb4:2.  Eb4:2.  D4:2.  D4:2.")
    B = P("Eb5:2 D5:4  Bb4:2 G4:4  C5:2 Eb5:4  D5:2.  G4:2 Db5!:4  C5:2.  Eb5:2 C5:4  D5:2 F#4:4")
    CLOSE = P("Bb4:2 A4:4  D5:2.  C5:2 Bb4:4  A4:2.")
    A_CH = "Gm:2. Gm:2. Cm:2. Gm:2. Eb:2. Cm:2. D:2. D:2."
    A2_CH = "Gm:2. Gm:2. Cm:2. Gm:2. Eb:2. Cm:2. D:2. Gm:2."
    B_CH = "Eb:2. Eb:2. Cm:2. D:2. Gm:2. Gm:2. Cm:2. D:2."
    C_CH = "Gm:2. Gm:2. Cm:2. D:2."
    bass = Bass([(0, 1.4, "r")], unit=3.0, lo=36)
    off = Stab([(1, .4), (2, .4)], unit=3.0, lo=55, count=2, vel=0.6)
    choir = Pad(lo=55, count=2, vel=0.7)
    secs = [
        Section(8, A_CH, dict(organ=A, pizz=off, bass=bass)),
        Section(8, A2_CH, dict(tune=A2, organ=UNDER, choir=choir, pizz=off, bass=bass), levels={"organ": 0.8}),
        Section(8, B_CH, dict(organ=B, choir=choir, pizz=off, bass=bass)),
        Section(4, C_CH, dict(tune=CLOSE, choir=choir, bass=bass), levels={"choir": 0.8}),
    ]
    return Song("site_grave", 80, 3, "G minor (3/4)", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.46, wet=0.36, damp=2600.0),
                reverb=dict(wet=0.2, rt60=2.4),
                motif="loss motif (organ, then pizzicato; the close stops short of the tonic); the fiend motif's "
                      "tritone (organ, the middle)", **SNES)


# =========================================================================== SITE_WILD
def site_wild() -> Song:
    """E Dorian, 6/8 (a dotted quarter = 108, written as quarter = 162 in bars of three): the wild places.  A flute
    and an oboe talk in two-bar turns over a harp, a fretless bass on root and fifth and three hand drums (the
    kit's toms).  The flute opens on the party motif in the mode (1 2 5 3 on E minor: E F# B G) and answers itself
    with the same four notes on the Dorian major fourth (A B E C#); the oboe replies below, then leads while the
    flute replies above.  In the middle they play together, then pass the motif up a sequence (E minor, G, A, B
    minor) a bar each.  Form: A 8, A' 8, B 8, B' 8, A 8, A' 8, turn 8 = 56 bars, 62.2 s, the whole file loops."""
    scale = mode(4, DORIAN)
    tracks = [
        Track("flute", "s_flute", pan=0.2, gain=0.56, check=True),
        Track("oboe", "s_oboe", pan=-0.2, gain=0.56, check=True),
        Track("harp", "s_harp", pan=-0.35, gain=0.46),
        Track("bass", "s_fretless", gain=0.44),
        Track("drums", "kit", bus="dry", gain=0.2),
    ]
    R2 = "r:2. r:2.  "
    A_FL = P("E5:8 F#5:8 B5:8 G5:4.  A5:4 B5:8 C#6:4 A5:8  " + R2 +
             "E5:8 F#5:8 B5:8 G5:4.  A5:8 B5:8 E6:8 C#6:4.  " + R2)
    A_OB = P(R2 + "B4:4. G4:8 F#4:8 E4:8  F#4:4. A4:4.  " + R2 + "D5:4 C#5:8 A4:4 F#4:8  E4:2.")
    A2_OB = P("E4:8 F#4:8 B4:8 G4:4.  A4:4 C#5:8 E5:4 C#5:8  " + R2 +
              "E4:8 F#4:8 B4:8 G4:4.  A4:8 B4:8 E5:8 C#5:4.  " + R2)
    A2_FL = P(R2 + "D6:4 B5:8 G5:4 B5:8  A5:4. F#5:4.  " + R2 + "F#5:4 B5:8 D6:4 B5:8  B5:2.")
    B_FL = P("G5:4. B5:4.  A5:4 F#5:8 D5:4 F#5:8  E5:4. A5:4.  G5:4 F#5:8 E5:4.  "
             "G5:4. D6:4.  D6:4 A5:8 F#5:4 A5:8  C#6:4. E6:4.  D6:4 B5:8 F#5:4.")
    B_OB = P("B4:2.  A4:2.  C#5:2.  B4:2.  D5:2.  D5:2.  E5:2.  D5:2.")
    B2_FL = P("E5:8 F#5:8 B5:8 G5:4.  r:2.  A5:8 B5:8 E6:8 C#6:4.  r:2.  "
              "E6:4 D6:8 B5:4 G5:8  r:2.  C#6:4 B5:8 A5:4 E5:8  F#5:2.")
    B2_OB = P("r:2.  G4:8 A4:8 D5:8 B4:4.  r:2.  B4:8 C#5:8 F#5:8 D5:4.  "
              "r:2.  D5:4 B4:8 G4:4 B4:8  r:2.  D5:2.")
    T_FL = P("B5:2.  r:2.  B5:4. C#6:4.  r:2.  D6:4. B5:4.  A5:4. F#5:4.  F#5:2.  r:2.")
    T_OB = P("r:2.  E5:4. C#5:4.  r:2.  E5:4 C#5:8 A4:4.  B4:2.  A4:2.  r:2.  F#4:4. B4:4.")
    A_CH = "Em:2. A:2. Em:2. D:2. Em:2. A:2. D:2. Em:2."
    A2_CH = "Em:2. A:2. G:2. D:2. Em:2. A:2. Bm:2. Em:2."
    B_CH = "G:2. D:2. A:2. Em:2. G:2. D:2. A:2. Bm:2."
    B2_CH = "Em:2. G:2. A:2. Bm:2. Em:2. G:2. A:2. Bm:2."
    T_CH = "Em:2. A:2. Em:2. A:2. G:2. D:2. Bm:2. Bm:2."
    harp = Arp([0, 2, 1, 3, 2, 1], step=0.5, lo=52, span=5, vel=0.56)
    bass = Bass([(0, 1.4, "r"), (1.5, 1.3, "5")], unit=3.0, lo=40)
    hand = Drums({"3": "x.........o.", "2": "......x.....", "1": "....o...o..."},
                 fill={"3": "x.....x.....", "2": "..o.....x...", "1": "....o.....x."}, fill_every=8)
    base = dict(harp=harp, bass=bass, drums=hand)
    secs = [
        Section(8, A_CH, {**base, "flute": A_FL, "oboe": A_OB}),
        Section(8, A2_CH, {**base, "flute": A2_FL, "oboe": A2_OB}),
        Section(8, B_CH, {**base, "flute": B_FL, "oboe": B_OB}, levels={"oboe": 0.8}),
        Section(8, B2_CH, {**base, "flute": B2_FL, "oboe": B2_OB}),
        Section(8, A_CH, {**base, "flute": A_FL, "oboe": A_OB}),
        Section(8, A2_CH, {**base, "flute": A2_FL, "oboe": A2_OB}),
        Section(8, T_CH, {**base, "flute": T_FL, "oboe": T_OB}, levels={"flute": 0.85, "oboe": 0.85}),
    ]
    return Song("site_wild", 162, 3, "E Dorian (6/8)", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.38, wet=0.3, damp=3200.0),
                reverb=dict(wet=0.14, rt60=1.4),
                motif="party motif in the mode (flute bar 1, on the Dorian fourth in bar 6; in sequence in B')",
                **SNES)


# =========================================================================== SITE_WORKS
class Cog:
    """A broken-chord figure with holes: (octave, degree) steps from the chord's root as `songs_demo.Fig` writes
    them ('r', '2' the ninth, '3' the chord's own third, '5'), or None for a step that is left out.  One step
    every sixteenth, starting again on each chord."""

    def __init__(self, steps, lo=45, vel=0.6, accent=1.15):
        self.steps, self.lo, self.vel, self.accent = steps, lo, vel, accent

    def gen(self, ctx):
        out = []
        for s, d, c in ctx.chords:
            root = self.lo + ((c.root - self.lo) % 12)
            semis = {"r": 0, "2": 2, "3": c.intervals[1], "5": 7}
            for i in range(int(round(d / 0.25))):
                step = self.steps[i % len(self.steps)]
                if step is not None:
                    v = self.vel * (self.accent if i % 4 == 0 else 1.0)
                    out.append(Ev(s + i * 0.25, 0.22, (root + 12 * step[0] + semis[step[1]],), v))
        return out


# The crystal figure's even sixteenths (MUSIC_PLAN 3.4) with every third step knocked out: the pizzicato plays the
# figure's notes (root, fifth, ninth, third) on eleven steps of a bar, the music box strikes in the five holes.  Three
# against four: the holes fall on a different part of each beat, like a wheel with a missing tooth.
WHEEL = [(0, "r"), (0, "5"), (1, "2"), None, (1, "3"), (1, "5"), None, (1, "2"),
         (1, "3"), None, (0, "5"), (1, "2"), None, (0, "5"), (0, "r"), None]
TEETH = [None, None, None, (2, "5"), None, None, (3, "r"), None,
         None, (3, "3"), None, None, (3, "2"), None, None, (2, "5")]


def site_works() -> Song:
    """B minor, 120 bpm, 4/4: a machine that still runs.  The crystal figure's rhythm, broken: its sixteenths with
    every third one missing on the pizzicato, and a music box striking in the holes (`WHEEL`, `TEETH`).  Under it
    a slap bass turns a two-bar ostinato, with a closed hat and a rim.  The machine runs alone for four bars; a
    low oboe enters late with long notes, sings a wider second strain, and leaves before the end; in the middle
    the music box stops and the oboe is alone over the wheel.
    Form: machine 4, A 8, A' 8, B 8, machine 4 = 32 bars, 64.0 s, the whole file loops."""
    scale = mode(11, NAT_MINOR)
    tracks = [
        Track("oboe", "s_oboe", pan=-0.1, gain=0.6, check=True),
        Track("pizz", "s_pizz", pan=-0.3, gain=0.8, humanize=0.001),
        Track("box", "s_musicbox", pan=0.3, gain=0.75, humanize=0.001),
        Track("bass", "s_slap", gain=0.75, humanize=0.002),
        Track("perc", "kit", bus="dry", gain=0.7),
    ]
    A = P("B4:2. A4:8 F#4:8  F#4:1  G4:2. F#4:8 D4:8  D4:2. r:4  "
          "E4:2. F#4:8 G4:8  B4:2 G4:2  A4:2. G4:8 E4:8  C#4:2. r:4")
    A2 = P("B4:4 D5:4 F#5:2  E5:4 D5:4 B4:2  G4:4 B4:4 D5:2  E5:4 D5:4 B4:2  "
           "E4:4 G4:4 B4:2  A4:4 G4:4 E4:2  A4:4 C#5:4 E5:2  E5:2. r:4")
    B = P("F#5:2 D5:2  A4:2. r:4  E5:2 C#5:2  A4:2. r:4  D5:2 B4:2  F#4:2. B4:4  D5:4 B4:4 G4:4 B4:4  A4:2 G4:2")
    M_CH = "Bm:1 Bm:1 Bm:1 Bm:1"
    A_CH = "Bm:1 Bm:1 G:1 G:1 Em:1 Em:1 A:1 A:1"
    B_CH = "D:1 D:1 A:1 A:1 Bm:1 Bm:1 G:1 G:1"
    T_CH = "Em:1 Em:1 A:1 A:1"
    wheel = Cog(WHEEL, vel=0.62)
    teeth = Cog(TEETH, vel=0.6, accent=1.0)
    turn = Held(Bass([(0, .4, "r"), (0.75, .2, "r"), (1.5, .4, "8"), (2.5, .4, "r"), (3, .4, "5"), (3.5, .4, "8"),
                      (4, .4, "r"), (4.75, .2, "r"), (5.5, .4, "8"), (6.5, .4, "5"), (7, .4, "3"), (7.5, .4, "2")],
                     unit=8.0, lo=35))
    perc = Drums(dict(h="x.o.x.o.x.o.x.o.", r="....x.......x..x"),
                 fill=dict(h="x.o.x.o.x.o.xxxx", r="....x.....x.x.x."), fill_every=4)
    base = dict(pizz=wheel, bass=turn, perc=perc)
    secs = [
        Section(4, M_CH, {**base, "box": teeth}, levels={"box": 0.8}),
        Section(8, A_CH, {**base, "box": teeth, "oboe": A}),
        Section(8, A_CH, {**base, "box": teeth, "oboe": A2}),
        Section(8, B_CH, {**base, "oboe": B}),
        Section(4, T_CH, {**base, "box": teeth}),
    ]
    return Song("site_works", 120, 4, "B minor", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.32, wet=0.24, damp=3200.0),
                reverb=dict(wet=0.1, rt60=1.1),
                motif="crystal figure's rhythm, broken (pizzicato and music box, every bar)", **SNES)


ALL = dict(site_grave=site_grave, site_wild=site_wild, site_works=site_works)
