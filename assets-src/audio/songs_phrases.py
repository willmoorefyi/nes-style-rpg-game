"""Test phrases for the voices of the engine tranche (docs/MUSIC_PLAN.md 8, task 0): a few bars each, so that a
new patch or the sampled kit can be heard and checked before a track is written on it.

They are one-shots, original, and belong to no track: `audio.PHRASE_NAMES` are built only when asked for by name
(`build_audio.py --only phrase_glock`, or `listen.py`, which builds them into the review folder), never into
`assets/` by the audio stage, and they are in no manifest.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import MAJOR, NAT_MINOR, mode

ONE_SHOT = dict(loop=False, tail=1.4, fade_out=0.5, **SNES)
ECHO = dict(delays=(0.16, 0.16), fb=0.34, wet=0.26, damp=3200.0)


def phrase_tremolo() -> Song:
    """Tremolo strings: a held, shivering chord and a slow line over a timpani pulse (the tension type)."""
    tracks = [
        Track("line", "s_tremolo", pan=0.1, gain=0.6, check=True),
        Track("chord", "s_tremolo", pan=-0.25, gain=0.42),
        Track("timp", "s_timpani", gain=0.7),
    ]
    line = P("G#4:2 A4:2  C#5:2. B4:4  A4:2 F#4:2  G#4:1")
    secs = [Section(4, "C#m:1 A:1 F#m:1 G#:1", dict(line=line, chord=Pad(lo=52, count=2, vel=0.75),
                                                   timp=Bass([(0, .9, "r"), (1, .9, "r"), (2, .9, "r"), (3, .9, "r")], lo=37)))]
    return Song("phrase_tremolo", 100, 4, "C# minor", mode(1, NAT_MINOR), tracks, secs, echo=ECHO,
                reverb=dict(wet=0.12, rt60=1.4), motif="none (a voice test)", **ONE_SHOT)


def phrase_pipeorgan() -> Song:
    """Pipe organ: a toccata flourish, a run across three octave zones and two full chords over a pedal."""
    tracks = [
        Track("manual", "s_pipeorgan", pan=0.0, gain=0.5, check=True, gate=0.9),
        Track("pedal", "s_pipeorgan", pan=0.0, gain=0.5),
    ]
    manual = P("G5:8 F#5!:16 G5:16 D5:8 Bb4:8 G4:2  Eb5:8 D5:16 Eb5:16 C5:8 A4:8 F#4!:2  "
               "G4:16 Bb4:16 D5:16 G5:16 Bb5:16 G5:16 D5:16 Bb4:16 C5:16 Eb5:16 G5:16 C6:16 Eb6:16 C6:16 G5:16 Eb5:16  "
               "[D5 F#5! A5]:2 [G4 Bb4 D5 G5]:2")
    secs = [Section(4, "Gm:1 D:1 Gm:2 Cm:2 D:2 Gm:2", dict(manual=manual, pedal=Bass([(0, 3.8, "r")], lo=31)))]
    return Song("phrase_pipeorgan", 120, 4, "G minor", mode(7, NAT_MINOR), tracks, secs, echo=ECHO,
                reverb=dict(wet=0.2, rt60=2.0), motif="none (a voice test)", **ONE_SHOT)


def phrase_clarinet() -> Song:
    """Clarinet: a tune in its clear register, then the same an octave down in the dark one, over pizzicato."""
    tracks = [
        Track("clar", "s_clarinet", pan=-0.1, gain=0.62, check=True),
        Track("pizz", "s_pizz", pan=0.3, gain=0.8),
        Track("bass", "s_fretless", gain=0.42),
    ]
    tune = P("D5:4. Eb5:8 F5:4 Bb5:4  G5:4. F5:8 D5:2  Eb5:8 F5:8 G5:4 Bb5:4. A5:8  F5:1")
    parts = dict(pizz=Stab([(1, .4), (1.5, .4), (3, .4)], lo=58, count=2, vel=0.7),
                 bass=Bass([(0, 1.4, "r"), (2, .9, "5"), (3, .9, "r")], lo=34))
    ch = "Bb:1 Gm:1 Eb:1 F:1"
    secs = [Section(4, ch, dict(clar=tune, **parts)), Section(4, ch, dict(clar=tune.transpose(-12), **parts))]
    return Song("phrase_clarinet", 104, 4, "Bb major", mode(10, MAJOR), tracks, secs, echo=ECHO,
                reverb=dict(wet=0.1, rt60=1.2), motif="none (a voice test)", **ONE_SHOT)


def phrase_glock() -> Song:
    """Glockenspiel: a high, bright figure over a harp and a held choir."""
    tracks = [
        Track("glock", "s_glock", pan=0.2, gain=0.6, check=True),
        Track("harp", "s_harp", pan=-0.3, gain=0.5),
        Track("choir", "s_choir", pan=0.0, gain=0.3),
    ]
    fig = P("E6:8 G6:8 B6:4 A6:8 G6:8 E6:4  F#6:8 A6:8 D7:4 A6:2  G6:8 E6:8 C6:8 E6:8 G6:4 B6:4  D7:2 B6:2")
    secs = [Section(4, "C:1 D:1 C:1 G:1", dict(glock=fig, harp=Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=48, span=6, vel=0.6),
                                               choir=Pad(lo=55, count=2, vel=0.7)))]
    return Song("phrase_glock", 96, 4, "C Lydian", mode(0, (0, 2, 4, 6, 7, 9, 11)), tracks, secs, echo=ECHO,
                reverb=dict(wet=0.16, rt60=1.8), motif="none (a voice test)", **ONE_SHOT)


ROCK = dict(k="x.....x.x.....x.", s="....x.......x...", h="x.x.x.x.x.x.x.x.", H="..............x.")
FILL = dict(k="x...x...x...x...", s="xx..............", **{"1": "....xx..", "2": "........xx......", "3": "............xx.."})
FILL["1"] += "." * 8
HAND = dict(k="x.......x.x.....", r="....x.......x..x", t="x.x.x.x.x.x.x.x.", T="x...............")


def _kit_phrase(name: str, inst: str, hand: bool) -> Song:
    tracks = [Track("bass", "s_slap", gain=0.75, humanize=0.002), Track("drums", inst, bus="dry", gain=0.5)]
    bass = Bass([(0, .45, "r"), (.75, .2, "r"), (1, .45, "8"), (2, .45, "5"), (2.5, .45, "r"), (3.5, .45, "3")], lo=33)
    secs = [Section(4, "Am:1 F:1 G:1 E:1", dict(bass=bass, drums=Drums(ROCK, fill=FILL, fill_every=4, crash_first=True)))]
    if hand:
        secs.append(Section(2, "Am:1 Am:1", dict(bass=bass, drums=Drums(HAND))))
    return Song(name, 132, 4, "A minor", mode(9, NAT_MINOR), tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.2, damp=3600.0), reverb=dict(wet=0.07, rt60=0.8),
                motif="none (a voice test)", **ONE_SHOT)


def phrase_kit() -> Song:
    """The sampled kit (snes_kit.KIT): four bars of a rock beat with a fill round the toms, then two bars of the
    hand percussion (tambourine, rim) with a timpani stroke."""
    return _kit_phrase("phrase_kit", "kit", True)


def phrase_kit_old() -> Song:
    """The same four bars on the synthesised kit of the live tracks (instruments.DRUMS), for comparison."""
    return _kit_phrase("phrase_kit_old", "drums", False)


ALL = dict(phrase_tremolo=phrase_tremolo, phrase_pipeorgan=phrase_pipeorgan, phrase_clarinet=phrase_clarinet,
           phrase_glock=phrase_glock, phrase_kit=phrase_kit, phrase_kit_old=phrase_kit_old)
