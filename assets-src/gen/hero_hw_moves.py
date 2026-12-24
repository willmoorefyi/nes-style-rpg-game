"""Pass RA (RA-I-118, RA-I-111 of docs/REMIX_ATTACK_OPEN_ISSUES.md): an attack move as the game plays it, for the
review pages. Pure (no image): the drawing is hero_hw_moves_draw.py.

  python3 -I assets-src/gen/hero_hw_moves.py selftest

Reads weapon-motion.yaml `attackMoves.<class>.moves.<id>` and gives, for a move:
- `timeline`: READY, the bridge in (`mv_<id>_b1`), then each step of the move's `sequence` on its own key for its own
  frames, then READY (moveChoreography.ts: the game shows no bridge between two keys of a move). Each segment
  carries the weapon's state (`style`) and, while a projectile is out, where it is (`shot`).
- `styled_entry`: the weapon atlas entry a frame is drawn with in a state, the twin of HeroWeaponView.ts `framesOf`
  and `usesNamed`: `hidden` draws nothing; `drawn` the weapon's second sprite (a bow's drawn string); `named` the
  item's own frame (a whip's wind and snap); a headed chain weapon (a flail) is its taut whole sprite on a strike
  frame but a move's swung frames (chainSwing.ts `swingFrom`); a whip is its turned sprite on a profile's attack.
- The projectile (moveStage.ts): it leaves as its `fromStep` starts; the weapon's own sprite hides the weapon in
  the hand until it is caught (`returns`) or the hero is at READY; `blink` stands at the target, without travel. A
  step whose hit lands on `arrival` holds until the projectile arrives.
"""
from __future__ import annotations

import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT / "assets-src") not in sys.path:
    sys.path.insert(0, str(ROOT / "assets-src"))

MOVE_FRAME = re.compile(r"^mv_(.+)_(k|b)([1-6])$")
PROFILE_STRIKE = re.compile(r"^(slash|heavy|thrust|punch|bow|gun|atk)_|^attack$")
READY_FRAMES, BRIDGE_FRAMES = 12, 4    # the review's READY hold and the bridge in (the profiles' bridges: 4)
SAMPLE = 2                             # a flying projectile is drawn every SAMPLE frames
WEAPON_SPRITE = "weapon"


@lru_cache(maxsize=1)
def motion() -> dict:
    import yaml
    return yaml.safe_load((ROOT / "assets" / "data" / "weapon-motion.yaml").read_text()) or {}


def class_moves(mo: dict, cls: str) -> dict | None:
    """The class's own `attackMoves` row (src/data/attackMoves.ts reads the class's own row only)."""
    return (mo.get("attackMoves") or {}).get(cls)


def move_of(mo: dict, cls: str, frame: str) -> tuple[str, dict, str, int] | None:
    """(move id, move, `k` or `b`, number) of a move frame of the class, or None."""
    m = MOVE_FRAME.match(frame or "")
    move = ((class_moves(mo, cls) or {}).get("moves") or {}).get(m.group(1)) if m else None
    return (m.group(1), move, m.group(2), int(m.group(3))) if move else None


def key_count(move: dict) -> int:
    return max(3, *(s["key"] for s in move["sequence"]))


def hit_step(move: dict) -> int:
    """attackMoves.ts `hitStep`: the step of the first effect; for `arrival`, the step the projectile leaves on."""
    s = (move.get("effects") or [{}])[0].get("step")
    n = (move.get("projectile") or {}).get("fromStep") if s == "arrival" else s
    return max(1, min(len(move["sequence"]), n or len(move["sequence"])))


def on_arrival(move: dict) -> bool:
    return bool(move.get("projectile")) and (move.get("effects") or [{}])[0].get("step") == "arrival"


def play_frames(mid: str, keys: int) -> list[str]:
    """attackMoves.ts `moveFrames`: b1, k1, then each later key and its bridge."""
    return [f"mv_{mid}_{k}" for k in ["b1", "k1"] + [f"{t}{i}" for i in range(2, keys + 1) for t in "kb"]]


def swing_from(mo: dict, cls: str, frame: str) -> str | None:
    """chainSwing.ts `swingFrom`: the frame before move frame `frame` (READY before the first), or None: no move
    frame of the class, or its hit key (the chain is taut there)."""
    f = move_of(mo, cls, frame)
    if not f:
        return None
    mid, move, kind, n = f
    if kind == "k" and n == move["sequence"][hit_step(move) - 1]["key"]:
        return None
    order = play_frames(mid, key_count(move))
    return None if frame not in order else "ready" if order.index(frame) == 0 else order[order.index(frame) - 1]


def strike_frame(name: str) -> bool:
    return bool(PROFILE_STRIKE.search(name)) or name.startswith("mv_")


def styled_entry(entry: dict, mo: dict, cls: str, name: str, style: dict | None, place: str = "held") -> dict | None:
    """The atlas entry weapon `entry` is drawn with on frame `name` in `style` ({overlay, named}); None: hidden."""
    style = style or {}
    if style.get("overlay") == "hidden":
        return None
    named = style.get("named") if style.get("overlay") == "named" else None
    head = (entry.get("twoStick") or {}).get("head") is not None
    taut = head and strike_frame(name) and not (place == "held" and swing_from(mo, cls, name))
    if (style.get("overlay") == "drawn" or taut) and entry.get("drawn"):
        e = {k: v for k, v in entry.items() if k not in ("twoStick", "named", "namedStone")}
        return {**e, "frames": entry["drawn"], "stone": entry.get("drawnStone", entry["drawn"])}
    if "named" in entry and named:               # E8: the item's own frame, no chain pieces
        f = entry["named"]["whirl_a" if named == "whirl" else named]
        return {**{k: v for k, v in entry.items() if k != "twoStick"}, "named": dict.fromkeys(entry["named"], f)}
    if "named" in entry and "twoStick" not in entry and PROFILE_STRIKE.search(name):
        return {k: v for k, v in entry.items() if k not in ("named", "namedStone")}   # pass RW: a whip's turned sprite
    return entry


def step_style(step: dict) -> dict:
    o = step.get("overlay", "shown")
    return {"overlay": o, "named": step.get("frame") if o == "named" else None}


def key_style(move: dict, key: int) -> dict | None:
    """The state of the first step that shows `key` (the pose page's tile of that key)."""
    return next((step_style(s) for s in move["sequence"] if s["key"] == key), None)


def state_text(style: dict | None) -> str:
    o = (style or {}).get("overlay", "shown")
    return "" if o == "shown" else f" {o}:{style['named']}" if o == "named" and style.get("named") else f" {o}"


def timeline(rest: str, mid: str, move: dict, shot: dict | None = None, flight: int = 0) -> list[dict]:
    """[{name, frames, style, step, shot}] of the move in play order. `shot`: the move's projectile when it flies
    (None: a fallback weapon, bare hands), `flight` its frames one way. A segment's `shot` is None or
    {p: 0..1 of the way, back: on its way home, blink}."""
    seq = move["sequence"]
    durs = [s["frames"] for s in seq]
    t0 = end = -1
    if shot:
        k = max(1, min(len(seq), shot["fromStep"]))
        if on_arrival(move):                       # the hit step holds until the projectile lands
            durs[k - 1] = max(durs[k - 1], flight)
        t0 = sum(durs[:k - 1])
        end = t0 + flight * (2 if shot.get("returns") else 1)
        durs[-1] += max(0, end - sum(durs))        # the last key holds until the weapon is caught
    own = bool(shot) and shot["sprite"] == WEAPON_SPRITE
    idle = {"overlay": rest, "named": None}
    out = [{"name": "ready", "frames": READY_FRAMES, "style": idle, "step": 0, "shot": None},
           {"name": f"mv_{mid}_b1", "frames": BRIDGE_FRAMES, "style": idle, "step": 0, "shot": None}]
    a = 0
    for n, s in enumerate(seq, 1):
        b = a + durs[n - 1]
        cuts = sorted({a, b} | ({t for t in list(range(t0, end, SAMPLE)) + [end] if a < t < b} if shot else set()))
        for u, v in zip(cuts, cuts[1:]):
            flying = bool(shot) and t0 <= u < end
            away = own and u >= t0 and not (shot.get("returns") and u >= end)
            back = flying and u >= t0 + flight
            fly = {"p": (u - t0 - (flight if back else 0)) / flight, "back": back, "blink": bool(shot.get("blink"))} if flying else None
            out.append({"name": f"mv_{mid}_k{s['key']}", "frames": v - u, "step": n, "shot": fly,
                        "style": {"overlay": "hidden", "named": None} if away else step_style(s)})
        a = b
    return out + [{"name": "ready", "frames": READY_FRAMES, "style": idle, "step": 0, "shot": None}]


def default_weapon(move: dict, families: dict[str, str], have, fallback: str) -> str:
    """The weapon a move is reviewed with: the first item (items.yaml order) of a family the move lists that the
    weapon atlas draws; `any`, or no such item: `fallback`."""
    fams = move["families"]
    return next((w for w, f in families.items() if fams != "any" and f in fams and w in have), fallback)


def flies(move: dict, family: str | None) -> dict | None:
    """The move's projectile when a weapon of `family` plays it as a listed move (resolveMove: a fallback has none)."""
    fams = move["families"]
    return move.get("projectile") if family and (fams == "any" or family in fams) else None


def selftest() -> list[str]:
    from gen.hero_hw_moves_selftest import run
    return run()


if __name__ == "__main__":
    fails = selftest()
    print("\n".join(fails) if fails else "hero_hw_moves selftest: OK")
    sys.exit(1 if fails else 0)
