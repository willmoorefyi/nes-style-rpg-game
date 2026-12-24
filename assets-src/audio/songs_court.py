"""Music tranche 4 (docs/MUSIC_PLAN.md 4 and 8): castle, the theme of the castles (Cornelia, Elfheim, the Western
Keep, the Citadel of Trials).

An original processional on the SNES route.  The castle theme of pass CG-5 that it replaced is kept in
songs_legacy_towns.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_demo import SNES
from .songs_field import MAJOR, mode


# =========================================================================== CASTLE
def castle() -> Song:
    """Bb major, 84 bpm, 4/4: a processional.  The brass carry bars 5 to 8 of the main theme (MUSIC_PLAN 3.1: the
    cell, its rise to the octave and the walk home; here D C Bb, up to F | up to Bb, A G | F Eb D C, Bb) at twice
    their length, in the main theme's own dotted rhythm; the strings move under the held notes; a harp, a walking
    fretless bass, timpani on tonic and dominant, snare ruffs into the bar.  The middle eight turns to G minor
    and ends on the dominant through its own dominant; the reprise puts a second brass voice a third below and
    closes deceptively (F7 to G minor) and then plagally (Eb to Bb).
    Form: A 8, B 8, A' 8 = 24 bars, 68.6 s."""
    scale = mode(10, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "s_brass", pan=0.05, gain=0.62, check=True),
        Track("second", "s_brass", pan=-0.2, gain=0.5, check=True),
        Track("counter", "s_strings", pan=0.3, gain=0.38, check=True),
        Track("harp", "s_harp", pan=-0.35, gain=0.46),
        Track("bass", "s_fretless", gain=0.46),
        Track("timp", "s_timpani", pan=0.0, gain=0.75, bus="dry"),
        Track("drums", "kit", bus="dry", gain=0.6),
    ]
    A16 = P("D5:2 D5:4. C5:8  Bb4:2 F5:2  Bb5:1  Bb5:4. A5:8 G5:2  F5:2 Eb5:4. D5:8  C5:2. Bb4:4  ")
    A = A16 + P("Bb4:2 G4:4. Bb4:8  C5:2. r:4")
    A2 = A16 + P("Bb4:2 C5:4. Bb4:8  Bb4:1")
    B = P("D5:2 G5:4. F5:8  F5:2. D5:4  Eb5:2 G5:4. F5:8  F5:2. D5:4  "
          "Eb5:4. D5:8 C5:4 G5:4  F5:2 Bb5:2  G5:4. F5:8 E5:4. G5:8  F5:2. r:4")
    UNDER16 = P("F4:2 Bb4:2  F4:2 D4:2  D4:4 G4:4 Bb4:4 D5:4  Eb5:2 Bb4:2  D5:2 Bb4:2  A4:2. F4:4  ")
    UNDER = UNDER16 + P("G4:2 G4:2  A4:4 F4:4 C4:2")
    UNDER2 = UNDER16 + P("G4:2 G4:2  F4:2 D4:2")
    TIMP16 = P("Bb2:4 r:2.  r:1  Bb2:4 r:2.  Bb2:4 r:2.  Bb2:4 r:4 F2:4 r:4  F2:4 r:4 F2:4 F2:8 F2:8  ")
    TIMP = TIMP16 + P("Bb2:4 r:4 Bb2:4 r:4  F2:4 F2:8 F2:8 F2:4 r:4")
    TIMP2 = TIMP16 + P("Bb2:4 r:4 Bb2:4 r:4  Bb2:4 F2:8 F2:8 Bb2:2")
    TIMP_B = P("r:1  r:1  r:1  Bb2:4 r:2.  r:1  Bb2:4 r:2.  r:1  F2:4 r:4 F2:8 F2:8 F2:4")
    A_CH = "Bb:1 Bb:1 Gm:1 Eb:1 Bb:1 F7:1 Gm:2 Eb:2 F:1"
    A2_CH = "Bb:1 Bb:1 Gm:1 Eb:1 Bb:1 F7:1 Gm:2 Eb:2 Bb:1"
    B_CH = "Gm:1 Dm:1 Eb:1 Bb:1 Cm:1 Bb:1 Eb:2 C7:2 F:1"
    walk = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "3")], lo=34)
    harp = Arp([0, 2, 1, 3, 2, 4, 3, 1], step=0.5, lo=58, span=5, vel=0.55)
    ruff = Drums(dict(s="x.......x.....oo"), fill=dict(s="x.....oox.ooxooo"), fill_every=4)
    base = dict(harp=harp, bass=walk, drums=ruff)
    secs = [
        Section(8, A_CH, {**base, "lead": A, "counter": UNDER, "timp": TIMP}),
        Section(8, B_CH, {**base, "lead": B, "counter": Pad(lo=58, count=2, vel=0.7), "timp": TIMP_B},
                levels={"lead": 0.9}),
        Section(8, A2_CH, {**base, "lead": A2, "second": A2.shift_scale(-2, sc), "counter": UNDER2, "timp": TIMP2},
                levels={"lead": 1.08}),
    ]
    return Song("castle", 84, 4, "Bb major", scale, tracks, secs,
                echo=dict(delays=(0.208, 0.208), fb=0.38, wet=0.28, damp=3000.0),
                reverb=dict(wet=0.16, rt60=1.8),
                motif="main theme, bars 5 to 8, at twice their length (brass)", **SNES)


ALL = dict(castle=castle)
