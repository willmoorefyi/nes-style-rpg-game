"""Music tranche 2, the great foes (docs/MUSIC_PLAN.md 4, 8): fiend, and the generators the three tracks share.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The Chaos fight's two tracks are songs_chaos.py.
See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Bass, Drums, Ev, P, Pad, Pattern, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import NAT_MINOR, mode

# The fiend motif, "The Unmaking" (MUSIC_PLAN 3.3), as semitones above its tonic: 1, up a tritone to b5, down to
# 4 | b2, b3, 1.  As a bass ostinato it is played in even notes (`E E Bb A | F F G E`).
UNMAKING_8 = (0, 0, 6, 5, 1, 1, 3, 0)                       # eight eighths: one bar of 4/4
UNMAKING_12 = (0, 0, 6, 5, 5, 0, 1, 1, 3, 0, 12, 0)         # twelve eighths: one bar of 12/8, the last pulse leaps


class Unmaking:
    """The fiend motif as a bass ostinato: `degrees` (semitones above the root), one every `step` beats, starting
    again on each chord's root (a half-bar chord gets the motif's first half).  With `pedal` (a pitch class) the
    chords are ignored and the figure runs on that note for the whole section.  Every `accent`th note is the loud
    one."""

    def __init__(self, degrees, step=0.5, lo=40, pedal=None, vel=0.85, accent=2):
        self.degrees, self.step, self.lo, self.pedal, self.vel, self.accent = degrees, step, lo, pedal, vel, accent

    def gen(self, ctx):
        spans = ctx.chords if self.pedal is None else [(0.0, ctx.length, None)]
        out = []
        for s, d, c in spans:
            pc = c.bass_pc if c is not None else self.pedal
            root = self.lo + ((pc - self.lo) % 12)
            for i in range(int(round(d / self.step))):
                note = root + self.degrees[i % len(self.degrees)]
                out.append(Ev(s + i * self.step, self.step * 0.9, (note,), self.vel * (1.0 if i % self.accent == 0 else 0.8)))
        return out


class Hits:
    """Percussion written over any number of bars: {lane: 'x..o'} with four steps a beat, the lines repeated to the
    section's end (`Drums` writes one bar and cannot phrase a 7/8 turn across two)."""

    VEL = {"x": 0.8, "X": 1.0, "o": 0.4}

    def __init__(self, lanes):
        self.lanes = lanes

    def gen(self, ctx):
        out = []
        steps = int(round(ctx.length * 4))
        for lane, line in self.lanes.items():
            for i in range(steps):
                ch = line[i % len(line)]
                if ch in self.VEL:
                    out.append(Ev(i * 0.25, 0.2, (lane,), self.VEL[ch]))
        return out


def chromatic(p: Pattern) -> Pattern:
    """`p` with every note marked deliberate: a line taken out of the song's key (a sequence rising by semitones,
    a statement a third away) is exempt from the scale check as a whole."""
    return Pattern([Ev(e.t, e.dur, e.notes, e.vel, True) for e in p.events], p.length)


# =========================================================================== FIEND
def fiend() -> Song:
    """D minor, 12/8 at a dotted quarter of 150 (written as bars of six quarters at 225: an eighth is `:8`, a
    pulse `:4.`, a bar `:1.`): the four fiends' battle.  The fiend motif is the bass, twelve eighths a bar on every
    chord's root (D D Ab G G D | Eb Eb F D, a leap, D); organ, then organ and brass in octaves, state it in full in
    a galloping long-short rhythm.  In the middle the brass begin the main theme's cell in the minor (F E D, up to
    A) and are broken off each time by the organ's motif; the bridge takes the motif up by semitones (D, Eb, E)
    under tremolo strings to the dominant.  Choir stabs, toms and pitched timpani.
    Form: intro 4 (once: the bass alone, then toms and choir), A 8, A' 8, B 8, bridge 8, A'' 8 = 44 bars; the loop
    is 40 bars, 64.0 s."""
    scale = tuple(sorted(set(mode(2, NAT_MINOR)) | {1}))             # D minor with the leading note C#
    tracks = [
        Track("organ", "s_organ", pan=0.12, gain=0.52, check=True),
        Track("brass", "s_brass", pan=-0.2, gain=0.56, check=True),
        Track("choir", "s_choir", pan=0.0, gain=0.6, gate=0.9),
        Track("trem", "s_tremolo", pan=0.3, gain=0.4),
        Track("bass", "s_slap", gain=0.62, humanize=0.002),
        Track("timp", "s_timpani", bus="dry", gain=0.68, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.43),
    ]
    # the motif in full, broadened to the gallop: the tonic struck again on the short note before the leap
    MOTIF = P("D5:2 D5:8 Ab5!:8 G5:2.  Eb5!:2 Eb5!:8 F5:8 D5:2.")
    A = (MOTIF + P("F5:4 G5:8 A5:4 Bb5:8 D6:2.  C#6:4. A5:4. E5:4 F5:8 E5:4.")
         + P("D5:2 D5:8 Ab5!:8 G5:2.  Eb5!:2 Eb5!:8 F5:8 D5:4. A5:4.  "
             "Bb5:4 A5:8 G5:4 Bb5:8 D6:4 C6:8 Bb5:4 G5:8  A5:2. C#6:4. E6:4."))
    # the theme's cell (3 2 1, up to 5) in the minor on the brass, three times, each broken off; the organ answers
    B_BRASS = P("F4:2 E4:4 D4:4. A4:4.  r:1.  G4:2 F4:4 E4:4. C5:4.  r:1.  "
                "D5:2 C5:4 Bb4:4. F5:4.  G5:2. D5:2.  C#5:1.  C#5:2. E5:4. r:4.")
    B_ORGAN = P("r:1.  D4:2 D4:8 Ab4!:8 G4:2.  r:1.  Eb4!:2 Eb4!:8 F4:8 D4:2.  r:1.  r:1.  "
                "A4:4 A4:8 Bb4:4 A4:8 C#5:4 C#5:8 D5:4 C#5:8  E5:4 E5:8 F5:4 E5:8 A5:2.")
    low = MOTIF.transpose(-12)
    HAMMER = P("A4:4. A4:4. A4:4. A4:4.  A4:4 A4:8 A4:4 A4:8 C#5:4 C#5:8 E5:4 E5:8")
    BRIDGE = low + chromatic(low.transpose(1)) + chromatic(low.transpose(2)) + HAMMER
    A_CH = "Dm:1. Dm:1. Bb:1. A:1. Dm:1. Dm:1. Gm:1. A:1."
    B_CH = "Bb:1. Dm:1. C:1. Dm:1. Bb:1. Gm:1. A:1. A:1."
    BR_CH = "Dm:1. Dm:1. Ebm:1. Ebm:1. Em:1. Em:1. A:1. A:1."
    ost = Unmaking(UNMAKING_12, step=0.5, lo=38, accent=3)
    stab = Stab([(0, .6), (2.5, .4), (3, .6)], unit=6.0, lo=57, count=2, vel=0.8)
    trem = Pad(lo=62, count=2, vel=0.75)
    timp = Bass([(0, 1.3, "r"), (3, 1.3, "l5")], unit=6.0, lo=45, vel=0.85)
    # 24 steps a bar; the four pulses are steps 0, 6, 12 and 18.  Never more than two drums at once (the voices).
    gallop = {"k": "x.........x.x.........x.", "s": "......x...........x.....", "3": "....x...........x......."}
    fill = {"k": "x.....x.....x...........", "s": "......x.................", "1": "............x.x.........",
            "2": "................x.x.....", "3": "....................x.xX"}
    toms = {"k": "x...........x...........", "3": "....x.x...x.....x.x...x.", "2": "......................x."}
    drums = Drums(gallop, fill=fill, fill_every=4, crash_first=True)
    full = dict(bass=ost, timp=timp, drums=drums)
    secs = [
        Section(2, "Dm:1. Dm:1.", dict(bass=ost, timp=timp), levels={"bass": 1.1}),
        Section(2, "Dm:1. Dm:1.", dict(bass=ost, timp=timp, choir=stab, drums=Drums(toms, fill=fill, fill_every=2)),
                levels={"choir": 0.8}),
        Section(8, A_CH, {**full, "organ": A}),
        Section(8, A_CH, {**full, "organ": A, "brass": A.transpose(-12), "choir": stab}, levels={"organ": 0.9}),
        Section(8, B_CH, {**full, "brass": B_BRASS, "organ": B_ORGAN, "choir": stab}, levels={"choir": 0.7}),
        Section(8, BR_CH, {**full, "organ": BRIDGE, "brass": BRIDGE.transpose(-12), "trem": trem}),
        Section(8, A_CH, {**full, "organ": A, "brass": A.transpose(-12), "choir": stab},
                levels={"organ": 0.95, "brass": 1.08}),
    ]
    return Song("fiend", 225, 6, "D minor (12/8)", scale, tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.22, damp=3400.0),
                reverb=dict(wet=0.09, rt60=1.0), drive=0.9,
                motif="fiend motif in full (bass ostinato; organ and brass); main theme cell, broken off (brass, B)",
                intro_bars=4, **SNES)


ALL = dict(fiend=fiend)
