"""Music tranche 1, the battle set (docs/MUSIC_PLAN.md 4, 8): how a fight ends.  victory and gameover, one-shots.

Original compositions on the plan's motifs (MUSIC_PLAN 3.2 the party motif, 3.5 the loss motif) on the SNES
route.  The battle themes are songs_fight.py; the songs these ids played before are kept, unregistered, in
songs_legacy_fight.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_demo import SNES
from .songs_field import MAJOR, NAT_MINOR, mode


# =========================================================================== VICTORY (one-shot)
def victory() -> Song:
    """C major, 138 bpm, 4/4: the victory fanfare, played once.  The party motif twice (C D G E on the tonic,
    F G C A on the subdominant) on the trumpet with a second brass voice a third below, a call on the dominant
    under a snare and timpani roll, and a held C major chord with the third on top; a harp runs up through every
    bar, the strings hold the chords.  4 bars and a ringing tail, 9.0 s."""
    scale = mode(0, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.62, check=True, gate=0.97),
        Track("second", "s_brass", pan=-0.2, gain=0.5, check=True, gate=0.97),
        Track("strings", "s_strings", pan=0.2, gain=0.36),
        Track("harp", "s_harp", pan=0.3, gain=0.5, check=True),
        Track("timp", "s_timpani", bus="dry", gain=0.9, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.55),
    ]
    MOTIF = P("C5:8 D5:8 G5:4 E5:2  F5:8 G5:8 C6:4 A5:2")
    CALL = P("D6:8 D6:8 D6:4 B5:4 D6:4")
    HOLD = P("E6:1")
    run = Arp([0, 1, 2, 3, 4, 5, 6, 7], step=0.25, lo=48, span=8, vel=0.6)
    pad = Pad(lo=55, count=2, vel=0.75)
    secs = [
        Section(2, "C:1 F:1", dict(lead=MOTIF, second=MOTIF.shift_scale(-2, sc), strings=pad, harp=run,
                                   timp=P("C3:4 r:4 G2:8 G2:8 C3:4  C3:4 r:4 C3:8 C3:8 C3:4"))),
        Section(1, "G:1", dict(lead=CALL, second=CALL.shift_scale(-2, sc), strings=pad, harp=run,
                               timp=P(" ".join(f"G2:16@{0.45 + 0.03 * i:.2f}" for i in range(16))),
                               drums=Drums(dict(s="ooooooooxxxxxxXX")))),
        Section(1, "C:1", dict(lead=HOLD, second=HOLD.shift_scale(-2, sc), strings=pad,
                               harp=P("C4:16 E4:16 G4:16 C5:16 E5:16 G5:16 C6:16 E6:16 G6:2"),
                               timp=P("C3:1"), drums=Drums(dict(C="X...............")))),
    ]
    return Song("victory", 138, 4, "C major", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.34, wet=0.26, damp=3200.0),
                reverb=dict(wet=0.16, rt60=1.4), drive=0.8, loop=False, tail=2.05, fade_out=1.6,
                motif="party motif, twice (trumpet and brass in thirds), to a held chord", **SNES)


# =========================================================================== GAME OVER (one-shot)
def gameover() -> Song:
    """A minor, 60 bpm, 4/4: the game over, played once.  A piano alone states the loss motif (C B, up to E; D C,
    down to A) over its own slow broken chords and a held bass; the strings come in under its second bar and
    answer with the motif's first half an octave lower, which hangs on the fifth over an open A (no third).
    3 bars and a tail, 14.0 s."""
    scale = mode(9, NAT_MINOR)
    tracks = [
        Track("piano", "s_piano", pan=0.05, gain=0.7, check=True, gate=0.99),
        Track("left", "s_piano", pan=-0.15, gain=0.6),
        Track("strings", "s_strings", pan=0.2, gain=0.56, check=True, gate=0.99),
        Track("pad", "s_strings", pan=-0.2, gain=0.36),
        Track("bass", "s_fretless", gain=0.4),
    ]
    left = Arp([0, 1, 2, 1], step=1.0, lo=45, span=3, vel=0.55)
    bass = Bass([(0, 3.9, "r")], lo=33)
    pad = Pad(lo=57, count=2, vel=0.7)
    secs = [
        Section(1, "Am:1", dict(piano=P("C5:4 B4:4 E5:2"), left=left, bass=bass)),
        Section(1, "Dm:2 Am:2", dict(piano=P("D5:4 C5:4 A4:2"), left=left, pad=pad, bass=bass)),
        Section(1, "Fmaj7:2 A5:2", dict(strings=P("C4:4 B3:4 E4:2"), piano=P("r:2 [A2 E3]:2@0.6"), pad=pad, bass=bass)),
    ]
    return Song("gameover", 60, 4, "A minor (open ending)", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.46, wet=0.36, damp=2800.0),
                reverb=dict(wet=0.22, rt60=2.2), drive=0.6, loop=False, tail=2.0, fade_out=3.5,
                motif="loss motif (piano; its first half answered by the strings, left on the fifth)", **SNES)


ALL = dict(victory=victory, gameover=gameover)
