"""Pass HW P2, repair batch D: the committed negative fixture of the monk's stub rules (hero_hw_redraw.yaml `accept:`).

  python3 -I assets-src/gen/hero_hw_redraw_pre.py                       # selftest, then check
  python3 -I assets-src/gen/hero_hw_redraw_pre.py write --pre-sheet DIR # maintenance: re-extract the fixture

`verify` proves the redrawn keys are clean now; this proves the monk's eight rules would catch the stubs coming back.
gen/fixtures/hw_pre_d/monk.png holds the eight pre-batch-D monk key cells the rules guard (READY_GAUGE, DEFEND,
VICTORY, EVADE, SLASH_WIND, SLASH_STRIKE, WALK_A, WALK_B: one 80 x 80 cell each, left to right in `keys` order),
extracted byte for byte from the approved monk sheet of commit 5c6b753b (the sheet before batch D; its png and json
sha256 are pinned in monk.json, so the fixture never depends on reading git history). `check` fails unless
  - the fixture's keys are exactly the monk recipe's redrawn keys (a ninth key, or one left out, fails), and
  - every stub rule rect (`clear`, `empty`, each `absent`) of every key, taken alone from the live recipe, rejects
    its pre-batch-D cell (shifted by the key's recorded `shift`: SLASH_STRIKE sat 1 px further right before D).
So a rule edited off its stub, or emptied, fails here, not only in a review.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PIL import Image

from gen import hero_hw as H
from gen import hero_hw_redraw as RD
from gen import hero_hw_redraw_accept as AC

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures" / "hw_pre_d"
CLS = "monk"
SHIFT = {"slash_strike": [1, 0]}     # the key's place in its cell before batch D, relative to now


def _rules(acc: dict) -> list[tuple[str, dict]]:
    """Each stub rule rect of a key's accept block as a one-rule accept of its own."""
    out = [(f"{r}{x}", {r: [x]}) for r in ("clear", "empty") for x in (acc.get(r) or [])]
    if acc.get("absent"):
        out.append((f"absent{acc['absent'].get('rect')}", {"absent": acc["absent"]}))
    return out


def load(fix: Path = FIX) -> tuple[dict, dict[str, np.ndarray]]:
    meta = json.loads((fix / f"{CLS}.json").read_text())
    im = np.asarray(Image.open(fix / f"{CLS}.png").convert("RGBA"))
    w, h = H.CELL
    return meta, {k: im[:h, i * w:(i + 1) * w] for i, k in enumerate(meta["keys"])}


def check(fix: Path = FIX, recipe: dict | None = None) -> list[str]:
    meta, cells = load(fix)
    jobs = (recipe if recipe is not None else RD.recipe()).get(CLS, {})
    acc = {k.lower(): (row or {}).get("accept") or {} for j in jobs.values() for k, row in j["keys"].items()}
    fails = []
    if sorted(acc) != sorted(meta["keys"]):
        fails.append(f"pre-D fixture: keys {sorted(meta['keys'])} != the monk recipe's redrawn keys {sorted(acc)}")
    for k in sorted(set(acc) & set(meta["keys"])):
        rules = _rules(acc[k])
        if not rules:
            fails.append(f"{CLS}/{k}: no stub rule to test against its pre-D cell")
        for name, one in rules:
            got = AC.stub_fails(f"{CLS}/{k}", "pre-D", one, cells[k], meta["dark"], tuple(meta["shift"].get(k, [0, 0])))
            if not got:
                fails.append(f"{CLS}/{k}: rule {name} does not reject the pre-D stub (a rule moved off its stub?)")
            elif any("is not [x0" in g or "leaves the cell" in g or "needs rect" in g for g in got):
                fails.append(f"{CLS}/{k}: rule {name} is malformed: {got}")
    return fails


def write(pre_sheet: Path) -> Path:
    """Re-extract the fixture from the pre-batch-D approved monk sheet dir (battle.png / battle.json)."""
    png, js = pre_sheet / "battle.png", pre_sheet / "battle.json"
    m = json.loads(js.read_text())
    keys = sorted({k.lower() for j in RD.recipe()[CLS].values() for k in j["keys"]},
                  key=lambda k: m["poses"].index(k))
    im = np.asarray(Image.open(png).convert("RGBA"))
    w, h = H.CELL
    cc = m["layout"][0]
    out = np.zeros((h, w * len(keys), 4), np.uint8)
    for i, k in enumerate(keys):
        j = m["poses"].index(k)
        out[:, i * w:(i + 1) * w] = im[(j // cc) * h:(j // cc + 1) * h, (j % cc) * w:(j % cc + 1) * w]
    FIX.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(FIX / f"{CLS}.png", optimize=False)
    meta = {"about": "pre-batch-D monk key cells (commit 5c6b753b) for hero_hw_redraw_pre.py; see its docstring",
            "commit": "5c6b753b", "keys": keys, "shift": {k: v for k, v in SHIFT.items() if k in keys},
            "dark": [int(v) for v in min(m["palette"], key=sum)],
            "sha256": {"battle.png": hashlib.sha256(png.read_bytes()).hexdigest(),
                       "battle.json": hashlib.sha256(js.read_bytes()).hexdigest()}}
    (FIX / f"{CLS}.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    return FIX


def selftest() -> None:
    """The check bites: a rule moved off its stub, a key dropped from the fixture or an extra recipe key all fail."""
    rcp = json.loads(json.dumps(RD.recipe()))
    assert check(recipe=rcp) == [], check(recipe=rcp)
    job, key = next((j, k) for j, v in rcp[CLS].items() for k, r in v["keys"].items() if (r.get("accept") or {}).get("clear"))
    rcp[CLS][job]["keys"][key]["accept"]["clear"] = [[0, 0, 2, 2]]          # an empty corner: rejects nothing
    assert any("does not reject the pre-D stub" in f for f in check(recipe=rcp)), check(recipe=rcp)
    rcp = json.loads(json.dumps(RD.recipe()))
    rcp[CLS][job]["keys"]["KNEEL"] = {"accept": {"clear": [[0, 0, 2, 2]]}}
    assert any("!= the monk recipe's redrawn keys" in f for f in check(recipe=rcp))
    rcp = json.loads(json.dumps(RD.recipe()))
    rcp[CLS][job]["keys"][key]["accept"]["clear"] = [[70, 70, 90, 90]]
    assert any("is malformed" in f for f in check(recipe=rcp)), check(recipe=rcp)
    rcp = json.loads(json.dumps(RD.recipe()))
    rcp[CLS][job]["keys"][key]["accept"] = {"two_fists": True}                # every stub rule of one key dropped
    assert any(f"{CLS}/{key.lower()}: no stub rule to test" in f for f in check(recipe=rcp)), check(recipe=rcp)
    meta, cells = load()
    assert len(meta["keys"]) == 8 and all(c.shape == (H.CELL[1], H.CELL[0], 4) for c in cells.values()), meta["keys"]
    print("hero_hw_redraw_pre selftest: OK")


def main(argv: list[str]) -> int:
    if argv[:1] == ["write"] and "--pre-sheet" in argv:
        print(write(Path(argv[argv.index("--pre-sheet") + 1])))
        return 0
    if argv:
        print(__doc__)
        return 2
    selftest()
    f = check()
    print("\n".join(f) or f"hero_hw_redraw_pre check: OK ({counts()})")
    return 1 if f else 0


def counts() -> str:
    """'8 monk keys, 14 stub rules reject their pre-D cells' (the figures the fast tier pins)."""
    meta, _ = load()
    n = sum(len(_rules(((r or {}).get("accept") or {}))) for j in RD.recipe()[CLS].values() for r in j["keys"].values())
    return f"{len(meta['keys'])} monk keys, {n} stub rules reject their pre-D cells"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
