"""Music tranche 7, the end (docs/MUSIC_PLAN.md 4, 8, 16): ending.

An original medley on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  Each section has its own tempo (`Section.bpm`).  The
song this id played before is kept, unregistered, in songs_legacy_heights.py.  See songs_field.py for the notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_demo import CRYSTAL, SNES, Fig
from .songs_field import MAJOR, mode
from .songs_front import THEME_1, THEME_2

# The loss motif (MUSIC_PLAN 3.5) in E minor: b3 2, up to 5 | 4 b3, down to 1.
LOSS = "G5:4 F#5:4 B5:2  A5:4 G5:4 E5:2"
# The same two bars in G major: 3 2, up to 5 | 4 3, down to 1.  The step down now leads home: the motif resolved.
LOSS_RESOLVED = "B5:4 A5:4 D6:2  C6:4 B5:4 G5:2"
# The party motif (3.2) in sequence: 1 2 5 3 on C, A minor, F and G.
PARTY_SEQ = "C5:8 D5:8 G5:4 E5:2  A4:8 B4:8 E5:4 C5:2  F5:8 G5:8 C6:4 A5:2  G5:8 A5:8 D6:4 B5:2"


def ending() -> Song:
    """A medley for the end card and the epilogue, 148.5 s; it plays through and the whole file loops.

    1  E minor, 80: a piano alone on the loss motif, hanging on the dominant.                               8 bars
    2  E minor to G major, 80: the flute takes the motif, and answers it in the major (`LOSS_RESOLVED`: the
       step down reaches home); strings come in under it.                                                    8 bars
    3  C major, 88: the party motif in sequence on the strings over the harp's crystal figure; the bass
       enters; a horn leads the turn to D.                                                                    8 bars
    4  G major, 80: the crystal figure alone with the choir, as the title opens.                              4 bars
    5  G major, 92: the main theme on flute and strings in octaves over a horn line and a soft march.         8 bars
    6  G major, 88: the main theme in full: trumpet and strings in octaves, horn, choir, walking bass,
       timpani, a crash on each half and a snare roll between them.                                           8 bars
    7  G major, 80: the party motif on the music box, then the theme's cell at half speed on the piano
       (3 2 1, up to 5) and a held G major chord.                                                             8 bars
    The scale checked is G major and C major together (section 3 has F, the others F#)."""
    scale = tuple(sorted(set(mode(7, MAJOR)) | set(mode(0, MAJOR))))
    tracks = [
        Track("piano", "s_piano", pan=-0.05, gain=0.8, check=True),
        Track("keys", "s_piano", pan=-0.2, gain=0.42),
        Track("flute", "s_flute", pan=0.15, gain=0.64, check=True),
        Track("strings", "s_strings", pan=0.1, gain=0.54, check=True),
        Track("horn", "s_horn", pan=-0.3, gain=0.46, check=True),
        Track("lead", "s_trumpet", pan=0.05, gain=0.56, check=True),
        Track("box", "s_musicbox", pan=0.35, gain=0.85, check=True),
        Track("harp", "s_harp", pan=-0.25, gain=0.46, humanize=0.003),
        Track("choir", "s_choir", pan=0.0, gain=0.3),
        Track("pad", "s_strings", pan=0.0, gain=0.3),
        Track("bass", "s_fretless", gain=0.4),
        Track("timp", "s_timpani", bus="dry", gain=0.9, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.8),
    ]
    theme = P(THEME_1) + P(THEME_2)
    rest4 = P("r:1 r:1 r:1 r:1")
    S1 = P(LOSS) + P("E5:4 D5:4 G5:2  F#5:4 E5:4 D5:2") + P(LOSS) + P("G5:4 E5:4 F#5:4 A5:4  B5:2. r:4")
    S2 = P(LOSS) + P(LOSS_RESOLVED) + P("E6:2 D6:4 C6:4  B5:2 A5:4 G5:4  A5:4 C6:4 B5:4 A5:4  G5:1")
    S3 = P(PARTY_SEQ) + P("A5:2 C6:2  G5:2. E5:4  E5:4 A5:4 F#5:4 A5:4  D6:2. r:4")
    S3_HORN = rest4 + P("C4:1  E4:1  E4:2 F#4:2  G4:2 F#4:2")
    HORN = P("D4:2 G4:2  G4:2. E4:4  E4:2 A4:2  G4:2 F#4:2  D4:2 G4:2  B4:2 C5:2  B4:2 C5:4 A4:4  B4:1")
    BOX = P("C6:8 D6:8 G6:4 E6:2  G5:8 A5:8 D6:4 B5:2  A5:8 B5:8 E6:4 C6:2  A5:4 D6:4 F#6:2") + rest4
    CELL = rest4 + P("B5:2. A5:4  G5:2 D6:2  [B4 D5 G5]:1  r:1")
    S1_CH = "Em:1 Am:2 Em:2 C:1 Bm:1 Em:1 Am:2 Em:2 C:2 D:2 Bsus4:2 B:2"
    S2_CH = "Em:1 Am:2 Em:2 G:1 C:2 G:2 C:1 G:1 Am7:2 D7:2 G:1"
    S3_CH = "C:1 Am:1 F:1 G:1 F:1 C:1 Am:2 D7:2 Dsus4:2 D:2"
    S4_CH = "G:1 Em:1 C:1 D:1"
    T1_CH = "G:1 C:1 Am:1 Dsus4:2 D:2"                 # no slash chords: the walking bass counts from its own note
    T2_CH = "G:1 Em:2 C:2 G:2 D7:2 G:1"
    S7_CH = "C:1 G:1 Am7:1 D7:1 G:1 Em:2 Dsus4:2 G:1 G:1"
    keys = Arp([0, 1, 2, 1], step=0.5, lo=47, span=4, vel=0.55)
    crystal = Fig(CRYSTAL, step=0.25, lo=41, vel=0.6)
    held = Bass([(0, 3.8, "r")], lo=36)
    walk = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "3")], lo=36)
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=55, span=6, vel=0.55)
    timp = Bass([(0, .9, "r"), (2, .9, "r")], lo=40, vel=0.8)
    # the snare only ghosts the downbeat (as in the opening's march); the roll's last stroke is before the crash
    march = Drums(dict(s="o..o...oo.o...o."))
    roll = Drums(dict(s="................"), fill=dict(s="........o.o.xxxX"), fill_every=4, crash_first=True)
    crash = Drums(dict(s="................"), crash_first=True)
    secs = [
        Section(8, S1_CH, dict(piano=S1, keys=keys), bpm=80),
        Section(8, S2_CH, dict(flute=S2, keys=keys, pad=Pad(lo=55, count=2, vel=0.6)), bpm=80),
        Section(8, S3_CH, dict(strings=S3, horn=S3_HORN, harp=crystal, choir=Pad(lo=55, count=2, vel=0.6), bass=held),
                bpm=88),
        Section(4, S4_CH, dict(harp=Fig(CRYSTAL, step=0.25, lo=43, vel=0.62), choir=Pad(lo=55, count=3, vel=0.65),
                               bass=held), levels={"harp": 1.15}, bpm=80),
        Section(8, T1_CH + " " + T2_CH, dict(flute=theme, strings=theme.transpose(-12), horn=HORN, harp=harp,
                                             bass=walk, drums=march), levels={"drums": 0.6}, bpm=92),
        Section(4, T1_CH, dict(lead=P(THEME_1).transpose(-12), strings=P(THEME_1), horn=P("D4:2 G4:2  G4:2. E4:4  E4:2 A4:2  G4:2 F#4:2"),
                               choir=Pad(lo=55, count=2, vel=0.75), bass=walk, timp=timp, drums=roll),
                levels={"strings": 1.1}, bpm=88),
        Section(4, T2_CH, dict(lead=P(THEME_2).transpose(-12), strings=P(THEME_2), horn=P("D4:2 G4:2  B4:2 C5:2  B4:2 C5:4 A4:4  B4:1"),
                               choir=Pad(lo=55, count=2, vel=0.75), bass=walk, timp=timp, drums=crash),
                levels={"strings": 1.1}, bpm=88),
        Section(8, S7_CH, dict(box=BOX, piano=CELL, harp=P("r:1 r:1 r:1 r:1 r:1 r:1 [G2 D3]:1 r:1"),
                               pad=Pad(lo=55, count=2, vel=0.6), bass=held), bpm=80),
    ]
    return Song("ending", 80, 4, "G major (through E minor and C major)", scale, tracks, secs,
                echo=dict(delays=(0.224, 0.224), fb=0.44, wet=0.32, damp=3000.0),
                reverb=dict(wet=0.18, rt60=2.2), drive=0.6,
                motif="loss motif resolved; party motif; crystal figure; main theme in full, last", **SNES)


ALL = dict(ending=ending)
