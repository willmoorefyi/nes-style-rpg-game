"""Music tranche 1, the battle set (docs/MUSIC_PLAN.md 4, 8): battle, battle_remix, boss.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band, the sampled kit.  The victory fanfare and the game
over are songs_outcome.py; the songs these ids played before are kept, unregistered, in songs_legacy_fight.py.
See songs_field.py for the note notation.
"""
from __future__ import annotations

import dataclasses

from .music import Arp, Bass, Drums, Ev, P, Pad, Section, Song, Track
from .songs_demo import SNES, demo_battle
from .songs_field import NAT_MINOR, mode


# =========================================================================== BATTLE
def battle() -> Song:
    """A minor, 164 bpm, 4/4: the plan's battle theme as the demo proved it (songs_demo.demo_battle: a slap-bass
    ostinato with a sixteenth pick-up, brass stabs, the trumpet on the main theme's cell in the minor, the party
    motif in sequence in the bridge), note for note, with its kit moved to the sampled one.  No feedback on the
    demo was recorded at its sign-off, so nothing else changed.  Form: intro 4 (once), A 8, A' 8, B 8, bridge 8,
    break 4, A'' 8 = 48 bars; the loop is 44 bars, 64.4 s."""
    demo = demo_battle()
    tracks = [dataclasses.replace(t, inst="kit") if t.inst == "drums" else t for t in demo.tracks]
    return dataclasses.replace(demo, name="battle", tracks=tracks)


# =========================================================================== BATTLE (REMIX MODE)
# The party motif (MUSIC_PLAN 3.2: 1 2 5 3), syncopated: the leap lands on the "and" of two, the third on the
# "and" of three.  One bar; `{}` are the four notes.
SYNC = "{}:8 {}:8 r:8 {}:4 {}:4."
# The same motif in diminution, as an answer in the second half of a bar.
ANSWER = "r:2 {}:16 {}:16 {}:8 {}:4"


def battle_remix() -> Song:
    """E minor, 176 bpm, 4/4: the battle theme of Remix mode.  A drawbar organ leads on the party motif syncopated
    (E F# B G, then on G, on C), each statement answered by a run; from the second time the trumpet answers with
    the motif in diminution.  The trumpet sings a broad middle over the organ a third below, the organ climbs the
    motif by sequence over a thinned break (Em, G, Am, B), and the head returns.  The fourth bar's A major is the
    Dorian sixth.  Strings in sixteenths, slap bass in sixteenths, the kit in double time (snare on every
    off-beat).  Form: intro 2 (once), A 8, A' 8, B 8, C 8, A'' 8, B' 8 = 50 bars; the loop is 48 bars, 65.5 s."""
    scale = mode(4, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("organ", "s_organ", pan=0.1, gain=0.56, check=True),
        Track("trumpet", "s_trumpet", pan=-0.25, gain=0.56, check=True),
        Track("second", "s_organ", pan=-0.1, gain=0.4, check=True),
        Track("ost", "s_strings", pan=0.3, gain=0.6, gate=0.9, humanize=0.002),
        Track("bass", "s_slap", gain=0.6, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.5),
    ]
    A = P("  ".join([SYNC.format("E5", "F#5", "B5", "G5"), "r:8 G5:8 F#5:8 E5:8 B4:4 E5:4",
                     SYNC.format("G5", "A5", "D6", "B5"), "r:8 C#6:8 B5:8 A5:8 E5:4 A5:4",
                     SYNC.format("E5", "F#5", "B5", "G5"), "r:8 G5:8 A5:8 B5:8 E6:4 D6:4",
                     SYNC.format("C6", "D6", "G6", "E6"), "D#6:4. B5:8 F#5:4 B5:8 D#6:8"]))
    A_TPT = P("  ".join(["r:1", ANSWER.format("E5", "F#5", "B5", "G5"), "r:1", ANSWER.format("A5", "B5", "E6", "C#6"),
                         "r:1", ANSWER.format("E5", "F#5", "B5", "G5"), "r:1", ANSWER.format("B4", "C#5!", "F#5", "D#5")]))
    B = P("G5:2. E5:4  A5:2. F#5:4  B5:2 G5:4 B5:4  D6:1  C6:2. A5:4  E6:2 D6:4 C6:4  B5:1  "
          "B5:8 D#6:8 B5:8 F#5:8 B5:4 D#6:4")
    C1 = P("  ".join([SYNC.format("E5", "F#5", "B5", "G5"), "r:4 G5:8 B5:8 r:8 G5:8 E5:4",
                      SYNC.format("G5", "A5", "D6", "B5"), "r:4 B5:8 D6:8 r:8 B5:8 G5:4"]))
    C2 = P("  ".join([SYNC.format("A5", "B5", "E6", "C6"), "r:4 C6:8 E6:8 r:8 C6:8 A5:4",
                      SYNC.format("B5", "C#6!", "F#6", "D#6"), "D#6:4 B5:4 F#5:4 B5:4"]))
    A_CH = "Em:1 Em:1 G:1 A:1 Em:1 Em:1 C:1 B:1"
    B_CH = "C:1 D:1 Em:1 G:1 Am:1 C:1 B:1 B:1"
    slap = Bass([(i * 0.25, 0.2, tok) for i, tok in enumerate("r r 8 r r 8 r r 5 r 8 r r 8 3 5".split())], lo=40)
    run = Bass([(0, .45, "r"), (.5, .45, "r"), (1, .45, "r"), (1.5, .45, "8"),
                (2, .45, "r"), (2.5, .45, "r"), (3, .45, "5"), (3.5, .45, "8")], lo=40)
    ost = Arp([0, 2, 1, 2, 3, 2, 1, 2], step=0.25, lo=59, span=4, vel=0.6, accent=1.2)
    # no hat on the downbeat: the loop point carries the kick and the crash only (a hat there measured a seam
    # jump of 0.79 of an ordinary step, with little margin under the limit of 1)
    d_main = dict(k="x...x...x...x...", s="..x...x...x...x.", h=".oxoxoxoxoxoxoxo")
    d_fill = dict(k="x...x...x...x...", s="..x...x.x.xxxxxx", h="xoxoxoxo........", **{"1": "........x.x....."})
    d_break = dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x.")
    drums = Drums(d_main, fill=d_fill, fill_every=4, crash_first=True)
    base = dict(ost=ost, bass=slap, drums=drums)
    secs = [
        Section(1, "Em:1", dict(bass=slap, drums=Drums(dict(h="xoxoxoxoxoxoxoxo")))),
        Section(1, "Em:1", dict(bass=slap, ost=ost, drums=Drums(d_fill, fill=d_fill, fill_every=1))),
        Section(8, A_CH, {**base, "organ": A}),
        Section(8, A_CH, {**base, "organ": A, "trumpet": A_TPT}),
        Section(8, B_CH, {**base, "trumpet": B, "second": B.shift_scale(-2, sc)}),
        Section(4, "Em:1 Em:1 G:1 G:1", dict(organ=C1, bass=run, drums=Drums(d_break, crash_first=True))),
        Section(4, "Am:1 Am:1 B:1 B:1", dict(organ=C2, trumpet=C2.transpose(-12), ost=ost, bass=run,
                                             drums=Drums(d_break, fill=d_fill, fill_every=4)),
                levels={"trumpet": 0.8}),
        Section(8, A_CH, {**base, "organ": A, "trumpet": A_TPT}, levels={"organ": 1.08}),
        Section(8, B_CH, {**base, "trumpet": B, "second": B.shift_scale(-2, sc)}, levels={"trumpet": 1.08}),
    ]
    return Song("battle_remix", 176, 4, "E minor", scale, tracks, secs,
                echo=dict(delays=(0.112, 0.112), fb=0.28, wet=0.2, damp=3600.0),
                reverb=dict(wet=0.07, rt60=0.8), drive=0.9,
                motif="party motif, syncopated (organ); in diminution (trumpet answers)", intro_bars=2, **SNES)


# =========================================================================== BOSS
class FiendBass:
    """The first bar of the fiend motif (MUSIC_PLAN 3.3: 1, up a tritone to b5, down to 4; a dotted quarter, an
    eighth, a half) as a galloping bass: the root in an eighth and two sixteenths, the tritone on the "and" of
    two, the fourth galloping through the second half of the bar.  Played from the root of every chord."""

    BAR = ((0, .45, 0), (.5, .2, 0), (.75, .2, 0), (1, .45, 0), (1.5, .45, 6),
           (2, .45, 5), (2.5, .2, 5), (2.75, .2, 5), (3, .45, 5), (3.5, .45, 5))

    def __init__(self, lo=36, vel=0.85):
        self.lo, self.vel = lo, vel

    def gen(self, ctx):
        out = []
        for s, d, c in ctx.chords:
            root = self.lo + ((c.bass_pc - self.lo) % 12)
            for bar in range(int(round(d / 4.0))):
                for beat, dur, semis in self.BAR:
                    out.append(Ev(s + 4.0 * bar + beat, dur, (root + semis,), self.vel * (1.0 if beat % 1 == 0 else 0.85)))
        return out


def boss() -> Song:
    """C minor, 152 bpm, 4/4: Garland and the site bosses.  The slap bass gallops the fiend motif's first bar
    (C, up to Gb, down to F) under every chord; trumpet and brass section carry the tune in octaves (short
    repeated notes that open into long ones), tremolo strings hold the harmony and take a line a third below in
    the reprises.  The bridge climbs by semitones from G to D, a bar a step, over diminished chords and the
    Phrygian second (Db, the motif's second bar).  Timpani on C with the kick, toms in the bridge.
    Form: intro 4 (once: the bass and timpani alone, then the tremolo strings and a tom fill), A 8, A' 8, B 8,
    bridge 8, A'' 8 = 44 bars; the loop is 40 bars, 63.2 s."""
    scale = mode(0, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.58, check=True),
        Track("low", "s_brass", pan=-0.15, gain=0.56, check=True),
        Track("harm", "s_tremolo", pan=-0.3, gain=0.46, check=True),
        Track("pad", "s_tremolo", pan=0.25, gain=0.36),
        Track("bass", "s_slap", gain=0.62, humanize=0.002),
        Track("drums", "kit", dict(f0=65.4), bus="dry", gain=0.44),
    ]
    A = P("C5:8 C5:8 Eb5:4 D5:8 C5:8 G5:4  G5:2. F5:8 Eb5:8  F5:8 F5:8 Ab5:4 G5:8 F5:8 C6:4  B5:2. G5:4  "
          "C5:8 C5:8 Eb5:4 D5:8 C5:8 G5:4  Bb5:2 Ab5:4 G5:4  Ab5:8 Ab5:8 Db6:4 C6:8 Ab5:8 F5:4  G5:4. B5:8 D6:2")
    B = P("Ab5:2. F5:4  G5:2. Eb5:4  F5:4 Ab5:4 C6:2  Eb6:2. C6:4  C6:2 Ab5:4 C6:4  Ab5:2 F5:4 Ab5:4  G5:1  "
          "G5:4 r:4 B5:4 D6:4")
    # the bridge: G, Ab, A, Bb, B, C, Db, D, each a chord tone of its bar, in the fiend motif's dotted rhythm
    C = P("G5:4. G5:8 G5:4 Eb5:4  Ab5:4. Ab5:8 Ab5:4 F5:4  A5:4. A5:8 A5:4 F#5:4  Bb5:4. Bb5:8 Bb5:4 G5:4  "
          "B5:4. B5:8 B5:4 G5:4  C6:4. C6:8 C6:4 G5:4  Db6:4. Db6:8 Db6:2  D6:2. r:4")
    A_CH = "Cm:1 Cm:1 Fm:1 G:1 Cm:1 Cm:1 Db:1 G:1"
    B_CH = "Fm:1 Cm:1 Fm:1 Cm:1 Ab:1 Fm:1 G:1 G:1"
    C_CH = "Cm:1 Ddim:1 F#dim:1 Gm:1 G:1 Cm:1 Db:1 G:1"
    bass = FiendBass(lo=36)
    pad2, pad1 = Pad(lo=55, count=2, vel=0.75), Pad(lo=55, count=1, vel=0.75)
    # no hat on the downbeat: kick, timpani and the crash are the kit's three voices there
    d_main = dict(k="x.......x.x.....", T="x.......o.......", s="....x.......x...", h="..x.x.x.x.x.x.x.")
    d_fill = dict(k="x.......x.......", T="x.......o...x...", s="....x.....x.xxxx", **{"3": "........x.x....."})
    d_bridge = dict(k="x.......x.......", T="X.......x.......", **{"2": "....x.x.....x.x.", "3": "......x.......x."})
    d_bridge_fill = dict(k="x.......x.......", T="X.......x...x...", s="........x.x.xxxx", **{"2": "....x.x........."})
    drums = Drums(d_main, fill=d_fill, fill_every=4, crash_first=True)
    tune = lambda p: dict(lead=p, low=p.transpose(-12))  # noqa: E731
    secs = [
        Section(2, "Cm:1 Cm:1", dict(bass=bass, drums=Drums(dict(k="x.......x.......", T="X.......x.......")))),
        Section(2, "Cm:1 G:1", dict(bass=bass, pad=pad2, drums=Drums(dict(k="x.......x.......", T="X.......x......."),
                                                                     fill=d_bridge_fill, fill_every=2))),
        Section(8, A_CH, dict(**tune(A), pad=pad2, bass=bass, drums=drums)),
        Section(8, A_CH, dict(**tune(A), harm=A.shift_scale(-2, sc), pad=pad1, bass=bass, drums=drums)),
        Section(8, B_CH, dict(**tune(B), pad=pad2, bass=bass, drums=drums), levels={"pad": 1.2}),
        Section(8, C_CH, dict(**tune(C), pad=pad2, bass=bass,
                              drums=Drums(d_bridge, fill=d_bridge_fill, fill_every=4, crash_first=True)),
                levels={"pad": 1.3}),
        Section(8, A_CH, dict(**tune(A), harm=A.shift_scale(-2, sc), pad=pad1, bass=bass, drums=drums),
                levels={"lead": 1.08, "harm": 1.15}),
    ]
    return Song("boss", 152, 4, "C minor", scale, tracks, secs,
                echo=dict(delays=(0.144, 0.144), fb=0.32, wet=0.22, damp=3400.0),
                reverb=dict(wet=0.09, rt60=1.0), drive=0.9,
                motif="fiend motif, first bar, as the galloping bass; its rhythm in the bridge", intro_bars=4, **SNES)


ALL = dict(battle=battle, battle_remix=battle_remix, boss=boss)
