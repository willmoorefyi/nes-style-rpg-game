# Music plan (pass MU): an original soundtrack in the SNES JRPG style

The user's request of 2026-12-23: comprehensive music for the game, inspired by the classic SNES Japanese RPGs. First a specification of how that music works (the hardware's sound, and the conventions of each kind of track), then new music of our own in that style. This document is the specification, the motif plan, the track list and the production route. Three demo tracks (section 7) prove the route through the real pipeline; the rest of the soundtrack is built by the tranche tasks of section 8.

**The originality rule.** Everything here describes conventions in words. Games are named only as style references. No melody, bass line or chord progression that identifies an existing piece may be copied: every theme, motif and figure in sections 3 and 4 is ours, and a tranche that finds one of its lines falling into a known tune changes the line. The one deliberate near-miss is called out where it matters (the crystal figure of 3.4 is built so that it is *not* the famous closed 1-2-3-5 harp run).

Where things are: the generator is `assets-src/audio/` (the audio stage of `assets-src/build_assets.py`), the built tracks are `assets/audio/music/*.ogg` (never hand-edited), the ids the game loads are `assets/data/audio-manifest.json`, the field's choice of track is `assets/data/music-map.yaml`.

---

## 1. The SNES sound

### 1.1 The hardware's character

The console's sound unit is a sample player, not a synthesiser, and its limits are the style.

| Property | What it is | What it does to the music |
|----------|------------|---------------------------|
| Eight voices | Eight channels, one note each. | Arrangements are counted: a three-note string pad is three channels. A typical layout is 1 lead, 1 counter or harmony, 2 chord voices, 1 bass, 2 to 3 percussion. Composers thin the chords (root and third, or open fifths) and let the echo imply the rest. |
| Short looped samples | About 64 KB holds every sample, the sequence and the echo buffer. An instrument is a short attack followed by a loop of a few waveform periods, compressed 4-bit. | Timbres are static after the attack: a string does not swell in brightness, it only gets louder or softer. One sample is stretched over an octave or more, so instruments change colour between registers (thin and nasal high, dull low). |
| Gaussian interpolation | A 4-point Gaussian filter resamples each voice. | A soft, slightly muffled top end; nothing sparkles above about 10 kHz. This is most of the "warm blanket" people hear. |
| 32 kHz output | 16 kHz bandwidth. | No air band. Cymbals and hi-hats are short and dull. |
| Echo | One shared delay line (16 ms steps up to 240 ms) with feedback and an 8-tap filter; each voice chooses whether it feeds it. | The signature space of the system: a medium slap-back with darkening repeats stands in for reverb. Slow pieces use long delay and high feedback; battle music uses a short one, and bass and kick are usually kept out of it. |
| Envelopes | Key-on, key-off, with a hardware attack / decay / sustain / release per voice. | Clear, slightly stepped note shapes; plucked sounds are a looped sample under a falling envelope. |
| Vibrato, tremolo, pitch slides | Done by the sequence driver, not the hardware. | Leads get a delayed vibrato after a held note's start; brass and basses often scoop into the pitch. |
| Noise and pitch modulation | A noise generator can replace a voice's sample. | Wind, surf, some hi-hats. |

The typical sample set of a 16-bit JRPG, and how each is used:

| Sample | Role |
|--------|------|
| Strings (ensemble, with the chorus baked into the loop) | Pads, sustained melody, tremolo tension, fast ostinatos in battle. |
| Brass section and solo trumpet | Battle and castle melody, stabs, fanfares. |
| French horn | Warm counter-lines, overworld answers. |
| Flute | Town and overworld melody, prelude and sad scenes. The breath is in the loop. |
| Oboe | Pastoral and sad leads; nasal, cuts through with one voice. |
| Harp | Arpeggios (preludes, sacred places, menus), glissando flourishes. |
| Pizzicato strings | Off-beat chords in towns and shops, walking figures. |
| Timpani | Cadences, boss and castle downbeats, rolls into a section. |
| Slap bass | Battle and boss ostinatos; the percussive front gives drive without a drum voice. |
| Fretless bass | Towns, overworld, dungeon lines; slides into notes. |
| Organ (pipe or drawbar) | Final bosses, temples, toccata introductions; rock organ in later battle themes. |
| Choir pad ("aah") | Sacred places, final dungeons, endings. |
| Music box / celesta / glockenspiel | Inn jingle, sad scenes, sparkle on a melody's octave. |
| Piano | Sad and tender scenes, endings. |
| Drum kit (kick, snare, closed and open hat, toms, crash) | Battle, boss, airship; light or absent elsewhere. |

### 1.2 What makes it read as "SNES JRPG" (the short list)

1. **Melody first.** One singable lead line, in clear four- or eight-bar phrases, that the player can hum after one loop.
2. **A counter-line instead of thick chords.** With eight voices the second idea is a line (horn under strings, flute over oboe), not a block chord.
3. **The bass is a part.** Ostinatos in battle, stepwise descending lines under towns and themes, slides on the fretless.
4. **Echo as the room.** A shared delay with darkening repeats, long for slow pieces, short for fast ones.
5. **Orchestral colours with a rhythm section.** Strings, brass and woodwind over slap bass and kit in battle; no electric guitar wall.
6. **Loops with a turn.** An introduction (often not repeated), then A and B sections of 8 or 16 bars, the last bar handing back to the loop point through the dominant.
7. **Leitmotifs.** A main theme that returns in the title, the overworld and the ending, and short motifs for the party and the antagonist that other tracks quote.

### 1.3 Conventions by music type

Tempo is in quarter-note beats per minute unless a dotted beat is named. "Loop" is the length of the looped body the genre usually has; ours run 60 s or more (section 5.6).

| Type | Tempo, metre | Key and mode habits | Lead and backing | Bass and drums | Form and loop | What makes it read as the type |
|------|--------------|---------------------|------------------|----------------|---------------|-------------------------------|
| Overworld | 100 to 126, 4/4 (sometimes a broad 3/4) | Major, or minor that turns to the relative major in the B section; IV and bVII colour | Strings or flute melody, horn or trumpet answer, harp or string figure | Walking or root-fifth bass on the fretless; snare march figure or no kit at all | Intro 2 to 4 bars; A 16, B 16; 60 to 90 s | A long-breathed, optimistic tune over steady forward motion: the feeling of distance. Quotes the main theme. |
| Town | 92 to 120, 4/4 or 3/4 | Major; sub-dominant leaning, a touch of the secondary dominant | Oboe, flute or acoustic guitar tune; pizzicato off-beats, harp arpeggios, a soft pad | Fretless bass stepping down a scale; shaker or tambourine, light kick | A 8, B 8, A' 8; 50 to 70 s | Lilt and warmth: pizzicato on the off-beat, a woodwind tune with dotted rhythms, nothing loud. |
| Castle | 76 to 96, 4/4 | Major (Bb, Eb, D: brass keys); plagal and deceptive cadences | Brass or strings in a processional melody; harp; strings below | Half-note or walking bass; timpani on the cadence, snare ruffs | A 8, B 8, A' 8; 60 to 80 s | Stately dotted rhythm, trumpet and timpani, a hymn-like bass. |
| Dungeon and cave | 70 to 100, 4/4 or 6/8 | Minor, Phrygian or Dorian; pedal points; chromatic neighbour notes | A sparse line on oboe, flute or low strings; an ostinato on harp, pizzicato or bass | The ostinato *is* the bass, two or four bars long; little or no percussion, perhaps a low tom | Ostinato 2 to 4 bars under 8-bar phrases; 50 to 70 s | Repetition and space: a short figure that never resolves, long echo, a melody that enters late and leaves early. Caves are wetter and slower, with harp or music-box drips. |
| Battle | 150 to 180, 4/4 | Minor (A, E, D, C); the dominant major chord for bite; a turn to the relative major in the bridge | Trumpet or strings lead; brass stabs; fast string or organ figure | Slap-bass ostinato in eighths and sixteenths with octave jumps; kick and snare on a driving rock pattern, hat in eighths or sixteenths, a fill every four bars | Intro 2 to 4 bars (a bass run or a stab figure, often not looped); A 8, A' 8, B 8, bridge 8; 45 to 65 s | The bass ostinato starts before anything else; syncopated brass stabs; a lead that begins on short repeated notes and opens into long ones. |
| Boss | 150 to 170, 4/4 (or a gallop in 12/8) | Minor with chromatic and diminished colour; tritone steps in the bass; fewer major chords than the battle theme | Brass in octaves, organ, tremolo strings | Galloping bass (eighth and two sixteenths); timpani with the kick; heavier toms | Intro 4; A 8, B 8, chromatic bridge 8; 50 to 70 s | Heavier and darker than the battle theme at about the same speed: low brass, tremolo, a chromatic line, the antagonist's motif. |
| Final boss | 130 to 180, often changing; 4/4 with odd bars | Minor to a late major breakthrough; organ-fugue harmony, pedal points, modulations by thirds | Pipe organ, choir, full brass and strings; the main theme against the antagonist's motif | Sixteenth ostinato, double-time kit; a slow, heavy introduction | Long: introduction, several sections, 90 to 180 s loop | Scale. An organ or choir opening, several movements, every motif of the score returning, the hero's theme breaking through near the end of the loop. |
| Victory fanfare | 130 to 150, 4/4 | Major | Brass in thirds, strings; a held chord | Timpani and snare roll into the first chord | A fanfare of 2 to 4 bars (played once), then a short, lighter vamp | Brass arpeggio up to a held major chord. Ours is a one-shot built on the party motif. |
| Game over | 56 to 72, free 4/4 | Minor, ending on an open or unresolved chord | Piano, music box or strings | None, or a single low string | 8 to 12 bars, played once or looped softly | Slow falling line, bare texture, no drums. Ours quotes the loss motif. |
| Title and prelude | 66 to 84, 4/4 | Major with added ninths; a diatonic progression that rises or falls by step | Harp arpeggio alone, then a flute or string melody, then choir or horn | None at first; a held bass enters with the melody; no kit | Harp alone 4 to 8 bars; theme 8 + 8; 60 to 90 s | The arpeggiated harp crossing three octaves in even sixteenths, a long melody above it entering late. Ours uses the crystal figure and then states the main theme. |
| Shop | 110 to 132, 4/4, often swung | Major; II7 and V7 turns | Pizzicato, clarinet-like oboe, music box | Slap or walking bass, two-beat feel; rim or shaker | A 8, B 8; 40 to 60 s | Bounce and brevity: a comic two-beat with off-beat pizzicato. |
| Inn jingle | 72 to 88, 4/4 | Major, a full cadence | Music box and harp, a soft pad | None | 3 to 4 bars, 6 to 8 s, played once | A lullaby cadence that is over before the screen fades back. |
| Ship | 96 to 120, 6/8 or a swaying 4/4 | Major; Mixolydian touches | Horn and strings melody, harp or string waves in arpeggios | Root and fifth in a rocking figure; snare rolls, a crash on the swell | A 16, B 8; 60 to 80 s | A rocking accompaniment and a broad, confident tune: the first vehicle. |
| Airship | 138 to 160, 4/4 | Major (E, A, D); rising sequences, key lifts | Trumpet or strings lead over a fast string or harp ostinato | Driving eighths on the bass; full kit, bright hat | Intro 4; A 16, B 8; 50 to 70 s | Speed and height: a sixteenth-note ostinato, a rising melody with wide leaps, the main theme at its most triumphant. |
| Sad or tender scene | 56 to 76, 3/4 or 4/4 | Minor, or major with the minor sub-dominant; descending bass | Piano, music box or oboe; strings enter in the second phrase | Held bass, no kit | A 8, A' 8 with strings; 50 to 70 s | One instrument alone, then strings: a sighing figure that falls by step. Ours is the loss motif. |
| Tension | 90 to 120, 4/4 or free | Chromatic, diminished, whole-tone; a pedal | Tremolo strings, low piano or bass ostinato, timpani | Timpani pulse or heartbeat kick; no hat | 4-bar cell, building; 30 to 60 s | A pulse and a pedal, rising by semitones, no tune to speak of. |
| Sacred place | 54 to 72, 4/4 or 3/4 | Major or Lydian, or Dorian for an older, colder place; plagal cadences | Choir pad, harp, music box; organ for a temple | Held bass or none | A 8, B 8; 60 to 80 s | Stillness: slow harmony, choir, a harp figure, the longest echo of the score. |
| Ending | 72 to 96, with tempo and key changes | Major; begins quietly on a motif, ends on the full main theme | Everything in turn: piano or flute, strings, brass, choir | Enters late; timpani and cymbal on the final statement | A medley: 2 to 4 minutes | Every motif returning and resolving; the main theme in full orchestration last. |

---

## 2. Where the game stands

Twenty tracks, all original, built by code (`assets-src/audio/songs_*.py`). They are tuneful and loop cleanly, but their sound is of an earlier machine: pulse-wave leads, detuned saw "strings", FM bells. No track shares a theme with another, most are 48 to 70 s, and the game reuses them widely:

| Reuse found (code and data, 2026-12-24) | Where | Consequence |
|------------------------------------------|-------|-------------|
| Every boss plays `boss` | `src/systems/BattleTrigger.ts` sets `music: 'boss'` for any boss config | Garland, the four fiends, the 27 site bosses and every form of Chaos share one track. The form-change script has a `music` step (`assets/data/battle-interludes.yaml`) that no interlude uses. (Tranche 2 gave the fiends and Chaos their own tracks: section 12.) |
| Remix battles play `battle` | `src/scenes/battle/remix/RemixBattleScene.ts` falls back to `battle` | The reimagined mode has no sound of its own. (Tranche 1 gave it `battle_remix`.) |
| The 28 Classic sites play `dungeon` | 130 compiled maps carry `music: dungeon`; `music-map.yaml` has no site rows | A crypt, a windmill works and a forest sound the same. (Tranche 8 gave the sites three tracks of their own and routed every site map: section 13.) |
| Every town plays `town` | 80 town maps (Cornelia, Pravoka, Elfheim, Melmond, Crescent Lake, Onrac, Gaia, Lufenia) | The blighted town and the elf town share the cheerful tune. (Tranche 4 gave Elfheim, Melmond and the four far towns their own tracks.) |
| Shops, inns and houses play `shop` | 51 maps | Acceptable; the inn's rest itself is silent (`InnScene` plays nothing). |
| Cutscenes | One `music` step in `cutscenes.yaml` (`opening` at the bridge) | No sad, tense or sacred cue exists to call. (Tranche 9 built `sad`, `tension` and `crystal` and their `music` steps: section 14.) |
| Jingles | Only `victory` and `gameover` | No inn jingle, no key-item fanfare. |

---

## 3. Our leitmotifs

Five ideas, all original. Notation is the generator's: `C5:4` is a quarter note on C5, `:8` an eighth, `:2` a half, `:1` a whole, `4.` dotted, `r` a rest; bars are separated by two spaces here and by `|` in prose. Degrees are given so that any track can take a motif into its own key.

### 3.1 The main theme, "The Road of Light" (the world and the journey)

G major, 4/4, eight bars. Its first cell is **3 2 1, up to 5** (`B A G, D`): a step down to the tonic and a leap of a fifth away from it, in a dotted rhythm.

```
B5:4. A5:8 G5:4 D6:4   E6:2. D6:8 B5:8   C6:4. B5:8 A5:4 E6:4   D6:2. r:4
B5:4. A5:8 G5:4 D6:4   G6:2. F#6:8 E6:8  D6:4 C6:8 B5:8 A5:4. G5:8   G5:1
```

Harmony: `G | C | Am | Dsus4 D | G | Em C | G/D D7 | G`. Bars 1 and 2 are the cell and its landing on the sixth degree; bars 3 and 4 repeat it a step higher over the supertonic (`C B A, E`) and rest on the dominant; bars 5 to 8 take the cell up to the octave and walk home.

### 3.2 The party motif, "Four Lights" (the four warriors)

Four notes, one each: **1 2 5 3**, two eighths, a quarter and a half.

```
C5:8 D5:8 G5:4 E5:2
```

It is a pick-up and a landing, so it sits at the head of a phrase (the town tune), in sequence (the battle bridge: on C, G, A minor, E minor), or alone as a fanfare (victory, the key-item jingle, the inn cadence). On a minor chord the last note is the minor third (`D E A F`).

### 3.3 The fiend motif, "The Unmaking" (the fiends and Chaos)

Low brass or organ in octaves, 4/4, two bars: **1, up a tritone to b5, down to 4 | b2, b3, 1**.

```
E3:4. Bb3:8 A3:2   F3:4. G3:8 E3:2
```

The tritone leap that sinks instead of resolving upward, then the Phrygian second closing in on the tonic from above. The dotted rhythm is the main theme's own, turned to a march. As a bass ostinato it is played in even eighths (`E E Bb A | F F G E`).

### 3.4 The crystal figure (the crystals, sacred places, the prelude)

A harp figure in even sixteenths, one bar per chord: from the root, **1 5 9 3 5 9 3 5** rising through three octaves, then **1 5 3 9 5 3 9 5** back down. On G:

```
G2 D3 A3 B3 D4 A4 B4 D5   G5 D5 B4 A4 D4 B3 A3 D3      (sixteen sixteenths)
```

An open add-nine chord laid out in fifths and seconds. It must never be played as a closed 1-2-3-5 run repeated up the octaves: that is another game's prelude. On a minor chord the third is minor; on a suspended chord it is the fourth. In the generator it is `Fig(CRYSTAL)` in `songs_demo.py`.

### 3.5 The loss motif (a death, a ruined town, the game over)

Slow, in the minor, two bars: **b3 2, up to 5 | 4 b3, down to 1**.

```
C5:4 B4:4 E5:2   D5:4 C5:4 A4:2
```

It is the main theme's cell in the minor with the tonic taken out: the step down no longer reaches home, the leap to the fifth hangs, and the tonic is found only at the end, low. In 3/4 the half notes become dotted halves over two bars.

### 3.6 Which track quotes what

The track list (section 4) names the motif of every track. The rule of thumb: the main theme belongs to the title, the opening, the overworld, the airship and the ending in full, and to others as its first cell only; the party motif marks anything the party does (battle bridge, victory, town, inn, key item); the fiend motif marks the antagonists and their places and never appears in a major key; the crystal figure marks the sacred and the menu; the loss motif is reserved (game over, the blighted town, the sad cue, the graves, and once in the Chaos fight).

---

## 4. The track list

35 tracks: the 20 live ids (to be recomposed on the SNES route, one tranche at a time, each on the user's sign-off) and 15 new ids for the gaps of section 2. "Len" is the planned length of the looped body in seconds; every loop is 60 s or more; one-shots are marked. Loop point: a track marked "whole file" loops whole (the last bar hands back to bar 1); a track marked "intro" sets `intro_bars` and loops from the end of its introduction (the `loopStart` of 5.4, built by the engine tranche), and its "Len" is the loop without the introduction. Tracks marked **demo** are built (section 7).

| Id | Status | Type | BPM, metre | Key | Lead / backing | Bass and drums | Motif | Len, loop |
|----|--------|------|-----------|-----|----------------|----------------|-------|-----------|
| `title` | live, **built** (tranche 3; **demo** `demo_title`) | Title, prelude | 76, 4/4 | G major | Harp alone; flute, then strings with horn; music box close; choir and string pad | Held fretless; none | Crystal figure; main theme in full; party motif (close) | 76, whole file |
| `opening` | live, **built** (tranche 3) | Opening (the bridge) | 92, 4/4 | D major | Trumpet and strings in octaves; horn counter; harp | Walking bass; snare march, timpani | Main theme in full, as an anthem | 73, intro 4 bars |
| `overworld` | live, **built** (tranche 5) | Overworld | 112, 4/4 | C major, B section in A minor | Strings melody, horn answers, flute doubling; harp figure | Root-fifth fretless, walking in quarters; soft snare march | Main theme varied (A); party motif in sequence (B) | 86, intro 2 bars |
| `ship` | live, **built** (tranche 5) | Ship | 108 dotted, 6/8 | D major (Mixolydian turns) | Horn melody, strings; harp waves | Rocking root-fifth; snare rolls, crash | Main theme, second phrase | 71, whole file |
| `airship` | live, **built** (tranche 5) | Airship | 152, 4/4 | E major, lift to F# | Trumpet lead; sixteenth string ostinato; brass stabs | Driving slap eighths; full kit | Party motif (ostinato rhythm); main theme, triumphant | 63, intro 4 bars |
| `town` | live, built (tranche 4); **demo** `demo_town` | Town (Cornelia, Pravoka) | 104, 4/4 | F major | Oboe tune, flute answer and descant; pizzicato off-beats, harp, string pad | Stepping fretless; shaker and soft kick (the sampled kit) | Party motif (bar 1); main theme cell (close) | 65, whole file |
| `town_elf` | live, built (tranche 4) | Town (Elfheim) | 88, 3/4 | E major (Lydian touches) | Flute over harp; music box octave; choir pad | Held fretless; none | Crystal figure, fragments | 65 |
| `town_blight` | live, built (tranche 4) | Town (Melmond, blighted) | 72, 4/4 | D minor | Oboe and piano; strings in the second half | Descending fretless; none | Loss motif; town tune's head in the minor | 67 |
| `town_far` | live, built (tranche 4) | Town (Crescent Lake, Onrac, Gaia, Lufenia) | 96 dotted, 6/8 | Bb major | Flute tune; pizzicato, harp | Rocking fretless; hand drum (two toms), shaker (the kit's closed hat) | Party motif, inverted | 62 |
| `castle` | live, built (tranche 4) | Castle | 84, 4/4 | Bb major | Brass processional; strings counter; harp | Walking bass; timpani, snare ruffs | Main theme, bars 5 to 8, broadened | 69 |
| `shop` | live, **built** (tranche 3) | Shop | 126 swung, 4/4 | C major | Pizzicato and oboe; music box | Slap two-beat; rim (closed hat), shaker | Party motif's rhythm only | 61 |
| `inn` | live, **built** (tranche 3) | Inn jingle | 80, 4/4 | F major | Music box and harp; string pad | None | Party motif as a cadence | 7, one-shot |
| `menu` | live, **built** (tranche 3) | Menu | 80, 4/4 | Eb major | Harp; choir pad; music box | Held bass; none | Crystal figure, half speed | 60 |
| `keyitem` | live, **built** (tranche 5) | Key-item fanfare | 132, 4/4 | C major | Brass in thirds; harp run | Timpani | Party motif | 3, one-shot |
| `dungeon` | live, **built** (tranche 6) | Dungeon | 92, 4/4 | C minor (Phrygian second) | Oboe line; tremolo strings; pizzicato | Fretless ostinato, 2 bars; low tom | Fiend motif, first bar only, in the ostinato | 63 |
| `cave` | live, **built** (tranche 6) | Cave | 76 dotted, 6/8 | E minor (Dorian) | Flute, late entry; harp ostinato; music-box drips | Harp is the bass; none | Crystal figure in the minor | 63 |
| `volcano` | live, **built** (tranche 6) | Dungeon (fire, earth) | 120, 4/4 | D minor | Brass in octaves; string ostinato | Slap pedal; toms and timpani | Fiend motif's rhythm | 64 |
| `temple` | live, **built** (tranche 6) | Sacred place, fallen | 76, 4/4 | D minor | Organ and choir; tolling music box low | Organ pedal; timpani, sparse | Fiend motif in full, slow | 76 |
| `sky` | live, **built** (tranche 7) | Dungeon (the Sky Castle) | 100, 4/4 | A Lydian | Music box and organ arpeggios; strings | Fretless; soft kit | Crystal figure, mechanical (staccato) | 67, whole file |
| `past` | live, **built** (tranche 7) | Final dungeon | 88, 4/4 | B minor | Choir and organ; strings; horn | Organ pedal; timpani | Main theme in the minor against the fiend motif | 76, whole file |
| `site_grave` | new, **built** (tranche 8) | Site: crypts, barrows, the haunted castle | 80, 3/4 | G minor | Pipe organ and pizzicato; choir | Pizzicato bass; none | Loss motif; fiend tritone | 63, whole file |
| `site_wild` | new, **built** (tranche 8) | Site: woods, mires, oases, eyries | 108 dotted, 6/8 | E Dorian | Flute and oboe in dialogue; harp | Fretless root and fifth; three hand drums (the kit's toms) | Party motif, modal | 62, whole file |
| `site_works` | new, **built** (tranche 8) | Site: mines, mills, towers, vaults, wrecks | 120, 4/4 | B minor | Pizzicato and music-box machine figure; low oboe | Slap, 2-bar ostinato; closed hat, rim | Crystal figure's rhythm, broken | 64, whole file |
| `crystal` | new, **built** (tranche 9) | Sacred place (crystal chambers, shrines) | 60, 4/4 | C Lydian | Choir, harp, music box | Held bass; none | Crystal figure; main theme cell, augmented | 64 |
| `sad` | new, **built** (tranche 9) | Sad or tender scene | 66, 3/4 | A minor | Piano alone, then oboe and strings | Held bass; none | Loss motif | 65 |
| `tension` | new, **built** (tranche 9) | Tension | 100, 4/4 | C# pedal, chromatic | Tremolo strings, low piano | Timpani pulse | Fiend motif, first three notes, rising by semitones | 62 |
| `battle` | live, **built** (tranche 1); **demo** `demo_battle` | Battle | 164, 4/4 | A minor | Trumpet lead, strings harmony; brass stabs; pizzicato figure in the bridge | Slap ostinato with a sixteenth pick-up; rock kit (the sampled kit), fill every 4 bars | Main theme cell in the minor (A); party motif in sequence (bridge) | 64, intro 4 bars |
| `battle_remix` | live, **built** (tranche 1) | Battle (Remix mode) | 176, 4/4 | E minor | Organ lead, trumpet answers; string sixteenths | Slap in sixteenths; double-time kit | Party motif, syncopated | 65, intro 2 bars |
| `boss` | live, **built** (tranche 1) | Boss (Garland, site bosses) | 152, 4/4 | C minor | Brass octaves; tremolo strings | Galloping slap; timpani with the kick | Fiend motif, first bar, as the bass | 63, intro 4 bars |
| `fiend` | new, **built** (tranche 2) | Boss (the four fiends and their rematches) | 150 dotted, 12/8 | D minor | Organ and brass; choir stabs | Fiend motif as an eighth-note ostinato; toms, timpani | Fiend motif in full; main theme cell, broken off | 64, intro 4 bars |
| `chaos` | new, **built** (tranche 2) | Final boss, early forms (the Sovereign, the Orrery) | 132, 4/4 | G minor | Organ toccata opening; choir; brass | Organ pedal, then slap sixteenths; heavy kit | Fiend motif; loss motif (once, on the oboe) | 91, intro 8 bars |
| `chaos_final` | new, **built** (tranche 2) | Final boss, last form (the Last Horizon and its Core) | 172, 4/4 with 7/8 turns | E minor to E major | Full: organ, choir, trumpet, strings | Sixteenth ostinato; double-time kit | Fiend ostinato under the main theme, which breaks through in the major at the end of the loop; party motif | 123, intro 8 bars |
| `victory` | live, **built** (tranche 1) | Victory fanfare | 138, 4/4 | C major | Brass in thirds; strings; harp run | Timpani, snare roll | Party motif, twice, to a held chord | 9, one-shot |
| `gameover` | live, **built** (tranche 1) | Game over | 60, 4/4 | A minor, open ending | Piano; strings | Held bass | Loss motif | 14, one-shot |
| `ending` | live, **built** (tranche 7) | Ending | 80 to 92 by section (was 80 to 96), 4/4 | G major (through E minor, C) | Piano, flute, strings, horn, trumpet, choir in turn; music box close | Enters late; timpani, crash | Loss motif resolved; party motif; crystal figure; main theme in full, last | 148, plays through and loops |

Wiring the new ids needs small engine and data changes, each named in its tranche (section 8): `BattleTrigger` choosing `fiend` or `chaos` by the boss, the `music` step in the Chaos interludes, `RemixBattleScene`'s default, rows of `music-map.yaml` for the towns and the site maps, a jingle in `InnScene`, a key-item jingle at the pickup. Until a tranche lands, its ids are not in the manifest and nothing changes.

---

## 5. The production route

### 5.1 The voices: samples built in code (built: `assets-src/audio/snes_voices.py`)

No recorded sample enters the repository. A voice is built the way a cartridge's was laid out, by numpy alone:

- **One looped sample per octave zone**, made from a harmonic recipe (a spectrum with formants) by inverse FFT, at a notional 32 kHz, band-limited so that no partial passes 14.5 kHz at the top of its zone. Zones split at F#, so an instrument changes colour between registers as the originals did.
- **The ensemble is in the loop.** Strings, choir, brass and horn loops are 128 periods long and hold copies of the spectrum at 127/128 and 129/128 of the pitch: an exact, periodic chorus whose beat rate rises with the note, as a stretched ensemble sample's does. The flute's loop is 32 periods with a breath of band-passed noise baked in.
- **Playback** steps through the loop at the note's pitch with a 4-point Gaussian interpolator (the soft top end), with driver-style delayed vibrato and pitch scoops.
- **Envelope**: linear attack, exponential decay to a sustain level that may itself fall (plucked and struck voices), exponential release from key-off. Every voice respects its gate: one note is one channel.
- **Plucked and struck voices** (harp, pizzicato, piano, music box, timpani, slap bass) cross-fade from a bright loop to a dull one under the falling envelope; inharmonic ones (music box, timpani) place partials at fractional ratios in an 8-period loop.
- **Attack transients** (chiff, bow, hammer, slap, timpani thump) are a fixed 50 ms burst per patch.

Fifteen patches are registered as instruments `s_<name>`: `strings, brass, trumpet, horn, flute, oboe, organ, choir, harp, pizz, piano, musicbox, timpani, slap, fretless`. The engine tranche (section 8, task 0) added four more: `s_tremolo` (the string ensemble under a 13 Hz bow tremolo, a driver effect like vibrato: `Patch.trem`), `s_pipeorgan` (a principal chorus with a mixture and a chiff, no vibrato), `s_clarinet` (odd harmonics, a dark low register) and `s_glock` (a struck bar: partials at 1, 2.75, 5.375 and 8.875, a fast fall).

**The kit** (`assets-src/audio/snes_kit.py`). A track whose instrument is `kit` plays one-shot samples: each drum is built once at the notional 32 kHz (sines and shaped noise, seeded by its name), and played from its start to its end through the same Gaussian interpolator at a pitch ratio, as a cartridge's kit was. The three toms are one tom sample at three pitches; the timpani lane takes its pitch from the track. The lanes keep the letters of the old kit (`k s h H 1 2 3 T C`), so a `Drums` pattern plays on either, and add the hand percussion: `t` tambourine, `r` rim. The live tracks and the three demos stay on the synthesised kit (`drums`, `instruments.DRUMS`); a tranche moves its tracks to `kit` when it writes them.

**Checks and test phrases.** `python3 -I assets-src/audio/check_voices.py` plays every patch on notes a fourth apart across its zones and fails one that sounds more than 6 cents from the pitch asked for (the one-sided chorus of brass, horn and pipe organ sits 2 to 4 cents sharp by design), and checks that the kit's one-shots end in silence and build the same twice; it runs in the play gate (`tests/data/musicTracks.test.ts`). `songs_phrases.py` holds a few bars for each new voice and for the kit (`phrase_tremolo`, `phrase_pipeorgan`, `phrase_clarinet`, `phrase_glock`, `phrase_kit`, and `phrase_kit_old`, the same beat on the old kit): they are built only by name, never into `assets/`, and `listen.py` plays them.

### 5.2 The mix: the console's output (built: `Song.band_limit`, the echo of `synth.echo`)

- **Band**: the mix is cut at 16 kHz (`band_limit=16000`), the Nyquist of 32 kHz output. The file itself stays 44.1 kHz stereo Ogg Vorbis, as the game's loader expects.
- **Echo**: one delay for both channels, in 16 ms steps (demos: 128 ms battle, 176 ms town, 240 ms prelude), feedback 0.3 to 0.5, repeats low-passed. Drums go to the dry bus. A light reverb (wet 0.07 to 0.2) stays under the echo: a liberty, kept small.
- **Stereo**: voices are mono and panned; width comes from placing the parts, not from stereo samples.
- **Loudness target**: decoded peak -3.0 dBFS (the encoder is calibrated to it, as today), RMS between -21 and -14 dBFS (the live tracks sit at -19 to -16), so a track change in play is not a jump.

To grow: the 8-tap echo filter as its own stage, per-track echo sends as a level, not a bus choice.

### 5.3 The limits: eight voices (built: `Song.max_voices`, `music.voice_report`)

A song that sets `max_voices=8` fails to build when more than eight notes are held at once by their written gates (a chord counts each note, a drum hit one). The arranger's budget is written in the song: 1 lead + 1 harmony + 2 stab voices + 1 bass + 3 kit voices is a full battle bar. Release tails and the echo are not counted (the console's release also rang on while the sequence moved on, but only until the same channel's next key-on: ours may overlap by the release time, a known liberty).

### 5.4 The score format (built: `music.py`'s DSL, `Song.intro_bars`)

A track is one Python function returning a `Song` in a `songs_*.py` module under `assets-src/audio/`: tempo, bar length, scale, a `Track` list (instrument, pan, gain, bus), and `Section`s, each with a chord string and a part per track. Melodies are note strings (`"B5:4. A5:8 G5:4 D6:4"`); accompaniments are generators that follow the chords (`Pad`, `Arp`, `Bass`, `Stab`, `Drums`, and `Fig` for a written broken-chord figure such as the crystal figure). The theory check refuses a melody note outside the scale and the chord unless it is marked `!`. A new SNES-route song spreads `SNES = dict(band_limit=16000.0, max_voices=8)` into its `Song`. Modules stay small: one to three songs each.

**A tempo per section** (built by tranche 7 for the ending's medley). A `Section` may set `bpm`; a section that does not keeps the song's. The tempo steps at the section's first beat (no ritardando), and a note keeps the tempo of the beat it starts on. A song in which no section sets one is timed by the same arithmetic as before (`Song.beat_clock`), so every older track builds to the bytes it had.

**Loop points.** A track loops whole unless its song sets `intro_bars` (built by the engine tranche, task 0 of section 8). A whole-file loop is rendered circularly: tails wrap round the end, and the length is a multiple of 256 samples so the Vorbis decoder adds no gap. With `intro_bars = n` the first n bars are heard once and the track loops from their end:

- **The renderer** (`music_render.render_song`) renders two spans. The body, from the loop start to the end, is circular in itself: its note tails, echo and reverb wrap to the loop start, not to zero, so the jump from the last sample to the loop start is as clean as a whole-file loop's. The introduction is rendered straight, and its last 30 ms cross-fade into the body's own last 30 ms, so the first pass enters the loop exactly as every later pass does. What the introduction would still ring after the loop start is dropped: the tail of the body's last bar stands in its place, as on every later pass. (One buffer cannot hold both; this choice keeps the seam that is heard on every loop exact.)
- **The build** writes the loop start in seconds beside the track: a manifest entry becomes `{"path": "...", "loopStart": 5.853651}` in place of the plain path (a plain path stays valid and means the whole file loops). A track that is in no manifest (a demo) is recorded in `assets/audio/music/loop-starts.json`.
- **The game** (`AudioManager.playMusic`) starts the source at 0 and sets the looping buffer source's `loopStart` and `loopEnd` (the end of the buffer) from the entry; a one-shot ignores it.
- **The check** (`check_tracks.py --built`) measures the seam from the last sample to the loop start, that the recorded loop start is the score's, and that the step where the introduction enters the loop is an ordinary one. The 60 s rule counts the loop without its introduction.

### 5.5 Determinism (built)

- All randomness is seeded: the sample tables and transients by the patch name (CRC32, not Python's salted `hash`), humanised timing by a fixed seed per render.
- The encoder call is bit-exact (`-fflags +bitexact`, no encoder tag, no metadata): before this pass two builds of one track differed in 404 bytes (the Ogg stream serial), now they are identical. `check_tracks.py --twice` builds each track twice and compares the bytes with each other and with the committed file.
- **A limit to know**: byte-stability holds for one ffmpeg version. The 20 live `.ogg` files were encoded by an earlier ffmpeg; a rebuild today decodes to different samples than the committed files (the renders are equal, the Vorbis encoder is not). So a tranche rebuilds **only its own ids** (`build_audio.py --only a,b,c`), never the whole audio stage, and the nightly should not assert bytes across machines; the score check (5.6) is the portable one.

### 5.6 How a track is checked (built: `assets-src/audio/check_tracks.py`, `tests/data/musicTracks.test.ts`)

| Check | Where | Rule |
|-------|-------|------|
| Voices | score, in the play gate | At most `max_voices` (8) notes at once. |
| Length | score, in the play gate | A loop (the file less its introduction) is 60 s or more; the file is a multiple of 256 samples. |
| Theory | score, in the play gate and at build | No unmarked melody note outside scale and chord. |
| File | `--built` | The decoded length is the score's, to 50 ms. |
| Clipping | `--built` | Decoded peak under -2.5 dBFS. |
| Loop seam | `--built` | The jump across the loop point (from the last sample to sample 0, or to the loop start of a song with `intro_bars`) is smaller than the track's own ordinary sample steps, and the last 10 ms are within 18 dB of the median level (no hole). |
| Loop start | `--built` | The loop start the build recorded (manifest or `loop-starts.json`) is the score's; the step where the introduction enters the loop is under twice an ordinary one. |
| Voices in tune | `check_voices.py`, in the play gate | Every patch within 6 cents across its zones; the kit's one-shots end in silence and build the same twice. |
| Band | `--built` | Less than -50 dB of the energy above 16.5 kHz. |
| Loudness | `--built` | RMS between -21 and -14 dBFS. |
| Stable | `--twice` | Two builds give the same bytes, and the committed file's. |

`python3 -I assets-src/audio/check_tracks.py [ids] --built --twice` is run by whoever builds a track (it needs ffmpeg; about a minute for three tracks). The vitest file runs the score part for every song that sets `max_voices` and asserts that no `demo_` id is in the manifest.

**Listening.** Numbers cannot say whether a tune is good. Every tranche is labelled for sign-off and its reference page plays each new track beside the one it replaces (an `<audio controls>` line per file, the `.ogg` copied beside `ref.md`), as this pass's page does. `python3 -I assets-src/audio/listen.py ids... [--name folder] [--twice] [--without-loop-start]` (built by the engine tranche) writes that page for any set of ids to `$TF_WIP_DIR/review/music/<folder>/`: each track's `.ogg` copied beside an `index.html` with an `<audio controls loop>` player, its row of the track list, its check results, and the live track it replaces as mainline has it. A track with a loop start also gets what the game plays (the introduction once, the loop twice: a browser's loop button can only repeat a whole file) and a short clip across the seam; `--without-loop-start` adds the same song built to loop whole, for comparison. `index.md` beside it is the same page in the markdown of a sign-off reference, to paste into `ref.md`. Test phrases are built straight into the folder.

---

## 6. Rulings and limits of this pass

- No melody, bass line or progression of an existing piece (the originality rule above). The plan's motifs are the only shared material.
- Live tracks are replaced only by a tranche, on the user's sign-off, never as a side effect: this pass changed no live `.ogg` and no manifest entry.
- The composer of this pass cannot hear. The demos were written from the conventions of section 1 and checked by measurement (pitch of every patch across its zones, per-track levels, spectrum, seam, loudness). Taste is the user's call at sign-off.

---

## 7. The proof: three demo tracks

Built by the audio stage beside the live tracks, in no manifest (`audio.DEMO_NAMES`, `assets-src/audio/songs_demo.py`):

| File | Would replace | BPM, key | Form | Voices | Length | What it shows |
|------|---------------|----------|------|--------|--------|---------------|
| `assets/audio/music/demo_battle.ogg` | `battle` | 164, A minor | Intro 4 (once), then the loop: A 8, A' 8, B 8, bridge 8, break 4, A'' 8 | 8 | 70.2 s, loop 64.4 s from 5.85 s | Slap ostinato, brass stabs, trumpet lead, kit; the main theme's cell in the minor and the party motif in the bridge. |
| `assets/audio/music/demo_town.ogg` | `town` | 104, F major | A 8, B 8, A' 8, close 4 | 8 | 64.6 s | Oboe and flute, off-beat pizzicato, harp, stepping fretless bass; opens on the party motif. |
| `assets/audio/music/demo_title.ogg` | `title` | 76, G major | Harp 4, theme 8, theme 8, close 4 | 7 | 75.8 s | The crystal figure alone, the main theme on flute and then strings over a horn line, the party motif on the music box. |

Check results at the build of 2026-12-24 (`check_tracks.py --built --twice`): all three pass; peak -3.0 dBFS; RMS -18.6, -16.6, -17.5 dBFS; seam jump 0.19, 0.55, 0.11 of an ordinary step; energy above 16.5 kHz under -80 dB; two builds byte-identical.

---

**The loop start, proved on `demo_battle`** (engine tranche, 2026-12-24). The battle demo now sets `intro_bars=4`: its introduction plays once and the track loops from 5.853651 s (`loop-starts.json`; no demo is in the manifest, so `tests/core/AudioManagerLoop.test.ts` plays it through an entry made from that file). So that the loop alone still runs 60 s, the introduction's own four bars come back once inside the loop as a break before the reprise (48 bars in all). Check results at that build: seam jump 0.19 of an ordinary step, entry into the loop 0.57, RMS -19.0 dBFS, two builds byte-identical; `demo_town` and `demo_title` rebuilt to the same bytes as before.

---

**Tranche 4, towns and castle** (2026-12-24, for sign-off). Five tracks on the SNES route, each looping whole:

| Id | Module | Form | Voices | Length | Notes |
|----|--------|------|--------|--------|-------|
| `town` | `songs_towns.py` | A 8, B 8, A' 8, close 4 | 8 | 64.6 s | `demo_town` note for note, its shaker and kick on the sampled kit. No feedback on the demo was recorded at its sign-off, so nothing else changed. |
| `town_elf` | `songs_towns.py` | Harp 4, A 8, B 8, A' 8, close 4 (3/4) | 6 | 65.5 s | Flute over the harp's crystal-figure fragments (its first five notes rising, and the same falling from the top); the Lydian fourth is the F# chord over the tonic pedal; the music box doubles the reprise an octave up and closes alone. |
| `town_blight` | `songs_outlands.py` | A 8, A' 8, close 4 | 5 | 66.7 s | The oboe states the loss motif over the piano's broken chords and a bass stepping down D C Bb A G F E; strings and the town tune's head in the minor in the second half; the piano closes alone on the loss motif. |
| `town_far` | `songs_outlands.py` | A 8, A' 8, B 8, B' 8, A 8, A' 8, turn 2 (6/8) | 7 | 62.5 s | The flute opens on the party motif upside down (5 4, down to 1, up to 3). 50 bars, not 48: 48 bars are 60.0 s to the sample, with no margin over the 60 s rule. |
| `castle` | `songs_court.py` | A 8, B 8, A' 8 | 7 | 68.6 s | The brass carry bars 5 to 8 of the main theme at twice their length; root-position chords throughout, because the walking bass's third and fifth are counted from the bass note of a slash chord. |

Check results at that build (`check_tracks.py --built --twice`): all five pass; peak -2.9 to -3.1 dBFS; RMS -16.6, -15.7, -16.1, -16.5, -16.5 dBFS; seam jump 0.25, 0.06, 0.20, 0.22, 0.95 of an ordinary step (the castle's first sample carries a timpani and a snare stroke: inside the rule, with little margin); two builds byte-identical; `demo_town` rebuilt to its committed bytes. The old `town` and `castle` functions are kept, unregistered, in `songs_legacy_towns.py`. Field wiring: rows of `music-map.yaml` by map family (`elfheim*` to `town_elf`, `melmond*` to `town_blight`, `crescent*`, `onrac*`, `gaia*` and `lufenia*` to `town_far`), after four rows that keep a town's shops and inn on `shop`; Cornelia and Pravoka keep their maps' own `town`; the castles' rows come first and are unchanged (`tests/data/musicMap.test.ts`). The composer cannot hear: taste is the user's call at sign-off.

---

## 8. The tranches

Each is its own task, labelled for the user's sign-off, with a reference page that plays every new track beside the one it replaces. None waits on another; task 0 is the engine work the later ones profit from but do not need.

| # | Tranche | Tracks |
|---|---------|--------|
| 0 | Engine (built 2026-12-24) | `loopStart` (manifest, `AudioManager`, renderer), `listen.py`, the kit as samples, the missing patches |
| 1 | Battle set (built 2026-12-24, section 11) | `battle`, `battle_remix`, `boss`, `victory`, `gameover` |
| 2 | The great foes (built 2026-12-24, section 12) | `fiend`, `chaos`, `chaos_final` |
| 3 | Front of house (built 2026-12-24, section 9) | `title`, `opening`, `menu`, `shop`, `inn` |
| 4 | Towns and castle (built 2026-12-24, for sign-off) | `town`, `town_elf`, `town_blight`, `town_far`, `castle` |
| 5 | Travel (built 2026-12-24, section 10) | `overworld`, `ship`, `airship`, `keyitem` |
| 6 | Depths (built 2026-12-24, section 15) | `dungeon`, `cave`, `volcano`, `temple` |
| 7 | Heights and the end (built 2026-12-24, section 16) | `sky`, `past`, `ending` |
| 8 | Sites (built 2026-12-24, section 13) | `site_grave`, `site_wild`, `site_works` |
| 9 | Story cues (built 2026-12-24, section 14) | `sad`, `tension`, `crystal` |

---

## 9. Tranche 3 as built: front of house (2026-12-24)

Five tracks on the SNES route, in `assets-src/audio/songs_front.py` (`title`, `opening`, `menu`) and `songs_rooms.py` (`shop`, `inn`). The four songs these ids played before are kept, unregistered, in `songs_legacy_front.py` (`LEGACY`, never built). `inn` is new: in `MUSIC_NAMES` and the manifest, a one-shot.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `title` | 76, G major | Harp 4, theme 8, theme 8, close 4 | 7 | 75.8 s, whole file | `demo_title` under the live id, unchanged: no change was asked for on the plan's task. |
| `opening` | 92, D major | Intro 4 (once), A 8, B 8, A' 8, turn 4 | 8 | 83.5 s, loop 73.0 s from 10.43 s | The main theme as a march: trumpet over a horn line, the strings' middle on the theme's cell in B minor, trumpet and strings in octaves, the cell falling by step to the dominant. Snare (the sampled kit), pitched timpani (`s_timpani` on root and fifth), walking fretless, harp. |
| `menu` | 80, Eb major | A 8, B 8, close 4 | 6 | 60.0 s, whole file | The crystal figure in eighths, two bars a chord (`Held(Fig(CRYSTAL, step=0.5))`), held bass, choir; a music box in long notes from bar 9. |
| `shop` | 126 swung, C major | A 8, A' 8, B 8, A'' 8 | 6 | 61.0 s, whole file | Oboe tune on the party motif's rhythm (not its notes), slap bass on one and three, pizzicato on two and four, swung closed hat and rim; the music box doubles, then leads the middle. |
| `inn` | 80, F major | 2 bars and a tail | 5 | 7.2 s, one-shot | The party motif twice as ii7 - V7 - I (G A D Bb, then F G C A) on the music box, harp and string pad. |

Decisions of the build:

- **The opening's loop is 28 bars (73.0 s), not the row's 70**: the theme is eight bars, so the forms that fit are 24 bars (62.6 s) or 28. The row now says 73.
- **The inn's jingle is two bars**, not the "3 to 4" of 1.3: at 80 the row's 7 s is two bars and a tail.
- **Two generators the DSL lacked**, each in the module that uses it: `Held` (`songs_front.py`: a chord written over several bars is one chord held that long, for a figure, a pad or a bass; the chord string cannot write more than six beats) and `Swing` (`songs_rooms.py`: percussion at any beat position; `Drums` has four even steps a beat).
- **No chord of the menu has a ninth outside the key**: the crystal figure plays the chord's ninth, so the mediant (G minor in Eb) is not used.
- **No slash chord under a walking bass** (`opening`): `Bass` counts its third and fifth from the bass note, which under `D/F#` is not the chord's.
- **The snare only ghosts the downbeat in `opening`**: a full stick attack on the loop point measured 0.99 of an ordinary step after encoding (the limit is 1); ghosted it is 0.47.
- **The inn's rest lasts as long as the jingle.** `InnScene` plays `inn` once (`playMusic('inn', false)`) as the screen fades, and holds the black screen `INN_JINGLE_FRAMES` (400 frames; 7 s with the fade) instead of 60; confirm still skips. With audio off (`?mute=1`) nothing plays and the hold is the old 60 frames. The field's track comes back when the scene pops (`ExplorationScene.onResume`). Tests: `tests/scenes/InnScene.test.ts`, `tests/data/musicTracks.test.ts`.

Check results (`check_tracks.py title opening menu shop inn --built --twice`): all five pass; peak -3.1 to -2.9 dBFS; RMS -17.5, -17.5, -18.2, -19.9, -18.2 dBFS; seam jump 0.11, 0.47 (entry 0.73), 0.07, 0.30 of an ordinary step; energy above 16.5 kHz under -72 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 10. Tranche 5 as built: travel (2026-12-24)

Four tracks on the SNES route, in `assets-src/audio/songs_travel.py` (`overworld`, `ship`, `airship`) and `songs_jingles.py` (`keyitem`). The three songs these ids played before are kept, unregistered, in `songs_legacy_travel.py` (`LEGACY`, never built). `keyitem` is new: in `MUSIC_NAMES` and the manifest, a one-shot.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `overworld` | 112, C major | Intro 2 (once), A 16, B 16, A' 8 | 8 | 90.0 s, loop 85.7 s from 4.29 s | The main theme varied on the strings: the cell (E D C, up to G) is kept, its landings turn upward, its second half moves the cell to F, Bb and A minor; a horn answers in every fourth bar. The middle is the party motif in sequence in A minor (on Am, F, G, C) on the flute, then on the strings under a flute descant, and a walk back to the dominant. The reprise is the theme's eight bars with the flute an octave above. Fretless bass walking root, fifth and octave in quarters, harp figure, a ghosted snare march. |
| `ship` | 108 dotted, 6/8, D major | A 16, B 8, A' 16, B 8, A'' 16 | 8 | 71.1 s, whole file | The theme's second phrase (its bars 5 to 8) in 6/8 on the horn, an octave under the written line; the answer turns Mixolydian (the cell on C major). The strings lead a broad middle and end it on a rising arpeggio; in the last A horn and strings sing the phrase in octaves. Rocking root and fifth, a harp in waves, a snare roll every eighth bar and a crash where each reprise begins. |
| `airship` | 152, E major, lifting to F# | Intro 4 (once), A 16, B 8, A' 16 in F# | 8 | 69.5 s, loop 63.2 s from 6.32 s | A string ostinato in sixteenths whose pitch changes in the party motif's rhythm, on its degrees (1 2 5 3 of each chord), starts alone. The trumpet states the theme's eight bars and a second strain of its cell rising by leaps; the strings lead a middle that climbs to C# major; the theme returns a tone higher with the strings an octave below and turns home through A and B7. Slap bass in eighths, brass stabs off the beat, the full sampled kit. |
| `keyitem` | 132, C major | 1 bar and a tail | 4 | 3.0 s, one-shot | The party motif once (C D G E) as IV - V - I: trumpet over a second brass voice a third below, a harp run in sixteenths, pitched timpani on the dominant and home. |

Decisions of the build:

- **The ship is written as 3/4 at 162**, the way the engine writes 6/8 (an eighth is `:8`, a dotted quarter `:4.`): 64 bars of two dotted beats at 108.
- **The horn sings an octave under the row's "melody" register.** Written in the fifth octave the phrase sat above a horn's range; it is played from F#4, and the strings double it an octave above in the last A.
- **The airship's scale check is E major and F# major together** (a song has one scale): a note of either key passes in either half. Its top note is F#6 (the theme's octave leap after the lift); the second strain was kept under that.
- **The airship's ostinato is its own small generator** (`Ostinato`, in `songs_travel.py`): `Fig` plays one degree a step and has no accents.
- **No loop point carries a hard stick attack**: the snare only ghosts the downbeat in `overworld` and `ship`; the airship's loop point has the crash and kick, as the battle demo's has.
- **Two parts raised after measuring**: the airship's ostinato sat at -30 dB before the effects (it is the track's signature: +3 dB), the ship's snare at -32 dB (+2 dB).
- **The key-item fanfare is played by the field's music resolver, which watches the bag** (`src/scenes/exploration/keyItemWatch.ts`, `fieldMusic.ts`'s `tick`). A key item arrives by a chest, an NPC's gift or trade, a cutscene's `give_item` or a guarded chest after its fight; one look at the bag every field frame covers them all, and the files of those routes (two of them at their line ceilings) are untouched. The first look at a bag only notes it, so a load is not a pickup. The fanfare plays once (`playMusic('keyitem', false)`); the field's track waits `KEY_ITEM_JINGLE_MS` (3.2 s) and then returns: under the dialog if it is still open (the interrupted track, which may be a cutscene's), else on the next free frame. The track starts again from its beginning, as after a battle. A cutscene's `music` step ends the wait. With audio off nothing plays. Tests: `tests/scenes/keyItemJingle.test.ts`, `tests/data/musicTracks.test.ts`.

Check results (`check_tracks.py overworld ship airship keyitem --built --twice`): all four pass; peak -3.1 to -2.9 dBFS; RMS -16.6, -17.0, -17.2, -15.2 dBFS; seam jump 0.48 (entry 0.84), 0.26, 0.59 (entry 0.70) of an ordinary step; energy above 16.5 kHz under -80 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 11. Tranche 1 as built: the battle set (2026-12-24)

Five tracks on the SNES route, in `assets-src/audio/songs_fight.py` (`battle`, `battle_remix`, `boss`) and `songs_outcome.py` (`victory`, `gameover`). The four songs these ids played before are kept, unregistered, in `songs_legacy_fight.py` (`LEGACY`, never built). `battle_remix` is new: in `MUSIC_NAMES` and the manifest.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `battle` | 164, A minor | Intro 4 (once), A 8, A' 8, B 8, bridge 8, break 4, A'' 8 | 8 | 70.2 s, loop 64.4 s from 5.85 s | `demo_battle` under the live id, note for note, its kit moved to the sampled one. No feedback on the demo was recorded on the plan's task (its sign-off was still open when this tranche was built), so nothing else changed. |
| `battle_remix` | 176, E minor | Intro 2 (once), A 8, A' 8, B 8, C 8, A'' 8, B' 8 | 7 | 68.2 s, loop 65.5 s from 2.73 s | A drawbar organ leads on the party motif syncopated (E F# B G: the leap lands on the "and" of two, the third on the "and" of three), on E minor, G and C, each statement answered by a run; from the second time the trumpet answers with the motif in diminution. The trumpet sings a broad middle over the organ a third below; the organ climbs the motif by sequence over a thinned break (Em, G, Am, B); the head and the middle return. Strings and slap bass in sixteenths, the kit in double time (snare on every off-beat). |
| `boss` | 152, C minor | Intro 4 (once), A 8, A' 8, B 8, bridge 8, A'' 8 | 8 | 69.5 s, loop 63.2 s from 6.32 s | The slap bass gallops the fiend motif's first bar (C, up to Gb, down to F) from the root of every chord (`FiendBass`). Trumpet and brass section carry the tune in octaves; tremolo strings (`s_tremolo`) hold the harmony and take a line a third below in the reprises. The bridge climbs by semitones from G to D, a bar a step, in the motif's dotted rhythm, over diminished chords and the Phrygian second. Timpani on C with the kick, toms in the bridge. |
| `victory` | 138, C major | 4 bars and a tail | 7 | 9.0 s, one-shot | The party motif twice (C D G E on the tonic, F G C A on the subdominant) on the trumpet with a second brass voice a third below, a call on the dominant under a snare and timpani roll, a held C major chord with the third on top; a harp runs up through every bar, the strings hold the chords. |
| `gameover` | 60, A minor | 3 bars and a tail | 6 | 14.0 s, one-shot | A piano alone states the loss motif over its own slow broken chords and a held bass; the strings come in under its second bar and answer with the motif's first half an octave lower, which hangs on the fifth over an open A (no third). |

Decisions of the build:

- **The Remix battle's loop is 48 bars (65.5 s), not the row's 60**: at 176 a bar is 1.36 s and 44 bars are 60.0 s to the sample, with no margin over the 60 s rule; the phrases are eight bars, so the next form is 48. The row now says 65.
- **The A major in the Remix battle's fourth bar is outside E minor** (the Dorian sixth, C#): a deliberate colour, sung only as a chord tone.
- **The fiend bass plays the tritone from every chord's root**, not only the tonic's: over G it is G, Db, C (the Phrygian second of the motif's own second bar). The bass is not a checked melody.
- **No hat on a downbeat that carries the crash** (`battle_remix`, `boss`): in `boss` kick, timpani and crash are the kit's three voices there (the eighth voice would be a ninth); in `battle_remix` a hat on the loop point measured a seam jump of 0.79 of an ordinary step, without it 0.66.
- **Levels set after measuring** (the per-track levels before the effects, `render_song(stems=...)`): the boss's kit came down 2 dB and its timpani is soft on beat three (two full timpani strokes a bar sat 6 dB over the tune), its tremolo pad down 2 dB; the Remix organ up 1 dB.
- **The fanfare's roll is into the held chord**, in its third bar, not before the first chord as 1.3 describes the type: a victory's first note should sound at once.
- **The victory is longer than before (9.0 s for 7.7 s) and the game over much longer (14.0 s for 7.8 s)**, as their rows ask. Nothing in the game waits for either: both screens take input while the one-shot plays.
- **Remix battles play `battle_remix`** (`RemixBattleScene`'s default); a battle that names its track (every boss: `BattleTrigger` sets `boss`) keeps it, and the Classic battle scene still defaults to `battle`. Tests: `tests/scenes/battle/remix/RemixBattleScene.test.ts`, `tests/data/musicTracks.test.ts`.

Check results (`check_tracks.py battle battle_remix boss victory gameover --built --twice`): all five pass; peak -3.0 to -2.8 dBFS; RMS -18.1, -17.3, -16.1, -16.2, -18.3 dBFS; seam jump 0.09 (entry 0.72), 0.66 (entry 0.43), 0.25 (entry 0.43) of an ordinary step; energy above 16.5 kHz under -80 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 12. Tranche 2 as built: the great foes (2026-12-24)

Three new tracks on the SNES route, in `assets-src/audio/songs_foes.py` (`fiend`, and the generators the three share) and `songs_chaos.py` (`chaos`, `chaos_final`). All three are new ids in `MUSIC_NAMES` and the manifest, each with a loop start; `boss` (tranche 1's, section 11) and every other `.ogg` are untouched.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `fiend` | 150 dotted, 12/8, D minor | Intro 4 (once), A 8, A' 8, B 8, bridge 8, A'' 8 | 8 | 70.4 s, loop 64.0 s from 6.40 s | The fiend motif is the bass: twelve eighths a bar on each chord's root (D D Ab G G D, Eb Eb F D, a leap, D), alone for two bars, then with toms and choir. Organ, then organ and brass in octaves, state the motif in full in a galloping long-short rhythm and answer it. In the middle the brass begin the main theme's cell in the minor (F E D, up to A) three times and are broken off each time by the organ's motif. The bridge takes the motif up by semitones (D, Eb, E) under tremolo strings to a hammered dominant. Choir stabs, toms, pitched timpani. |
| `chaos` | 132, G minor | Intro 8 (once), A 8, A' 8, B 8, C 4 + 4, D 8, A'' 8, turn 2 | 7 | 105.5 s, loop 90.9 s from 14.55 s | A pipe organ alone opens: a dotted fall to the tonic, broken chords climbing over a pedal, the fiend motif in bare octaves, a run and a held dominant under a timpani roll. The loop is a heavy march: the organ sings the motif and its answer over the motif itself in slap-bass sixteenths, the brass double it, and a broad brass strain crosses Eb and F under an organ figure. Then the kit stops and an oboe plays the loss motif once (Bb A, up to D, C Bb, down to G) over the organ pedal and the choir; the motif creeps back low under tremolo strings, the theme is stated a minor third up (Bb minor) and comes home. |
| `chaos_final` | 172, E minor to E major | Intro 8 (once), A 16, turn 4, B 16, turn 4, P 8, A' 16, break 4, major 16, return 4 | 8 | 134.0 s, loop 122.8 s from 11.16 s | A slow opening (the fiend motif at half speed in organ octaves over the choir), then the ostinato alone. In the loop the ostinato runs in sixteenths on an E pedal under the main theme in the minor (G F# E, up to B), on the organ, then on the trumpet over the strings. Two turns phrase two bars as 7/8, 7/8, 2/8 under the party motif. Between them the strings take the theme a third up (G minor) against the motif in the organ's bass, and the trumpet climbs by step. The party motif runs in sequence, the theme returns with everything, and a break on the dominant climbs the major scale. Then the ostinato stops and the main theme breaks through in E major, in full, twice (trumpet and strings in octaves; then the strings, with the party motif in the major on the trumpet). Four bars of the motif alone hand back to the minor. |

Decisions of the build:

- **12/8 is written as bars of six quarters at 225** (`fiend`), the way the ship's 6/8 is written: an eighth is `:8`, a pulse `:4.`, a bar `:1.`.
- **The 7/8 turns are phrased inside 4/4 bars** (`chaos_final`): a song has one bar length, so a turn is two 4/4 bars grouped as 7/8, 7/8, 2/8 by the bass, the kit and the melody. The fiend motif with its repeated flat second dropped is seven eighths (1 1 b5 4 b2 b3 1), so the ostinato itself makes the bar. `Hits` (`songs_foes.py`) writes percussion across bar lines; `Drums` writes one bar.
- **The ostinato is one generator** (`Unmaking`, `songs_foes.py`): the motif's semitones, from each chord's root (a half-bar chord gets its first half) or on a pedal. Eighths in 12/8 (`fiend`), sixteenths with every note doubled (`chaos`, `chaos_final`), the seven-eighth form for the turns.
- **The fiend motif never sounds in the major** (3.6): in `chaos_final` the ostinato stops at the break and the major statement runs over a plain driving bass; it comes back only in the four bars that return to the minor.
- **Lines taken out of the key are marked as a whole** (`chromatic`, `songs_foes.py`): the bridge's motif on Eb and E, the Chaos theme in Bb minor, the theme in G minor. The scale check stays on for everything written in the key. `chaos_final` checks E minor and E major together, as the airship checks its two keys.
- **The loops are 91 and 123 s, not the rows' 90 and 120**: 50 and 88 bars; the rows now say so.
- **Never more than two drums at once**, so that organ, brass, two choir voices, bass and timpani fit in eight voices: the hat stays off the kick's steps in `chaos`, and kick and snare take the eighths in turn in `chaos_final`.
- **Levels after measuring** (per-track energy before the effects, against `demo_battle`, `airship` and `opening`): the fiend's choir stabs raised (they sat at -37 dB), its kit and timpani lowered (the kit was 1.4 dB over the battle demo's), the kit of `chaos_final` lowered a little, the organ figure of `chaos` raised.

**Wiring: the battle's track is data.** An enemy record may name its fight's track (`music:` in `assets/data/enemies.yaml`, `EnemyData.music`, checked by `validateEnemyRoster`; `tests/data/crossFileValidation.test.ts` holds every named id to the manifest). `src/systems/battleMusic.ts` gives a battle the track of the first enemy of its formation that names one, else `boss` for a boss fight, else nothing (the scene plays `battle`); `BattleTrigger` hands it to either battle scene. The records that name one: the four fiends (`lich`, `ashen_queen`, `drowned_sovereign`, `hollow_seraph`) and their rematches in the past (`fiend`), Chaos's first two forms (`chaos`) and its last two (`chaos_final`). Garland, the 27 site bosses and every other boss still play `boss`.

**The Chaos fight changes track once, at the second interlude.** `chaos_i2` (the rings shatter and the Last Horizon rises) has a `music` step right after its `swap`, so `chaos_final` starts as the last body appears and runs through the Core (F3 and F4 are one body, from 0.40 of the pool to the end: about five of the fight's thirteen median rounds). The Core's own interlude (`chaos_i3`, at 0.15) does not restart it. A fight that starts on the last body (the `chaos_final` and `chaos_interlude_3` scenarios) opens on `chaos_final` by the record. A retry starts again at F1 on `chaos`. `tests/data/interludes.test.ts` holds the scripts and the records together: a form change to a record with another track has exactly that track's `music` step, and no other script has one. Tests: `tests/systems/battleMusic.test.ts`, `tests/data/interludes.test.ts`, `tests/core/enemyRosterValidation.test.ts`, `tests/data/musicTracks.test.ts`.

Check results (`check_tracks.py fiend chaos chaos_final --built --twice`): all three pass; peak -2.9, -3.1, -3.1 dBFS; RMS -16.8, -17.8, -17.1 dBFS; seam jump 0.73 (entry 0.39), 0.21 (entry 0.58), 0.26 (entry 0.30) of an ordinary step (the fiend's loop point carries the kick and the crash, as the battle demo's and the airship's do); energy above 16.5 kHz under -78 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 13. Tranche 8 as built: the Classic sites (2026-12-24)

Three new tracks on the SNES route, in `assets-src/audio/songs_sites.py`. All three are new ids in `MUSIC_NAMES` and the manifest, each looping whole; `dungeon` and every other `.ogg` are untouched.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `site_grave` | 80, 3/4, G minor | A 8, A' 8, B 8, close 4 | 7 | 63.0 s, whole file | A slow, bare waltz. A pipe organ states the loss motif (Bb A, up to D, C Bb, down to G; each of its bars is two bars of 3/4) over a plucked bass on the downbeat and pizzicato on two and three. The second time a pizzicato line takes the motif an octave up over the organ's falling long notes and the choir. In the middle the organ leaps the fiend motif's tritone (G up to Db, sinking to C). The close is the motif alone, plucked, and it stops a step above the tonic on the dominant: the loop begins it again. No percussion. |
| `site_wild` | 108 dotted, 6/8, E Dorian | A 8, A' 8, B 8, B' 8, A 8, A' 8, turn 8 | 5 | 62.2 s, whole file | A flute and an oboe talk in two-bar turns over a harp, a fretless bass on root and fifth and three hand drums. The flute opens on the party motif in the mode (E F# B G) and answers itself with the same four notes on the Dorian major fourth (A B E C#); the oboe replies below, then leads while the flute replies above. In the middle they play together (the oboe in long notes), then pass the motif up a sequence (E minor, G, A, B minor) a bar each. The turn thins to single calls and hands back through B minor. |
| `site_works` | 120, 4/4, B minor | Machine 4, A 8, A' 8, B 8, machine 4 | 5 | 64.0 s, whole file | The crystal figure's sixteenths with every third one knocked out: the pizzicato plays the figure's notes (root, fifth, ninth, third) on eleven steps of a bar and a music box strikes in the five holes, three against four. A slap bass turns a two-bar ostinato under a closed hat and a rim. The machine runs alone for four bars; a low oboe enters late in long notes, sings a wider second strain and leaves before the end; in the middle the music box stops and the oboe is alone over the wheel. |

**Which site plays what.** One track a site (a site's floors share it, so the music does not start again on a stair). The three new tracks take 23 of the 28 sites. The ice and cavern sites share `cave` and the fire shrine `volcano`, as the main quest's ice and fire dungeons do (the Ice Cave plays `cave`, Gurgu `volcano`); the Hermit's Hut has no boss and no fights of its own kind and keeps `town`. No site stays on `dungeon`. The rows are in `assets/data/music-map.yaml` (globs on the site map ids; the generated maps still say `music: dungeon` and are not edited), and `tests/data/musicMap.test.ts` holds every map of every site to this table.

| Site | Name | Place types | Track | Why |
|------|------|-------------|-------|-----|
| cs01 | Erdrick's Crypt | crypt | `site_grave` | A crypt. |
| cs02 | Rotting Row | house, cellar | `site_grave` | A ruined town house of the restless dead. |
| cs03 | The Beacon Tower and Smugglers' Cove | tower, sea cave | `site_works` | A tower with its lamp and causeway; the cove's floors share the site's track. |
| cs04 | Howling Hollow | den | `site_wild` | A beasts' den in the woods. |
| cs05 | The Elfheim Royal Barrow | barrow | `site_grave` | A barrow. |
| cs06 | The Moonwell Circle | grove, well cave | `site_wild` | A grove. |
| cs07 | Webwood | thicket, hollow | `site_wild` | A wood. |
| cs08 | The Gloam Caverns | cavern | `cave` | Wet caverns: the cave track's harp and drips. |
| cs09 | The Duergar Deepmine | mine | `site_works` | A mine with its rail lines. |
| cs10 | The Melmond Undercroft | undercroft | `site_grave` | The vaults under the blighted town. |
| cs11 | The Basilisk Mire | fen, sunken temple | `site_wild` | A mire. |
| cs12 | The Sand-Keel | keel | `site_works` | A wreck with its sand valves. |
| cs13 | The Mistwood | mistwood, glen | `site_wild` | A wood. |
| cs14 | The Ember Shrine | ember | `volcano` | A fire dungeon, as Gurgu. |
| cs15 | The Frost Shrine | frost | `cave` | An ice dungeon, as the Ice Cave. |
| cs16 | The Stormspire | storm | `site_works` | A tower. |
| cs17 | The Roc's Eyrie | eyrie | `site_wild` | An eyrie. |
| cs18 | The Hermit's Hut | hut, cellar | `town` (its maps' own) | A home, no boss. |
| cs19 | The Drowned Galleon | galleon | `site_works` | A wreck. |
| cs20 | The Lost Oasis | oasis, sand tomb | `site_wild` | An oasis; its tomb floors share the site's track. |
| cs21 | The Hidden Lagoon | lagoon, sea cave, coral | `site_wild` | An open lagoon and its tides. |
| cs22 | Cairnmoor | cairnmoor | `site_grave` | Barrows. |
| cs23 | The Windworks | windworks | `site_works` | A mill. |
| cs24 | The Star Vaults | vaults | `site_works` | Vaults. |
| cs25 | Castle Nocturne | nocturne | `site_grave` | The haunted castle. |
| cs26 | Hrimfell | snowfield, hrimfell | `cave` | An ice hall, as the Ice Cave. |
| cs27 | The Tusk Barrens | barrens, frost cave | `site_wild` | Open barrens and their herds; the ice caves share the site's track. |
| cs28 | Nerrick's Millrace | millrace | `site_works` | A mill. |

Decisions of the build:

- **The shrines are not on `crystal`.** That track is tranche 9's and is not built; a row naming it would name a track the manifest lacks. The Ember and Frost Shrines are dungeons with bosses, not still places, so the fire and ice tracks fit them; if `crystal` should take a site when it lands, it is one row of `music-map.yaml`.
- **One track a site, not a track a floor**: the cove under the Beacon Tower, the Oasis's tomb, the Lagoon's grotto and the Barrens' ice caves play their site's track. A split is one more row each (a floor's glob before its site's).
- **`site_wild` is written as 3/4 at 162**, as the ship's and the far towns' 6/8 are. Its loop is 56 bars (62.2 s), not the row's 60: 54 bars are 60.0 s to the sample, with no margin over the 60 s rule, and the phrases are eight bars. The row now says 62.
- **The bass of `site_wild` follows the chords on root and fifth**; a drone on E alone sat a second under the D chord in every fourth bar. The row now says so.
- **The organ of `site_grave` is the pipe organ** (`s_pipeorgan`, no vibrato), not the drawbar organ.
- **The loss motif does not close at the end of `site_grave`**: its last note is the second degree over the dominant, not the tonic. The motif reaches home in the organ's first statement only.
- **The broken figure is one small generator** (`Cog`, `songs_sites.py`): `Fig`'s steps with holes. No chord of `site_works` has a ninth outside the key (the figure plays the ninth), so the dominant is the flat seventh (A), not F#.
- **The slap ostinato is two bars a chord** (`Held`, from `songs_front.py`, round a `Bass` of eight beats).
- **Levels after measuring** (per-track energy before the effects, against `town_far`, `town_blight` and `shop`): the grave's pizzicato parts raised 2 to 3 dB and its choir raised (the first build sat at -21.4 dBFS RMS, under the loudness floor; now -19.7), the wild's hand drums lowered, the works' music box and bass raised.

Check results (`check_tracks.py site_grave site_wild site_works --built --twice`): all three pass; peak -3.1, -3.0, -3.1 dBFS; RMS -19.7, -16.3, -18.2 dBFS; seam jump 0.05, 0.24, 0.35 of an ordinary step; energy above 16.5 kHz under -89 dB; two builds byte-identical. No other `.ogg` changed. Tests: `tests/data/musicMap.test.ts`, `tests/data/musicTracks.test.ts`. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 14. Tranche 9 as built: the story cues (2026-12-24)

Three new tracks on the SNES route, in `assets-src/audio/songs_cues.py`. All three are new ids in `MUSIC_NAMES` and the manifest, each looping whole; no other `.ogg` changed.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `sad` | 66, 3/4, A minor | A 8, A' 8, B 8 | 6 | 65.5 s, whole file | A piano alone states the loss motif in 3/4 (after a breath, C B, up to E; D C, down to A), then a fourth up, hanging on the dominant, over its own broken chords and a left hand that steps down the scale (A G F E, D C B E). The oboe takes the motif over a string pad and a held fretless bass. In the third phrase the oboe sings a falling line with the strings a third and a sixth below, comes back to the motif and ends on the dominant's fifth, which hands back to the piano. No percussion. |
| `tension` | 100, 4/4, a C# pedal | Pulse 2, six cells of 4 | 8 | 62.4 s, whole file | A timpani pulse in quarters on C# and a low piano ostinato in eighths (C# and its octave, the Phrygian D once a bar) run alone for two bars and never stop. Each cell of four bars: the low piano strikes the fiend motif's first three notes (1, up a tritone, down to 4) twice in the motif's dotted rhythm; from the second cell tremolo strings hold the same three notes, a bar, a bar and two bars. Every cell is a semitone higher (C#, D, Eb, E, F, F#) and a layer fuller: an open fifth under the first three, a diminished chord under the last three, the tremolo an octave up from the fourth, doubled by plain strings from the fifth, the piano in octaves and a timpani roll in the sixth. Then the loop drops back to the pulse. No tune, no kit. |
| `crystal` | 60, 4/4, C Lydian | A 8, B 8 | 6 | 64.0 s, whole file | The harp plays the crystal figure in sixteenths, a bar a chord, over a choir pad and a held bass; the Lydian fourth is the D chord over the tonic. A music box sings the main theme's first cell at twice its length (E D, C, up to G), then a step higher on the supertonic, as the theme itself does (F# E, D, up to A), and comes down. In the second half the choir carries a slow line and the music box answers twice with the cell. The longest echo of the score (240 ms, feedback 0.5). |

Decisions of the build:

- **The loss motif in 3/4 is two quarters after a rest and a dotted half** (`r C B | E.`): 3.5 says the half notes become dotted halves over two bars; the quarters keep their length and the bar's first beat is a breath, so the sigh still falls on the weak beats.
- **"Piano alone" is three piano voices** (the tune, the broken chords, the bass line as a left hand); the fretless bass enters with the oboe.
- **The strings under the oboe are written, not shifted**: a diatonic third below would put G natural under the dominant's G#.
- **The pedal of `tension` is C#2 on the timpani and the piano**, the lowest timpani note of the score (the opening's is G2); `check_voices.py` holds the patch in tune there.
- **The cells of `tension` are marked chromatic as a whole** (the track is checked against C# Phrygian; every cell above the first leaves it). Its harmony is two chords only, the open fifth and the diminished triad on C#: the rise is in the lines, the pedal never moves.
- **The loop of `tension` ends on its loudest bar and starts on its barest**: the drop is the loop's turn, as a tension cue is cut off by the fight or the scene's end more often than it loops.
- **The music box of `crystal` keeps exact time** (`humanize=0`): jittered early, its first note wrapped to the file's last samples and the seam measured 0.94 of an ordinary step after encoding (the limit is 1); on the beat it is 0.06.
- **Levels after measuring** (per-track energy before the effects): the piano's left hand of `sad` raised 3 dB (it sat at -30 dB); the ostinato of `tension` lowered 3 dB (it was the loudest part) and its timpani raised 3 dB.

**Where the cues play.** A cutscene's `music` step (`assets/data/cutscenes.yaml`) starts the cue, and the cue is held for as long as the cutscene runs: `FieldMusic` keeps it over the map load of the scene's own `warp` (`elf_o_crown_taken` and `ert_lich_falls` warp before their last line; a map load resets and resolves the map's track, which would otherwise have brought the dungeon's track back under the fade). The cue is not restarted by the warp (the audio manager keeps a track that is already playing); after a battle inside a cutscene it starts again. The field's track comes back on the first free frame after the cutscene ends (`FieldMusic.ts`; the scene tells it whether a cutscene runs). A cutscene with no cue holds nothing, so its warp plays the new map's track as before. Eight cutscenes have a cue (seven of the tranche, and the `opening` since the follow-up of 2026-12-24, below):

| Cutscene | Cue, and the line it stands before | Why |
|----------|------------------------------------|-----|
| `elf_o_crown_taken` | `tension`, the scene's first step | The false king takes the crown and stops being a man: the threat before the fight with Astos. |
| `ert_lich_falls` | `sad`, "The Sovereign's crown cracks across" | A death: the Rime Sovereign asks whether his kingdom was still there. |
| `ert_earth_crystal` | `crystal`, "Shade: I bound the earth's life into this stone" | The earth crystal takes back its light. |
| `fir_ashen_falls` | `crystal`, "A thread of flame slips from the robe" | The fire crystal kindles (the Ashen Queen's fall, the line before, has no cue: the victory's silence holds). |
| `wat_drowned_falls` | `sad`, "The king folds down"; then `crystal`, "Behind the throne the dark crystal takes the light" | A death ("I only wanted them to be safe"), then the water crystal's light. |
| `wnd_seraph_falls` | `crystal`, "The cloudy crystal on the altar shivers" | The wind crystal clears. |
| `pst_time_gate` | `crystal`, "Four small lights" | The four crystals' light opens the time gate. |
| `opening` | `sad`, "The world is veiled in darkness" | The world's decay, told before the game begins. Played by `OpeningSequence`, not the field (below). |

Not given a cue, and why: the `ending` (its card plays `ending`; tranche 7's); the four rematches and the Death Eye in the past (two lines each, between two fights); the keeper's last line of `pst_time_gate` (a cue for one line); the other boss falls (no death is mourned in them).

**The opening (follow-up, 2026-12-24).** The `opening` cutscene is played by the party-creation scene's `OpeningSequence`, whose step runner now has a `music` hook: `OpeningSequence.play(flags, party, reword, audio)` plays a `music` step's track through the audio host it is given (the game's `AudioManager`; a failing track is logged and the opening goes on). The sequence does not stop or restore anything at its end: the cue runs over the last fade to black, and the exploration scene's enter starts the field's track (Cornelia's `town`), which replaces it. Its one step is `sad`, before the first line; the title track plays up to it.

**A boss's words before its fight (follow-up, 2026-12-24).** These are not a cutscene: they are the dialog of the boss's NPC, and then the `message` of the scripted encounter its talk starts. A scripted encounter has the optional field `preBattleMusic` (a track of the manifest; `ScriptedEncounter`, `src/types/map.ts`, set in the map's layout script). The track starts when the talk to the encounter's `npc` opens its dialog, if the fight is due (`src/scenes/exploration/preBattleCue.ts`), and is asked for again when the encounter's `message` shows (a fight stepped onto has only the message; the audio manager keeps a track that is already playing). The battle's music ends it, and the field's track comes back when the scene resumes after the battle. It needs a `message`: an encounter without one starts its battle at once.

| Map | Boss (the encounter's first enemy) | Lines under `tension` |
|-----|------------------------------------|------------------------|
| `temple-of-fiends` | Garland (`garland`; three cells, the middle one his NPC's) | "Garland: You dare follow me here?", "No one will take the princess from me!", then "I, Garland, will knock you all down!" (stepped onto beside him: the last line only) |
| `cavern-earth-b5` | The Rime Sovereign (`lich`), the earth fiend | His NPC's dialog, then "The Sovereign stands, and the cavern walls bulge" |
| `gurgu-b5` | The Ashen Queen (`ashen_queen`), the fire fiend | Her NPC's dialog ("I am the fire now"), then "She rises, and keeps rising" |
| `sea-shrine-b5` | The Drowned Sovereign (`drowned_sovereign`), the water fiend | His NPC's dialog, then "The king lifts his head" |
| `sky-castle-5f` | The Hollow Seraph (`hollow_seraph`), the wind fiend | Her NPC's dialog, then "The plates snap together" |
| `past-chaos` | Chaos (`chaos`) | "A robed figure sits", "Chaos: The fiends fed me", then "The crown of flame climbs" |

No other fight has the field: the four rematches and the Death Eye in the past (as their cutscenes: short, between fights), the mid-bosses and the Classic sites' bosses. Giving one a cue is one key in its layout script. With these, `tension` has seven uses (the six bosses and `elf_o_crown_taken`).

**The field.** No map is a crystal's chamber: each crystal stands on its fiend's floor, which keeps its dungeon's track. The one sacred map of the main quest is Cornelia's wayside shrine (`cornelia-house-shrine`, no encounters, a priest and a save point): a row of `music-map.yaml` gives it `crystal`, before the town rows. The three Classic sites named shrines (the Ember, Frost and Pearl Shrines) are dungeons with encounters and bosses and belong to tranche 8's site rows; they were left alone.

Tests: `tests/scenes/fieldMusic.test.ts` (a cue, then a map load, then still the cue and not restarted; the field's track after the scene; a cutscene without a cue holds nothing), `tests/data/storyCues.test.ts` (the three tracks at their rows; every cutscene `music` step names a manifest track; the table above, step by step; each of those scenes played through the real step runner and `FieldMusic`, every line after a cue heard under it, over the warp too; no other cutscene has a `music` step; the shrine's row; every `preBattleMusic` of a map names a manifest track and has a message; the six bosses of the table above have `tension` and no other fight a cue), `tests/data/musicMap.test.ts` (Cornelia's other maps keep `town`), `tests/scenes/OpeningSequence.test.ts` (a `music` step reaches the hook in order with the lines; the real opening plays `sad` once through a mock audio host and stops nothing), `tests/scenes/ExplorationScene.test.ts` (the cue starts as the boss NPC's dialog opens and nothing else plays before the battle; no cue without the field or once the boss is beaten).

Check results (`check_tracks.py sad tension crystal --built --twice`): all three pass; peak -3.0, -2.9, -3.0 dBFS; RMS -17.7, -19.1, -17.5 dBFS; seam jump 0.25, 0.17, 0.06 of an ordinary step; energy above 16.5 kHz under -87 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 15. Tranche 6 as built: the depths (2026-12-24)

Four tracks on the SNES route, in `assets-src/audio/songs_depths.py` (`dungeon`, `cave`) and `songs_lairs.py` (`volcano`, `temple`). The four songs these ids played before are kept, unregistered and never built: the old dungeon in `songs_legacy_depths.py`, whose `LEGACY` names all four, and the old cave, volcano and temple where they were, in `songs_caves.py` and `songs_halls.py` (their `ALL` is now `LEGACY`; the two paths stay because pass RN's rename guard lists them, a file that goes is a change to its allowlist); and `songs_field.py` now holds only the notation and the scales the songs share. No manifest entry and no map changed: every one loops whole.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `dungeon` | 92, C minor (Phrygian second) | Ostinato 4, A 8, B 8, A' 4 | 6 | 62.6 s, whole file | A fretless bass repeats two bars: the fiend motif's first bar (C, up to Gb, down to F) and a bar that rocks on the fifth and the minor sixth and stops on the fifth. It is a pedal, the same under every chord. Tremolo strings hold two low notes, pizzicato plucks the off-beats, a low tom answers every second bar. The oboe enters late in each phrase and leaves early; its last phrase hangs on Db. |
| `cave` | 76 dotted, 6/8, E minor (Dorian) | Harp 16, A 16, B 16, A' 16, close 16 | 3 | 63.2 s, whole file | The harp plays the crystal figure in the minor from the low E, two bars a chord (its first six notes rising, the same falling): it is the bass. A music box drips two or three high notes a chord. The flute enters after sixteen bars, sings two strains (the Dorian C# on the A major chord) and the first again, half of a falling close, and leaves the harp alone for the last eight bars and the first sixteen of the next pass. |
| `volcano` | 120, D minor | Intro 4, A 8, B 8, A' 8, turn 4 | 6 | 64.0 s, whole file | Every bar of the brass tune is in the fiend motif's rhythm (a dotted quarter, an eighth, a half), two brass voices an octave apart; the timpani strikes the same three onsets and the toms fill the gaps. Slap bass on a D pedal (A under the dominant), strings in an eighth-note ostinato. In the middle the brass play the rhythm twice as long while the drums keep it; the reprise adds a third voice a third below; the turn climbs the rhythm over Dm, Eb, Dm, A. |
| `temple` | 76, D minor | A 8, B 8, A' 8 | 7 | 75.8 s, whole file | A pipe organ states the fiend motif in full at half speed (D, Ab, G; Eb, F, D: four bars) in octaves over its own pedal, and the choir answers with a chant to a plagal close. The organ sings a middle strain over the choir; the motif returns under the chant. A music box tolls D low on the third beat of every second bar; a pitched timpani strikes the first bar of each four and rolls softly into the next. |

Decisions of the build:

- **The cave is written as 3/4 at 228**, the way the engine writes 6/8 (as the ship is): 80 bars of two dotted beats at 76.
- **The crystal figure in 6/8 is twelve eighths over two bars** (`CRYSTAL_68`): root, fifth, ninth, third, fifth, ninth up, and from the third above back down. Sixteen notes do not fit a bar of six; the order of the plan's figure is kept, and it is still never the closed 1-2-3-5 run. No chord of the cave has a ninth outside E Dorian (so no F# minor and no C).
- **The dungeon's ostinato is a written pedal, not a generated bass**: it does not follow the chords, and its Gb is outside the scale (the bass is not a checked melody). Its second bar is not the motif's second bar: the row says the first bar only.
- **The volcano's brass are two voices of the brass section**, not trumpet over brass as in `boss`, so the two tracks do not share a lead colour.
- **The volcano has no kick, snare or hat**: toms and timpani only, as its row says. The timpani is the kit's (on D throughout, also under the A pedal); the temple's is the pitched `s_timpani` (D, and A in the roll).
- **Levels set after measuring** (`render_song(stems=...)`): the volcano's kit sat 4.6 dB over the tune and came down 5 dB with softer second and third timpani strokes; the dungeon's tom down 2.4 dB, its pizzicato up 1.7 dB, its bass down 1 dB (43 % of the mix's energy was under 250 Hz; now 39 %); the temple's pedal down 1.4 dB, its tolling box and timpani up 2 dB.
- **The cave is silent of its flute for 24 bars in a row** across the loop point (19 s of 63): the type's "enters late and leaves early", taken literally. If it reads as empty, the fix is the flute's close over all sixteen bars.

Check results (`check_tracks.py dungeon cave volcano temple --built --twice`): all four pass; peak -2.6, -3.0, -3.0, -3.0 dBFS (the dungeon's is 0.1 dB inside the -2.5 rule); RMS -17.2, -16.3, -15.5, -16.6 dBFS; seam jump 0.10, 0.12, 0.07, 0.23 of an ordinary step; energy above 16.5 kHz under -99 dB; two builds byte-identical. No other `.ogg` changed. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.

---

## 16. Tranche 7 as built: heights and the end (2026-12-24)

Three tracks on the SNES route, in `assets-src/audio/songs_heights.py` (`sky`, `past`) and `songs_finale.py` (`ending`). The three songs these ids played before are kept, unregistered, in `songs_legacy_heights.py` (`LEGACY`, never built); `songs_story.py`, which held only the old ending, is gone. All three loop whole.

| Id | BPM, key | Form | Voices | Length | What it is |
|----|----------|------|--------|--------|------------|
| `sky` | 100, A Lydian | Machine 4, A 8, B 8, A' 8 | 8 | 67.2 s, whole file | A music box plays the crystal figure in sixteenths with half gates (staccato) and starts alone; a drawbar organ ticks a broken chord in staccato eighths from bar 3. The Lydian fourth is the B major chord over the tonic pedal (`B/A`), every second bar. The strings sing a long line over it (A), a second strain over F# minor, E and B (B), and the line again with a second string voice a third below (A'). Fretless bass in octaves; kick, off-beat hat and a rim on two and four, never two at once. |
| `past` | 88, B minor | Ground 4, A 8, B 8, A' 8 | 7 | 76.4 s, whole file | The organ pedal plays the fiend motif in full (B, up to F, down to E, then C, D, B) as a two-bar ground, alone at first under the choir's open fifths. The choir sings the main theme in the minor, degree for degree (D C# B, up to F#), over it: the theme's held sixth lands on the motif's C (a C major chord, the Phrygian second), and its last note on the same C before the ground falls home. In the middle the ground moves to E and then to F#, and the horn breaks the theme's cell off twice, the second time a step higher with the strings an octave above, over tremolo strings. The choir and the strings return with the theme in octaves over a horn line. Pitched timpani on the ground's first and last notes. |
| `ending` | 80 to 92 by section, G major | 8 sections, 52 bars (below) | 8 | 148.5 s, whole file | A medley; it plays through, then loops. |

The ending's sections:

| # | Bars | BPM | Key | What plays |
|---|------|-----|-----|------------|
| 1 | 8 | 80 | E minor | A piano alone on the loss motif (G F#, up to B, then A G, down to E), twice, with its own broken chords; it hangs on the dominant. |
| 2 | 8 | 80 | E minor to G major | The flute takes the motif, then answers it in the major (B A, up to D, then C B, down to G): the step down now leads home. Strings come in under it; a cadence in G. |
| 3 | 8 | 88 | C major | The party motif in sequence on the strings (on C, A minor, F, G) over the harp's crystal figure and the choir; the bass enters here; a horn leads the turn to D. |
| 4 | 4 | 80 | G major | The crystal figure alone with the choir, as the title opens. |
| 5 | 8 | 92 | G major | The main theme on flute and strings in octaves over the title's horn line, a walking bass and a soft march. |
| 6 | 8 | 88 | G major | The main theme in full: trumpet and strings in octaves, horn, choir, walking bass, pitched timpani, a crash on each half and a snare roll between them. |
| 7 | 8 | 80 | G major | The party motif on the music box (the title's close), then the theme's cell at half speed on the piano and a held G major chord. |

Decisions of the build:

- **The ending changes tempo by section**, as the task allowed: `Section.bpm` (5.4). The tempos are 80, 88 and 92, not the row's "80 to 96": the full statement is broader (88) than the one before it (92), so the top of the range is not used. The row now says 80 to 92.
- **The ending is 148.5 s**, the row's "about 150": 52 bars. The row now says 148.
- **The main theme is the last tune, not the last sound**: the close after it (section 7) is the party motif on the music box and then the theme's own first cell, so the last notes heard are still the theme's.
- **The ending's checked scale is G major and C major together** (a song has one scale): section 3 has F, the others F#.
- **The trumpet plays the theme an octave under the written line** in section 6 (its top note would be G6); the strings have the written octave above it.
- **The loss motif resolved** is the motif's two bars moved from E minor to G major, note for note by degree. In the minor the step down does not reach the tonic; in the major the same shape ends on it.
- **`past` keeps the ground on the tonic through both statements of the theme** and harmonises round it (`Em/B`, `D7/C`, `Cmaj7`, `A/E`): the theme does not bend to the motif, nor the motif to the theme. The ground's F natural against the B minor chord is meant.
- **The Sky Castle's intro comes round again** (the whole file loops): the four bars of the machine alone are the breath between passes, as the title's harp is.
- **Levels set after measuring** (`render_song(stems=...)`): the sky's organ up 3 dB (it sat 7 dB under the music box it partners), the pedal of `past` down 1 dB (it was the loudest part) and its tremolo strings up 2.5 dB, the ending's kit up 4 dB (its crash and roll were 20 dB under the tune).
- **Nothing in the game changed**: the ids, the manifest entries (plain paths: no loop start) and `music-map.yaml` are as they were.

Check results (`check_tracks.py sky past ending --built --twice`): all three pass; peak -2.9, -2.9, -3.0 dBFS; RMS -18.1, -17.1, -17.7 dBFS; seam jump 0.07, 0.49, 0.03 of an ordinary step; energy above 16.5 kHz under -90 dB; two builds byte-identical. No other `.ogg` changed; `menu`, `opening`, `battle` and `keyitem` were rebuilt after the tempo change to the bytes they had. As in section 6, the composer cannot hear: the tunes are the user's call at sign-off.
