"""Music tranche 7, heights (docs/MUSIC_PLAN.md 4, 8, 16): sky, past.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The songs these ids played before are kept,
unregistered, in songs_legacy_heights.py; the ending is songs_finale.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_demo import CRYSTAL, SNES, Fig
from .songs_field import NAT_MINOR, mode

LYDIAN = (0, 2, 4, 6, 7, 9, 11)

# The fiend motif, "The Unmaking" (MUSIC_PLAN 3.3), on B: 1, up a tritone to b5, down to 4 | b2, b3, 1.
FIEND_B = "B2:4. F3:8 E3:2  C3:4. D3:8 B2:2"
# The main theme (MUSIC_PLAN 3.1) in B minor, degree for degree (3 2 1, up to 5: D C# B, F#), bars 1 to 4 and 5 to 8.
THEME_MINOR_1 = "D5:4. C#5:8 B4:4 F#5:4  G5:2. F#5:8 D5:8  E5:4. D5:8 C#5:4 G5:4  F#5:2. r:4"
THEME_MINOR_2 = "D5:4. C#5:8 B4:4 F#5:4  B5:2. A5:8 G5:8  F#5:4 E5:8 D5:8 C#5:4. B4:8  B4:1"


# =========================================================================== SKY
def sky() -> Song:
    """A Lydian, 100 bpm, 4/4: the Sky Castle, a machine that still runs.  A music box plays the crystal figure
    (`CRYSTAL`: root, fifth, ninth, third, never the closed 1-2-3-5 run) in sixteenths, staccato (half gates), and
    a drawbar organ ticks a broken chord in staccato eighths; the Lydian fourth (D#) is the B major chord over the
    tonic pedal.  The strings sing a long line over it, and in the reprise a second string voice a third below.
    Fretless bass in octaves, a soft kit (kick, off-beat hat, rim on two and four: never two at once).
    Form: machine 4 (box, then organ and bass), A 8, B 8, A' 8 = 28 bars, 67.2 s, the whole file loops."""
    scale = mode(9, LYDIAN)
    sc = set(scale)
    tracks = [
        Track("lead", "s_strings", pan=0.1, gain=0.56, check=True),
        Track("harm", "s_strings", pan=-0.2, gain=0.4, check=True),
        Track("box", "s_musicbox", pan=0.3, gain=0.62, gate=0.5, humanize=0.0),
        Track("organ", "s_organ", pan=-0.35, gain=0.36, gate=0.5, humanize=0.0),
        Track("pad", "s_strings", pan=0.0, gain=0.26),
        Track("bass", "s_fretless", gain=0.4),
        Track("drums", "kit", bus="dry", gain=0.4),
    ]
    A = P("E5:2 A5:4 G#5:4  F#5:2. D#5:4  E5:4 C#5:4 E5:4 A5:4  B5:2. r:4  "
          "C#6:2 A5:4 F#5:4  G#5:2. E5:4  F#5:4 D#5:4 F#5:4 B5:4  A5:2. r:4")
    B = P("A5:4. G#5:8 F#5:2  G#5:4. F#5:8 E5:2  D#5:4 F#5:4 B5:2  G#5:2. E5:4  "
          "A5:4. B5:8 C#6:2  B5:4. G#5:8 E5:2  D#6:2 B5:4 F#5:4  G#5:2 B5:2")
    A_CH = "A:1 B/A:1 A:1 B/A:1 F#m:1 E:1 B:1 A:1"
    B_CH = "F#m:1 E:1 B:1 C#m:1 F#m:1 E:1 B:1 E:1"
    box = Fig(CRYSTAL, step=0.25, lo=52, vel=0.6)
    organ = Arp([0, 2, 1, 3], step=0.5, lo=57, span=4, vel=0.6, accent=1.15)
    bass = Bass([(0, .9, "r"), (1.5, .4, "r"), (2, .9, "8"), (3, .9, "r")], lo=33)
    pad = Pad(lo=57, count=2, vel=0.7)
    kit = Drums(dict(k="x.......o.......", h="..x...x...x...x.", r="....o.......o..."))
    hat = Drums(dict(h="..x...x...x...x."))
    secs = [
        Section(2, "A:1 B/A:1", dict(box=box), levels={"box": 1.15}),
        Section(2, "A:1 B/A:1", dict(box=box, organ=organ, bass=bass, drums=hat), levels={"box": 1.15}),
        Section(8, A_CH, dict(lead=A, box=box, organ=organ, pad=pad, bass=bass, drums=kit)),
        Section(8, B_CH, dict(lead=B, box=box, organ=organ, pad=pad, bass=bass, drums=kit)),
        Section(8, A_CH, dict(lead=A, harm=A.shift_scale(-2, sc), box=box, organ=organ, pad=pad, bass=bass,
                              drums=kit), levels={"lead": 1.08}),
    ]
    return Song("sky", 100, 4, "A Lydian", scale, tracks, secs,
                echo=dict(delays=(0.208, 0.208), fb=0.42, wet=0.32, damp=3200.0),
                reverb=dict(wet=0.16, rt60=1.8), drive=0.6,
                motif="crystal figure, mechanical: staccato sixteenths on the music box", **SNES)


# =========================================================================== PAST
def past() -> Song:
    """B minor, 88 bpm, 4/4: the final dungeon, the temple two thousand years ago.  The organ pedal plays the fiend
    motif in full as a two-bar ground, alone at first; the choir sings the main theme in the minor over it, so the
    theme's held sixth lands on the motif's Phrygian second (a C major chord) and its last note on the same C before
    the ground falls home.  In the middle the ground moves to E and then to F# while the horn breaks the theme's
    cell off twice a step higher (strings an octave above over tremolo strings); the choir and the strings return
    with the theme in octaves over the horn.  Pitched timpani on the ground's first and last notes.
    Form: ground 4, A 8, B 8, A' 8 = 28 bars, 76.4 s, the whole file loops."""
    scale = mode(11, NAT_MINOR)
    tracks = [
        Track("choir", "s_choir", pan=0.0, gain=0.62, check=True),
        Track("strings", "s_strings", pan=0.2, gain=0.42, check=True),
        Track("horn", "s_horn", pan=-0.3, gain=0.5, check=True),
        Track("organ", "s_pipeorgan", pan=-0.15, gain=0.2),
        Track("trem", "s_tremolo", pan=0.25, gain=0.4),
        Track("ped", "s_pipeorgan", pan=0.0, gain=0.4, humanize=0.002),
        Track("timp", "s_timpani", bus="dry", gain=0.8, humanize=0.002),
    ]
    ground = P(FIEND_B)
    theme = P(THEME_MINOR_1) + P(THEME_MINOR_2)
    FIFTHS = P("r:1  r:1  [B3 F#4]:1  [C4 G4]:2 [B3 F#4]:2")
    B_HORN = P("G4:4. F#4:8 E4:4 B4:4  C5:2 B4:2  G4:4. F#4:8 E4:4 B4:4  A4:2 G4:2  "
               "A#4:4. G#4!:8 F#4:4 C#5:4  D5:2 C#5:2  A#4:4. G#4!:8 F#4:4 C#5:4  D5:4 B4:4 A#4:2")
    B_STR = P("r:1  r:1  r:1  r:1") + P("A#5:4. G#5!:8 F#5:4 C#6:4  D6:2 C#6:2  A#5:4. G#5!:8 F#5:4 C#6:4  D6:4 B5:4 A#5:2")
    COUNTER = P("F#4:2 B4:2  G4:2 F#4:2  G4:2 B4:2  A4:2 F#4:2  F#4:2 D4:2  E4:2 D4:2  F#4:2 E4:2  E4:2 D4:2")
    I_CH = "Bm:1 C:2 Bm:2 Bm:1 C:2 Bm:2"
    A_CH = "Bm:1 C:2 Bm:2 Em/B:1 D7/C:2 Bm:2 Bm:1 Cmaj7:2 G/B:2 Bm:2 A/E:2 Cmaj7:2 Bm:2"
    B_CH = "Em:1 F:2 Em:2 Em:1 F:2 Em:2 F#:1 G:2 F#:2 F#:1 G:2 F#:2"
    timp = P("B2:4 r:2.  r:2 B2:4 r:4")
    timp_full = P("B2:4 r:2 B2:8@0.6 B2:8@0.7  r:2 B2:4 F#2:4@0.7")
    organ = Pad(lo=54, count=2, vel=0.7)
    secs = [
        Section(4, I_CH, dict(ped=ground + ground, choir=FIFTHS, timp=timp + timp), levels={"choir": 0.6}),
        Section(8, A_CH, dict(choir=theme, organ=organ, ped=ground + ground + ground + ground,
                              timp=timp + timp + timp + timp)),
        Section(8, B_CH, dict(horn=B_HORN, strings=B_STR, trem=Pad(lo=52, count=2, vel=0.7),
                              ped=(ground + ground).transpose(5) + (ground + ground).transpose(-5),
                              timp=(timp + timp).transpose(5) + (timp + timp).transpose(-5)), levels={"horn": 1.15}),
        Section(8, A_CH, dict(choir=theme, strings=theme.transpose(12), horn=COUNTER, organ=organ,
                              ped=ground + ground + ground + ground,
                              timp=timp_full + timp_full + timp_full + timp_full), levels={"choir": 1.08}),
    ]
    return Song("past", 88, 4, "B minor", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.46, wet=0.36, damp=2600.0),
                reverb=dict(wet=0.2, rt60=2.6), drive=0.6,
                motif="main theme in the minor (choir) against the fiend motif in full (organ pedal ground)", **SNES)


ALL = dict(sky=sky, past=past)
