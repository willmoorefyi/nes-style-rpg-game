"""The listening page (docs/MUSIC_PLAN.md 5.6):  python3 -I assets-src/audio/listen.py ids... [--name folder]
                                                    [--twice] [--without-loop-start]

Numbers cannot say whether a tune is good, so every track is heard before it is accepted.  This writes, for any
set of music ids, a folder `$TF_WIP_DIR/review/music/<folder>/` (default folder: the ids joined) holding

  <id>.ogg            the built track, copied from assets/audio/music/ (a test phrase of audio.PHRASE_NAMES is
                      built straight into the folder: phrases never enter assets/)
  <live>.live.ogg     the live track the id replaces, as mainline has it: the track of the plan's row when it is
                      in the manifest (demo_battle -> battle; battle -> battle as it was before the rebuild)
  <id>.game.ogg       for a track with a loop start: what the game plays, the introduction once and the loop
                      twice (an <audio loop> element can only loop a whole file)
  <id>.seam.ogg       for a looping track: the last SEAM_S seconds and then on from the loop point, i.e. the seam
  <id>.whole.ogg, <id>.whole.seam.ogg   with --without-loop-start: the same song built with no loop start
                      (the whole file loops, the introduction comes round again), for comparison
  index.html          the page: per track an <audio controls loop> player, its row of the plan's track list (type,
                      BPM, key, instruments, motif) and its check_tracks.py results (score and --built; --twice too
                      when asked)
  index.md            the same in the markdown of a sign-off reference (raw <audio> lines), to paste into ref.md

Nothing here is a source of truth and nothing is written into the repository.
"""
from __future__ import annotations

import argparse
import dataclasses
import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import audio  # noqa: E402
import check_tracks  # noqa: E402
from audio import verify  # noqa: E402
from audio.music import render_song  # noqa: E402
from audio.synth import SR  # noqa: E402
from gen.wip import wip_dir  # noqa: E402

ROOT = HERE.parent.parent
PLAN = ROOT / "docs" / "MUSIC_PLAN.md"
SEAM_S = 8.0
ROW_KEYS = ("id", "status", "type", "bpm", "key", "lead", "bass", "motif", "len")
ROW_TITLES = dict(type="Type", bpm="BPM, metre", key="Key", lead="Lead / backing", bass="Bass and drums", motif="Motif",
                  len="Len, loop")


def plan_rows() -> list[dict]:
    """The rows of the plan's track list (section 4), as dicts keyed by ROW_KEYS."""
    rows = []
    for line in PLAN.read_text().split("## 4. The track list")[1].split("\n## ")[0].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| `") and len(cells) == len(ROW_KEYS):
            rows.append(dict(zip(ROW_KEYS, cells)))
    return rows


def plan_row(name: str, song) -> dict:
    """The plan's row of `name` (its own, or the row whose status names it: `demo_battle` is on the row of
    `battle`); a track the plan does not list (a test phrase) gets a row made from its song."""
    for row in plan_rows():
        if row["id"] == f"`{name}`" or f"`{name}`" in row["status"]:
            return row
    insts = ", ".join(dict.fromkeys(t.inst for t in song.tracks))
    return dict(id=f"`{name}`", status="not in the plan", type="voice test" if name in audio.PHRASE_NAMES else "",
                bpm=f"{song.bpm:g}", key=song.key, lead=insts, bass="", motif=song.motif, len=f"{song.n_samples / SR:.0f}")


def live_bytes(live_id: str) -> bytes | None:
    """The live track as mainline has it (the working file when git cannot say)."""
    rel = f"assets/audio/music/{live_id}.ogg"
    got = subprocess.run(["git", "-C", str(ROOT), "show", f"mainline:{rel}"], capture_output=True)
    if got.returncode == 0:
        return got.stdout
    return (ROOT / rel).read_bytes() if (ROOT / rel).exists() else None


def encode(x: np.ndarray, ogg: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        audio._write_wav(Path(tmp) / "x.wav", x)
        audio._encode(Path(tmp) / "x.wav", ogg)


def seam_clip(x: np.ndarray, lead: int) -> np.ndarray:
    """The last SEAM_S seconds, then on from the loop point for SEAM_S seconds, with short fades at both ends."""
    k = int(SEAM_S * SR)
    clip = np.concatenate([x[:, -k:], x[:, lead:lead + k]], axis=1)
    ramp = np.linspace(0.0, 1.0, int(0.05 * SR))
    clip[:, :len(ramp)] *= ramp
    clip[:, -len(ramp):] *= ramp[::-1]
    return clip


def build_track(name: str, out: Path, twice: bool, without: bool) -> dict:
    """Copy or build everything of one id into `out`; returns what the page shows."""
    song = audio.song_registry()[name]()
    row = plan_row(name, song)
    ogg = out / f"{name}.ogg"
    if name in audio.PHRASE_NAMES:
        with tempfile.TemporaryDirectory() as tmp:
            audio.build(tmp, only=[name])
            shutil.copyfile(Path(tmp) / "audio" / "music" / f"{name}.ogg", ogg)
    else:
        shutil.copyfile(check_tracks.MUSIC / f"{name}.ogg", ogg)
    info = dict(name=name, song=song, row=row, files=[(f"{name}.ogg", "the track", song.loop)],
                check=check_tracks.check(name, built=True, twice=twice, path=ogg))
    lead = song.loop_start_sample
    if song.loop:
        x = verify.decode_ogg(ogg)
        if lead:
            encode(np.concatenate([x, x[:, lead:]], axis=1), out / f"{name}.game.ogg")
            info["files"][0] = (f"{name}.ogg", f"the file (the browser's loop button repeats the introduction; the game "
                                f"loops from {song.loop_start:.2f} s)", True)
            info["files"].append((f"{name}.game.ogg", "as the game plays it: the introduction once, the loop twice", False))
        encode(seam_clip(x, lead), out / f"{name}.seam.ogg")
        info["files"].append((f"{name}.seam.ogg", f"the seam: the last {SEAM_S:g} s, then on from the loop point", False))
        if lead and without:
            whole = render_song(dataclasses.replace(song, intro_bars=0))
            with tempfile.TemporaryDirectory() as tmp:
                audio._encode_calibrated(whole, -3.0, Path(tmp) / "w.wav", out / f"{name}.whole.ogg")
            encode(seam_clip(verify.decode_ogg(out / f"{name}.whole.ogg"), 0), out / f"{name}.whole.seam.ogg")
            info["files"].append((f"{name}.whole.ogg", "without the loop start: the whole file loops, the introduction "
                                  "comes round again", True))
            info["files"].append((f"{name}.whole.seam.ogg", f"its seam: the last {SEAM_S:g} s, then on from the start", False))
    live_id = row["id"].strip("`")
    live = live_bytes(live_id) if live_id in check_tracks.json.loads(check_tracks.MANIFEST.read_text())["music"] else None
    if live is not None and live != ogg.read_bytes():
        (out / f"{live_id}.live.ogg").write_bytes(live)
        loop = audio.song_registry()[live_id]().loop if live_id in audio.song_registry() else True
        info["files"].append((f"{live_id}.live.ogg", f"the live track it replaces (`{live_id}`)", loop))
    return info


def results(check: dict) -> list[tuple[str, str]]:
    keys = [("voices", "voices at once"), ("seconds", "length, s"), ("loop_start", "loop start, s"), ("peak", "peak, dBFS"),
            ("rms", "RMS, dBFS"), ("seam", "seam jump (of an ordinary step)"), ("entry", "entry into the loop (same)"),
            ("over_band_db", "above the band, dB"), ("sha256", "two builds, sha256")]
    out = [("check", "passes" if check["ok"] else "FAILS: " + "; ".join(check["problems"]))]
    return out + [(title, str(check[k])) for k, title in keys if k in check and not (k == "loop_start" and not check[k])]


def page_md(infos: list[dict]) -> str:
    out = []
    for i in infos:
        r = i["row"]
        out += [f"### {i['name']}", "", "| " + " | ".join(ROW_TITLES.values()) + " |", "|" + "---|" * len(ROW_TITLES),
                "| " + " | ".join(r[k] for k in ROW_TITLES) + " |", ""]
        for file, label, loop in i["files"]:
            out += [f"{label[0].upper()}{label[1:]}:", "", f'<audio controls{" loop" if loop else ""} src="{file}"></audio>', ""]
        out += ["| Check | Result |", "|---|---|"] + [f"| {a} | {b} |" for a, b in results(i["check"])] + [""]
    return "\n".join(out)


def page_html(infos: list[dict], title: str) -> str:
    esc = html.escape
    out = [f"<!doctype html><meta charset=utf-8><title>{esc(title)}</title>",
           "<style>body{font:15px/1.5 system-ui;background:#16181d;color:#dde;max-width:1100px;margin:2em auto;padding:0 1em}"
           "table{border-collapse:collapse;margin:.6em 0}td,th{border:1px solid #445;padding:.25em .6em;text-align:left;"
           "vertical-align:top}th{background:#232733}audio{width:520px;vertical-align:middle}h2{margin-top:2em;"
           "border-top:1px solid #445;padding-top:.8em}.bad{color:#f88}</style>",
           f"<h1>{esc(title)}</h1><p>Written by <code>assets-src/audio/listen.py</code>. Nothing plays by itself; "
           "the loop button of a player is on where the track loops.</p>"]
    for i in infos:
        r = i["row"]
        out.append(f"<h2>{esc(i['name'])}</h2><table><tr>" + "".join(f"<th>{esc(t)}</th>" for t in ROW_TITLES.values())
                   + "</tr><tr>" + "".join(f"<td>{esc(r[k].replace('`', ''))}</td>" for k in ROW_TITLES) + "</tr></table><table>")
        for file, label, loop in i["files"]:
            out.append(f"<tr><td>{esc(label.replace('`', ''))}</td><td><audio controls{' loop' if loop else ''} "
                       f"preload=none src=\"{esc(file)}\"></audio></td></tr>")
        out.append("</table><table>" + "".join(
            f"<tr><th>{esc(a)}</th><td{'' if i['check']['ok'] or a != 'check' else ' class=bad'}>{esc(b)}</td></tr>"
            for a, b in results(i["check"])) + "</table>")
    return "\n".join(out) + "\n"


def write_page(ids: list[str], name: str = "", twice: bool = False, without: bool = False) -> Path:
    unknown = [i for i in ids if i not in audio.song_registry()]
    if unknown:
        raise SystemExit(f"no such music id: {', '.join(unknown)}")
    out = wip_dir("review", "music", name or "_".join(ids)[:80])
    out.mkdir(parents=True, exist_ok=True)
    infos = [build_track(i, out, twice, without) for i in ids]
    (out / "index.html").write_text(page_html(infos, f"Listening page: {', '.join(ids)}"))
    (out / "index.md").write_text(page_md(infos))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--name", default="", help="the folder under review/music/ (default: the ids joined)")
    ap.add_argument("--twice", action="store_true", help="also build each track twice and compare the bytes")
    ap.add_argument("--without-loop-start", action="store_true",
                    help="for a track with a loop start, also build it with none, for comparison")
    args = ap.parse_args()
    out = write_page(args.ids, args.name, args.twice, args.without_loop_start)
    print(out / "index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
