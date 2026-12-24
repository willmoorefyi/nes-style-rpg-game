"""The three songs the game played before music tranche 7 (docs/MUSIC_PLAN.md 8): sky, past, ending, as they were
(pulse leads, saw strings, FM bells).  Kept, unregistered: no id of `LEGACY` is in the song registry, so nothing here
is built.  The live songs of these ids are songs_heights.py (sky, past) and songs_finale.py (ending).  See
songs_field.py for the notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import MAJOR, NAT_MINOR, PHRYGIAN, mode


# =========================================================================== SKY
def sky() -> Song:
    """E natural minor, 116 bpm, 4/4: a cold machine pulse, glassy bells and a long pulse-wave line, ancient and
    mechanical.  Form A (8) B (8) A' (8) = 24 bars, ~50 s."""
    scale = mode(4, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("lead", "pulse", dict(duty=0.25, a=0.01, d=0.15, s=0.75, r=0.2, vib=0.005, cutoff=5200.0), pan=0.05,
              gain=0.5, check=True),
        Track("bells", "bell", pan=0.3, gain=0.3, check=True),
        Track("seq", "pulse", dict(duty=0.125, a=0.002, d=0.05, s=0.25, r=0.04, cutoff=4200.0), pan=-0.35, gain=0.35),
        Track("bass", "bass", dict(cutoff=1000.0, saw_mix=0.3), gain=0.5),
        Track("pad", "strings", dict(a=0.8, r=1.2, cutoff=2200.0, detune=13.0), gain=0.45),
        Track("drums", "drums", dict(), bus="dry", gain=0.55),
    ]
    A = P("B4:2 E5:2  F#5:4 G5:4 A5:2  G5:2 E5:2  D5:1  "
          "B4:2 E5:2  G5:4 A5:4 B5:2  C6:4 B5:4 A5:4 F#5:4  E5:1")
    B = P("C6:2 B5:2  A5:4 G5:4 E5:2  D5:2 F#5:2  B5:1  "
          "C6:2 E6:2  D6:4 C6:4 B5:2  A5:4 G5:4 F#5:4 D#5:4  E5:1")
    A_CH = "Em:1 C:1 Em:1 D:1 Em:1 G:1 Am:1 Em:1"
    B_CH = "Am:1 C:1 G:1 Bm:1 Am:1 G:1 B:1 Em:1"
    seq = Arp([0, 2, 1, 3, 2, 1, 3, 2], step=0.25, lo=64, span=6, vel=0.45)
    drums = Drums(dict(k="x.......x.......", h="..x...x...x...x.", s="........o......."))
    base = dict(seq=seq, bass=Bass([(0, .9, "r"), (2, .9, "r"), (3, .4, "5"), (3.5, .4, "8")], lo=40),
                pad=Pad(lo=52, count=3, vel=0.7), drums=drums)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "bells": B.transpose(12)}, levels={"pad": 1.2}),
        Section(8, A_CH, {**base, "lead": A, "bells": A.shift_scale(-2, sc).transpose(12)}),
    ]
    return Song("sky", 116, 4, "E minor", scale, tracks, secs,
                echo=dict(delays=(0.26, 0.32), fb=0.46, wet=0.36, damp=3600.0),
                reverb=dict(wet=0.24, rt60=2.0), motif="B4-E5 then F#5-G5-A5 climb")


# =========================================================================== PAST
def past() -> Song:
    """C# phrygian, 66 bpm, 4/4: a low choir, a heartbeat timpani and a bell that never resolves; the last dungeon.
    Form A (8) B (8) A' (8) = 24 bars, ~87 s."""
    scale = mode(1, PHRYGIAN)
    sc = set(scale)
    tracks = [
        Track("choir", "strings", dict(a=0.5, r=1.0, cutoff=2000.0, detune=14.0, vib=0.004), pan=0.0, gain=0.6,
              check=True),
        Track("bells", "deep_bell", pan=0.3, gain=0.4, check=True),
        Track("flute", "flute", pan=-0.2, gain=0.45, check=True),
        Track("bass", "bass", dict(cutoff=500.0, slide=0.4), gain=0.65),
        Track("drone", "strings", dict(a=1.8, r=2.4, cutoff=700.0, detune=16.0), gain=0.55),
        Track("wind", "wind", dict(a=2.0, r=2.2), gain=0.5),
        Track("drums", "drums", dict(f0=69.3), bus="dry", gain=0.55),
    ]
    A = P("G#5:2 E5:2  D5:2 C#5:2  E5:4 D5:4 B4:2  C#5:1  "
          "C#5:2 E5:2  F#5:2 E5:2  D5:4 E5:4 D5:4 B4:4  C#5:1")
    B = P("A5:2 G#5:2  F#5:2 E5:2  D5:1  E5:2 G#5:2  "
          "A5:2 F#5:2  D5:2 F#5:2  E5:4 D5:4 B4:4 D5:4  C#5:1")
    A_CH = "C#m:1 C#m:1 D:1 C#m:1 C#m:1 F#m:1 D:1 C#m:1"
    B_CH = "F#m:1 A:1 D:1 E:1 F#m:1 D:1 E:1 C#m:1"
    base = dict(bass=Bass([(0, 0.8, "r"), (1.5, 0.5, "r")], lo=37), drone=Pad(lo=37, count=3, vel=0.8),
                drums=Drums(dict(T="x.....x.........")))
    secs = [
        Section(8, A_CH, {**base, "choir": A, "wind": P("r:1 r:1 C#5:1 r:1 r:1 r:1 G#5:1 r:1")}),
        Section(8, B_CH, {**base, "choir": B, "flute": B.transpose(12), "bells": P("A5:1 r:1 D6:1 r:1 A5:1 r:1 E6:1 C#6:1")},
                levels={"drone": 1.2}),
        Section(8, A_CH, {**base, "choir": A, "bells": A.shift_scale(-2, sc).transpose(12)}, levels={"choir": 1.1}),
    ]
    return Song("past", 66, 4, "C# phrygian", scale, tracks, secs,
                echo=dict(delays=(0.33, 0.41), fb=0.52, wet=0.42, damp=2400.0),
                reverb=dict(wet=0.34, rt60=3.0), motif="G#5-E5 / D5-C#5 phrygian fall")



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


LEGACY = dict(sky=sky, past=past, ending=ending)
