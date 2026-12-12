"""The site registries, loaded together (classic pass T0, CS-L203): so the tranches of a pass never edit one shared file.

- **Place types' policy** (`site_places.json` + every `site_places.d/<pack>.json`): `types` (each place type's floors,
  walls, props and `edges`), merged in file order (the base file first, then the fragments sorted by name); a type in
  two files stops the build.
- **Prop kinds** (`site_props.json` + every `site_props.d/<pack>.json`): `kinds` (each interactive kind's parts and
  default line) and `poses` (each part's lying / floor / standing), merged the same way; a kind or a pose given twice
  with different values stops the build.
- **Place materials** (every `site_places_<pack>.py`): its `PLACES_*` dicts (place type -> material remaps, the site
  kits) and `HOUSE_PLACES_*` dicts (the house kits), merged in file order; the same type twice must be the same table.

The TS twin is `tests/helpers/siteRegistry.ts` (the same files, the same order, the same refusals).
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _fragments(base: str) -> list[Path]:
    return [HERE / f"{base}.json"] + sorted((HERE / f"{base}.d").glob("*.json"))


def _merge(base: str, keys: tuple[str, ...]) -> dict:
    out: dict = {k: {} for k in keys}
    for f in _fragments(base):
        doc = json.loads(f.read_text())
        for k in keys:
            for name, rec in (doc.get(k) or {}).items():
                if name in out[k] and out[k][name] != rec:
                    raise SystemExit(f"site_registry: {base} {k} {name!r} given twice ({f.name} and an earlier file)")
                out[k][name] = rec
        if f.name == f"{base}.json":
            out.update({k: v for k, v in doc.items() if k not in keys})
    return out


def places() -> dict:
    """site_places.json merged with its fragments: {note, common, types}."""
    return _merge("site_places", ("types",))


def props() -> dict:
    """site_props.json merged with its fragments: {note, kinds, poses}."""
    return _merge("site_props", ("kinds", "poses"))


def materials() -> tuple[dict[str, dict], dict[str, dict]]:
    """Every `site_places_<pack>.py`'s place materials: (site-kit types, house-kit types)."""
    site: dict[str, dict] = {}
    house: dict[str, dict] = {}
    for f in sorted(HERE.glob("site_places_*.py")):
        mod = importlib.import_module(f"sites.{f.stem}")
        for attr in sorted(vars(mod)):
            dst = house if attr.startswith("HOUSE_PLACES_") else site if attr.startswith("PLACES_") else None
            if dst is None:
                continue
            for t, m in getattr(mod, attr).items():
                if t in dst and dst[t] is not m and dst[t] != m:
                    raise SystemExit(f"site_registry: place type {t!r} given twice ({f.name})")
                dst[t] = m
    return site, house
