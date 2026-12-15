"""The pinned cells of a classic dungeon map before its conversion (CS-L196): writes
`tests/fixtures/classicPins/<map>.json` from the map's source at a git revision (default: `git merge-base HEAD
mainline`), for `tests/data/classicPins.test.ts`, which diffs the converted map against it.

  python3 -I assets-src/tools/layouts/classic/classic_pins.py <map id> [<map id> ...] [--rev REV]

The pins: the map's size, every entrance, NPC (chests included), patch (its first cell), key-item gate, scripted
encounter, room (its rects) and the set of places its transitions lead to. A fixture's `moved` (kept across rewrites)
lists every pin the conversion changes on purpose: `{"<pin>": {"to": <value or null>, "reason": "..."}}`; a pin the
converted map adds is listed there too, with its value. A fixture does not record the revision it was written
from: tracked files cite no git commit (the revision is an input of this run only; history may be rewritten).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "tests" / "fixtures" / "classicPins"


def pins(src: dict) -> dict:
    """The pin table of a map source (the TS twin is `pinsOf` in tests/data/classicPins.test.ts)."""
    rows = src["ground"].rstrip("\n").split("\n")
    out: dict = {"size": [len(rows[0]), len(rows)]}
    for k, v in (src.get("entrances") or {}).items():
        out[f"entrance:{k}"] = list(v)[:2]
    for n in src.get("npcs") or []:
        out[f"npc:{n['id']}"] = [n["x"], n["y"]]
    for p in src.get("patches") or []:
        out[f"patch:{p['id']}"] = list(p["cells"][0])
    for g in src.get("keyItemGates") or []:
        out[f"gate:{g['x']},{g['y']}"] = g.get("item") or g.get("flag") or True
    for e in src.get("scriptedEncounters") or []:
        out[f"encounter:{e.get('npc') or e.get('flag')}"] = [e["x"], e["y"]]
    for r in src.get("rooms") or []:
        out[f"room:{r['id']}"] = [list(q) for q in r["rects"]]
    for t in src.get("transitions") or []:
        out[f"exit:{t['targetMap']}/{t.get('targetEntrance') or ''}"] = True
    return dict(sorted(out.items()))


def main(argv: list[str]) -> int:
    rev = None
    if "--rev" in argv:
        i = argv.index("--rev")
        rev, argv = argv[i + 1], argv[:i] + argv[i + 2:]
    rev = rev or subprocess.run(["git", "merge-base", "HEAD", "mainline"], cwd=ROOT, capture_output=True, text=True,
                                check=True).stdout.strip()
    OUT.mkdir(parents=True, exist_ok=True)
    for mid in argv:
        text = subprocess.run(["git", "show", f"{rev}:assets-src/maps/{mid}.yaml"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout
        path = OUT / f"{mid}.json"
        old = json.loads(path.read_text()) if path.is_file() else {}
        doc = {"map": mid, "pins": pins(yaml.safe_load(text)), "moved": old.get("moved", {})}
        path.write_text(json.dumps(doc, indent=1) + "\n")
        print(f"classic_pins: {path.relative_to(ROOT)} ({len(doc['pins'])} pins, {len(doc['moved'])} moved)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
