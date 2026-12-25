"""Original compositions (pass CG-5): cave, volcano, as the game played them before music tranche 6
(docs/MUSIC_PLAN.md 15).  Kept, unregistered (`LEGACY`, with songs_legacy_depths.py): nothing here is built; the
live songs of these ids are songs_depths.py (cave) and songs_lairs.py (volcano).  See songs_field.py for notation.

The NES original's roles (docs/CLASSIC_GAPS_PLAN.md 8): the caverns' theme (Matoya's cave, the Ice Cave, the waterfall, the dwarf
hall, the sage's cave, Cardia) and the fire theme (the Earth Cave, Gurgu Volcano, the giant's tunnel).  Original music.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_field import NAT_MINOR, mode

DORIAN = (0, 2, 3, 5, 7, 9, 10)
HARMONIC_MINOR = (0, 2, 3, 5, 7, 8, 11)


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


LEGACY = dict(cave=cave, volcano=volcano)
