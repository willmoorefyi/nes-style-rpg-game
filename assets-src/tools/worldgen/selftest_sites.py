"""Pass CS's world checks' selftests (docs/CLASSIC_SITES_PLAN.md 7.2 item 2, `gates_sites.py`).

  python3 -I assets-src/tools/worldgen/selftest_sites.py      # one OK line per case; exit 1 on a failure

- green: `same_partition` agrees on a corridor with and without a cell off its line; the composed world's `sites`
  and `sites_basins` lines pass;
- RED: an icon cell across a one-cell corridor splits it (`same_partition`);
- RED: a site icon placed across the tomb pocket's road (the world's own doc, mutated) fails `sites`;
- RED: a site patch across Pravoka's channel cuts the ship's water and fails `sites_basins`;
- RED: a door whose spot is gone fails `sites`.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "layouts"))
from worldgen import gates_sites as GS  # noqa: E402

FAILS: list[str] = []


def case(name: str, ok: bool, detail: str = "") -> None:
    print(f"{name}: {'OK' if ok else 'FAIL'}{f' ({detail})' if detail else ''}")
    if not ok:
        FAILS.append(name)


def main() -> int:
    a = np.zeros((5, 9), bool)
    a[2, :] = True
    a[1, 4] = True
    b = a.copy()
    b[1, 4] = False
    case("green: an icon off the corridor's line", GS.same_partition(a, b, {(4, 1)}) == [])
    c = a.copy()
    c[2, 4] = False
    case("RED: an icon across a one-cell corridor", GS.same_partition(a, c, {(4, 2)}) != [])
    import world as WD
    g, meta, _b, doc, ch = WD.build()
    data = GS.load()
    case("green: the world's sites line", ch["sites"]["ok"], ch["sites"].get("note", ""))
    case("green: the world's sites_basins line", ch["sites_basins"]["ok"], ch["sites_basins"].get("note", ""))
    d2 = copy.deepcopy(doc)
    tx, ty = doc["entrances"]["a1_crypt"]
    d2["objects"].append({"type": "deco", "name": "cs99_block", "parts": [["boulder"]], "x": tx - 3, "y": ty + 1})
    r = GS.sites(g, meta, d2, data)
    case("RED: an icon across the tomb's road", not r["ok"], "; ".join(r["why"])[:120])
    d3 = copy.deepcopy(doc)
    p = next(p for p in d3["patches"] if p["id"] == "a1_cs03_causeway")
    px, py = doc["entrances"]["a1_pravoka"]
    p["cells"] = [[x, py + 4] for x in range(px, px + 12) if g[py + 4, x] == "o"]
    r = GS.sites_basins(g, meta, d3, data)
    case("RED: a patch across the harbour's water", not r["ok"], "; ".join(r["why"])[:120])
    d4 = copy.deepcopy(doc)
    del d4["spots"]["a1_s_hollow"]
    r = GS.sites(g, meta, d4, data)
    case("RED: a door without its spot", not r["ok"] and any("a1_s_hollow" in w for w in r["why"]))
    print(f"selftest_sites: {'OK' if not FAILS else 'FAIL ' + ', '.join(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
