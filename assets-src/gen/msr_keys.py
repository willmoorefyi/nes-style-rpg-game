"""Pass MSR key rule (docs/MONSTER_REGEN_PLAN.md 2.1-2.3) on the lists of gen/msr_keys.yaml: each monster sprite's
drawn keys (the order of the Drive job's boxes) and, for a G-A sprite, the keys its EF-H sheet already has.

  python3 -I assets-src/gen/msr_keys.py [sprite ...]     # one line per sprite: its keys and the existing ones
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent


def rule(path: Path | None = None) -> dict:
    return yaml.safe_load((path or HERE / "msr_keys.yaml").read_text())


def _ids(x) -> list[str]:
    return [s if isinstance(s, str) else s.get("id") for s in (x or [])]


def facts(sid: str, enemies: list[dict], user: dict) -> dict:
    recs = [e for e in enemies if e.get("sprite", e["id"]) == sid]
    return {"spells": any(_ids(e.get("spells")) for e in recs), "specials": any(_ids(e.get("specials")) for e in recs),
            "heavy": any(e.get("attackAnim") == "heavy" for e in recs), "user": sid in user}


def keys_for(sid: str, f: dict, r: dict | None = None) -> tuple[list[str], list[str]]:
    """(keys in order, the G-A keys that already exist)."""
    r = r or rule()
    k = {"IDLE", "ATTACK", "HURT", "KNEEL"}
    if not f["user"]:
        k.add("WIND")
    if f["spells"]:
        k.add("CAST")
    if f["specials"]:
        k.add("SPECIAL")
    if sid in r["main_bosses"] + r["site_bases"] + r["strong_extra"]:
        k.add("CHARGE")
    if sid in r["main_bosses"] + r["site_bases"]:
        k |= {"WIND", "SWING", "FOLLOW"}
    if f["heavy"]:
        k.add("RAISE")
    keys = [x for x in r["order"] if x in k]
    return keys, ([x for x in r["existing_ga"] if x in keys] if f["user"] else [])


def load(repo: Path = REPO) -> tuple[list[str], list[dict], dict]:
    gen = repo / "assets-src" / "gen"
    sprites = [m["id"] for m in yaml.safe_load((gen / "monsters.yaml").read_text())]
    enemies = yaml.safe_load((repo / "assets" / "data" / "enemies.yaml").read_text())
    user = yaml.safe_load((gen / "monster_user.yaml").read_text()) or {}
    return sprites, enemies, user


def all_keys(repo: Path = REPO) -> dict[str, tuple[list[str], list[str]]]:
    sprites, enemies, user = load(repo)
    r = rule(repo / "assets-src" / "gen" / "msr_keys.yaml")
    return {s: keys_for(s, facts(s, enemies, user), r) for s in sprites}


def main(argv: list[str]) -> int:
    ks = all_keys()
    for s in argv or list(ks):
        if s not in ks:
            raise SystemExit(f"{s}: not a sprite of monsters.yaml")
        k, e = ks[s]
        print(" ".join([s, str(len(k)), str(k)] + ([f"existing {e}"] if e else [])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
