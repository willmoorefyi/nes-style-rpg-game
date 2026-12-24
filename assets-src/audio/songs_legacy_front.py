"""The four front-of-house songs the game played before music tranche 3 (docs/MUSIC_PLAN.md 8): title, shop,
opening, menu, as they were (pulse leads, saw strings, FM bells).  Kept, unregistered: no id of `LEGACY` is in the
song registry, so nothing here is built.  The live songs of these ids are songs_front.py and songs_rooms.py.
See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_field import MAJOR, mode


# =========================================================================== TITLE
def title() -> Song:
    """D major, 72 bpm, 4/4.  Motif: rising fourth then third (A4-D5-F#5), then answered by a
    stepwise fall.  Form: A  A'  B  A''  Outro (4 bars each, 20 bars, ~67 s)."""
    scale = mode(2, MAJOR)
    tracks = [
        Track("pad", "strings", dict(a=0.7, r=1.2, cutoff=2300.0), pan=0.0, gain=0.55),
        Track("harp", "harp", pan=-0.25, gain=0.3),
        Track("lead", "brass", dict(a=0.08, r=0.25, bright=3400.0, dark=1000.0), pan=0.05, gain=1.0, check=True),
        Track("bells", "celesta", pan=0.35, gain=0.5, check=True),
        Track("counter", "strings", dict(a=0.15, r=0.5, cutoff=3600.0), pan=0.2, gain=0.5, check=True),
        Track("solo", "flute", pan=-0.1, gain=0.9, check=True),
        Track("bass", "bass", gain=0.42),
        Track("drums", "drums", dict(f0=73.4), bus="dry", gain=0.7),
    ]
    A_LEAD = P("A4:4 D5:4 F#5:2  E5:4. D5:8 C#5:2  D5:4 F#5:4 B5:2  G5:4. F#5:8 E5:2")
    A2_LEAD = P("A4:4 D5:4 F#5:4 A5:4  A5:4. F#5:8 C#5:2  B4:4 D5:4 G5:2  E5:2 C#5:4 E5:4")
    B_LEAD = P("B4:4 D5:4  C#5:4. D5:8  D5:4 G5:4  F#5:4. E5:8  G5:4 B5:4  A5:4 G5:4  E5:2. C#5:4")
    B_COUNTER = P("D5:2 C#5:2 B4:2 A4:2 B4:2 D5:2 C#5:1")
    OUTRO = P("B5:2 A5:2  E5:2 A4:2  D5:2 F#5:2  E5:2 C#5:2")
    bass_t = [(0, 1.9, "r"), (2, 1.9, "5")]
    base = dict(
        pad=Pad(lo=57, count=4, vel=0.8),
        bass=Bass(bass_t, lo=38),
    )
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=50, span=6, vel=0.6)
    harp_busy = Arp([0, 2, 1, 3, 2, 4, 3, 5], step=0.5, lo=50, span=6, vel=0.65, accent=1.2)
    timp = Drums(dict(T="X.......o......."), fill=dict(T="X.......o.o.oxxX"), fill_every=4)
    timp_big = Drums(dict(T="X...o...X...o..."), fill=dict(T="X..xx.x.o.o.oxXX", C="X..............."),
                     fill_every=4, crash_first=True)
    secs = [
        Section(4, "D:1 A:1 Bm:1 G:1", {**base, "lead": A_LEAD, "harp": harp, "drums": timp}),
        Section(4, "D:1 F#m:1 G:1 A:1", {**base, "lead": A2_LEAD, "harp": harp, "bells": A2_LEAD.transpose(12),
                                         "drums": timp}),
        Section(4, "Bm:2 F#m:2 G:2 D:2 Em:2 G:2 A:1",
                {**base, "lead": B_LEAD, "counter": B_COUNTER, "harp": harp_busy, "drums": timp_big},
                levels={"pad": 1.15}),
        Section(4, "D:1 A:1 Bm:1 G:1",
                {**base, "lead": A_LEAD, "bells": A_LEAD.transpose(12),
                 "counter": A_LEAD.shift_scale(-2, set(scale)), "harp": harp_busy, "drums": timp_big},
                levels={"lead": 1.1, "pad": 1.2}),
        Section(4, "G:1 A:1 Bm:1 A:1",
                {**base, "solo": OUTRO, "harp": harp, "drums": timp}, levels={"pad": 0.9}),
    ]
    return Song("title", 72, 4, "D major", scale, tracks, secs,
                echo=dict(delays=(0.21, 0.25), fb=0.46, wet=0.36, damp=3000.0),
                reverb=dict(wet=0.22, rt60=1.8), motif="A4-D5-F#5 (rising 4th + 3rd)")


# =========================================================================== SHOP
def shop() -> Song:
    """F major, 120 bpm, bouncy pizzicato + celesta.  Form: A (8) B (8) A' (8) = 24 bars, 48 s."""
    scale = mode(5, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "pizz", pan=0.0, gain=0.6, check=True, gate=0.8),
        Track("bells", "celesta", pan=0.3, gain=0.4, check=True),
        Track("bells2", "chime", pan=-0.3, gain=0.18, check=True),
        Track("bass", "bass", dict(cutoff=1000.0, saw_mix=0.2), gain=0.5),
        Track("comp", "guitar", pan=-0.35, gain=0.35),
        Track("pad", "strings", dict(a=0.3, r=0.5, cutoff=1800.0), gain=0.3),
        Track("drums", "drums", dict(), bus="dry", gain=0.55),
    ]
    A_LEAD = P("A4:8 C5:8 F5:8 r:8 C5:8 F5:8 A5:4  D5:8 F5:8 A5:8 r:8 F5:8 A5:8 D6:4  "
               "G5:8 Bb5:8 D6:8 r:8 Bb5:8 G5:8 D5:4  E5:8 G5:8 C6:8 G5:8 E5:4 r:4  "
               "A4:8 C5:8 F5:8 r:8 C5:8 F5:8 A5:4  D6:8 A5:8 F5:8 A5:8 D5:4 F5:4  "
               "Bb4:8 D5:8 F5:8 Bb5:8 A5:8 G5:8 F5:4  E5:8 G5:8 Bb5:8 G5:8 E5:4 G5:4")
    B_LEAD = P("D6:4 Bb5:8 D6:8 F6:4 D6:4  Bb5:4 G5:8 Bb5:8 D6:2  C6:4 A5:8 C6:8 F6:2  E6:4 C6:4 G5:4 E5:4  "
               "D6:4 F6:4 D6:4 Bb5:4  C6:8 E6:8 A5:8 C6:8 E6:4 C6:4  D6:8 Bb5:8 G5:8 Bb5:8 D6:4 G5:4  "
               "G5:8 E5:8 C5:4 r:2")
    A_CH = "F:1 Dm:1 Gm:1 C:1 F:1 Dm:1 Bb:1 C:1"
    B_CH = "Bb:1 Gm:1 F:1 C:1 Bb:1 Am:1 Gm:1 C:1"
    bass = Bass([(0, .45, "r"), (1, .45, "8"), (1.5, .45, "5"), (2, .45, "r"), (3, .45, "8"), (3.5, .45, "5")], lo=36)
    comp = Stab([(1, .3), (3, .3)], lo=57, count=3, vel=0.6)
    comp2 = Stab([(1, .3), (2.5, .3), (3, .3)], lo=57, count=3, vel=0.6)
    pad = Pad(lo=53, count=3, vel=0.7)
    d = dict(k="x.......x.x.....", s="....o.......x...", h="x.o.x.o.x.o.x.o.")
    f = dict(k="x.......x.......", s="....o...o.o.oxxx", h="x.o.x.o.x.o.x.o.")
    drums = Drums(d, fill=f, fill_every=4)
    secs = [
        Section(8, A_CH, dict(lead=A_LEAD, bass=bass, comp=comp, drums=drums)),
        Section(8, B_CH, dict(bells=B_LEAD, lead=B_LEAD.shift_scale(-2, sc), bass=bass, comp=comp2, pad=pad,
                              drums=drums), levels={"lead": 0.7}),
        Section(8, A_CH, dict(lead=A_LEAD, bells=A_LEAD.transpose(12), bells2=A_LEAD.transpose(24),
                              bass=bass, comp=comp2, pad=pad, drums=drums)),
    ]
    return Song("shop", 120, 4, "F major", scale, tracks, secs,
                echo=dict(delays=(0.125, 0.1875), fb=0.38, wet=0.3, damp=3800.0),
                reverb=dict(wet=0.15, rt60=1.1), motif="A4-C5-F5 pizzicato triad bounce")


# =========================================================================== OPENING
def opening() -> Song:
    """C major, 80 bpm, 4/4: a heroic march, brass in octaves over rolling timpani; the four set out.
    Form A (8) B (8) A' (8) = 24 bars, ~72 s."""
    scale = mode(0, MAJOR)
    sc = set(scale)
    tracks = [
        Track("lead", "brass", dict(a=0.06, r=0.3, bright=3800.0, dark=1100.0), pan=0.0, gain=0.9, check=True),
        Track("octave", "brass", dict(a=0.06, r=0.3, bright=3000.0, dark=900.0), pan=-0.15, gain=0.45, check=True),
        Track("strings", "strings", dict(a=0.2, r=0.6, cutoff=3200.0), pan=0.2, gain=0.5, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.35),
        Track("bass", "bass", dict(cutoff=900.0), gain=0.5),
        Track("pad", "strings", dict(a=0.5, r=0.9, cutoff=2200.0), gain=0.5),
        Track("drums", "drums", dict(f0=65.4), bus="dry", gain=0.7),
    ]
    A = P("C5:4. G4:8 C5:4 E5:4  G5:2 E5:2  F5:4 E5:4 D5:4 C5:4  D5:1  "
          "C5:4. G4:8 C5:4 E5:4  A5:2 G5:2  F5:4 D5:4 B4:4 D5:4  C5:1")
    B = P("E5:2 A5:2  G5:4 F5:4 E5:2  F5:2 D5:2  G5:1  "
          "A5:2 C6:2  B5:4 A5:4 G5:2  F5:4 A5:4 G5:4 F5:4  E5:2 D5:2")
    A_CH = "C:1 C:1 F:1 G:1 C:1 F:1 G:1 C:1"
    B_CH = "Am:1 C:1 Dm:1 G:1 F:1 G:1 F:1 G:1"
    harp = Arp([0, 1, 2, 3, 4, 3, 2, 1], step=0.5, lo=48, span=6, vel=0.55)
    timp = Drums(dict(T="X.......o......."), fill=dict(T="X..xx.x.o.o.oxXX", C="X..............."),
                 fill_every=4, crash_first=True)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2, 1.9, "5")], lo=36), pad=Pad(lo=55, count=4, vel=0.8),
                drums=timp)
    secs = [
        Section(8, A_CH, {**base, "lead": A}),
        Section(8, B_CH, {**base, "lead": B, "strings": B.shift_scale(-2, sc)}, levels={"pad": 1.15}),
        Section(8, A_CH, {**base, "lead": A, "octave": A.transpose(-12), "strings": A.shift_scale(-2, sc)},
                levels={"lead": 1.1, "pad": 1.2}),
    ]
    return Song("opening", 80, 4, "C major", scale, tracks, secs,
                echo=dict(delays=(0.21, 0.26), fb=0.42, wet=0.3, damp=3200.0),
                reverb=dict(wet=0.24, rt60=1.9), motif="C5. G4 C5 E5 - G5 heroic call")


# =========================================================================== MENU
def menu() -> Song:
    """F major, 84 bpm, 4/4: a quiet music-box waltz of thirds over a harp.  Form A (8) A' (8) = 16 bars, ~46 s."""
    scale = mode(5, MAJOR)
    sc = set(scale)
    tracks = [
        Track("box", "celesta", pan=0.15, gain=0.55, check=True),
        Track("box2", "chime", pan=-0.15, gain=0.2, check=True),
        Track("harp", "harp", pan=-0.3, gain=0.4),
        Track("bass", "bass", dict(cutoff=700.0, saw_mix=0.1), gain=0.4),
        Track("pad", "strings", dict(a=0.8, r=1.2, cutoff=1500.0), gain=0.3),
    ]
    A = P("A5:4 C6:4 F6:2  E6:4 C6:4 G5:2  F5:4 A5:4 D6:2  C6:4 Bb5:4 A5:2  "
          "G5:4 Bb5:4 E6:2  D6:4 C6:4 A5:2  Bb5:4 G5:4 E5:4 G5:4  F5:1")
    CH = "F:1 C:1 Dm:1 F:1 C:1 Dm:1 Gm:1 F:1"
    harp = Arp([0, 1, 2, 3, 2, 1, 2, 1], step=0.5, lo=53, span=6, vel=0.5)
    base = dict(harp=harp, bass=Bass([(0, 1.9, "r"), (2, 1.9, "5")], lo=41), pad=Pad(lo=53, count=3, vel=0.6))
    secs = [
        Section(8, CH, {**base, "box": A}),
        Section(8, CH, {**base, "box": A, "box2": A.shift_scale(-2, sc).transpose(12)}, levels={"pad": 1.2}),
    ]
    return Song("menu", 84, 4, "F major", scale, tracks, secs,
                echo=dict(delays=(0.24, 0.3), fb=0.42, wet=0.32, damp=3000.0),
                reverb=dict(wet=0.22, rt60=1.7), motif="A5-C6-F6 music-box thirds")


LEGACY = dict(title=title, shop=shop, opening=opening, menu=menu)
