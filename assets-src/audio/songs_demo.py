"""The three proof tracks of docs/MUSIC_PLAN.md (7): demo_battle, demo_town, demo_title.

Original compositions on the plan's own motifs (MUSIC_PLAN 3), played by the sampled-style voices of
snes_voices.py within the console's limits: eight notes at most at once (`max_voices`), a 16 kHz band
(`band_limit`), one shared echo delay in 16 ms steps.  They are in no manifest and replace no live track.
See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, Ev, P, Pad, Section, Song, Stab, Track
from .songs_field import MAJOR, NAT_MINOR, mode

SNES = dict(band_limit=16000.0, max_voices=8)


class Fig:
    """A broken-chord figure written as (octave, degree) steps from the chord's root: 'r', '2' (the ninth),
    '3' (the chord's own third or fourth), '5'.  One step every `step` beats, restarting on each chord."""

    def __init__(self, steps, step=0.25, lo=43, vel=0.6, accent=1.15):
        self.steps, self.step, self.lo, self.vel, self.accent = steps, step, lo, vel, accent

    def gen(self, ctx):
        out = []
        for s, d, c in ctx.chords:
            root = self.lo + ((c.root - self.lo) % 12)
            semis = {"r": 0, "2": 2, "3": c.intervals[1], "5": 7}
            for i in range(int(round(d / self.step))):
                octave, deg = self.steps[i % len(self.steps)]
                v = self.vel * (self.accent if i % 4 == 0 else 1.0)
                out.append(Ev(s + i * self.step, self.step * 0.9, (root + 12 * octave + semis[deg],), v))
        return out


# The crystal figure (MUSIC_PLAN 3.4): root, fifth, ninth, third, fifth, ninth, third, fifth, up three octaves
# and back.  An open add-nine chord in fifths and seconds, never the closed 1-2-3-5 run.
CRYSTAL = [(0, "r"), (0, "5"), (1, "2"), (1, "3"), (1, "5"), (2, "2"), (2, "3"), (2, "5"),
           (3, "r"), (2, "5"), (2, "3"), (2, "2"), (1, "5"), (1, "3"), (1, "2"), (0, "5")]


# =========================================================================== DEMO BATTLE
def demo_battle() -> Song:
    """A minor, 164 bpm, 4/4.  Slap-bass ostinato with a sixteenth pick-up, brass stabs, trumpet lead on the main
    theme's first cell in minor (C-B-A, up to E); the bridge turns to C major on the party motif.
    Form: intro 4, A 8, A' 8, B 8, C 8, break 4, A'' 8 = 48 bars, 70.2 s.  The four bars of the introduction play
    once (`intro_bars`); the loop is the 44 bars after them, 64.4 s.  The break is the introduction's own four bars
    (bass, stabs, kit), back as a breath before the reprise: without it the loop alone would be 58.5 s, under the
    plan's 60 (engine tranche, 2026-12-24)."""
    scale = mode(9, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.62, check=True),
        Track("harm", "s_strings", pan=-0.3, gain=0.42, check=True),
        Track("stab", "s_brass", pan=-0.15, gain=0.6, gate=0.9),
        Track("pad", "s_strings", pan=0.25, gain=0.42),
        Track("arp", "s_pizz", pan=0.35, gain=0.8),
        Track("bass", "s_slap", gain=0.62, humanize=0.002),
        Track("drums", "drums", bus="dry", gain=0.46),
    ]
    A17 = P("C5:8 B4:8 A4:8 E5:4. E5:4  E5:8 D5:8 C5:8 D5:4. E5:4  F5:8 E5:8 C5:8 A5:4. A5:4  "
            "G5:8 A5:8 B5:8 D6:4. B5:4  C5:8 B4:8 A4:8 E5:4. G5:4  A5:8 G5:8 E5:8 G5:4. A5:4  "
            "C6:4. A5:8 F5:4 A5:4")
    A8 = P("B5:4. G#5:8 E5:4 G#5:8 B5:8")
    A_LEAD = A17 + A8
    A_HARM = A17.shift_scale(-2, sc) + P("G#5:4. E5:8 B4:4 E5:8 G#5:8")
    B_LEAD = P("A5:2 C6:4 A5:4  B5:2 D6:4 B5:4  E6:2 D6:4 B5:4  C6:2. A5:4  "
               "A5:2 C6:4 F6:4  D6:2 B5:4 D6:4  E6:1  E6:8 D6:8 B5:8 G#5:8 E5:4 G#5:4")
    C_LEAD = P("C5:8 D5:8 G5:4 E5:2  B4:8 D5:8 G5:4 D5:2  C5:8 D5:8 A5:4 E5:2  B4:8 D5:8 G5:4 E5:2  "
               "F5:8 G5:8 C6:4 A5:2  E5:8 G5:8 C6:4 G5:2  D5:8 E5:8 A5:4 F5:2  E5:4 G#5:4 B5:4 E6:4")
    I_CH = "Am:1 Am:1 F:1 E:1"
    A_CH = "Am:1 Am:1 F:1 G:1 Am:1 Am:1 F:1 E:1"
    B_CH = "F:1 G:1 Em:1 Am:1 F:1 G:1 E:1 E:1"
    C_CH = "C:1 G:1 Am:1 Em:1 F:1 C:1 Dm:1 E:1"
    ost = Bass([(0, .45, "r"), (.5, .2, "r"), (.75, .2, "r"), (1, .45, "8"), (1.5, .45, "r"),
                (2, .45, "5"), (2.5, .2, "r"), (2.75, .2, "r"), (3, .45, "8"), (3.5, .45, "3")], lo=33)
    run = Bass([(0, .45, "r"), (.5, .45, "r"), (1, .45, "r"), (1.5, .45, "r"),
                (2, .45, "r"), (2.5, .45, "r"), (3, .45, "8"), (3.5, .45, "r")], lo=33)
    stab = Stab([(0, .3), (1.5, .3), (3, .3), (3.5, .3)], lo=57, count=2, vel=0.75)
    arp = Arp([0, 2, 1, 3, 2, 4, 3, 1], step=0.5, lo=60, span=5, vel=0.6)
    d_in = Drums(dict(k="x.......x.......", h="x.x.x.x.x.x.x.x."),
                 fill=dict(k="x...x...x.x.....", s="....x...x.x.xxxx"), fill_every=4)
    d_main = dict(k="x.....x.x.....x.", s="....x.......x...", h="x.x.x.x.x.x.x.x.")
    d_fill = dict(k="x.....x.x.......", s="....x.....x.xxxx", **{"1": "........x.x....."})
    drums = Drums(d_main, fill=d_fill, fill_every=4, crash_first=True)
    secs = [
        Section(4, I_CH, dict(bass=ost, stab=stab, drums=d_in), levels={"stab": 0.8}),
        Section(8, A_CH, dict(lead=A_LEAD, bass=ost, stab=stab, drums=drums)),
        Section(8, A_CH, dict(lead=A_LEAD, harm=A_HARM, bass=ost, stab=stab, drums=drums)),
        Section(8, B_CH, dict(lead=B_LEAD, harm=B_LEAD.transpose(-12), bass=ost, stab=stab, drums=drums),
                levels={"harm": 1.25}),
        Section(8, C_CH, dict(lead=C_LEAD, pad=Pad(lo=55, count=2, vel=0.75), arp=arp, bass=run, drums=drums)),
        Section(4, I_CH, dict(bass=ost, stab=stab, drums=d_in), levels={"stab": 0.8}),
        Section(8, A_CH, dict(lead=A_LEAD, harm=A_HARM, bass=ost, stab=stab, drums=drums),
                levels={"lead": 1.08, "harm": 1.15}),
    ]
    return Song("demo_battle", 164, 4, "A minor", scale, tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.22, damp=3600.0),
                reverb=dict(wet=0.07, rt60=0.8), drive=0.9,
                motif="main theme cell in minor (A); party motif (C section)", intro_bars=4, **SNES)


# =========================================================================== DEMO TOWN
def demo_town() -> Song:
    """F major, 104 bpm, 4/4.  Oboe tune that opens on the party motif (F-G-C-A) over off-beat pizzicato and a
    stepping bass; the flute answers in the middle and joins a third above in the reprise; the close quotes the
    main theme's first cell.  Form: A 8, B 8, A' 8, close 4 = 28 bars, 64.6 s."""
    scale = mode(5, MAJOR)
    sc = set(scale)
    tracks = [
        Track("oboe", "s_oboe", pan=-0.1, gain=0.6, check=True),
        Track("flute", "s_flute", pan=0.2, gain=0.6, check=True),
        Track("pizz", "s_pizz", pan=0.3, gain=0.85),
        Track("harp", "s_harp", pan=-0.35, gain=0.5),
        Track("pad", "s_strings", pan=0.0, gain=0.3),
        Track("bass", "s_fretless", gain=0.42),
        Track("drums", "drums", bus="dry", gain=0.3),
    ]
    A = P("F5:8 G5:8 C6:4 A5:4. G5:8  G5:4. E5:8 G5:2  F5:8 G5:8 A5:4 D5:4. E5:8  F5:4. D5:8 Bb4:2  "
          "A4:8 C5:8 F5:4 A5:4. G5:8  Bb5:4 A5:8 G5:8 F5:4 D5:4  E5:4. F5:8 G5:4 E5:4  F5:2. r:4")
    B = P("D6:4. C6:8 Bb5:4 D6:4  C6:4. Bb5:8 G5:2  E6:4. D6:8 C6:4 A5:4  D6:2. A5:4  "
          "Bb5:4. C6:8 D6:4 F6:4  E6:4. D6:8 C6:4 G5:4  A5:4 C6:4 F6:2  D6:4 Bb5:4 G5:4 E5:4")
    B_UNDER = P("F5:1  E5:1  E5:2 C5:2  F5:1  D5:1  G5:2 E5:2  C5:2 D5:2  Bb4:2 C5:2")
    CLOSE = P("D5:4. C5:8 Bb4:4 F5:4  A5:4. G5:8 F5:4 C6:4  Bb5:2 G5:4 D5:4  E5:4 G5:4 C6:2")
    A_CH = "F:1 C/E:1 Dm:1 Bb:1 F/A:1 Gm7:1 C:1 F:1"
    B_CH = "Bb:1 C:1 Am:1 Dm:1 Bb:1 C:1 F:2 Dm:2 Gm:2 C:2"
    C_CH = "Bb:1 F/A:1 Gm7:1 C:1"
    bass = Bass([(0, 1.4, "r"), (1.5, .45, "r"), (2, .9, "8"), (3, .9, "r")], lo=41)
    off2 = Stab([(1, .4), (1.5, .4), (3, .4)], lo=60, count=2, vel=0.7)
    off1 = Stab([(1, .4), (1.5, .4), (3, .4)], lo=64, count=1, vel=0.7)
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=53, span=6, vel=0.6)
    pad = Pad(lo=57, count=2, vel=0.7)
    perc = Drums(dict(h="..x...x...x...x.", k="x.......x......."))
    secs = [
        Section(8, A_CH, dict(oboe=A, pizz=off2, pad=pad, bass=bass, drums=perc)),
        Section(8, B_CH, dict(flute=B, oboe=B_UNDER, harp=harp, pad=pad, bass=bass, drums=perc),
                levels={"oboe": 0.7}),
        Section(8, A_CH, dict(oboe=A, flute=A.shift_scale(2, sc), pizz=off1, harp=harp, pad=pad, bass=bass,
                              drums=perc), levels={"flute": 0.7}),
        Section(4, C_CH, dict(oboe=CLOSE, pizz=off2, pad=pad, bass=bass, drums=perc)),
    ]
    return Song("demo_town", 104, 4, "F major", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.36, wet=0.28, damp=3200.0),
                reverb=dict(wet=0.12, rt60=1.2),
                motif="party motif (bar 1); main theme cell (close)", **SNES)


# =========================================================================== DEMO TITLE
def demo_title() -> Song:
    """G major, 76 bpm, 4/4: the prelude.  The harp's crystal figure alone, then the main theme on the flute, then
    on strings with a horn line under it; a music box closes on the party motif and the harp turns back.
    Form: intro 4, A 8, A' 8, close 4 = 24 bars, 75.8 s."""
    scale = mode(7, MAJOR)
    tracks = [
        Track("harp", "s_harp", pan=-0.2, gain=0.5, humanize=0.003),
        Track("flute", "s_flute", pan=0.15, gain=0.66, check=True),
        Track("strings", "s_strings", pan=0.1, gain=0.6, check=True),
        Track("horn", "s_horn", pan=-0.3, gain=0.52, check=True),
        Track("box", "s_musicbox", pan=0.35, gain=0.85, check=True),
        Track("choir", "s_choir", pan=0.0, gain=0.3),
        Track("pad", "s_strings", pan=0.0, gain=0.3),
        Track("bass", "s_fretless", gain=0.4),
    ]
    T1 = P("B5:4. A5:8 G5:4 D6:4  E6:2. D6:8 B5:8  C6:4. B5:8 A5:4 E6:4  D6:2. r:4")
    T2 = P("B5:4. A5:8 G5:4 D6:4  G6:2. F#6:8 E6:8  D6:4 C6:8 B5:8 A5:4. G5:8  G5:1")
    HORN = P("D4:2 G4:2  G4:2. E4:4  E4:2 A4:2  G4:2 F#4:2  D4:2 G4:2  B4:2 C5:2  B4:2 C5:4 A4:4  B4:1")
    BOX = P("C6:8 D6:8 G6:4 E6:2  B5:8 D6:8 G6:4 D6:2  A5:8 B5:8 E6:4 C6:2  A5:4 D6:4 F#6:2")
    I_CH = "G:1 Em:1 C:1 D:1"
    A_CH = "G:1 C:1 Am:1 Dsus4:2 D:2 G:1 Em:2 C:2 G/D:2 D7:2 G:1"
    C_CH = "C:1 G/B:1 Am7:1 D:1"
    harp = Fig(CRYSTAL, step=0.25, lo=43, vel=0.62)
    bass = Bass([(0, 3.8, "r")], lo=36)
    secs = [
        Section(4, I_CH, dict(harp=harp, choir=Pad(lo=55, count=3, vel=0.6)), levels={"harp": 1.15}),
        Section(8, A_CH, dict(harp=harp, flute=T1 + T2, pad=Pad(lo=55, count=3, vel=0.7), bass=bass)),
        Section(8, A_CH, dict(harp=harp, strings=T1 + T2, flute=P("r:1 r:1 r:1 r:1") + T2, horn=HORN,
                              pad=Pad(lo=55, count=2, vel=0.7), bass=bass), levels={"flute": 0.75}),
        Section(4, C_CH, dict(harp=harp, box=BOX, choir=Pad(lo=55, count=3, vel=0.7), bass=bass)),
    ]
    return Song("demo_title", 76, 4, "G major", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.48, wet=0.38, damp=2800.0),
                reverb=dict(wet=0.2, rt60=2.2), drive=0.6,
                motif="crystal figure (harp); main theme (flute, strings); party motif (music box)", **SNES)


ALL = dict(demo_battle=demo_battle, demo_town=demo_town, demo_title=demo_title)
