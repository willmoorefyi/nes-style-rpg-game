"""Music tranche 4 (docs/MUSIC_PLAN.md 4 and 8), the home towns: town (Cornelia, Pravoka) and town_elf (Elfheim).

Original compositions on the plan's motifs, on the SNES route (the s_ voices, eight notes at once, the 16 kHz
band).  The other towns are songs_outlands.py, the castle songs_court.py; the tune `town` replaced is kept in
songs_legacy_towns.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

import dataclasses

from .music import Bass, P, Pad, Section, Song, Track
from .songs_demo import SNES, Fig, demo_town
from .songs_field import MAJOR, mode


# =========================================================================== TOWN
def town() -> Song:
    """F major, 104 bpm, 4/4: the plan's town tune as the demo proved it (songs_demo.demo_town: the oboe opens on
    the party motif over off-beat pizzicato and a stepping fretless bass, the flute answers, the close quotes the
    main theme's cell), note for note, with its shaker and soft kick moved to the sampled kit.  No feedback on the
    demo was recorded at its sign-off, so nothing else changed.  Form: A 8, B 8, A' 8, close 4 = 28 bars, 64.6 s."""
    demo = demo_town()
    tracks = [dataclasses.replace(t, inst="kit") if t.inst == "drums" else t for t in demo.tracks]
    return dataclasses.replace(demo, name="town", tracks=tracks)


# =========================================================================== TOWN_ELF
# Fragments of the crystal figure (MUSIC_PLAN 3.4) in eighths, one bar of 3/4 each: its first five notes (root,
# fifth, ninth, third, fifth) and a turn back; and the same from the top of the figure, falling.
ELF_RISE = [(0, "r"), (0, "5"), (1, "2"), (1, "3"), (1, "5"), (1, "3")]
ELF_FALL = [(2, "r"), (1, "5"), (1, "3"), (1, "2"), (0, "5"), (1, "2")]


def town_elf() -> Song:
    """E major with the Lydian fourth (the F# chord over the tonic pedal), 88 bpm, 3/4: Elfheim.  A flute tune over
    the harp's crystal-figure fragments and a held fretless bass; a choir pad; the music box doubles the reprise
    an octave up and closes alone.  No percussion.
    Form: harp 4, A 8, B 8, A' 8, close 4 = 32 bars, 65.5 s."""
    scale = mode(4, MAJOR)
    tracks = [
        Track("flute", "s_flute", pan=0.1, gain=0.57, check=True),
        Track("box", "s_musicbox", pan=0.35, gain=0.6, check=True),
        Track("harp", "s_harp", pan=-0.25, gain=0.56, humanize=0.003),
        Track("choir", "s_choir", pan=0.0, gain=0.3),
        Track("bass", "s_fretless", gain=0.4),
    ]
    A = P("G#5:2 B5:4  A#5:4. G#5:8 F#5:4  G#5:4 A5:4 C#6:4  B5:2.  "
          "C#6:4. B5:8 G#5:4  A#5:2 C#6:4  E6:2 D#6:8 C#6:8  D#6:2 r:4")
    B = P("E6:2 C#6:4  B5:4. C#6:8 E6:4  A5:2 C#6:4  B5:2 F#5:4  "
          "C#6:2 E6:4  D#6:4. B5:8 G#5:4  A#5:4 C#6:4 F#6:4  F#6:2 D#6:4")
    CLOSE_BOX = P("C#6:4 E6:4 G#6:4  B5:4 E6:4 G#6:4  A#5:4 C#6:4 F#6:4  F#6:2 r:4")
    CLOSE_FLUTE = P("E6:2.  E6:2.  C#6:2.  D#6:2 r:4")
    I_CH = "E:2. F#/E:2. E:2. F#/E:2."
    A_CH = "E:2. F#/E:2. Amaj7:2. E:2. C#m:2. F#:2. Bsus4:2. B:2."
    B_CH = "A:2. E/G#:2. F#m:2. B:2. A:2. G#m:2. F#:2. B:2."
    C_CH = "Amaj7:2. E/G#:2. F#/E:2. B:2."
    rise = Fig(ELF_RISE, step=0.5, lo=52, vel=0.62, accent=1.0)
    fall = Fig(ELF_FALL, step=0.5, lo=52, vel=0.58, accent=1.0)
    bass = Bass([(0, 2.8, "r")], unit=3.0, lo=40)
    choir = Pad(lo=59, count=2, vel=0.7)
    secs = [
        Section(4, I_CH, dict(harp=rise, choir=choir, bass=bass), levels={"harp": 1.12}),
        Section(8, A_CH, dict(flute=A, harp=rise, choir=choir, bass=bass)),
        Section(8, B_CH, dict(flute=B, harp=fall, choir=choir, bass=bass)),
        Section(8, A_CH, dict(flute=A, box=A.transpose(12), harp=rise, choir=choir, bass=bass),
                levels={"box": 0.8}),
        Section(4, C_CH, dict(box=CLOSE_BOX, flute=CLOSE_FLUTE, harp=fall, choir=choir, bass=bass),
                levels={"flute": 0.7}),
    ]
    return Song("town_elf", 88, 3, "E major (Lydian fourth)", scale, tracks, secs,
                echo=dict(delays=(0.224, 0.224), fb=0.44, wet=0.34, damp=3000.0),
                reverb=dict(wet=0.16, rt60=1.8), drive=0.6,
                motif="crystal figure, fragments (harp)", **SNES)


ALL = dict(town=town, town_elf=town_elf)
