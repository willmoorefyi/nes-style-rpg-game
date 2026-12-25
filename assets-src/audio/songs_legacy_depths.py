"""The four songs of the depths that the game played before music tranche 6 (docs/MUSIC_PLAN.md 15): dungeon, cave,
volcano and temple, as they were (pulse leads, saw strings, FM bells).  Kept, unregistered: no id of `LEGACY` is in
the song registry, so nothing here is built.  The live songs of these ids are songs_depths.py (dungeon, cave) and
songs_lairs.py (volcano, temple).  See songs_field.py for the notation.

The last three are original compositions of pass CG-5 for the NES original's roles (docs/CLASSIC_GAPS_PLAN.md 8): the
caverns' theme (Matoya's cave, the Ice Cave, the waterfall, the dwarf hall, the sage's cave, Cardia), the fire theme
(the Earth Cave, Gurgu Volcano, the giant's tunnel) and the temple theme (the Temple of Fiends and the Sea Shrine).
The castles' theme of that pass is songs_legacy_towns.py; the live `castle` is songs_court.py.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_field import DORIAN, NAT_MINOR, PHRYGIAN, mode

HARMONIC_MINOR = (0, 2, 3, 5, 7, 8, 11)


# =========================================================================== DUNGEON
def dungeon() -> Song:
    """E phrygian, 70 bpm, 4/4.  Low drone, slow heartbeat bass, sparse tolling bells; the
    F-B tritone and a deliberate Bb carry the unease.  Form A A' B A'' (16 bars, ~55 s)."""
    scale = mode(4, PHRYGIAN)
    tracks = [
        Track("drone", "strings", dict(a=1.6, r=2.2, cutoff=520.0, detune=14.0, vib=0.004), gain=0.55),
        Track("pulse", "bass", dict(a=0.02, d=0.3, s=0.6, r=0.4, cutoff=420.0, slide=0.3), gain=0.7),
        Track("bells", "deep_bell", pan=0.25, gain=0.45, check=True),
        Track("pluck", "harp", pan=-0.35, gain=0.3, check=True),
        Track("wind", "wind", dict(a=1.8, r=2.0), pan=0.0, gain=0.6),
        Track("drums", "drums", dict(f0=82.4), bus="dry", gain=0.5),
    ]
    A_B = P("B5:2 r:4 G5:4  r:2 F5:4 E5:4  A5:2 C6:2  B5:4 r:4 E5:2")
    A2_B = P("E5:2 G5:4 B5:4  r:2 C6:4 B5:4  A5:2 F5:2  G5:2 r:4 F5:4")
    B_B = P("C6:2 B5:4 A5:4  F5:2 B5:2  D5:2 Bb4!:2  G#5:2 B5:2")
    A3_B = P("B5:2 r:4 G5:4  r:1  D6:2 B5:2  F5:2 D5:2")
    pl_a = Arp([0, 2, 1, 3], step=1.0, lo=52, span=6, vel=0.5)
    base = dict(
        drone=Pad(lo=40, count=3, vel=0.8),
        pulse=Bass([(0, 0.8, "r"), (1.5, 0.5, "r")], lo=34),
        drums=Drums(dict(T="o.......o.......")),
    )
    secs = [
        Section(4, "Em:1 Em:1 F:1 Em:1", {**base, "bells": A_B, "wind": P("r:1 r:1 E5:1 r:1")}),
        Section(4, "Em:1 Am:1 F:1 Em:1", {**base, "bells": A2_B, "pluck": pl_a}),
        Section(4, "Am:1 F:1 Dm:1 E:1", {**base, "bells": B_B, "pluck": pl_a, "wind": P("E5:1 r:1 B5:1 r:1")},
                levels={"drone": 1.25, "pulse": 1.15}),
        Section(4, "Em:1 F:1 Em:1 Bdim:1", {**base, "bells": A3_B, "wind": P("r:1 r:1 r:1 E5:1")},
                levels={"drone": 0.9}),
    ]
    return Song("dungeon", 70, 4, "E phrygian", scale, tracks, secs,
                echo=dict(delays=(0.31, 0.37), fb=0.5, wet=0.4, damp=2600.0),
                reverb=dict(wet=0.3, rt60=2.4), motif="E-F rocking over a low drone")


# =========================================================================== CAVE
def cave() -> Song:
    """A dorian, 92 bpm, 4/4: dripping harp arpeggios and a wandering flute, a little magic in the dark.
    Form A (8) B (8) A' (8) = 24 bars, ~63 s."""
    scale = mode(9, DORIAN)
    sc = set(scale)
    tracks = [
        Track("flute", "flute", pan=0.1, gain=0.6, check=True),
        Track("bells", "celesta", pan=0.3, gain=0.3, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.45),
        Track("drip", "chime", pan=0.4, gain=0.15),
        Track("bass", "bass", dict(cutoff=650.0, saw_mix=0.1), gain=0.5),
        Track("pad", "strings", dict(a=1.0, r=1.4, cutoff=1300.0, detune=12.0), gain=0.45),
    ]
    A = P("E5:4. D5:8 C5:4 A4:4  B4:2 D5:2  E5:4 G5:4 F#5:4 D5:4  E5:1  "
          "A5:4. G5:8 E5:4 C5:4  D5:2 B4:2  C5:4 A4:4 B4:4 G4:4  A4:1")
    B = P("C5:4 E5:4 G5:2  F#5:4 D5:4 A4:2  B4:4 D5:4 F#5:4 A5:4  G5:2 E5:2  "
          "C5:4 E5:4 A5:2  G5:4 E5:4 D5:2  B4:4 C5:4 D5:4 B4:4  E5:1")
    A_CH = "Am:1 G:1 D:1 Am:1 Am:1 G:1 F:1 Am:1"
    B_CH = "C:1 D:1 Bm:1 Em:1 Am:1 C:1 G:1 Em:1"
    harp = Arp([0, 2, 1, 3, 2, 4, 3, 1], step=0.5, lo=45, span=6, vel=0.5)
    drip = Arp([5, 3], step=2.0, lo=72, span=6, vel=0.4)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2.5, 1.4, "5")], lo=33), pad=Pad(lo=48, count=3, vel=0.7))
    secs = [
        Section(8, A_CH, {**base, "flute": A, "drip": drip}),
        Section(8, B_CH, {**base, "flute": B, "bells": B.transpose(12)}),
        Section(8, A_CH, {**base, "flute": A, "bells": A.shift_scale(-2, sc).transpose(12), "drip": drip},
                levels={"pad": 1.2}),
    ]
    return Song("cave", 92, 4, "A dorian", scale, tracks, secs,
                echo=dict(delays=(0.28, 0.34), fb=0.48, wet=0.38, damp=2800.0),
                reverb=dict(wet=0.28, rt60=2.2), motif="E5-D5-C5-A4 falling, with the dorian F#")


# =========================================================================== VOLCANO
def volcano() -> Song:
    """C harmonic minor, 104 bpm, 4/4: a heavy marching bass, brass calls and a pulse ostinato like lava pressing up.
    Form A (8) B (8) A' (8) = 24 bars, ~55 s."""
    scale = mode(0, HARMONIC_MINOR)
    sc = set(scale)
    tracks = [
        Track("lead", "brass", dict(a=0.05, r=0.2, bright=3600.0, dark=900.0), pan=0.05, gain=0.85, check=True),
        Track("harm", "strings", dict(a=0.1, r=0.4, cutoff=3000.0), pan=-0.2, gain=0.45, check=True),
        Track("ost", "pulse", dict(duty=0.125, a=0.002, d=0.06, s=0.35, r=0.05, cutoff=3200.0), pan=0.35, gain=0.35),
        Track("stab", "brass", dict(a=0.01, r=0.08, bright=3000.0), pan=-0.1, gain=0.55),
        Track("bass", "bass", dict(cutoff=900.0, saw_mix=0.45), gain=0.6),
        Track("pad", "strings", dict(a=0.4, r=0.8, cutoff=1600.0), gain=0.4),
        Track("drums", "drums", dict(f0=65.4), bus="dry", gain=0.7),
    ]
    A = P("C5:4 Eb5:4 G5:2  Ab5:4 G5:4 F5:2  Eb5:4 D5:4 C5:4 D5:4  B4:1  "
          "C5:4 Eb5:4 G5:2  C6:4 G5:4 Ab5:2  G5:4 F5:4 Eb5:4 D5:4  C5:1")
    B = P("Ab5:2 G5:2  F5:4 Eb5:4 D5:2  Eb5:2 G5:2  C6:1  "
          "Ab5:2 C6:2  B5:4 Ab5:4 G5:2  F5:4 Eb5:4 D5:4 F5:4  G5:1")
    A_CH = "Cm:1 Fm:1 Cm:1 G:1 Cm:1 Ab:1 Fm:1 Cm:1"
    B_CH = "Fm:1 Bb:1 Eb:1 Cm:1 Fm:1 G:1 Fm:1 G:1"
    ost = Arp([0, 2, 1, 2], step=0.25, lo=60, span=4, vel=0.5)
    stab = Stab([(0, .4), (1.5, .3), (3, .3)], lo=55, count=3, vel=0.6)
    bass = Bass([(0, .9, "r"), (1, .4, "r"), (1.5, .4, "r"), (2, .9, "5"), (3, .9, "r")], lo=36)
    drums = Drums(dict(k="x...x...x...x...", s="....x.......x...", T="x..............."),
                  fill=dict(k="x...x...x.x.x.x.", s="....x...x.x.xxxx"), fill_every=4)
    base = dict(bass=bass, pad=Pad(lo=48, count=3, vel=0.7), drums=drums, ost=ost)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "stab": stab, "harm": B.shift_scale(-2, sc)}, levels={"pad": 1.2}),
        Section(8, A_CH, {**base, "lead": A, "stab": stab, "harm": A.shift_scale(-2, sc)}, levels={"lead": 1.1}),
    ]
    return Song("volcano", 104, 4, "C harmonic minor", scale, tracks, secs,
                echo=dict(delays=(0.15, 0.19), fb=0.34, wet=0.24, damp=3000.0),
                reverb=dict(wet=0.16, rt60=1.4), motif="C5-Eb5-G5 call, Ab-G sigh")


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


LEGACY = dict(dungeon=dungeon, cave=cave, volcano=volcano, temple=temple)
