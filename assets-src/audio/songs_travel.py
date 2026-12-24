"""Music tranche 5, travel (docs/MUSIC_PLAN.md 4, 8): overworld, ship, airship.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The songs these ids played before are kept,
unregistered, in songs_legacy_travel.py.  The key-item fanfare is songs_jingles.py.  See songs_field.py for the
note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, Ev, P, Pad, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import MAJOR, mode
from .songs_front import THEME_1, THEME_2


# =========================================================================== OVERWORLD
def overworld() -> Song:
    """C major, 112 bpm, 4/4: the main theme varied, over a bass that walks root and fifth in quarters.  The strings
    sing it (the cell E D C, up to G, kept; its landings turned upward, its second half on F, Bb and A minor) and a
    horn answers in every fourth bar; the middle turns to A minor on the party motif in sequence (A B E C on the
    flute, then on F, G and C), the strings take it up and walk back to the dominant; the reprise is the theme's
    eight bars with the flute an octave above.  Form: intro 2 (once), A 16, B 16, A' 8 = 42 bars; the loop is 40
    bars, 85.7 s."""
    scale = mode(0, MAJOR)
    sc = set(scale)
    tracks = [
        Track("strings", "s_strings", pan=-0.1, gain=0.56, check=True),
        Track("horn", "s_horn", pan=-0.35, gain=0.4, check=True),
        Track("flute", "s_flute", pan=0.25, gain=0.5, check=True),
        Track("harp", "s_harp", pan=0.35, gain=0.42),
        Track("pad", "s_strings", pan=0.15, gain=0.26),
        Track("bass", "s_fretless", gain=0.42),
        Track("drums", "kit", bus="dry", gain=0.42),
    ]
    A1 = P("E5:4. D5:8 C5:4 G5:4  A5:2 G5:8 A5:8 C6:4  F5:4. E5:8 D5:4 A5:4  G5:2. r:4  "
           "E5:4. D5:8 C5:4 G5:4  C6:2 B5:8 A5:8 G5:8 A5:8  G5:4 E5:8 G5:8 F5:4. D5:8")
    A = (A1 + P("E5:2. r:4  "
                "A5:4. G5:8 F5:4 C6:4  D6:2. C6:8 Bb5:8  C6:4. B5:8 A5:4 E6:4  D6:2. r:4  "
                "E6:4. D6:8 C6:4 G5:4  A5:4. G5:8 F5:4 A5:4  D5:4 F5:8 A5:8 G5:4. B4:8  C5:1"))
    A_HORN = P("G4:2 E4:2  F4:2 A4:2  A4:2 F4:2  r:4 G4:8 A4:8 B4:4 D5:4  "
               "G4:2 E4:2  E4:2 F4:2  E4:2 D4:2  r:4 C4:8 D4:8 E4:4 G4:4  "
               "C4:2 F4:2  F4:2 D4:2  E4:2 A4:2  r:4 D4:8 E4:8 G4:4 B4:4  "
               "G4:2 E4:2  F4:2 C4:2  D4:2 F4:2  E4:1")
    SEQ = P("A5:8 B5:8 E6:4 C6:2  F5:8 G5:8 C6:4 A5:2  G5:8 A5:8 D6:4 B5:2  C6:8 D6:8 G6:4 E6:2")
    WALK = P("A5:4. G5:8 F5:4 A5:4  G5:2 E5:4 G5:4  F5:4. E5:8 D5:4 F5:4  D5:2 G5:4 B5:4")
    B_FLUTE = (SEQ + P("F6:2 E6:4 C6:4  D6:2 C6:4 A5:4  B5:2 G#5:4 B5:4  A5:2. r:4  "
                       "E6:1  C6:1  D6:1  E6:2 G6:2") + WALK.shift_scale(2, sc))    # a third above the strings
    B_STR = P("r:1 r:1 r:1 r:1  A4:2 C5:2  A4:2 F4:2  G#4:1  A4:2. r:4") + SEQ.transpose(-12) + WALK
    B_HORN = P("E4:1  F4:1  D4:1  E4:1  F4:1  F4:1  E4:1  E4:2. r:4  "
               "C4:1  C4:1  B3:1  C4:1  C4:2 F4:2  E4:2 C4:2  D4:1  D4:2 G4:2")
    CLOSE = A1 + P("C5:2 G5:4 D5:4")
    C_HORN = P("G4:2 E4:2  F4:2 A4:2  A4:2 F4:2  r:4 G4:8 A4:8 B4:4 D5:4  G4:2 E4:2  E4:2 F4:2  E4:2 D4:2  E4:2 D4:2")
    I_CH = "F:1 G:1"
    A_CH = "C:1 F:1 Dm:1 Gsus4:2 G:2 C:1 Am:2 F:2 C:2 G7:2 C:1 F:1 Bb:1 Am:1 Gsus4:2 G:2 C:1 F:1 Dm7:2 G7:2 C:1"
    B_CH = "Am:1 F:1 G:1 C:1 F:1 Dm:1 E:1 Am:1 Am:1 F:1 G:1 C:1 F:1 C:1 Dm:1 Gsus4:2 G:2"
    C_CH = "C:1 F:1 Dm:1 Gsus4:2 G:2 C:1 Am:2 F:2 C:2 G7:2 C:2 G:2"
    walk = Bass([(0, .9, "r"), (1, .9, "5"), (2, .9, "8"), (3, .9, "5")], lo=36)
    broad = Bass([(0, 1.4, "r"), (1.5, .45, "r"), (2, .9, "5"), (3, .9, "8")], lo=36)
    harp = Arp([0, 2, 1, 2, 3, 2, 1, 2], step=0.5, lo=52, span=5, vel=0.55)
    pad = Pad(lo=55, count=2, vel=0.7)
    # a soft march; the downbeat is only ghosted (no hard stick attack on the loop point), the fourth bar ruffs
    march = dict(s="o...x.oox...x.oo")
    ruff = dict(s="o...x.oox.ooxxxX")
    drums = Drums(march, fill=ruff, fill_every=4)
    secs = [
        Section(2, I_CH, dict(horn=P("C4:2 F4:2  G4:2. r:4"), harp=harp, bass=walk, drums=drums), levels={"harp": 1.15}),
        Section(16, A_CH, dict(strings=A, horn=A_HORN, harp=harp, pad=pad, bass=walk, drums=drums)),
        Section(16, B_CH, dict(flute=B_FLUTE, strings=B_STR, horn=B_HORN, harp=harp, bass=broad, drums=drums),
                levels={"strings": 0.9, "horn": 0.85}),
        Section(8, C_CH, dict(strings=CLOSE, flute=CLOSE.transpose(12), horn=C_HORN, harp=harp, pad=pad, bass=walk,
                              drums=drums), levels={"strings": 1.08, "flute": 0.7}),
    ]
    return Song("overworld", 112, 4, "C major (B section in A minor)", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.38, wet=0.28, damp=3200.0),
                reverb=dict(wet=0.13, rt60=1.4), drive=0.7,
                motif="main theme varied (strings, A); party motif in sequence (flute, then strings, B)",
                intro_bars=2, **SNES)


# =========================================================================== SHIP
def ship() -> Song:
    """D major, 6/8 at a dotted quarter of 108 (written as 3/4 at 162: an eighth is `:8`, a dotted quarter `:4.`).
    The second phrase of the main theme (its bars 5 to 8: F# E D, up to A, the octave, and the walk home) on the
    horn (an octave under the written line) over a rocking root and fifth and a harp in waves; the answer turns Mixolydian (the cell on C major), the
    strings take a broad middle, then horn and strings sing the phrase in octaves.  Snare rolls into each section
    and a crash on the swell.  Form: A 16, B 8, A' 16, B 8, A'' 16 = 64 bars, 71.1 s, the whole file loops."""
    scale = mode(2, MAJOR)
    tracks = [
        Track("horn", "s_horn", pan=-0.15, gain=0.56, check=True),
        Track("strings", "s_strings", pan=0.2, gain=0.5, check=True),
        Track("harp", "s_harp", pan=0.35, gain=0.44),
        Track("pad", "s_strings", pan=-0.3, gain=0.26),
        Track("bass", "s_fretless", gain=0.42),
        Track("drums", "kit", bus="dry", gain=0.52),
    ]
    PHRASE = "F#5:4 E5:8 D5:4 A5:8  D6:2 C#6:8 B5:8  A5:4 G5:8 F#5:4 E5:8  "
    A = P(PHRASE + "D5:2.  "
          "E5:4 D5:8 C5:4 G5:8  B5:2 A5:8 G5:8  F#5:4 G5:8 A5:4 D6:8  C#6:4. A5:4.  "
          + PHRASE + "F#5:2.  "
          "B5:4 A5:8 G5:4 D6:8  A5:2 F#5:8 A5:8  G5:4 F#5:8 E5:4 C#5:8  D5:2.")
    A_STR = P("r:2. r:2. r:2. r:4. F#5:8 A5:8 D6:8  r:2. r:2. r:2. r:4. E5:8 A5:8 C#6:8  "
              "r:2. r:2. r:2. r:4. D5:8 F#5:8 B5:8  r:2. r:2. r:2. r:4. F#5:8 A5:8 D6:8")
    B = P("D6:4. B5:4.  A5:4. F#5:4 A5:8  G5:4. B5:4.  A5:2.  "
          "B5:4 C#6:8 D6:4 B5:8  A5:4 B5:8 A5:4 F#5:8  G5:4 A5:8 G5:4 E5:8  E5:4 A5:8 C#6:4 E6:8")
    B_HORN = P("B3:2.  A3:2.  B3:2.  C#4:2.  D4:2.  D4:2.  C4:2.  C#4:4. E4:4.")
    HORN = A.transpose(-12)                                         # F#4 E4 D4, up to A4: the horn's own register
    A_CH = ("D:2. Bm:4. G:4. D:4. A7:4. D:2. C:2. G:2. D:2. A:2. "
            "D:2. Bm:4. G:4. D:4. A7:4. Bm:2. G:2. D:2. Em:4. A7:4. D:2.")
    B_CH = "G:2. D:2. Em:2. A:2. G:2. D:2. C:2. A:2."
    rock = Bass([(0, 1.4, "r"), (1.5, 1.4, "5")], unit=3.0, lo=38)
    waves = Arp([0, 1, 2, 3, 2, 1], step=0.5, lo=57, span=5, vel=0.55)
    pad = Pad(lo=54, count=2, vel=0.7)
    # twelve steps a bar; the two pulses of 6/8 are steps 0 and 6.  The downbeat is only ghosted (the loop point).
    sway = dict(s="o.....x...o.")
    roll = dict(s="o.....ooooxX")
    drums = Drums(sway, fill=roll, fill_every=8)
    swell = Drums(sway, fill=roll, fill_every=8, crash_first=True)
    base = dict(harp=waves, bass=rock)
    secs = [
        Section(16, A_CH, {**base, "horn": HORN, "pad": pad, "drums": drums}),
        Section(8, B_CH, {**base, "strings": B, "horn": B_HORN, "drums": drums}, levels={"horn": 0.7}),
        Section(16, A_CH, {**base, "horn": HORN, "strings": A_STR, "pad": pad, "drums": swell}, levels={"strings": 0.8}),
        Section(8, B_CH, {**base, "strings": B, "horn": B_HORN, "drums": drums}, levels={"horn": 0.7}),
        Section(16, A_CH, {**base, "horn": HORN, "strings": A, "pad": pad, "drums": swell},
                levels={"horn": 1.08, "strings": 0.75}),
    ]
    return Song("ship", 162, 3, "D major (6/8, Mixolydian turns)", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.36, wet=0.28, damp=3200.0),
                reverb=dict(wet=0.14, rt60=1.5), drive=0.7,
                motif="main theme, second phrase (horn; horn and strings in octaves)", **SNES)


# =========================================================================== AIRSHIP
class Ostinato:
    """The airship's string figure: sixteenths whose pitch changes in the party motif's rhythm (MUSIC_PLAN 3.2: two
    short notes, one twice as long, one four times), on the motif's degrees 1 2 5 3 of each chord, every half bar;
    the motif's four onsets are accented."""

    STEPS = ((0, 1.2), (2, 1.0), (7, 1.1), (7, 0.8), (None, 1.1), (None, 0.75), (None, 0.85), (None, 0.75))

    def __init__(self, lo=59, vel=0.6):
        self.lo, self.vel = lo, vel

    def gen(self, ctx):
        out = []
        for s, d, c in ctx.chords:
            root = self.lo + ((c.root - self.lo) % 12)
            for i in range(int(round(d / 0.25))):
                semis, accent = self.STEPS[i % 8]
                note = root + (c.intervals[1] if semis is None else semis)
                out.append(Ev(s + i * 0.25, 0.22, (note,), self.vel * accent))
        return out


def airship() -> Song:
    """E major, 152 bpm, 4/4, lifting to F# major: the main theme at its most triumphant.  A string ostinato in
    sixteenths (`Ostinato`: the party motif's rhythm and degrees) starts alone; the trumpet states the theme's eight
    bars and a second strain of its cell rising by leaps (on A, on F# minor), the strings lead a middle that climbs
    to C# major, and the theme returns a tone higher with the strings an octave below, turning home through A and
    B7.  Slap bass in driving eighths, brass stabs off the beat, the full kit.  The scale checked is E major and
    F# major together.  Form: intro 4 (once: the ostinato
    and the hat for two bars, then bass, stabs and a fill), A 16, B 8, A' 16 (F#) = 44 bars; the loop is 40 bars, 63.2 s."""
    scale = tuple(sorted(set(mode(4, MAJOR)) | set(mode(6, MAJOR))))
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.6, check=True),
        Track("harm", "s_strings", pan=-0.3, gain=0.44, check=True),
        Track("ost", "s_strings", pan=0.3, gain=0.52, gate=0.9, humanize=0.002),
        Track("stab", "s_brass", pan=-0.15, gain=0.5, gate=0.9),
        Track("bass", "s_slap", gain=0.6, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.5),
    ]
    theme = (P(THEME_1) + P(THEME_2)).transpose(-3)                 # G#5 F#5 E5, up to B5: the cell on E
    STRAIN = P("C#6:4. B5:8 A5:4 E6:4  G#5:2 B5:4 E6:4  A5:4. G#5:8 F#5:4 C#6:4  F#5:2 B5:4 D#6:4  "
               "E6:2 C#6:4 E6:4  B5:2. G#5:4")
    A = theme + STRAIN + P("A5:4 C#6:4 B5:4 D#6:4  E6:1")
    A_UP = (theme + STRAIN).transpose(2) + P("C#6:2 E6:4 A5:4  F#5:4 A5:4 B5:4 D#6:4")
    B_STR = P("G#5:2. E5:4  A5:2. E5:4  B5:2. G#5:4  F#5:2 B5:4 D#6:4  r:1 r:1 r:1 r:1")
    B_LEAD = P("r:1 r:1 r:1 r:1  E6:2 C#6:4 G#5:4  C#6:2 A5:4 E6:4  D#6:2 B5:4 F#6:4  F6:1")
    A_CH = "E:1 A:1 F#m:1 Bsus4:2 B:2 E:1 C#m:2 A:2 E:2 B7:2 E:1 A:1 E:1 F#m:1 B:1 A:1 E:1 F#m7:2 B7:2 E:1"
    B_CH = "C#m:1 A:1 E:1 B:1 C#m:1 A:1 B:1 C#:1"
    U_CH = "F#:1 B:1 G#m:1 C#sus4:2 C#:2 F#:1 D#m:2 B:2 F#:2 C#7:2 F#:1 B:1 F#:1 G#m:1 C#:1 B:1 F#:1 A:1 B7:1"
    drive = Bass([(0, .45, "r"), (.5, .45, "r"), (1, .45, "8"), (1.5, .45, "r"),
                  (2, .45, "r"), (2.5, .45, "5"), (3, .45, "8"), (3.5, .45, "5")], lo=40)
    ost = Ostinato(lo=59)
    stab = Stab([(.5, .3), (1.5, .3), (3, .3)], lo=59, count=2, vel=0.75)
    hats = Drums(dict(h="x.x.x.x.x.x.x.x."))
    d_in = Drums(dict(k="x.......x.......", h="x.x.x.x.x.x.x.x."), fill=dict(k="x...x...x.x.....", s="....x...x.x.xxxx"),
                 fill_every=2)
    d_main = dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x.")
    d_fill = dict(k="x.......x.......", s="....x.....x.xxxx", h="x.x.x.x.x.......", **{"1": "........x.x....."})
    drums = Drums(d_main, fill=d_fill, fill_every=4, crash_first=True)
    secs = [
        Section(2, "E:1 E:1", dict(ost=ost, drums=hats), levels={"ost": 1.25}),
        Section(2, "A:1 B:1", dict(ost=ost, bass=drive, stab=stab, drums=d_in), levels={"ost": 1.1, "stab": 0.8}),
        Section(16, A_CH, dict(lead=A, ost=ost, stab=stab, bass=drive, drums=drums)),
        Section(8, B_CH, dict(harm=B_STR, lead=B_LEAD, ost=ost, stab=stab, bass=drive, drums=drums),
                levels={"harm": 1.2}),
        Section(16, U_CH, dict(lead=A_UP, harm=A_UP.transpose(-12), ost=ost, stab=stab, bass=drive, drums=drums),
                levels={"lead": 1.08}),
    ]
    return Song("airship", 152, 4, "E major, lifting to F# major", scale, tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.22, damp=3600.0),
                reverb=dict(wet=0.08, rt60=0.9), drive=0.85,
                motif="party motif's rhythm and degrees (string ostinato); main theme, triumphant (trumpet)",
                intro_bars=4, **SNES)


ALL = dict(overworld=overworld, ship=ship, airship=airship)
