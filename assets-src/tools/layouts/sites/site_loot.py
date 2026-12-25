"""Pass CS (docs/CLASSIC_SITES_PLAN.md 5, D-CS4): the Classic treasure draw, fixed at build time. The original's items and gold
only. A chest's seed is `sha256("CS|<site id>|<chest id>")` (independent of PYTHONHASHSEED and script order); 55 % of
chests give gold, 30 % a consumable, 15 % gear (tier cap or cap - 1, equal odds); a site's last chest is gear and the
boss chest is gear of tier `min(cap + 1, 7)`.

A gear item's tier is its shop tier: the `TOWN_BAND` of the first town whose shop sells it (0 Cornelia, 1 Pravoka,
2 Elfheim and the dwarves, 3 Melmond, 4 Crescent, 5 Onrac, 6 Gaia, 7 Lufenia; kitSources.test.ts). The pools bar key
items, the items a gate or NPC reads (`requiredItem`), the items a stage or a cutscene grants, and every item no shop
sells (the uniques), so a gear pool is shop gear. A tier with fewer than 3 items widens to the tier below.
`tests/data/siteTreasure.test.ts` re-derives every chest with the same rule.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "assets" / "data"
TOWN_BAND = {"cornelia": 0, "pravoka": 1, "elfheim": 2, "dwarf": 2, "melmond": 3, "crescent": 4, "onrac": 5,
             "gaia": 6, "lufenia": 7}
GEAR = ("weapon", "armor")
MIN_TIER = 3


def _load(name: str):
    return yaml.safe_load((DATA / name).read_text())


@lru_cache(maxsize=1)
def bands() -> dict:
    return _load("sites.yaml")["bands"]


@lru_cache(maxsize=1)
def items() -> dict:
    d = _load("items.yaml")
    return {i["id"]: i for i in (d if isinstance(d, list) else d["items"])}


@lru_cache(maxsize=1)
def _shop_tier() -> dict[str, int]:
    d = _load("shops.yaml")
    out: dict[str, int] = {}
    for s in sorted((d if isinstance(d, list) else d["shops"]), key=lambda s: TOWN_BAND.get(s["id"].rsplit("_", 1)[0], 99)):
        town = s["id"].rsplit("_", 1)[0]
        if s.get("closed") or town not in TOWN_BAND:
            continue
        for i in s.get("inventory") or ():
            out.setdefault(i, TOWN_BAND[town])
    return out


@lru_cache(maxsize=1)
def barred() -> frozenset[str]:
    """Key items, items read as conditions on the compiled maps, items granted by a stage or a cutscene."""
    out = {i for i, r in items().items() if r.get("type") == "key"}
    for s in _load("quest.yaml")["stages"]:
        out |= set(s.get("grants", {}).get("items") or ()) | set(s.get("requires", {}).get("items") or ())
    for c in _load("cutscenes.yaml"):
        out |= {st["item"] for st in c.get("steps") or () if st.get("type") == "give_item" and st.get("item")}
    for p in (ROOT / "assets" / "maps" / "ai").glob("*.yaml"):
        if p.stem == "index":
            continue
        m = yaml.safe_load(p.read_text()) or {}
        out |= {g["requiredItem"] for g in m.get("keyItemGates") or () if g.get("requiredItem")}
        out |= {n["requiredItem"] for n in m.get("npcs") or () if n.get("requiredItem")}
    return frozenset(out)


def gear_tier(item: str) -> int | None:
    return _shop_tier().get(item) if items().get(item, {}).get("type") in GEAR and item not in barred() else None


def tier_pool(t: int) -> list[str]:
    """The unbarred shop gear of tier t, widened to the tier below while it holds fewer than 3 items."""
    out, k = [], t
    while k >= 0:
        out += sorted(i for i in items() if gear_tier(i) == k)
        if len(out) >= MIN_TIER:
            break
        k -= 1
    return out


def consumable_pool(cap: int) -> list[str]:
    return sorted(i for i, r in items().items() if r.get("type") == "consumable" and i in _shop_tier()
                  and i not in barred() and (r.get("price") or 0) <= cap)


def _rolls(site: str, chest: str) -> list[int]:
    h = hashlib.sha256(f"CS|{site}|{chest}".encode()).hexdigest()
    return [int(h[i:i + 8], 16) for i in range(0, 32, 8)]


def draw(site: str, chest: str, band: str, *, last: bool = False, boss: bool = False) -> dict:
    """The chest's `chestItem` or `chestGold` (one key)."""
    b = bands()[band]
    r = _rolls(site, chest)
    kind = "gear" if (last or boss) else ("gold" if r[0] % 100 < 55 else "consumable" if r[0] % 100 < 85 else "gear")
    if kind == "gold":
        lo, hi = b["gold"]
        return {"chestGold": int(round((lo + r[3] % (hi - lo + 1)) / 5) * 5)}
    if kind == "consumable":
        pool = consumable_pool(b["consumableCap"])
        return {"chestItem": pool[r[2] % len(pool)]}
    tier = min(b["gearCap"] + 1, 7) if boss else b["gearCap"] - (r[1] % 2)
    pool = tier_pool(max(tier, 0))
    return {"chestItem": pool[r[2] % len(pool)]}


def item_name(item: str) -> str:
    return items()[item]["name"]


def phrase(item: str) -> str:
    """"a Potion", "an Iron Helm", "Chain Mail" (the field's own rule, pickupText.itemPhrase)."""
    n = item_name(item)
    if n.endswith(("Armor", "Mail")):
        return n
    return f"{'an' if n[0].upper() in 'AEIOU' else 'a'} {n}"


def chest_npc(n: int, cid: str, band: str, x: int, y: int, *, last: bool = False, boss: bool = False) -> dict:
    """A site chest NPC at (x, y): its draw and its `CHEST_CS<nn>_<CID>` flag."""
    site = f"cs{n:02d}"
    loot = draw(site, cid, band, last=last, boss=boss)
    rec = {"id": f"{site}_chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestFlag": f"CHEST_CS{n:02d}_{cid.upper()}", **loot}
    rec["dialog"] = [f"You found {loot['chestGold']} G!"] if "chestGold" in loot else [f"You found {phrase(loot['chestItem'])}!"]
    return rec


def table_lines(chests: list[dict]) -> str:
    """The chest table a layout script prints."""
    return "\n".join(f"  {c['chestFlag']:<28} {c.get('chestItem') or str(c.get('chestGold')) + ' G'}" for c in chests)
