"""The songs of the depths that the game played before music tranche 6 (docs/MUSIC_PLAN.md 13), as they were (pulse
leads, saw strings, FM bells): the old dungeon here, and `LEGACY`, the four together, with the old cave and volcano
of songs_caves.py and the old temple of songs_halls.py (pass CG-5; they stay in their own modules).  Kept,
unregistered: no id of `LEGACY` is in the song registry, so nothing here is built.  The live songs of these ids
are songs_depths.py (dungeon, cave) and songs_lairs.py (volcano, temple).  See songs_field.py for the notation.
"""
from __future__ import annotations

from . import songs_caves, songs_halls
from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_field import PHRYGIAN, mode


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


LEGACY = dict(dungeon=dungeon, **songs_caves.LEGACY, **songs_halls.LEGACY)
