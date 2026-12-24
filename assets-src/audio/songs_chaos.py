"""Music tranche 2, the great foes (docs/MUSIC_PLAN.md 4, 8): chaos (the early forms) and chaos_final (the last).

Original compositions on the plan's motifs (MUSIC_PLAN 3) on the SNES route: the sampled-style voices of
snes_voices.py, eight notes at most at once, a 16 kHz band.  The fiend-motif ostinato and the fiends' own track
are songs_foes.py.  See songs_field.py for the note notation.
"""
from __future__ import annotations

from .music import Arp, Bass, Drums, P, Pad, Section, Song, Stab, Track
from .songs_demo import SNES
from .songs_field import MAJOR, NAT_MINOR, mode
from .songs_foes import UNMAKING_8, Hits, Unmaking, chromatic
from .songs_front import THEME_1, THEME_2

# the ostinato in sixteenths, every note of the eighth-note form played twice: one bar of 4/4
UNMAKING_16 = tuple(d for d in UNMAKING_8 for _ in (0, 1))
# a 7/8 turn: the motif with its repeated b2 dropped is seven eighths (1 1 b5 4 b2 b3 1); two of them and a 2/8
# bar are two bars of 4/4
SEVEN = tuple(d for d in (0, 0, 6, 5, 1, 3, 0) for _ in (0, 1))
UNMAKING_7 = SEVEN + SEVEN + (0, 12, 0, 12)


# =========================================================================== CHAOS
def chaos() -> Song:
    """G minor, 132 bpm, 4/4: Chaos's early forms.  A pipe organ alone opens: a dotted fall to the tonic, broken
    chords climbing over a pedal, the fiend motif in bare octaves (G, up to Db, down to C | Ab, Bb, G), a run and a
    held dominant under a timpani roll.  The loop is a heavy march: the organ sings the motif and its answer over
    the motif itself in slap-bass sixteenths; brass double it, a broad brass strain crosses Eb and F; then the kit
    stops and an oboe plays the loss motif once (Bb A, up to D | C Bb, down to G) over the organ pedal, the motif
    creeps back low under tremolo strings, the theme is stated a minor third up in Bb minor and comes home.
    Form: intro 8 (once), A 8, A' 8, B 8, C 4 + 4, D 8 (Bb minor), A'' 8, turn 2 = 58 bars; the loop is 50 bars,
    90.9 s."""
    scale = tuple(sorted(set(mode(7, NAT_MINOR)) | {6}))             # G minor with the leading note F#
    tracks = [
        Track("organ", "s_pipeorgan", pan=0.1, gain=0.5, check=True),
        Track("brass", "s_brass", pan=-0.2, gain=0.56, check=True),
        Track("oboe", "s_oboe", pan=0.15, gain=0.66, check=True),
        Track("fig", "s_pipeorgan", pan=0.3, gain=0.34),
        Track("choir", "s_choir", pan=-0.05, gain=0.32, gate=0.92),
        Track("trem", "s_tremolo", pan=0.3, gain=0.32),
        Track("pedal", "s_pipeorgan", gain=0.4),
        Track("bass", "s_slap", gain=0.6, humanize=0.002),
        Track("timp", "s_timpani", bus="dry", gain=0.85, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.5),
    ]
    TOCCATA = P("D6:8. C6:16 Bb5:8 A5:8 G5:2  r:8 G4:16 Bb4:16 D5:16 G5:16 Bb5:16 D6:16 G6:2  "
                "Eb6:8. D6:16 C6:8 Bb5:8 Ab5!:2  r:8 D4:16 F#4:16 A4:16 D5:16 F#5:16 A5:16 D6:2  "
                "[G3 G4]:4. [Db4! Db5!]:8 [C4 C5]:2  [Ab3! Ab4!]:4. [Bb3 Bb4]:8 [G3 G4]:2  "
                "D5:16 F#5:16 A5:16 D6:16 C6:16 A5:16 F#5:16 D5:16 Eb5:16 G5:16 Bb5:16 Eb6:16 D6:16 Bb5:16 G5:16 Eb5:16  "
                "[D5 F#5 A5 D6]:1")
    ROLL = P("r:1 r:1 r:1 r:1 r:1 r:1  D3:2 D3:4 D3:8 D3:8  " + " ".join(f"D3:16@{0.45 + 0.035 * i:.2f}" for i in range(16)))
    A = P("G4:4. Db5!:8 C5:2  Ab4!:4. Bb4:8 G4:2  Bb4:4. C5:8 Eb5:4 G5:4  F#5:2. D5:8 A4:8  "
          "G5:4. Db6!:8 C6:2  Ab5!:4. Bb5:8 G5:2  Eb6:4. D6:8 C6:4 G5:4  A5:4 F#5:4 D5:4. r:8")
    B_BRASS = P("G4:2 Bb4:4 Eb5:4  D5:2. C5:4  Bb4:2 D5:4 G5:4  F5:2. D5:4  "
                "Eb5:2 G5:4 Bb5:4  A5:2. F5:4  F#5:2 A5:4 D6:4  D6:2. r:4")
    LOSS = P("Bb4:4 A4:4 D5:2  C5:4 Bb4:4 G4:2  r:1 r:1")
    CREEP = P("G3:4. Db4!:8 C4:2  Ab3!:4. Bb3:8 G3:2  C4:4. Gb4!:8 F4:2  D4:4. Ab4!:8 G4:4 F#4:4")
    TURN = P("D5:16 F#5:16 A5:16 D6:16 C6:16 A5:16 F#5:16 D5:16 Eb5:16 G5:16 Bb5:16 Eb6:16 D6:16 Bb5:16 G5:16 Eb5:16  "
             "D5:4 F#5:4 A5:4 D6:4")
    T_ROLL = P("D3:2 D3:4 D3:8 D3:8  " + " ".join(f"D3:16@{0.45 + 0.035 * i:.2f}" for i in range(16)))
    I_CH = "Gm:1 Gm:1 Cm:1 D:1 Eb:1 Cm:1 D:1 D:1"
    A_CH = "Gm:1 Gm:1 Eb:1 D:1 Gm:1 Gm:1 Cm:1 D:1"
    B_CH = "Eb:1 F:1 Gm:1 Gm:1 Eb:1 F:1 D:1 D:1"
    C1_CH = "Gm:1 Gm:1 Eb:1 Cm:1"
    C2_CH = "Gm:1 Eb:1 Cm:1 D:1"
    D_CH = "Bbm:1 Bbm:1 Gb:1 F:1 Bbm:1 Bbm:1 Ebm:1 F:1"
    ost = Unmaking(UNMAKING_16, step=0.25, lo=31, accent=4)
    hold = Bass([(0, 3.9, "r")], lo=31, vel=0.8)
    timp = Bass([(0, .9, "r"), (2, .9, "l5")], lo=43, vel=0.8)
    pulse = Bass([(0, .9, "r")], lo=43, vel=0.6)
    stab = Stab([(0, .4), (1.5, .4), (2.5, .4)], lo=58, count=2, vel=0.8)
    pad = Pad(lo=58, count=2, vel=0.7)
    fig = Arp([0, 2, 1, 2, 3, 2, 1, 2], step=0.25, lo=67, span=4, vel=0.6)
    # never more than two drums at once (the voices): the hat stays off the kick's and the snare's steps
    heavy = dict(k="x.......x.x.....", s="....x.......x...", h="..x...x.......x.")
    fill = dict(k="x.......x.......", s="....x.....x.....", **{"1": "............x...", "2": ".............x..", "3": "..............xX"})
    drums = Drums(heavy, fill=fill, fill_every=4, crash_first=True)
    march = dict(bass=ost, drums=drums)
    secs = [
        Section(8, I_CH, dict(organ=TOCCATA, pedal=hold, timp=ROLL), levels={"organ": 1.15}),
        Section(8, A_CH, {**march, "organ": A, "timp": timp}),
        Section(8, A_CH, {**march, "organ": A, "brass": A.transpose(-12), "choir": stab}, levels={"organ": 0.9}),
        Section(8, B_CH, {**march, "brass": B_BRASS, "fig": fig, "choir": pad}, levels={"brass": 1.1}),
        Section(4, C1_CH, dict(oboe=LOSS, pedal=hold, choir=pad, timp=pulse), levels={"choir": 0.8}),
        Section(4, C2_CH, dict(organ=CREEP, pedal=hold, trem=pad, timp=timp, bass=ost), levels={"bass": 0.7}),
        Section(8, D_CH, {**march, "organ": chromatic(A.transpose(3)), "brass": chromatic(A.transpose(-9)), "choir": stab}),
        Section(8, A_CH, {**march, "organ": A, "brass": A.transpose(-12), "choir": stab},
                levels={"organ": 0.95, "brass": 1.08}),
        Section(2, "D:1 D:1", dict(organ=TURN, pedal=hold, timp=T_ROLL, bass=ost,
                                   drums=Drums(fill, fill=fill, fill_every=1))),
    ]
    return Song("chaos", 132, 4, "G minor", scale, tracks, secs,
                echo=dict(delays=(0.176, 0.176), fb=0.36, wet=0.26, damp=3200.0),
                reverb=dict(wet=0.14, rt60=1.6), drive=0.85,
                motif="fiend motif (organ; the slap-bass ostinato); loss motif (once, on the oboe)",
                intro_bars=8, **SNES)


# =========================================================================== CHAOS FINAL
def chaos_final() -> Song:
    """E minor to E major, 172 bpm, 4/4 with 7/8 turns: Chaos's last form.  A slow opening: the fiend motif at half
    speed in organ octaves over a choir, then its ostinato alone.  In the loop the ostinato runs in sixteenths on
    an E pedal under the main theme in the minor (G F# E, up to B), first on the organ, then on the trumpet over
    the strings.  Two turns phrase the bars as 7/8, 7/8, 2/8 (the motif without its repeated b2 is seven eighths)
    under the party motif (E F# B G); between them the strings take the theme a third up, in G minor, against the
    motif in the organ's bass, and the trumpet climbs by step.  The party motif runs in sequence, the theme
    returns with everything, and a break on the dominant climbs the major scale: the ostinato stops and the main
    theme breaks through in E major, in full, twice (trumpet and strings in octaves, then the strings under the
    party motif in the major).  Four bars of the motif alone hand back to the minor.
    Form: intro 8 (once), A 16, turn 4, B 16, turn 4, P 8, A' 16, break 4, major 16, return 4 = 96 bars; the loop
    is 88 bars, 122.8 s.  The scale checked is E minor and E major together."""
    g_major = set(mode(7, MAJOR))
    scale = tuple(sorted(g_major | set(mode(4, MAJOR))))
    tracks = [
        Track("organ", "s_pipeorgan", pan=0.12, gain=0.46, check=True),
        Track("lead", "s_trumpet", pan=0.08, gain=0.6, check=True),
        Track("strings", "s_strings", pan=-0.28, gain=0.46, check=True),
        Track("choir", "s_choir", pan=0.0, gain=0.3, gate=0.92),
        Track("bass", "s_slap", gain=0.6, humanize=0.002),
        Track("drums", "kit", bus="dry", gain=0.46),
    ]
    major = (P(THEME_1) + P(THEME_2)).transpose(-3)                  # G#5 F#5 E5, up to B5
    minor = (P(THEME_1) + P(THEME_2)).shift_scale(-2, g_major)       # the same theme a third lower in the scale: G5 F#5 E5, B5
    SLOW = P("[E3 E4]:2. [Bb3! Bb4!]:4  [A3 A4]:1  [F3! F4!]:2. [G3 G4]:4  [E3 E4]:1")
    MOTIF = P("[E3 E4]:4. [Bb3! Bb4!]:8 [A3 A4]:2  [F3! F4!]:4. [G3 G4]:8 [E3 E4]:2")
    SEVENS = P("E5:8 F#5:8 B5:4 G5:4.  E5:8 F#5:8 B5:4 G5:4.  B5:8 B5:8  "
               "A5:8 B5:8 E6:4 C6:4.  G5:8 A5:8 D6:4 B5:4.  B5:8 D#6:8")
    in_g = chromatic(minor.transpose(3))                             # the theme in G minor: Bb5 A5 G5, up to D6
    G_ORGAN = chromatic(P("G3:4. Db4:8 C4:2  Ab3:4. Bb3:8 G3:2"))
    CLIMB = P("E5:1  r:2 E5:4 A5:4  F#5:1  r:2 F#5:4 B5:4  G5:1  r:2 G5:4 C6:4  B5:1  B5:2. r:4")
    C_ORGAN = chromatic(P("A3:4. Eb4:8 D4:2  r:1  B3:4. F4:8 E4:2  r:1  C4:4. Gb4:8 F4:2  r:1  B3:4. F4:8 E4:2  r:1"))
    SEQ = P("E5:8 F#5:8 B5:4 G5:2  C5:8 D5:8 G5:4 E5:2  D5:8 E5:8 A5:4 F#5:2  G5:8 A5:8 D6:4 B5:2  "
            "A5:8 B5:8 E6:4 C6:2  E5:8 F#5:8 B5:4 G5:2  C5:8 D5:8 G5:4 E5:2  B4:8 C#5:8 F#5:4 D#5:2")
    # the reprise ends on the dominant, not the tonic: the last bar is the turn to the break
    HALF = P(THEME_1).shift_scale(-2, g_major) + P("G5:4. F#5:8 E5:4 B5:4  E6:2. D6:8 C6:8  B5:4 A5:8 G5:8 F#5:4. E5:8  F#5:2 B5:4 D#6:4")
    RISE = P("B4:2 C#5:2  D#5:2 E5:2  F#5:2 G#5:2  A5:4 B5:4 C#6:4 D#6:4")
    FOUR = P("E5:8 F#5:8 B5:4 G#5:2  A5:8 B5:8 E6:4 C#6:2  F#5:8 G#5:8 C#6:4 A5:2  B4:8 C#5:8 F#5:4 D#5:2  "
             "E5:8 F#5:8 B5:4 G#5:2  C#5:8 D#5:8 G#5:4 E5:2  G#5:2 F#5:2  E5:1")
    A_CH = "Em:1 C:1 Am:1 Bsus4:2 B:2 Em:1 C:2 Am:2 Em:2 B7:2 Em:1"
    H_CH = "Em:1 C:1 Am:1 Bsus4:2 B:2 Em:1 C:2 Am:2 Em:2 B7:2 B:1"
    T_CH = "Em:1 C:1 Am:1 B:1"
    G_CH = "Gm:1 Eb:1 Cm:1 Dsus4:2 D:2 Gm:1 Eb:2 Cm:2 Gm:2 D7:2 Gm:1"
    C_CH = "Am:1 Am:1 B:1 B:1 C:1 C:1 B:1 B:1"
    P_CH = "Em:1 C:1 D:1 G:1 Am:1 Em:1 C:1 B:1"
    M_CH = "E:1 A:1 F#m:1 Bsus4:2 B:2 E:1 C#m:2 A:2 E:2 B7:2 E:1"
    pedal = Unmaking(UNMAKING_16, step=0.25, lo=40, pedal=4, accent=4)
    roots = Unmaking(UNMAKING_16, step=0.25, lo=40, accent=4)
    sevens = Unmaking(UNMAKING_7, step=0.25, lo=40, pedal=4, accent=2)
    drive = Bass([(0, .45, "r"), (.5, .45, "r"), (1, .45, "8"), (1.5, .45, "r"),
                  (2, .45, "r"), (2.5, .45, "5"), (3, .45, "8"), (3.5, .45, "5")], lo=40)
    pad = Pad(lo=59, count=2, vel=0.7)
    stab = Stab([(0, .3), (1.5, .3), (2.5, .3)], lo=59, count=2, vel=0.8)
    # double time: kick and snare take the eighths in turn (never together: the voices); a tom fill every fourth bar
    double = dict(k="x...x...x...x...", s="..x...x...x...x.")
    fill = dict(k="x...x...x.......", s="..x...x.........", **{"1": "..........x.x...", "2": "............x.x.", "3": "..............xX"})
    drums = Drums(double, fill=fill, fill_every=4, crash_first=True)
    # 7/8 (2 + 2 + 3), 7/8, 2/8: 14 + 14 + 4 steps over two bars
    seven = "x...x...x.x..."
    turn = Hits(dict(k=seven + seven + "....", s="..x...x.....x." * 2 + "xxxX"))
    build = Drums(dict(k="x.......x.......", **{"3": "....x.x.....x.x."}), fill=dict(s="xxxxxxxxxxxxxxxX"), fill_every=4)
    slow = Drums(dict(k="x...............", **{"3": "........x......."}))
    secs = [
        Section(4, "Em:1 Em:1 C:1 B:1", dict(organ=SLOW, choir=pad, drums=slow), levels={"organ": 1.2}),
        Section(4, "Em:1 Em:1 Em:1 B:1", dict(bass=pedal, drums=Drums(dict(h="x.x.x.x.x.x.x.x."), fill=fill, fill_every=4)),
                levels={"bass": 1.1}),
        Section(16, A_CH + " " + A_CH, dict(organ=minor.transpose(-12) + P("r:1 r:1 r:1 r:1 r:1 r:1 r:1 r:1"),
                                            lead=P("r:1 r:1 r:1 r:1 r:1 r:1 r:1 r:1") + minor,
                                            strings=P("r:1 r:1 r:1 r:1 r:1 r:1 r:1 r:1") + minor.shift_scale(-2, g_major),
                                            bass=pedal, drums=drums)),
        Section(4, T_CH, dict(lead=SEVENS, bass=sevens, drums=turn, choir=pad)),
        Section(8, G_CH, dict(strings=in_g, organ=G_ORGAN + G_ORGAN + G_ORGAN + G_ORGAN, choir=pad, bass=roots, drums=drums),
                levels={"strings": 1.15}),
        Section(8, C_CH, dict(lead=CLIMB, organ=C_ORGAN, choir=pad, bass=roots, drums=drums)),
        Section(4, T_CH, dict(lead=SEVENS, strings=SEVENS.transpose(-12), bass=sevens, drums=turn, choir=pad)),
        Section(8, P_CH, dict(lead=SEQ, choir=stab, bass=roots, drums=drums)),
        Section(8, A_CH, dict(strings=minor, organ=MOTIF + MOTIF + MOTIF + MOTIF, choir=stab, bass=pedal, drums=drums),
                levels={"strings": 1.15}),
        Section(8, H_CH, dict(lead=HALF, strings=HALF.transpose(-12), choir=stab, bass=pedal, drums=drums),
                levels={"lead": 1.08}),
        Section(4, "B:1 B:1 B:1 B7:1", dict(strings=RISE, choir=pad, drums=build)),
        Section(8, M_CH, dict(lead=major, strings=major.transpose(-12), choir=pad, bass=drive, drums=drums),
                levels={"lead": 1.1}),
        Section(8, M_CH, dict(strings=major, lead=FOUR, organ=major.transpose(-12), choir=pad, bass=drive, drums=drums),
                levels={"strings": 1.2, "organ": 0.8}),
        Section(4, "Em:1 Em:1 Em:1 B:1", dict(organ=MOTIF + P("r:1 r:1"), bass=pedal, drums=Drums(slow.pattern, fill=fill, fill_every=4))),
    ]
    return Song("chaos_final", 172, 4, "E minor to E major (7/8 turns)", scale, tracks, secs,
                echo=dict(delays=(0.128, 0.128), fb=0.3, wet=0.22, damp=3600.0),
                reverb=dict(wet=0.1, rt60=1.1), drive=0.9,
                motif="fiend ostinato (bass) under the main theme in the minor; party motif (the 7/8 turns, the "
                      "sequence); main theme in full in E major (the end of the loop)",
                intro_bars=8, **SNES)


ALL = dict(chaos=chaos, chaos_final=chaos_final)
