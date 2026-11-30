"""Original compositions (pass CG-5): opening, ending.  See songs_field.py for notation.

NES FF1 roles (docs/CLASSIC_GAPS_PLAN.md 8): the opening theme (the bridge scene, when the journey begins) and the
ending theme (the end card and the epilogue).  Original music; no NES melody is used.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import MAJOR, mode


# =========================================================================== OPENING
def opening() -> Song:
    """C major, 80 bpm, 4/4: a heroic march, brass in octaves over rolling timpani; the four set out.
    Form A (8) B (8) A' (8) = 24 bars, ~72 s."""
    scale = mode(0, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "brass", dict(a=0.06, r=0.3, bright=3800.0, dark=1100.0), pan=0.0, gain=0.9, check=True),
        Track("octave", "brass", dict(a=0.06, r=0.3, bright=3000.0, dark=900.0), pan=-0.15, gain=0.45, check=True),
        Track("strings", "strings", dict(a=0.2, r=0.6, cutoff=3200.0), pan=0.2, gain=0.5, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.35),
        Track("bass", "bass", dict(cutoff=900.0), gain=0.5),
        Track("pad", "strings", dict(a=0.5, r=0.9, cutoff=2200.0), gain=0.5),
        Track("drums", "drums", dict(f0=65.4), bus="dry", gain=0.7),
    ]
    A = P("C5:4. G4:8 C5:4 E5:4  G5:2 E5:2  F5:4 E5:4 D5:4 C5:4  D5:1  "
          "C5:4. G4:8 C5:4 E5:4  A5:2 G5:2  F5:4 D5:4 B4:4 D5:4  C5:1")
    B = P("E5:2 A5:2  G5:4 F5:4 E5:2  F5:2 D5:2  G5:1  "
          "A5:2 C6:2  B5:4 A5:4 G5:2  F5:4 A5:4 G5:4 F5:4  E5:2 D5:2")
    A_CH = "C:1 C:1 F:1 G:1 C:1 F:1 G:1 C:1"
    B_CH = "Am:1 C:1 Dm:1 G:1 F:1 G:1 F:1 G:1"
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=48, span=6, vel=0.55)
    timp = Drums(dict(T="X.......o......."), fill=dict(T="X..xx.x.o.o.oxXX", C="X..............."),
                 fill_every=4, crash_first=True)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2, 1.9, "5")], lo=36), pad=Pad(lo=55, count=4, vel=0.8),
                drums=timp)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "strings": B.shift_scale(-2, sc)}, levels={"pad": 1.15}),
        Section(8, A_CH, {**base, "lead": A, "octave": A.transpose(-12), "strings": A.shift_scale(-2, sc)},
                levels={"lead": 1.1, "pad": 1.2}),
    ]
    return Song("opening", 80, 4, "C major", scale, tracks, secs,
                echo=dict(delays=(0.21, 0.26), fb=0.42, wet=0.3, damp=3200.0),
                reverb=dict(wet=0.24, rt60=1.9), motif="C5. G4 C5 E5 - G5 heroic call")


# =========================================================================== ENDING
def ending() -> Song:
    """F major, 70 bpm, 4/4: a warm hymn, the light returned; flute and strings, then the whole band.
    Form A (8) B (8) A' (8) = 24 bars, ~82 s."""
    scale = mode(5, MAJOR)
    sc = set(scale)
    tracks = [
        Track("flute", "flute", pan=0.1, gain=0.7, check=True),
        Track("strings", "strings", dict(a=0.3, r=0.8, cutoff=3000.0), pan=-0.15, gain=0.5, check=True),
        Track("bells", "celesta", pan=0.3, gain=0.35, check=True),
        Track("brass", "brass", dict(a=0.1, r=0.4, bright=3000.0, dark=1000.0), pan=0.0, gain=0.6, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.4),
        Track("bass", "bass", dict(cutoff=800.0), gain=0.45),
        Track("pad", "strings", dict(a=0.8, r=1.2, cutoff=2000.0), gain=0.5),
    ]
    A = P("C5:4 F5:4 A5:2  G5:4. F5:8 E5:2  F5:4 A5:4 C6:4 A5:4  G5:1  "
          "A5:4 Bb5:4 C6:2  D6:4 C6:4 A5:2  Bb5:4 G5:4 E5:4 G5:4  F5:1")
    B = P("D5:2 F5:2  A5:4. G5:8 F5:2  Bb4:2 D5:2  G5:4. F5:8 E5:2  "
          "F5:4 A5:4 D6:2  C6:4 A5:4 F5:2  G5:4 Bb5:4 A5:4 G5:4  C5:1")
    A_CH = "F:1 C:1 F:1 C:1 F:1 Bb:1 C:1 F:1"
    B_CH = "Dm:1 Am:1 Bb:1 C:1 Dm:1 F:1 Gm:1 C:1"
    harp = Arp([0, 1, 2, 3, 2, 1, 2, 3], step=0.5, lo=53, span=6, vel=0.5)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2, 1.9, "5")], lo=41), pad=Pad(lo=53, count=4, vel=0.75))
    secs = [
        Section(8, A_CH, {**base, "flute": A}),
        Section(8, B_CH, {**base, "flute": B, "strings": B.shift_scale(-2, sc)}),
        Section(8, A_CH, {**base, "brass": A, "bells": A.transpose(12), "strings": A.shift_scale(-2, sc)},
                levels={"pad": 1.2}),
    ]
    return Song("ending", 70, 4, "F major", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.29), fb=0.44, wet=0.33, damp=3000.0),
                reverb=dict(wet=0.26, rt60=2.2), motif="C5-F5-A5 rising hymn")


ALL = dict(opening=opening, ending=ending)
