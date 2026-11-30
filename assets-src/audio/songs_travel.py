"""Original compositions (pass CG-5): ship, airship, menu.  See songs_field.py for notation.

The NES FF1 roles (docs/CLASSIC_GAPS_PLAN.md 8): the world map by ship and by airship, and the field menu.  Original
music in the house style; no NES melody is used.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_field import MAJOR, mode

MIXOLYDIAN = (0, 2, 4, 5, 7, 9, 10)


# =========================================================================== SHIP
def ship() -> Song:
    """D major, 3/4 at 132 bpm: a rolling shanty.  Motif: D-F#-A swell and a stepwise fall like a deck pitching.
    Form A (8) B (8) A' (8) = 24 bars, ~33 s."""
    scale = mode(2, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "flute", pan=0.1, gain=0.7, check=True),
        Track("fiddle", "strings", dict(a=0.05, r=0.2, cutoff=3800.0, vib=0.006), pan=-0.2, gain=0.45, check=True),
        Track("bells", "celesta", pan=0.3, gain=0.25, check=True),
        Track("gtr", "guitar", pan=-0.3, gain=0.45),
        Track("bass", "bass", dict(cutoff=900.0), gain=0.55),
        Track("pad", "strings", dict(a=0.6, r=0.9, cutoff=1700.0), gain=0.35),
        Track("drums", "drums", dict(), bus="dry", gain=0.55),
    ]
    A = P("D5:4 F#5:4 A5:4  B5:2 A5:4  G5:4 E5:4 C#5:4  D5:2. "
          "F#5:4 A5:4 D6:4  C#6:2 B5:4  A5:4 G5:4 E5:4  D5:2.")
    B = P("G5:2 B5:4  A5:2 F#5:4  E5:4 G5:4 B5:4  A5:2.  "
          "B5:2 D6:4  C#6:2 A5:4  G5:4 E5:4 C#5:4  D5:2.")
    A_CH = "D:2. D:2. A:2. D:2. D:2. A:2. G:2. D:2."
    B_CH = "G:2. D:2. Em:2. A:2. G:2. A:2. A:2. D:2."
    gtr = Arp([0, 2, 1, 2, 3, 2], step=0.5, lo=55, span=6, vel=0.55)
    bass = Bass([(0, 0.9, "r"), (1, 0.9, "5"), (2, 0.9, "8")], unit=3.0, lo=38)
    pad = Pad(lo=57, count=3, vel=0.6)
    drums = Drums(dict(k="x...........", h="....x...x...", s="........o..."))
    base = dict(gtr=gtr, bass=bass, pad=pad, drums=drums)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "fiddle": B.shift_scale(-2, sc)}),
        Section(8, A_CH, {**base, "lead": A, "bells": A.transpose(12), "fiddle": A.shift_scale(-2, sc)},
                levels={"pad": 1.2}),
    ]
    return Song("ship", 132, 3, "D major (3/4)", scale, tracks, secs,
                echo=dict(delays=(0.19, 0.23), fb=0.38, wet=0.28, damp=3200.0),
                reverb=dict(wet=0.2, rt60=1.5), motif="D5-F#5-A5 swell, stepwise fall")


# =========================================================================== AIRSHIP
def airship() -> Song:
    """A mixolydian, 132 bpm, 4/4: soaring brass over a driving bass.  Motif: a leap of a fifth, then a climb.
    Form A (8) B (8) A' (8) = 24 bars, ~44 s."""
    scale = mode(9, MIXOLYDIAN)
    sc = set(scale)
    tracks = [
        Track("lead", "brass", dict(a=0.04, r=0.18, bright=4200.0, dark=1200.0), pan=0.05, gain=0.85, check=True),
        Track("harm", "pulse", dict(duty=0.25, a=0.006, s=0.7, r=0.1, cutoff=4200.0), pan=-0.25, gain=0.35,
              check=True),
        Track("arp", "pulse", dict(duty=0.125, a=0.002, d=0.05, s=0.3, r=0.04, cutoff=4500.0), pan=0.35, gain=0.35),
        Track("bass", "bass", dict(cutoff=1200.0, saw_mix=0.35), gain=0.55),
        Track("pad", "strings", dict(a=0.3, r=0.6, cutoff=2600.0), gain=0.45),
        Track("drums", "drums", dict(), bus="dry", gain=0.7),
    ]
    A = P("A4:4 E5:4 A5:2  G5:4 F#5:4 E5:2  D5:4 F#5:4 A5:4 B5:4  C#6:2 A5:2  "
          "A4:4 E5:4 A5:2  B5:4 G5:4 D5:2  E5:4 G5:4 B5:4 D6:4  C#6:1")
    B = P("D6:2 C#6:4 B5:4  A5:2 F#5:2  G5:2 F#5:4 E5:4  D5:2 E5:2  "
          "F#5:4 A5:4 D6:2  C#6:4 B5:4 A5:2  G5:4 B5:4 D6:4 B5:4  E5:1")
    A_CH = "A:1 A:1 D:1 A:1 A:1 G:1 Em:1 A:1"
    B_CH = "D:1 D:1 G:1 D:1 D:1 A:1 G:1 E:1"
    bass = Bass([(0, .45, "r"), (.5, .45, "r"), (1, .45, "8"), (1.5, .45, "r"),
                 (2, .45, "r"), (2.5, .45, "5"), (3, .45, "8"), (3.5, .45, "5")], lo=33)
    arp = Arp([0, 1, 2, 3, 2, 1, 2, 3], step=0.25, lo=64, span=6, vel=0.5)
    pad = Pad(lo=57, count=3, vel=0.7)
    drums = Drums(dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x."),
                  fill=dict(k="x.......x.......", s="....x.......xxxx", h="x.x.x.x.x.x.x.x."), fill_every=4)
    base = dict(bass=bass, pad=pad, drums=drums)
    secs = [
        Section(8, A_CH, {**base, "lead": A, "arp": arp}),
        Section(8, B_CH, {**base, "lead": B, "harm": B.shift_scale(-2, sc), "arp": arp}, levels={"pad": 1.2}),
        Section(8, A_CH, {**base, "lead": A, "harm": A.shift_scale(-2, sc), "arp": arp}, levels={"lead": 1.1}),
    ]
    return Song("airship", 132, 4, "A mixolydian", scale, tracks, secs,
                echo=dict(delays=(0.14, 0.18), fb=0.36, wet=0.27, damp=3800.0),
                reverb=dict(wet=0.16, rt60=1.2), motif="A4-E5-A5 leap, then a climb")


# =========================================================================== MENU
def menu() -> Song:
    """F major, 84 bpm, 4/4: a quiet music-box waltz of thirds over a harp.  Form A (8) A' (8) = 16 bars, ~46 s."""
    scale = mode(5, MAJOR)
    sc = set(scale)
    tracks = [
        Track("box", "celesta", pan=0.15, gain=0.55, check=True),
        Track("box2", "chime", pan=-0.15, gain=0.2, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.4),
        Track("bass", "bass", dict(cutoff=700.0, saw_mix=0.1), gain=0.4),
        Track("pad", "strings", dict(a=0.8, r=1.2, cutoff=1500.0), gain=0.3),
    ]
    A = P("A5:4 C6:4 F6:2  E6:4 C6:4 G5:2  F5:4 A5:4 D6:2  C6:4 Bb5:4 A5:2  "
          "G5:4 Bb5:4 E6:2  D6:4 C6:4 A5:2  Bb5:4 G5:4 E5:4 G5:4  F5:1")
    CH = "F:1 C:1 Dm:1 F:1 C:1 Dm:1 Gm:1 F:1"
    harp = Arp([0, 1, 2, 3, 2, 1, 2, 1], step=0.5, lo=53, span=6, vel=0.5)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2, 1.9, "5")], lo=41), pad=Pad(lo=53, count=3, vel=0.6))
    secs = [
        Section(8, CH, {**base, "box": A}),
        Section(8, CH, {**base, "box": A, "box2": A.shift_scale(-2, sc).transpose(12)}, levels={"pad": 1.2}),
    ]
    return Song("menu", 84, 4, "F major", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.3), fb=0.42, wet=0.32, damp=3000.0),
                reverb=dict(wet=0.22, rt60=1.7), motif="A5-C6-F6 music-box thirds")


ALL = dict(ship=ship, airship=airship, menu=menu)
