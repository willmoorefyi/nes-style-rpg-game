"""The three travel songs the game played before music tranche 5 (docs/MUSIC_PLAN.md 8): overworld, ship, airship,
as they were (pulse leads, saw strings, FM bells).  Kept, unregistered: no id of `LEGACY` is in the song registry,
so nothing here is built.  The live songs of these ids are songs_travel.py.  See songs_field.py for the notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import MAJOR, mode


# =========================================================================== OVERWORLD
def overworld() -> Song:
    """G mixolydian, 108 bpm, 4/4.  Motif: broken G triad rising then a stepwise answer.
    Form: A (8)  B (8)  A' (8, harmonised)  B' (8, brass/pulse + flute), 32 bars ~71 s."""
    scale = mode(7, (0, 2, 4, 5, 7, 9, 10))
    sc = set(scale)
    tracks = [
        Track("lead", "pulse", dict(duty=0.25, a=0.006, d=0.12, s=0.7, r=0.1, cutoff=6500.0), pan=0.05,
              gain=0.5, check=True),
        Track("harm", "pulse", dict(duty=0.5, a=0.01, s=0.7, r=0.1, cutoff=3200.0), pan=-0.2, gain=0.4, check=True),
        Track("flute", "flute", pan=0.25, gain=0.5, check=True),
        Track("bells", "celesta", pan=0.35, gain=0.35, check=True),
        Track("bass", "bass", dict(cutoff=1100.0), gain=0.5),
        Track("gtr", "guitar", pan=-0.3, gain=0.38),
        Track("pad", "strings", dict(a=0.4, r=0.6, cutoff=2000.0), gain=0.4),
        Track("drums", "drums", dict(), bus="dry", gain=0.8),
    ]
    A_LEAD = P("G4:8 B4:8 D5:4 B4:8 D5:8 G5:4  C5:8 F5:8 A5:4 G5:8 F5:8 D5:4  "
               "E5:4 G5:8 E5:8 C5:4 E5:4  D5:4. E5:8 F#5:4 A5:4  "
               "G4:8 B4:8 D5:4 B4:8 D5:8 G5:4  A5:4 C6:4 A5:4 F5:4  "
               "G5:4 E5:4 G5:4 C6:4  B5:4. A5:8 G5:2")
    B_LEAD = P("B4:4. E5:8 G5:2  A5:4. G5:8 F5:2  E5:4. G5:8 C6:2  B5:4. A5:8 G5:2  "
               "G5:4. B5:8 E6:2  D6:4. C6:8 A5:2  C6:4 B5:4 A5:4 E5:4  F#5:4 A5:4 D6:2")
    B_FLUTE = P("G4:2 B4:2  A4:2 C5:2  G4:2 E5:2  D5:2 B4:2  B4:2 G5:2  F5:2 D5:2  E5:2 C5:2  A4:2 F#4:2")
    walk_a = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "6")], lo=36)
    walk_b = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "3")], lo=36)
    gtr = Arp([0, 1, 2, 1, 3, 2, 1, 2], step=0.5, lo=55, span=6, vel=0.6)
    pad = Pad(lo=55, count=3, vel=0.7)
    d_main = dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x.")
    d_fill = dict(k="x.......x.......", s="....x.......xxxx", h="x.x.x.x.x.x.x.x.", **{"1": "..........x....."})
    drums = Drums(d_main, fill=d_fill, fill_every=4)
    drums_c = Drums(d_main, fill=d_fill, fill_every=4, crash_first=True)
    A, B = "G:1 F:1 C:1 D:1 G:1 F:1 C:1 G:1", "Em:1 F:1 C:1 G:1 Em:1 F:1 Am:1 D:1"
    secs = [
        Section(8, A, dict(lead=A_LEAD, bass=walk_a, gtr=gtr, pad=pad, drums=drums)),
        Section(8, B, dict(lead=B_LEAD, flute=B_FLUTE, bass=walk_b, gtr=gtr, pad=pad, drums=drums)),
        Section(8, A, dict(lead=A_LEAD, harm=A_LEAD.shift_scale(-2, sc), bells=A_LEAD.transpose(12),
                           bass=walk_a, gtr=gtr, pad=pad, drums=drums_c), levels={"pad": 1.2}),
        Section(8, B, dict(lead=B_LEAD, harm=B_LEAD.shift_scale(-2, sc), flute=B_FLUTE.transpose(12),
                           bells=B_LEAD.transpose(12), bass=walk_b, gtr=gtr, pad=pad, drums=drums_c),
                levels={"pad": 1.3, "lead": 1.1}),
    ]
    return Song("overworld", 108, 4, "G mixolydian", scale, tracks, secs,
                echo=dict(delays=(0.17, 0.21), fb=0.4, wet=0.3, damp=3400.0),
                reverb=dict(wet=0.17, rt60=1.3), motif="G4-B4-D5 broken triad rising to G5")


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


LEGACY = dict(overworld=overworld, ship=ship, airship=airship)
