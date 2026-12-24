"""Original composition (pass CG-5): temple, as the game played it before music tranche 6 (docs/MUSIC_PLAN.md 15).
Kept, unregistered (`LEGACY`, with songs_legacy_depths.py): nothing here is built; the live `temple` is
songs_lairs.py.  See songs_field.py for notation.

The NES original's role (docs/CLASSIC_GAPS_PLAN.md 8): the temple theme (the Temple of Fiends and the Sea Shrine).  Original
music.  The castles' theme of that pass is songs_legacy_towns.py; the live `castle` is songs_court.py.
"""
from __future__ import annotations

from .music import Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import NAT_MINOR, mode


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


LEGACY = dict(temple=temple)
