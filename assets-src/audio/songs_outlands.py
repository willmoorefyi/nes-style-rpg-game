"""Music tranche 4 (docs/MUSIC_PLAN.md 4 and 8), the towns away from home: town_blight (Melmond) and town_far
(Crescent Lake, Onrac, Gaia, Lufenia).

Original compositions on the plan's motifs, on the SNES route.  See songs_towns.py for `town` and `town_elf`, and
songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import MAJOR, NAT_MINOR, mode


# =========================================================================== TOWN_BLIGHT
def town_blight() -> Song:
    """D minor, 72 bpm, 4/4: Melmond, the blighted town.  The oboe states the loss motif (F E, up to A | G F, down
    to D) over a piano's broken chords and a fretless bass that steps down the scale; in the second half the
    strings enter and the oboe plays the head of the town tune (the party motif) in the minor; the piano closes
    alone on the loss motif.  No percussion.  Form: A 8, A' 8, close 4 = 20 bars, 66.7 s."""
    scale = mode(2, NAT_MINOR)
    tracks = [
        Track("oboe", "s_oboe", pan=-0.1, gain=0.62, check=True),
        Track("tune", "s_piano", pan=0.15, gain=0.8, check=True),
        Track("piano", "s_piano", pan=0.25, gain=0.62, humanize=0.006),
        Track("strings", "s_strings", pan=-0.2, gain=0.36),
        Track("bass", "s_fretless", gain=0.44),
    ]
    A = P("F5:4 E5:4 A5:2  G5:4 F5:4 D5:2  F5:4. G5:8 A5:4 Bb5:4  A5:2. E5:4  "
          "Bb5:4 A5:4 D6:2  C6:4 A5:4 F5:2  G5:4 E5:4 Bb5:2  A5:2. r:4")
    A2 = P("D5:8 E5:8 A5:4 F5:4. E5:8  E5:4. C5:8 E5:2  D5:8 E5:8 F5:4 Bb4:4. C5:8  D5:4. C#5:8 A4:2  "
           "G4:8 Bb4:8 D5:4 G5:4. F5:8  A5:4 G5:8 F5:8 E5:4 D5:4  E5:4. F5:8 G5:4 E5:4  E5:2. r:4")
    CLOSE = P("F5:4 E5:4 A5:2  G5:4 F5:4 D5:2  Bb4:4 A4:4 D5:2  C#5:4 E5:4 A4:2")
    A_CH = "Dm:1 Dm/C:1 Bb:1 A:1 Gm:1 Dm/F:1 Em7b5:1 A:1"
    C_CH = "Dm:1 Bb:1 Gm:1 A:1"
    piano = Arp([0, 2, 1, 2, 3, 2, 1, 2], step=0.5, lo=50, span=4, vel=0.55)
    bass = Bass([(0, 3.8, "r")], lo=40)
    pad = Pad(lo=57, count=2, vel=0.7)
    secs = [
        Section(8, A_CH, dict(oboe=A, piano=piano, bass=bass)),
        Section(8, A_CH, dict(oboe=A2, piano=piano, strings=pad, bass=bass)),
        Section(4, C_CH, dict(tune=CLOSE, piano=piano, strings=pad, bass=bass), levels={"piano": 0.8}),
    ]
    return Song("town_blight", 72, 4, "D minor", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.44, wet=0.34, damp=2800.0),
                reverb=dict(wet=0.18, rt60=2.0), drive=0.6,
                motif="loss motif (oboe, then piano); the town tune's head in the minor (second half)", **SNES)


# =========================================================================== TOWN_FAR
def town_far() -> Song:
    """Bb major, 6/8 (a dotted quarter = 96, written as quarter = 144 in bars of three): the far towns.  A flute
    tune that opens on the party motif turned upside down (5 4, down to 1, up to 3: F Eb Bb D) over pizzicato on
    the off-beats, a rocking fretless bass, a hand drum on two toms and a shaker; the harp joins each answering
    phrase.  Form: A 8, A' 8, B 8, B' 8, A 8, A' 8, turn 2 = 50 bars, 62.5 s."""
    scale = mode(10, MAJOR)
    tracks = [
        Track("flute", "s_flute", pan=0.1, gain=0.56, check=True),
        Track("pizz", "s_pizz", pan=0.3, gain=0.8),
        Track("harp", "s_harp", pan=-0.35, gain=0.5),
        Track("bass", "s_fretless", gain=0.44),
        Track("drums", "kit", bus="dry", gain=0.24),
    ]
    HEAD = P("F5:8 Eb5:8 Bb4:8 D5:4.  Eb5:8 G5:8 Bb5:8 G5:4.  A5:4 G5:8 F5:4 C5:8  D5:4. F5:4.  ")
    A = HEAD + P("G5:8 F5:8 D5:8 Bb4:4.  C5:8 Eb5:8 G5:8 Bb5:4.  A5:4 C6:8 A5:4 G5:8  F5:2.")
    A2 = HEAD + P("G5:8 F5:8 D5:8 Bb5:4.  C6:4 Bb5:8 G5:4 Eb5:8  F5:4 A5:8 C6:4 A5:8  Bb5:2.")
    B = P("G5:4. Bb5:4.  F5:4. D5:8 F5:8 Bb5:8  G5:4. Eb5:4.  D5:4 F5:8 Bb5:4.  "
          "G5:4. Bb5:8 C6:8 Bb5:8  D6:4. Bb5:4.  C6:4 Bb5:8 G5:4 E5:8  F5:4. C6:4.")
    B2 = P("Bb5:4 G5:8 Eb5:4 G5:8  A5:4 F5:8 C5:4 F5:8  F5:4. A5:8 D6:8 A5:8  Bb5:4. G5:4.  "
           "G5:8 Bb5:8 Eb6:8 D6:4.  C6:8 Eb6:8 C6:8 G5:4.  A5:4 C6:8 F6:4 Eb6:8  C6:4. A5:8 G5:8 Eb5:8")
    TURN = P("G5:8 Bb5:8 Eb6:8 D6:4 C6:8  C6:4. A5:8 G5:8 Eb5:8")
    A_CH = "Bb:2. Eb:2. F:2. Bb:2. Gm:2. Eb:2. F:2. F:2."
    A2_CH = "Bb:2. Eb:2. F:2. Bb:2. Gm:2. Cm:2. F:2. Bb:2."
    B_CH = "Eb:2. Bb/D:2. Cm:2. Bb:2. Eb:2. Bb/D:2. C7:2. F:2."
    B2_CH = "Eb:2. F:2. Dm:2. Gm:2. Eb:2. Cm:2. F:2. F7:2."
    T_CH = "Eb:2. F:2."
    off = Stab([(0.5, .35), (1.0, .35), (2.0, .35), (2.5, .35)], unit=3.0, lo=62, count=2, vel=0.68)
    harp = Arp([0, 2, 1, 3, 2, 1], step=0.5, lo=58, span=5, vel=0.58)
    bass = Bass([(0, 1.3, "r"), (1.5, .9, "8"), (2.5, .45, "r")], unit=3.0, lo=34)
    hand = Drums({"3": "x...........", "1": "......x...o.", "h": "..o.o...o.o."},
                 fill={"3": "x.....o.....", "1": "......x.x.x.", "h": "..o.o......."}, fill_every=8)
    base = dict(pizz=off, bass=bass, drums=hand)
    secs = [
        Section(8, A_CH, {**base, "flute": A}),
        Section(8, A2_CH, {**base, "flute": A2, "harp": harp}),
        Section(8, B_CH, {**base, "flute": B}),
        Section(8, B2_CH, {**base, "flute": B2, "harp": harp}),
        Section(8, A_CH, {**base, "flute": A}),
        Section(8, A2_CH, {**base, "flute": A2, "harp": harp}),
        Section(2, T_CH, {**base, "flute": TURN, "harp": harp}),
    ]
    return Song("town_far", 144, 3, "Bb major (6/8)", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.36, wet=0.28, damp=3200.0),
                reverb=dict(wet=0.12, rt60=1.2),
                motif="party motif, inverted (bar 1 and each return of the tune)", **SNES)


ALL = dict(town_blight=town_blight, town_far=town_far)
