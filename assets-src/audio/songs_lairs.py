"""Music tranche 6, the depths (docs/MUSIC_PLAN.md 4, 8, 14): volcano, temple, the two places of the fiends.

Original compositions on the fiend motif (MUSIC_PLAN 3.3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band, the sampled kit.  The dungeon and the cave are
songs_depths.py; the songs these ids played before are kept, unregistered, in songs_legacy_depths.py (its LEGACY).  See
songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Track
from .songs_demo import SNES
from .songs_depths import times
from .songs_field import NAT_MINOR, mode

# The rhythm of a bar of the fiend motif: a dotted quarter, an eighth, a half.  `{}` are the three notes.
FIEND_BAR = "{}:4. {}:8 {}:2"


# =========================================================================== VOLCANO
def volcano() -> Song:
    """D minor, 120 bpm, 4/4: the fire and earth dungeons.  Every bar of the brass tune is in the fiend motif's
    rhythm (a dotted quarter, an eighth, a half), two brass voices an octave apart; the timpani strikes the same
    rhythm and the toms fill its gaps.  The slap bass holds a pedal on D (on A where the tune rests on the
    dominant), the strings turn an ostinato in eighths.  In the middle the rhythm is twice as long in the brass
    while the drums keep it; the reprise adds a third brass voice a third below; the Neapolitan Eb is the motif's
    Phrygian second.  Form: intro 4, A 8, B 8, A' 8, turn 4 = 32 bars, 64.0 s, the whole file loops."""
    scale = mode(2, NAT_MINOR)
    sc = set(scale)
    tracks = [
        Track("lead", "s_brass", pan=0.1, gain=0.6, check=True),
        Track("low", "s_brass", pan=-0.15, gain=0.5, check=True),
        Track("harm", "s_brass", pan=-0.3, gain=0.4, check=True),
        Track("ost", "s_strings", pan=0.3, gain=0.5, gate=0.9, humanize=0.002),
        Track("bass", "s_slap", gain=0.66, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.34),
    ]
    bars = lambda *notes: P("  ".join(FIEND_BAR.format(*n.split()) for n in notes))  # noqa: E731
    A = bars("D5 F5 A5", "G5 F5 D5", "D5 F5 Bb5", "A5 G5 E5", "D5 F5 A5", "Bb5 A5 G5", "G5 Bb5 Eb6", "C#6 A5 E5")
    B = P("Bb5:2. A5:4  G5:1  A5:2. G5:4  F5:1  Bb5:2. C6:4  D6:1  C#6:2. A5:4  E5:2. r:4")
    TURN = bars("D5 F5 A5", "Eb5 G5 Bb5", "F5 A5 D6", "E5 A5 C#6")
    A_CH = "Dm:1 Dm:1 Bb:1 A:1 Dm:1 Gm:1 Eb:1 A:1"
    B_CH = "Gm:1 Gm:1 Dm:1 Dm:1 Bb:1 Bb:1 A:1 A:1"
    pedal = P("D2:4. D2:8 D2:4 D2:8 D3:8")
    on_d, on_a = (lambda n: times(pedal, n)), (lambda n: times(pedal.transpose(-5), n))  # noqa: E731
    ost = Arp([0, 1, 2, 1, 3, 1, 2, 1], step=0.5, lo=57, span=4, vel=0.6, accent=1.15)
    # the timpani on the motif's three onsets, the toms in its gaps; never more than two drums on a step
    d_main = {"T": "x.....o.o.......", "3": "....o.......x.x.", "2": "..........o....."}
    d_fill = {"T": "x.....o.o.......", "3": "....o.....x.....", "2": "............x.x.", "1": ".............x.x"}
    drums = Drums(d_main, fill=d_fill, fill_every=4)
    tune = lambda p: dict(lead=p, low=p.transpose(-12))  # noqa: E731
    secs = [
        Section(2, "Dm:1 Dm:1", dict(bass=on_d(2), drums=Drums(d_main))),
        Section(2, "Dm:1 Dm:1", dict(bass=on_d(2), ost=ost, drums=Drums(d_main, fill=d_fill, fill_every=2))),
        Section(8, A_CH, dict(**tune(A), ost=ost, bass=on_d(3) + on_a(1) + on_d(3) + on_a(1), drums=drums)),
        Section(8, B_CH, dict(**tune(B), ost=ost, bass=on_d(6) + on_a(2), drums=drums), levels={"ost": 1.15}),
        Section(8, A_CH, dict(**tune(A), harm=A.shift_scale(-2, sc), ost=ost,
                              bass=on_d(3) + on_a(1) + on_d(3) + on_a(1), drums=drums), levels={"lead": 1.08}),
        Section(4, "Dm:1 Eb:1 Dm:1 A:1", dict(**tune(TURN), ost=ost, bass=on_d(3) + on_a(1), drums=drums)),
    ]
    return Song("volcano", 120, 4, "D minor", scale, tracks, secs,
                echo=dict(delays=(0.16, 0.16), fb=0.34, wet=0.24, damp=3200.0),
                reverb=dict(wet=0.1, rt60=1.2), drive=0.85,
                motif="fiend motif's rhythm in every bar of the brass tune and on the timpani", **SNES)


# =========================================================================== TEMPLE
# The fiend motif in full (MUSIC_PLAN 3.3: 1, up a tritone to b5, down to 4 | b2, b3, 1) on D at half speed: four
# bars.  The tritone (Ab) and the Phrygian second (Eb) are outside D minor and marked.
UNMAKING = P("D3:2. Ab3!:4  G3:1  Eb3!:2. F3:4  D3:1")


def temple() -> Song:
    """D minor, 76 bpm, 4/4: a sacred place, fallen (the Temple of Fiends, the Sea Shrine).  A pipe organ states
    the fiend motif in full, at half speed, in octaves over its own pedal on D, and a choir answers with a slow
    chant to a plagal close; the organ sings a middle strain over the choir; the motif returns under the chant.
    A music box tolls low on the third beat of every second bar; the timpani strikes the first bar of each
    four and rolls softly into the next.  Form: A 8, B 8, A' 8 = 24 bars, 75.8 s, the whole file loops."""
    scale = mode(2, NAT_MINOR)
    tracks = [
        Track("organ", "s_pipeorgan", pan=-0.1, gain=0.5, check=True),
        Track("organ8", "s_pipeorgan", pan=0.1, gain=0.4, check=True),
        Track("chant", "s_choir", pan=0.0, gain=0.5, check=True),
        Track("choir", "s_choir", pan=-0.25, gain=0.3),
        Track("box", "s_musicbox", pan=0.3, gain=0.8),
        Track("pedal", "s_pipeorgan", gain=0.34),
        Track("timp", "s_timpani", bus="dry", gain=1.0, humanize=0.002),
    ]
    CHANT = P("A4:2 D5:2  F5:2. D5:4  D5:2 Bb4:2  A4:1")
    CHANT_2 = P("A4:1  Bb4:2. G4:4  G4:2 Bb4:2  A4:1")
    B = P("D5:2 F5:2  E5:2. C5:4  D5:2 A4:2  C#5:1  D5:2 F5:2  G5:2. Bb5:4  A5:2. G5:4  E5:1")
    CLOSE = P("Bb4:2 D5:2  F5:2. D5:4  D5:2 Bb4:2  A4:1")
    M_CH = "Dm:1 Gm/D:1 Eb/D:1 Dm:1"          # the motif's four bars over the pedal
    B_CH = "Bb:1 C:1 Dm:1 A:1 Bb:1 Gm:1 A:1 A:1"
    motif = dict(organ=UNMAKING, organ8=UNMAKING.transpose(12))
    toll = P("r:2 D4:2  r:1")
    timp = P("D2:2@0.7 r:2  r:1  r:1  r:2 r:4 A2:8@0.4 A2:8@0.5")
    pedal = Bass([(0, 3.8, "r")], lo=38)
    choir = Pad(lo=57, count=2, vel=0.7)
    base = lambda n: dict(pedal=pedal, box=times(toll, n // 2), timp=times(timp, n // 4))  # noqa: E731
    secs = [
        Section(4, M_CH, dict(**motif, **base(4))),
        Section(4, "Dm:1 Bb:1 Gm:1 Dm:1", dict(chant=CHANT, choir=choir, **base(4))),
        Section(8, B_CH, dict(organ=B, choir=choir, **base(8)), levels={"choir": 1.15}),
        Section(4, M_CH, dict(**motif, chant=CHANT_2, choir=choir, **base(4))),
        Section(4, "Gm:1 Dm:1 Gm:1 Dm:1", dict(organ=CLOSE, choir=choir, **base(4))),
    ]
    return Song("temple", 76, 4, "D minor", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.24), fb=0.5, wet=0.4, damp=2600.0),
                reverb=dict(wet=0.2, rt60=2.8), drive=0.6,
                motif="fiend motif in full, at half speed (pipe organ in octaves)", **SNES)


ALL = dict(volcano=volcano, temple=temple)
