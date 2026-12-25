"""Music tranche 5 (docs/MUSIC_PLAN.md 4, 8): the key-item fanfare, a one-shot.

An original jingle on the party motif (MUSIC_PLAN 3.2) on the SNES route.  The inn's jingle is songs_rooms.py, the
victory fanfare songs_outcome.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, P, Section, Song, Track
from .songs_demo import SNES
from .songs_field import MAJOR, mode


# =========================================================================== KEY ITEM (one-shot)
def keyitem() -> Song:
    """C major, 132 bpm, 4/4: the fanfare of a key item, played once when the party receives one.  The party motif
    once (C D G E) as IV - V - I: trumpet over a second brass voice a third below (a fourth under the leap), a harp
    run in sixteenths up through the three chords, the timpani on the dominant and home.  1 bar and a ringing
    tail, 3.0 s."""
    scale = mode(0, MAJOR)
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.62, check=True),
        Track("second", "s_brass", pan=-0.2, gain=0.5, check=True),
        Track("harp", "s_harp", pan=0.3, gain=0.5),
        Track("timp", "s_timpani", bus="dry", gain=0.9, humanize=0.002),
    ]
    sec = Section(1, "F:4 G:4 C:2", dict(
        lead=P("C5:8 D5:8 G5:4 E5:2"),
        second=P("A4:8 B4:8 D5:4 C5:2"),
        harp=Arp([0, 1, 2, 3, 4, 5, 6, 7], step=0.25, lo=48, span=8, vel=0.6),
        timp=P("G2:8 G2:8 G2:4 C3:2"),
    ))
    return Song("keyitem", 132, 4, "C major", scale, tracks, [sec],
                echo=dict(delays=(0.176, 0.176), fb=0.34, wet=0.26, damp=3200.0),
                reverb=dict(wet=0.16, rt60=1.4), drive=0.8, loop=False, tail=1.2, fade_out=1.0,
                motif="party motif, once (trumpet and brass in thirds)", **SNES)


ALL = dict(keyitem=keyitem)
