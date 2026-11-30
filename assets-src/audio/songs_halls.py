"""Original compositions (pass CG-5): castle, temple.  See songs_field.py for notation.

NES FF1 roles (docs/CLASSIC_GAPS_PLAN.md 8): the castles' theme (Cornelia, Elfheim, the Western Keep, the Citadel of
Trials) and the temple theme (the Temple of Fiends and the Sea Shrine).  Original music.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import MAJOR, NAT_MINOR, mode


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


# =========================================================================== TEMPLE
def temple() -> Song:
    """D natural minor, 76 bpm, 4/4: an organ-like string choir and tolling bells; a slow descending chant.
    Form A (8) B (8) A' (8) = 24 bars, ~76 s."""
    scale = mode(2, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("choir", "strings", dict(a=0.3, r=0.7, cutoff=2600.0, detune=11.0), pan=0.0, gain=0.6, check=True),
        Track("bells", "deep_bell", pan=0.25, gain=0.45, check=True),
        Track("organ", "pulse", dict(duty=0.5, a=0.05, s=0.8, r=0.3, cutoff=1800.0), pan=-0.2, gain=0.3, check=True),
        Track("bass", "bass", dict(cutoff=600.0, slide=0.3), gain=0.6),
        Track("pad", "strings", dict(a=1.2, r=1.8, cutoff=1100.0), gain=0.5),
        Track("drums", "drums", dict(f0=73.4), bus="dry", gain=0.45),
    ]
    A = P("A5:2 F5:2  G5:2 E5:2  F5:4 E5:4 D5:2  E5:1  "
          "D5:2 F5:2  E5:2 C5:2  Bb4:4 C5:4 D5:4 E5:4  D5:1")
    B = P("F5:2 A5:2  G5:2 Bb5:2  A5:4 G5:4 F5:2  E5:1  "
          "F5:2 D5:2  E5:2 G5:2  F5:4 E5:4 D5:4 E5:4  D5:1")
    A_CH = "Dm:1 C:1 Dm:1 A:1 Dm:1 C:1 Gm:1 Dm:1"
    B_CH = "F:1 Gm:1 Dm:1 C:1 Bb:1 C:1 Gm:1 Dm:1"
    toll = P("D5:1 r:1 A4:1 r:1 D5:1 r:1 A4:1 D5:1")
    base = dict(bass=Bass([(0, 3.8, "r")], lo=38), pad=Pad(lo=50, count=3, vel=0.75),
                drums=Drums(dict(T="x...............")))
    secs = [
        Section(8, A_CH, {**base, "choir": A, "bells": toll}),
        Section(8, B_CH, {**base, "choir": B, "organ": B.shift_scale(-2, sc)}, levels={"pad": 1.2}),
        Section(8, A_CH, {**base, "choir": A, "organ": A.shift_scale(-2, sc), "bells": toll}, levels={"choir": 1.1}),
    ]
    return Song("temple", 76, 4, "D minor", scale, tracks, secs,
                echo=dict(delays=(0.3, 0.37), fb=0.5, wet=0.4, damp=2500.0),
                reverb=dict(wet=0.34, rt60=2.8), motif="A5-F5 / G5-E5 falling chant")


ALL = dict(castle=castle, temple=temple)
