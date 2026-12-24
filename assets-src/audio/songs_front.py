"""Music tranche 3, front of house (docs/MUSIC_PLAN.md 4, 8): title, opening, menu.

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The songs these ids played before are kept,
unregistered, in songs_legacy_front.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

import dataclasses

from .music import Arp, Bass, Ctx, Drums, P, Pad, Section, Song, Track
from .songs_demo import CRYSTAL, SNES, Fig, demo_title
from .songs_field import MAJOR, mode

# The main theme, "The Road of Light" (MUSIC_PLAN 3.1), as written in G major: bars 1 to 4 and bars 5 to 8.
THEME_1 = "B5:4. A5:8 G5:4 D6:4  E6:2. D6:8 B5:8  C6:4. B5:8 A5:4 E6:4  D6:2. r:4"
THEME_2 = "B5:4. A5:8 G5:4 D6:4  G6:2. F#6:8 E6:8  D6:4 C6:8 B5:8 A5:4. G5:8  G5:1"


class Held:
    """A generated part that takes a chord written over several bars ("Eb:1 Eb:1") as one chord held that long: the
    chord string cannot write more than six beats, and a figure or a pad would otherwise start again every bar."""

    def __init__(self, part):
        self.part = part

    def gen(self, ctx):
        merged = []
        for s, d, c in ctx.chords:
            if merged and merged[-1][2].name == c.name:
                merged[-1] = (merged[-1][0], merged[-1][1] + d, c)
            else:
                merged.append((s, d, c))
        return self.part.gen(Ctx(merged, ctx.length, ctx.bar_beats))


# =========================================================================== TITLE
def title() -> Song:
    """G major, 76 bpm, 4/4: the prelude.  The proof track `demo_title` (songs_demo.py) as it was signed off with
    the plan, under the live id: no change was asked for on the plan's task.  The harp's crystal figure alone, the
    main theme on the flute, then on strings over a horn line; a music box closes on the party motif.
    Form: harp 4, theme 8, theme 8, close 4 = 24 bars, 75.8 s, the whole file loops."""
    return dataclasses.replace(demo_title(), name="title")


# =========================================================================== OPENING
def opening() -> Song:
    """D major, 92 bpm, 4/4: the main theme as an anthem, for the bridge.  A march: snare and pitched timpani, a
    walking bass and a harp; the trumpet states the theme over a horn line, the strings answer with its cell in the
    relative minor, then trumpet and strings play it in octaves, and four bars of the cell falling by step hand back
    through the dominant.  Form: intro 4 (once), A 8, B 8, A' 8, turn 4 = 32 bars; the loop is 28 bars, 73.0 s."""
    scale = mode(2, MAJOR)
    tracks = [
        Track("lead", "s_trumpet", pan=0.1, gain=0.6, check=True),
        Track("strings", "s_strings", pan=-0.25, gain=0.46, check=True),
        Track("horn", "s_horn", pan=-0.35, gain=0.36, check=True),
        Track("harp", "s_harp", pan=0.35, gain=0.42),
        Track("bass", "s_fretless", gain=0.4),
        Track("timp", "s_timpani", bus="dry", gain=0.95, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.62),
    ]
    theme = (P(THEME_1) + P(THEME_2)).transpose(-5)                 # F#5 E5 D5, up to A5: the cell on D
    HORN = P("A3:2 D4:2  D4:2. B3:4  B3:2 E4:2  D4:2 C#4:2  A3:2 D4:2  F#4:2 G4:2  F#4:2 G4:4 E4:4  F#4:1")
    CALL = P("r:1  r:1  A3:2 D4:2  E4:2. r:4")
    B = P("D5:4. C#5:8 B4:4 F#5:4  G5:2. F#5:8 D5:8  A5:4. G5:8 F#5:4 D6:4  C#6:2. r:4  "
          "D6:4. C#6:8 B5:4 F#5:4  G5:2 B5:4 D6:4  E6:4. D6:8 B5:4 G5:4  A5:2 E5:4 A5:4")
    B_HORN = P("F#4:1  G4:2 B4:2  A4:1  A4:2 E4:2  F#4:1  G4:1  G4:2 E4:2  E4:2 C#4:2")
    TURN = P("B5:4. A5:8 G5:4 D6:4  A5:4. G5:8 F#5:4 D6:4  G5:4. F#5:8 E5:4 B5:4  A5:2 C#6:4 E6:4")
    I_CH = "D:1 G:1 D:1 A:1"
    A_CH = "D:1 G:1 Em:1 Asus4:2 A:2 D:1 Bm:2 G:2 D:2 A7:2 D:1"
    B_CH = "Bm:1 G:1 D:1 A:1 Bm:1 G:1 Em:1 A:1"
    T_CH = "G:1 D:1 Em7:1 A7:1"       # no slash chords: the walking bass counts from its own note
    walk = Bass([(0, .9, "r"), (1, .9, "3"), (2, .9, "5"), (3, .9, "3")], lo=38)
    timp = Bass([(0, .9, "r"), (2, .9, "l5")], lo=43, vel=0.8)
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=50, span=6, vel=0.55)
    # the downbeat is the bass's and the timpani's: the snare only ghosts it, so that no hard stick attack sits on
    # the loop point (the seam check measures the step there)
    march = dict(s="o..oX..oX.ooX.o.")
    ruff = dict(s="o..oX..oX.ooxxxX")
    drums = Drums(march, fill=ruff, fill_every=4)
    full = Drums(march, fill=ruff, fill_every=4, crash_first=True)
    secs = [
        Section(4, I_CH, dict(horn=CALL, harp=harp, bass=walk, timp=timp, drums=drums), levels={"harp": 1.15}),
        Section(8, A_CH, dict(lead=theme, horn=HORN, harp=harp, bass=walk, drums=drums)),
        Section(8, B_CH, dict(strings=B, horn=B_HORN, harp=harp, bass=walk, drums=drums), levels={"strings": 1.1}),
        Section(8, A_CH, dict(lead=theme, strings=theme.transpose(-12), horn=HORN, harp=harp, bass=walk, timp=timp,
                              drums=full), levels={"lead": 1.08}),
        Section(4, T_CH, dict(lead=TURN, strings=TURN.transpose(-12), harp=harp, bass=walk, timp=timp, drums=drums)),
    ]
    return Song("opening", 92, 4, "D major", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.36, wet=0.26, damp=3200.0),
                reverb=dict(wet=0.12, rt60=1.4), drive=0.8,
                motif="main theme in full, as an anthem (trumpet; trumpet and strings in octaves)", intro_bars=4,
                **SNES)


# =========================================================================== MENU
def menu() -> Song:
    """Eb major, 80 bpm, 4/4: the crystal figure at half speed (eighths, two bars a chord) on the harp over a held
    bass and a choir pad; a music box sings long notes over the second half.  Never the closed 1-2-3-5 run: the
    figure is `CRYSTAL` (root, fifth, ninth, third).  No chord here has a ninth outside the key (so no G minor).
    Form: A 8 (harp, choir), B 8 and close 4 (music box) = 20 bars, 60.0 s, the whole file loops."""
    scale = mode(3, MAJOR)
    tracks = [
        Track("harp", "s_harp", pan=-0.2, gain=0.6, humanize=0.003),
        Track("box", "s_musicbox", pan=0.3, gain=0.7, check=True),
        Track("choir", "s_choir", pan=0.0, gain=0.28),
        Track("bass", "s_fretless", gain=0.4),
    ]
    BOX_B = P("C6:2. Ab5:4  Ab5:2 F5:2  D6:2. Bb5:4  C6:2 Bb5:2  Eb6:2. Bb5:4  G5:1  Ab5:2 C6:2  Eb6:1")
    BOX_C = P("F6:2. Eb6:4  C6:1  Bb5:2 Eb6:2  F6:1")
    A_CH = "Eb:1 Eb:1 Bb/D:1 Bb/D:1 Cm:1 Cm:1 Ab:1 Ab:1"
    B_CH = "Fm:1 Fm:1 Bb:1 Bb:1 Eb/G:1 Eb/G:1 Ab:1 Ab:1"
    C_CH = "Fm7:1 Fm7:1 Bbsus4:1 Bbsus4:1"
    harp = Held(Fig(CRYSTAL, step=0.5, lo=39, vel=0.62))
    choir = Held(Pad(lo=55, count=3, vel=0.6))
    bass = Held(Bass([(0, 7.8, "r")], unit=8.0, lo=36))
    secs = [
        Section(8, A_CH, dict(harp=harp, choir=choir, bass=bass), levels={"harp": 1.1}),
        Section(8, B_CH, dict(harp=harp, box=BOX_B, choir=choir, bass=bass)),
        Section(4, C_CH, dict(harp=harp, box=BOX_C, choir=choir, bass=bass)),
    ]
    return Song("menu", 80, 4, "Eb major", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.46, wet=0.36, damp=2800.0),
                reverb=dict(wet=0.2, rt60=2.2), drive=0.6,
                motif="crystal figure at half speed (harp)", **SNES)


ALL = dict(title=title, opening=opening, menu=menu)
