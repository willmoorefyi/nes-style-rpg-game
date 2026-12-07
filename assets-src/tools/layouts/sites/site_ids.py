"""Pass CS ids (docs/CLASSIC_SITES_PLAN.md D-CS2, D-CS11): site `cs<nn>`, flags `CS<nn>_<NAME>` and
`CHEST_CS<nn>_<NAME>` (one regex, `SITE_FLAG`, the twin of `src/core/GameFlags.ts`), the boss flag `CS<nn>_BOSS`,
the Remix anchors `cs<nn>_anchor_<role>` (named entrances) and the region prefixes of the site map ids."""
from __future__ import annotations

import re

SITE_FLAG = re.compile(r"^(CHEST_)?CS\d\d_[A-Z0-9_]+$")
REGION_PREFIXES = ("a1", "elf", "ert", "fir", "ord", "wat", "wnd")
MAP_ID = re.compile(r"^(a1|elf|ert|fir|ord|wat|wnd)-[a-z0-9-]+$")


def site_id(n: int) -> str:
    return f"cs{n:02d}"


def flag(n: int, name: str) -> str:
    out = f"CS{n:02d}_{name.upper()}"
    assert SITE_FLAG.match(out), out
    return out


def chest_flag(n: int, name: str) -> str:
    return f"CHEST_{flag(n, name)}"


def boss_flag(n: int) -> str:
    return flag(n, "BOSS")


def anchor(n: int, role: str) -> str:
    return f"cs{n:02d}_anchor_{role}"
