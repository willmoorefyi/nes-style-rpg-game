"""sprite_lint's per-sheet allow list: the known false errors, each with its reason (RA-I-317, 2026-12-23).

A row is (sheet, frame, check, reason). `sheet` is the sheet's allow key: an atlas id, or for `--sheet DIR` the
directory under `approved/` (`shieldmaiden/hw`); `frame` and `check` are the lint's own names, as its table prints
them. A listed error or warning becomes a `note` (printed with the reason, kept in the JSON with `allowed`), so an
import can require 0 errors. A row is for a flag a person looked at and judged false: never list a real defect, and
drop a row when its sheet is redrawn (a row that matches nothing is reported as unused).
"""
from __future__ import annotations

from pathlib import Path

_SHIELD = "the shield is thrust forward on the same arm (no hand change)"
_RUNE = "the shield is before the body on READY and drawn back on the same arm in the cut (seen by eye)"
_MYSTIC = "the shield is before the body on READY and on the rear arm in the sweep: the same arm by eye"
_SAYA = "the band is the scabbard at the hip, seen at its full length in the thrust's stance"

ALLOW: tuple[tuple[str, str, str, str], ...] = (
    ("shieldmaiden/hw", "atk_wind2", "side", _SHIELD),
    ("shieldmaiden/hw", "attack", "side", _SHIELD),
    ("shieldmaiden/hw", "atk_follow", "side", _SHIELD),
    ("rune_knight/hw", "attack", "side", _RUNE),
    ("rune_knight/hw", "atk_follow", "side", _RUNE),
    ("mystic_warrior/hw", "atk_wind2", "side", _MYSTIC),
    ("mystic_warrior/hw", "attack", "side", _MYSTIC),
    ("mystic_warrior/hw", "atk_follow", "side", _MYSTIC),
    ("samurai/hw", "mv_thrust_k1", "strip", _SAYA),
    ("samurai/hw", "mv_thrust_k2", "strip", _SAYA),
    ("samurai/hw", "mv_thrust_k3", "strip", _SAYA),
)


def allow_key(d: Path) -> str:
    """The allow key of a sheet directory: its path under `approved/`, else its name."""
    parts = d.resolve().parts
    if "approved" in parts:
        i = len(parts) - 1 - parts[::-1].index("approved")
        if i + 1 < len(parts):
            return "/".join(parts[i + 1:])
    return d.name


def apply_allow(key: str, res: dict[str, list[dict]], allow=ALLOW) -> list[tuple[str, str, str, str]]:
    """Turn the listed errors and warnings of one sheet's result into notes (in place); the unused rows of `key`."""
    unused = []
    for row in allow:
        sheet, frame, check, reason = row
        if sheet != key:
            continue
        hit = [f for f in res.get(frame, []) if f["check"] == check and f["severity"] in ("error", "warn")]
        for f in hit:
            f["allowed"], f["was"], f["severity"] = reason, f["severity"], "note"
        if not hit:
            unused.append(row)
    return unused
