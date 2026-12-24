"""The town and castle songs that were live before music tranche 4 (docs/MUSIC_PLAN.md 8): the pass CG-5 castle
and the first town tune, on the old synthesised voices.  Kept for reference and unregistered: no registry lists
this module, nothing builds it.  The live `town` and `castle` are songs_towns.py and songs_court.py.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import MAJOR, mode


# =========================================================================== TOWN
def town() -> Song:
    """G major, 6/8 (dotted quarter = 96, written here as quarter = 144), pastoral.
    Motif: B-D-(E-D) lilt over a rocking guitar arpeggio.  Form: A B A' B' A'' (40 bars, 50 s)."""
    scale = mode(7, MAJOR)
    sc = set(scale)
    tracks = [
        Track("flute", "flute", pan=0.1, gain=0.7, check=True),
        Track("oboe", "pulse", dict(duty=0.125, a=0.03, d=0.2, s=0.6, r=0.15, cutoff=2600.0, vib=0.006),
              pan=-0.15, gain=0.45, check=True),
        Track("bells", "celesta", pan=0.35, gain=0.28, check=True),
        Track("gtr", "guitar", pan=-0.3, gain=0.45),
        Track("harp", "harp", pan=0.3, gain=0.3),
        Track("bass", "bass", dict(cutoff=800.0, saw_mix=0.15), gain=0.55),
        Track("pad", "strings", dict(a=0.5, r=0.8, cutoff=1900.0), gain=0.4),
        Track("drums", "drums", dict(), bus="dry", gain=0.6),
    ]
    A_LEAD = P("B4:4. D5:8 E5:8 D5:8  E5:4. G5:8 F#5:8 E5:8  D5:4. B4:8 D5:8 G5:8  F#5:4. E5:8 D5:8 C5:8  "
               "B4:4. D5:8 E5:8 D5:8  G5:4. E5:4.  F#5:4 A5:8 D6:4.  B5:4. G5:4.")
    B_LEAD = P("G5:4. B5:8 A5:8 G5:8  F#5:4. D5:4.  G5:4. E5:8 D5:8 C5:8  B4:4. D5:4.  "
               "C5:4. E5:8 A5:8 G5:8  G5:4. E5:4.  F#5:4. A5:4.  A5:2 F#5:4")
    A_CH = "G:2. C:2. G:2. D:2. G:2. C:2. D:2. G:2."
    B_CH = "Em:2. Bm:2. C:2. G:2. Am:2. Em:2. D:2. D:2."
    gtr = Arp([0, 2, 1, 2, 3, 2], step=0.5, lo=55, span=6, vel=0.6)
    harp = Arp([3, 4, 2, 4, 1, 4], step=0.5, lo=55, span=6, vel=0.5)
    bass = Bass([(0, 1.4, "r"), (1.5, 1.4, "5")], unit=3.0, lo=40)
    pad = Pad(lo=55, count=3, vel=0.7)
    drums = Drums(dict(k="x.....o.....", h="o.x.o.x.o.x."))
    base = dict(gtr=gtr, bass=bass, pad=pad, drums=drums)
    secs = [
        Section(8, A_CH, {**base, "flute": A_LEAD}),
        Section(8, B_CH, {**base, "flute": B_LEAD, "harp": harp}),
        Section(8, A_CH, {**base, "flute": A_LEAD, "bells": A_LEAD.transpose(12), "oboe": A_LEAD.shift_scale(-2, sc)}),
        Section(8, B_CH, {**base, "oboe": B_LEAD, "flute": B_LEAD.shift_scale(2, sc), "harp": harp,
                          "bells": B_LEAD.transpose(12)}),
        Section(8, A_CH, {**base, "flute": A_LEAD, "harp": harp, "oboe": A_LEAD.shift_scale(-2, sc)},
                levels={"pad": 1.3}),
    ]
    return Song("town", 144, 3, "G major (6/8)", scale, tracks, secs,
                echo=dict(delays=(0.2, 0.26), fb=0.4, wet=0.3, damp=3000.0),
                reverb=dict(wet=0.2, rt60=1.5), motif="B4. D5 E5 D5 lilt")


# =========================================================================== CASTLE
def castle() -> Song:
    """Bb major, 84 bpm, 4/4: a stately processional, brass melody over strings and a walking bass.
    Form A (8) B (8) A' (8) = 24 bars, ~69 s."""
    scale = mode(10, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "brass", dict(a=0.08, r=0.3, bright=3200.0, dark=1000.0), pan=0.0, gain=0.85, check=True),
        Track("counter", "strings", dict(a=0.15, r=0.5, cutoff=3400.0), pan=0.25, gain=0.45, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.35),
        Track("bass", "bass", dict(cutoff=900.0), gain=0.5),
        Track("pad", "strings", dict(a=0.6, r=1.0, cutoff=2100.0), gain=0.45),
        Track("drums", "drums", dict(f0=58.3), bus="dry", gain=0.6),
    ]
    A = P("Bb4:4 D5:4 F5:2  Eb5:4. D5:8 C5:2  D5:4 F5:4 Bb5:4 A5:4  F5:1  "
          "G5:4 F5:4 Eb5:2  D5:4. C5:8 Bb4:2  C5:4 D5:4 Eb5:4 C5:4  Bb4:1")
    B = P("D5:2 G5:2  F5:4. Eb5:8 D5:2  Eb5:4 G5:4 C6:2  Bb5:2 F5:2  "
          "G5:4 Bb5:4 Eb6:2  D6:4 C6:4 Bb5:2  A5:4 C6:4 F5:4 A5:4  Bb5:1")
    A_CH = "Bb:1 Eb:1 Bb:1 F:1 Eb:1 Bb:1 F:1 Bb:1"
    B_CH = "Gm:1 Bb:1 Cm:1 Bb:1 Eb:1 Bb:1 F:1 Bb:1"
    walk = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "3")], lo=34)
    harp = Arp([0, 1, 2, 3], step=1.0, lo=58, span=6, vel=0.5)
    drums = Drums(dict(T="x.......o......."), fill=dict(T="x.......o.o.oxxx"), fill_every=4)
    base = dict(bass=walk, pad=Pad(lo=53, count=4, vel=0.7), drums=drums, harp=harp)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "counter": B.shift_scale(-2, sc)}, levels={"pad": 1.15}),
        Section(8, A_CH, {**base, "lead": A, "counter": A.shift_scale(-2, sc)}, levels={"lead": 1.1}),
    ]
    return Song("castle", 84, 4, "Bb major", scale, tracks, secs,
                echo=dict(delays=(0.22, 0.27), fb=0.42, wet=0.3, damp=3000.0),
                reverb=dict(wet=0.26, rt60=2.0), motif="Bb4-D5-F5 rising triad, Eb-D-C answer")
