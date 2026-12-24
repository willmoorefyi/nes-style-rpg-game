"""Procedural SNES-flavoured game audio for the console-RPG style game (numpy only, no samples).

Public API
    build(out_root, only=None, verbose=False)
        out_root is the repo's ``assets/`` directory.  Writes ``out_root/audio/music/*.ogg`` and
        ``out_root/audio/sfx/*.ogg`` (Ogg Vorbis, 44.1 kHz stereo) with exactly the names listed
        in ``assets/data/audio-manifest.json``.  Needs ``ffmpeg`` with the native ``vorbis``
        encoder on PATH.  Output is deterministic (fixed RNG seeds).

CLI (run from the repo root)
    python3 -I assets-src/audio/build_audio.py [--only title,battle] [--no-verify]
Note ``python3 -I`` does not put the script directory on sys.path, so ``build_audio.py`` adds
``assets-src`` itself.  Importers must do the same:  sys.path.insert(0, "assets-src").

Layout
    synth.py        oscillators (band-limited wavetables), ADSR, filters, circular echo/reverb, Bus
    instruments.py  voices: pulse lead, flute, FM bell/celesta, harp/guitar/pizz, bass, strings,
                    brass, wind + drum kit.  Register new voices in INSTRUMENTS.
    music_render.py render_song(): the two spans of a song with intro_bars, the buses, echo, reverb, master
    music.py        the DSL (P("C5:4 E5:8 r:8"), Chord, Pad/Arp/Bass/Stab/Drums generators), Song /
                    Section / Track, theory_report() and render_song()
    songs_field.py  the note notation and the scales the songs share
    songs_depths.py, songs_lairs.py   music tranche 6 on the SNES route: dungeon, cave; volcano, temple
    songs_legacy_depths.py, songs_caves.py, songs_halls.py   the songs of before tranche 6, kept and unregistered:
                    the old dungeon (and LEGACY, the four together); the old cave and volcano; the old temple
    songs_towns.py, songs_outlands.py, songs_court.py   music tranche 4 on the SNES route: town, town_elf;
                    town_blight, town_far; castle (songs_legacy_towns.py keeps the old town and castle, unregistered)
    songs_fight.py, songs_outcome.py   music tranche 1 on the SNES route: battle, battle_remix, boss; victory,
                    gameover (one-shots)
    songs_legacy_fight.py   the battle, boss, victory and gameover songs of before tranche 1, kept and unregistered
    songs_foes.py, songs_chaos.py   music tranche 2 on the SNES route: fiend (and the fiend-motif ostinato the
                    three share); chaos, chaos_final
    songs_sites.py  music tranche 8 on the SNES route: site_grave, site_wild, site_works (the Classic sites by kind)
    songs_front.py, songs_rooms.py   music tranche 3 on the SNES route: title, opening, menu; shop, inn (a one-shot)
    songs_legacy_front.py   the title, shop, opening and menu songs of before tranche 3, kept and unregistered
    songs_travel.py, songs_jingles.py   music tranche 5 on the SNES route: overworld, ship, airship; keyitem (a one-shot)
    songs_legacy_travel.py  the overworld, ship and airship songs of before tranche 5, kept and unregistered
    songs_heights.py, songs_finale.py   music tranche 7 on the SNES route: sky, past; ending (a medley with a tempo
                    per section: Section.bpm)
    songs_legacy_heights.py the sky, past and ending songs of before tranche 7, kept and unregistered
    songs_cues.py   music tranche 9 on the SNES route, the story cues: sad, tension, crystal
    sfx.py          the seven sound effects
    verify.py       ffprobe + numeric analysis (peak/RMS/silence/spectral balance/loop seam)
    build_audio.py  CLI
    snes_voices.py  the SNES route (docs/MUSIC_PLAN.md 5): sampled-style voices "s_strings", "s_harp", ...
    snes_kit.py     the SNES route's drum kit: one-shot samples through the same interpolator (Track inst "kit")
    songs_demo.py   demo_battle, demo_town, demo_title: the plan's proof tracks (DEMO_NAMES, in no manifest)
    songs_phrases.py  a few bars per new voice and for the sampled kit (PHRASE_NAMES: built only by name)
    check_voices.py the tuning of every SNES patch across its zones, and the kit's one-shots
    listen.py       the listening page of any ids, under $TF_WIP_DIR/review/music/
    check_tracks.py the track check: voices, length, theory; --built seam / clipping / band; --twice byte-stable

How looping works
    Looping tracks are rendered *circularly*: note tails wrap around the buffer end and the echo /
    reverb are applied by FFT multiplication over the whole loop, so the end of the loop contains
    the tails of the start and there is no gap, click, or level step at the seam.  The length is
    forced to a multiple of 256 samples because ffmpeg's Vorbis encoder pads to that block size,
    and padding would otherwise leave a silent gap when the browser loops the buffer.
    A song with ``intro_bars`` loops from the end of its introduction instead: the body is circular in itself
    (tails wrap to the loop start), the build writes the loop start in seconds beside the track's path in the
    manifest (``{"path": ..., "loopStart": s}``; a demo's goes to ``assets/audio/music/loop-starts.json``) and
    ``AudioManager`` gives it to the looping source (music.render_song, docs/MUSIC_PLAN.md 5.4).
    ``victory``, ``gameover``, ``inn`` and ``keyitem`` are one-shots (AudioManager.playMusic(id, false)): they are
    rendered non-circularly with a ringing tail and end in a fade to silence.

How to add a track
    1. Write a function returning ``Song(...)`` in a songs_*.py module (copy a
       neighbour): choose ``bpm``, ``bar_beats``, ``scale`` (pitch classes), ``Track`` list and
       ``Section`` list.  Each Section gives a chord string ("Am:1 F:1 C:2 G:2", durations in the
       same 1/2/4/8 notation, 1 = a whole note) and a part per track: a note string for melodies
       (checked against the scale + current chord; mark deliberate chromatics with '!') or a
       generator (Pad, Arp, Bass, Stab, Drums) that follows the chords.
    2. Add it to the ALL dict of that module (the name must match audio-manifest.json).
    3. Run the CLI; fix any theory violations it reports and check the verification table.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

__all__ = ["build", "MUSIC_NAMES", "DEMO_NAMES", "PHRASE_NAMES", "SFX_NAMES"]

MUSIC_NAMES = ["title", "overworld", "town", "shop", "dungeon", "battle", "boss", "victory", "gameover",
               # pass CG-5: the NES-equivalent roles the game lacked (docs/CLASSIC_GAPS_PLAN.md 8)
               "ship", "airship", "menu", "cave", "volcano", "castle", "temple", "sky", "past", "opening",
               "ending",
               # music tranche 3 (docs/MUSIC_PLAN.md 8): the inn's jingle, a one-shot
               "inn",
               # music tranche 5: the key-item fanfare, a one-shot
               "keyitem",
               # music tranche 4 (docs/MUSIC_PLAN.md 8): the towns that had shared `town`
               "town_elf", "town_blight", "town_far",
               # music tranche 1: the battle theme of Remix mode
               "battle_remix",
               # music tranche 2 (docs/MUSIC_PLAN.md 8): the four fiends' battle and the Chaos fight's two tracks
               "fiend", "chaos", "chaos_final",
               # music tranche 8 (docs/MUSIC_PLAN.md 8, 13): the Classic sites by kind
               "site_grave", "site_wild", "site_works",
               # music tranche 9 (docs/MUSIC_PLAN.md 14): the story cues of the cutscenes; crystal is also a shrine's track
               "sad", "tension", "crystal"]
# docs/MUSIC_PLAN.md 7: the three proof tracks of the SNES-style route.  Built beside the live tracks but in no
# manifest: the game never loads them.
DEMO_NAMES = ["demo_battle", "demo_town", "demo_title"]
# Test phrases of the new voices and the sampled kit (songs_phrases.py): built only when named in `only`.
PHRASE_NAMES = ["phrase_tremolo", "phrase_pipeorgan", "phrase_clarinet", "phrase_glock", "phrase_kit", "phrase_kit_old"]
# Where the build records the loop start of a track that is in no manifest (the demos): {id: seconds}.
LOOP_SIDE_FILE = "loop-starts.json"
SFX_NAMES = ["cursor-move", "cursor-select", "cursor-cancel", "battle-hit", "battle-miss", "battle-victory",
             "spell-cast"]


def _write_wav(path: Path, x: np.ndarray) -> None:
    pcm = (np.clip(x.T, -1.0, 1.0) * 32767.0).round().astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(pcm.tobytes())


def _encode(wav: Path, ogg: Path) -> None:
    ogg.parent.mkdir(parents=True, exist_ok=True)
    # bitexact: a fixed Ogg stream serial and no encoder tag, so two builds give the same bytes (MUSIC_PLAN 5.5)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-c:a", "vorbis", "-strict", "-2",
                    "-q:a", "5", "-ar", "44100", "-ac", "2", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                    "-map_metadata", "-1", str(ogg)], check=True)


def _encode_calibrated(x: np.ndarray, target_db: float, wav: Path, ogg: Path) -> None:
    """Encode, decode again, and re-scale so the *decoded* peak lands on target_db (Vorbis overshoots)."""
    from .verify import decode_ogg
    from .synth import db, undb
    for _ in range(3):
        _write_wav(wav, x)
        _encode(wav, ogg)
        err = target_db - db(np.max(np.abs(decode_ogg(ogg))))
        if abs(err) < 0.12:
            return
        x = x * undb(err)


def song_registry() -> dict:
    from . import songs_cues
    from . import (songs_chaos, songs_court, songs_demo, songs_depths, songs_fight, songs_finale, songs_foes, songs_front,
                   songs_heights, songs_jingles, songs_lairs, songs_outcome, songs_outlands, songs_phrases, songs_rooms,
                   songs_sites, songs_towns, songs_travel)
    return {**songs_depths.ALL, **songs_fight.ALL, **songs_outcome.ALL, **songs_travel.ALL, **songs_lairs.ALL,
            **songs_heights.ALL, **songs_finale.ALL, **songs_front.ALL, **songs_rooms.ALL, **songs_jingles.ALL,
            **songs_towns.ALL, **songs_outlands.ALL, **songs_court.ALL, **songs_foes.ALL, **songs_chaos.ALL, **songs_sites.ALL, **songs_cues.ALL,
            **songs_demo.ALL, **songs_phrases.ALL}


def render_music(name: str) -> tuple[np.ndarray, bool]:
    """Returns (stereo float array, is_loop)."""
    from .music import render_song, theory_report, voice_report
    song = song_registry()[name]()
    bad, _ = theory_report(song)
    if bad:
        raise ValueError("music-theory check failed:\n  " + "\n  ".join(bad))
    peak, at = voice_report(song)
    if song.max_voices and peak > song.max_voices:
        raise ValueError(f"{name}: {peak} notes at once at beat {at:g}, the limit is {song.max_voices}")
    return render_song(song), song.loop


def _write_json(path: Path, data: dict) -> None:
    text = json.dumps(data, indent=2) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def record_loop_starts(out_root: Path, starts: dict) -> None:
    """Write the loop starts of the tracks just built (docs/MUSIC_PLAN.md 5.4).  `starts` is {id: seconds}, 0.0 for
    a track that loops whole.  A track of the manifest gets `{"path": ..., "loopStart": seconds}` in place of its
    plain path (and the plain path back when its introduction is gone); any other track (a demo) is recorded in
    LOOP_SIDE_FILE beside the music.  Neither file is touched when nothing in it changes."""
    manifest_path = out_root / "data" / "audio-manifest.json"
    side_path = out_root / "audio" / "music" / LOOP_SIDE_FILE
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    side = json.loads(side_path.read_text()) if side_path.exists() else {}
    before = json.dumps([manifest, side], sort_keys=True)
    for name, seconds in starts.items():
        if manifest is not None and name in manifest["music"]:
            entry = manifest["music"][name]
            path = entry if isinstance(entry, str) else entry["path"]
            manifest["music"][name] = dict(path=path, loopStart=seconds) if seconds else path
        elif seconds:
            side[name] = seconds
        else:
            side.pop(name, None)
    if json.dumps([manifest, side], sort_keys=True) == before:
        return
    if manifest is not None:
        _write_json(manifest_path, manifest)
    if side or side_path.exists():
        _write_json(side_path, dict(sorted(side.items())))


def build(out_root, only=None, verbose: bool = False) -> None:
    """Synthesize every manifest audio file into out_root/audio/{music,sfx}/NAME.ogg (and the demo tracks; a test
    phrase of PHRASE_NAMES only when `only` names it)."""
    from .sfx import render_sfx
    out_root = Path(out_root)
    wanted = set(only) if only else None
    starts = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in MUSIC_NAMES + DEMO_NAMES + [p for p in PHRASE_NAMES if wanted and p in wanted]:
            if wanted and name not in wanted:
                continue
            x, _ = render_music(name)
            starts[name] = song_registry()[name]().loop_start
            wav = Path(tmp) / f"{name}.wav"
            _encode_calibrated(x, -3.0, wav, out_root / "audio" / "music" / f"{name}.ogg")
            if verbose:
                print(f"music/{name}.ogg  {x.shape[1] / 44100:.1f}s" + (f"  loops from {starts[name]} s" if starts[name] else ""))
        record_loop_starts(out_root, starts)
        for name in SFX_NAMES:
            if wanted and name not in wanted:
                continue
            x = render_sfx(name)
            wav = Path(tmp) / f"{name}.wav"
            _encode_calibrated(x, -1.0, wav, out_root / "audio" / "sfx" / f"{name}.ogg")
            if verbose:
                print(f"sfx/{name}.ogg  {x.shape[1] / 44100:.2f}s")
