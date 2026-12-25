"""Shared parts of the Marsh Cave floors (docs/WORLD_PLAN.md 4.2, stage S5; ELF-D): materials, the encounter tables,
the peat hazards and the floor writer. The floors are `marsh_b1.py`, `marsh_b2.py` and `marsh_b3.py`.

  python3 -I assets-src/tools/layouts/elf/marsh_b1.py   (and _b2, _b3)
  python3 -I assets-src/tools/build_map.py marsh-cave-b1 marsh-cave-b2 marsh-cave-b3

The cave is the brown `cave` remap of the temple stone. Black water (`≈`) fills the bog between the banks; the
boardwalks are plank floor (`_`); peat (`w`, swamp) is walkable but each step costs every living member 1 HP (the
map's `hazards`, rects made from the `w` cells); the fog-dark rooms are the `cave` remap at shade 0.7 (the `+`
material). Chests use `CHEST_ELF_D_*`; the guard's fight sets MARSH_GUARD_DEFEATED and `elf_d_crown` gives the crown.

Classic pass tranche A (CS-L220..CS-L239): every floor is a `ClassicFloor` (layouts/classic/classic_floor.py) of place
type `marsh_bog` on its matched texture set (`clt_marsh_bog_*`: the mossy rock ceiling and face, the mud floor `-`,
the plank boardwalk `_`, the black bog water `≈` with its peat bank and shimmer, the set's rubble decals `%`); peat
`w` and the fog-dark floor `+` are the set's mud floor darkened. The props are the marsh pack's
(`gen/approved/town/marsh_props`, cells `marsh_<piece>_<r>_<c>`, gen/cla_art_cut.py): the stairs cut in the barrow
stone, the collapsed boardwalk (B2's drop to B3, a drawn hole with its cue), the oak coffins, the bier with and without
its crown, the barrow stones, the reeds and the drowned escort; the AR props are placed by the scripts (ex
props_ar_dress/marsh.py). The rock knuckles that stood in the water as face blocks are gone (rule 16).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401

# tranche A: the fog-dark floor (`+`) and the peat (`w`) are the set's own mud floor, darkened (one matched set)
MATS = {"carpet": {"from": "clt_marsh_bog_floor", "shade": 0.72},
        "swamp": {"from": "clt_marsh_bog_floor", "shade": 0.58, "sat": 1.15}}
EXIT = ("overworld", "elf_marsh")
DONE = "MARSH_GUARD_DEFEATED"
CHANCE = 8                               # pass S1 (S1-4a): the original's dungeon chance, 8/256 per step
BACKDROP = "swamp_cave"


# The marsh's floor lights (CS-L237, the fix round): the AR prop flames of the lantern, the glowing
# mushrooms, the brewing cauldron (26 px) and B3's tall braziers (40 px) carry a floor glow whose sparse Bayer ring read on the dark peat as a
# dithered box round the prop (rule 23). Each keeps its art and gets a glow-only light of SOFT_GLOW px at the prop's
# own light centre (the compiled centre of its prop flame), a halo round the lamp head rather than a floor patch.
# The braziers keep a little more (FIRE_GLOW) for their fire; the wall torches keep their prop flames (their glow
# falls on the lit 2-row face, where it reads as light, not as a box).
SOFT_GLOW, FIRE_GLOW = 12, 16
LIGHTS = {"bog_lantern": ("lamp", 15, 22, SOFT_GLOW), "mushrooms_glow": ("green", 24, 16, SOFT_GLOW),
          "cauldron_brew": ("green", 24, 7, SOFT_GLOW), "brazier_tall": ("fire", 22, 20, FIRE_GLOW)}


def dress_ar(f, items) -> None:
    """props_ar.place() each (id, x, y); the floor lights of LIGHTS get their soft glow instead of the prop flame."""
    for pid, x, y in items:
        if pid in LIGHTS:
            style, ox, oy, glow = LIGHTS[pid]
            place(f, pid, x, y, lit=False)
            f.ambient.append({"kind": "flame", "x": x, "y": y, "ox": ox, "oy": oy, "style": style, "glow": glow})
        else:
            place(f, pid, x, y)


def group(*ids_counts) -> list[dict]:
    return [{"id": i, "min": lo, "max": hi} for i, lo, hi in ids_counts]


# the S5 roster (WORLD 3.2): the bog's oozes and stingers above, the dead below
TABLES = {
    "b1": [{"groups": group(("green_slime", 2, 4)), "weight": 3},
           {"groups": group(("gray_ooze", 1, 2)), "weight": 2},
           {"groups": group(("crawler", 1, 2)), "weight": 2},
           {"groups": group(("scorpion", 1, 2), ("zombie", 0, 2)), "weight": 2},
           {"groups": group(("zombie", 3, 5)), "weight": 2}],
    "b2": [{"groups": group(("ghoul", 1, 3)), "weight": 3},
           {"groups": group(("scorpion", 1, 3)), "weight": 2},
           {"groups": group(("shadow", 2, 3)), "weight": 2},
           {"groups": group(("crawler", 1, 1), ("gray_ooze", 1, 1)), "weight": 2},
           {"groups": group(("zombie", 2, 3), ("ghoul", 1, 1)), "weight": 2}],
    "b3": [{"groups": group(("ghast", 1, 3)), "weight": 3},
           {"groups": group(("bloodbones", 1, 2)), "weight": 2},
           {"groups": group(("shadow", 2, 4)), "weight": 2},
           {"groups": group(("ghoul", 2, 3), ("ghast", 0, 1)), "weight": 2},
           {"groups": group(("bloodbones", 1, 1), ("zombie", 2, 3)), "weight": 1}],
}


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_elf_d_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_ELF_D_{cid.upper()}", "dialog": [f"You found {label}!"]}


def talk(before: list[str], after: list[str]) -> list[dict]:
    """An NPC's lines: `after` once the marsh's guard has fallen."""
    return [{"condition": DONE, "text": after}, {"text": before}]


def peat_rects(rows: list[list[str]]) -> list[list[int]]:
    """The `w` cells as inclusive [x0, y0, x1, y1] rects: each row's runs, merged downward while they line up."""
    runs: list[list[int]] = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x] != "w":
                x += 1
                continue
            x0 = x
            while x < len(row) and row[x] == "w":
                x += 1
            for r in runs:
                if r[0] == x0 and r[2] == x - 1 and r[3] == y - 1:
                    r[3] = y
                    break
            else:
                runs.append([x0, y, x - 1, y])
    return sorted(runs, key=lambda r: (r[1], r[0]))


class Floor(ClassicFloor):
    """One Marsh Cave floor: place type marsh_bog and the marsh pack, its encounter table, the peat hazards from its
    grid, the exit."""

    def __init__(self, map_id: str, name: str, w: int, h: int, script: str):
        super().__init__(map_id, name, w, h, script=script, place="marsh_bog", exit_to=EXIT, pack="marsh")
        self.mats = {**self.mats, **MATS}

    def stairs_down(self, x, y, to_map, to_entrance, piece="stair_down"):
        super().stairs_down(x, y, to_map, to_entrance, piece)

    def stairs_up(self, x, y, to_map, to_entrance, piece="stair_up"):
        super().stairs_up(x, y, to_map, to_entrance, piece)

    def coffin(self, x: int, y: int) -> None:
        """A barrow coffin of black bog oak lying east-west over (x, y) and (x + 1, y) (lying: blocks both; it speaks
        with the kind's shared line, site_props.d/classic_a.json)."""
        self.prop("coffin", x, y, 2, 1)

    def write_marsh(self, table: str, header: str, entrances: dict, extra: dict | None = None,
                    roots: list | None = None):
        """`roots`: more entrances the reachability checks start from (B2's halves are joined only through B1). The
        compiler's `no_static_chokepoints` walks from the first entrance only, so a floor with roots leaves it to
        `tests/quest/elf/elf_d_marsh.test.ts`, which checks the chests from every arrival."""
        doc = dict(extra or {})
        rects = peat_rects(self.g.g)
        if rects:
            doc["hazards"] = [{"id": f"elf_d_peat_{table}", "rects": rects, "damage": 1}]
        if not roots:
            doc["no_static_chokepoints"] = True
        return self.write_classic(header, entrances, chance=CHANCE, table=TABLES[table], backdrop=BACKDROP,
                                  roots=roots, extra=doc)
