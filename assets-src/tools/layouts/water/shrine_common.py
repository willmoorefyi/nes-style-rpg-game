"""Shared parts of the Sea Shrine floors (docs/WORLD_PLAN.md 4.6, stage S24; WAT-D; classic pass tranche D,
docs/CLASSIC_SITES_PLAN.md "Classic pass tranche D", CS-L280..): the encounter tables, the chest and dialog helpers and
the floor writer. The floors are `shrine_b1.py` ... `shrine_b5.py`.

  python3 -I assets-src/tools/layouts/water/shrine_b3.py   (and _b1, _b2, _b4, _b5)
  python3 -I assets-src/tools/build_map.py sea-shrine-b1 sea-shrine-b2 sea-shrine-b3 sea-shrine-b4 sea-shrine-b5

Classic pass D (CS-L280, CS-L284): every floor is a `ClassicFloor` of place type `sea_shrine`, on its matched texture set
(`clt_sea_shrine_*`: `-` the barnacled flagstone, `+` the shell mosaic of the holy rooms, `%` broken coral, `≈` the
sea water, `W` / `F` the ceiling and the shell-frieze face), with the sea shrine's prop pack (`gen/approved/town/
ssh_props`, cells `ssh_<piece>_<r>_<c>`, gen/cld_art_cut.py), so it keeps the sites' construction rules (a wall top
over a 2-row face everywhere, faces phased and edges made in code, every prop posed, every interactive prop answering,
the water shimmering). Chests use `CHEST_WAT_D_*`. The submarine from Onrac's dry dock berths in B3, the nave; the
Drowned Sovereign waits on B5's throne, met single file on the causeway to his throne room (CS-L285), and his fall
(`wat_drowned_falls`) lights the water crystal in its socket behind the throne (a patch pair) and gives the slab.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.tranche_d import DFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401
from sites.site_floor import art  # noqa: E402

EXIT = ("overworld", "wat_onrac")
DONE = "WATER_CRYSTAL_LIT"
CHANCE = 8                                   # pass S1 (S1-4e): the original's dungeon chance, 8/256; B1 has none (D-S2)
SHRINE_BG = "water_temple"
THRONE_BG = "throne_kraken"
WALL = 1                                     # TerrainType.Wall: a patch that keeps a repainted prop's cells solid
NOTE = ("Concept: a temple of the sea folk in a drowned cave under Onrac's bay, sunk with the kingdom whose king "
        "flooded it to save it, where the last mermaids keep the dry grotto at the top.\n"
        "Distinct: the submarine berths in a flooded pool in the middle floor, so the shrine splits up and down from "
        "the nave; a cloister whose garth is a sunken sea garden; a grotto of mermaids with no monsters in it; a "
        "sunken library whose stacks stand in the tide; the throne reached by a causeway over a drowned court, with "
        "the crystal's socket behind it.\n"
        "Topology: B3 nave (the submarine) -> up B2 cloister -> B1 grotto (a dead end); B3 -> down B4 flooded halls "
        "(two routes, two stairs) -> B5 boss.")


def group(*ids_counts) -> list[dict]:
    return [{"id": i, "min": lo, "max": hi} for i, lo, hi in ids_counts]


# the S24 roster (WORLD 3.2): the sea folk's foes in the upper floors, the drowned court and the tide below
TABLES = {
    "b2": [{"groups": group(("sahagin_prince", 2, 3)), "weight": 3},
           {"groups": group(("sea_scorpion", 1, 3)), "weight": 2},
           {"groups": group(("ghost", 1, 2)), "weight": 2},
           {"groups": group(("sea_snake", 1, 2), ("sahagin_prince", 0, 1)), "weight": 2}],
    "b3": [{"groups": group(("sahagin_prince", 2, 4)), "weight": 3},
           {"groups": group(("sea_snake", 1, 2)), "weight": 2},
           {"groups": group(("deepeyes", 1, 2)), "weight": 2},
           {"groups": group(("ghost", 1, 3)), "weight": 2},
           {"groups": group(("sea_scorpion", 1, 2), ("sahagin_prince", 0, 2)), "weight": 2}],
    "b4": [{"groups": group(("sea_troll", 1, 3)), "weight": 3},
           {"groups": group(("water_naga", 1, 2)), "weight": 2},
           {"groups": group(("ghost", 2, 3)), "weight": 2},
           {"groups": group(("water_elemental", 1, 1), ("sea_scorpion", 0, 2)), "weight": 2},
           {"groups": group(("deepeyes", 1, 1), ("sea_troll", 1, 2)), "weight": 1}],
    "b5": [{"groups": group(("water_elemental", 1, 2)), "weight": 3},
           {"groups": group(("sea_troll", 2, 3)), "weight": 2},
           {"groups": group(("water_naga", 1, 1), ("ghost", 1, 2)), "weight": 2},
           {"groups": group(("deepeyes", 1, 2)), "weight": 1}],
}


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_wat_d_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_WAT_D_{cid.upper()}", "dialog": [f"You found {label}!"]}


def talk(before: list[str], after: list[str]) -> list[dict]:
    """An NPC's lines: `after` once the water crystal is lit."""
    return [{"condition": DONE, "text": after}, {"text": before}]


def ssh(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a sea-shrine pack piece (gen/approved/town/ssh_props: `ssh_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="ssh")


class Floor(DFloor):
    """One Sea Shrine floor (a ClassicFloor of place type `sea_shrine`, the `ssh` prop pack): its encounter table
    (none: the grotto), the exit to Onrac, the shrine's props and its stairs."""

    def __init__(self, map_id: str, name: str, w: int, h: int):
        super().__init__(map_id, name, w, h, script=f"water/shrine_{map_id.split('-')[-1]}.py", place="sea_shrine",
                         exit_to=EXIT, pack="ssh")

    def write_shrine(self, table: str | None, header: str, entrances: dict, extra: dict | None = None, throne: bool = False,
              roots: list | None = None):
        return self.write_classic(header, entrances, chance=CHANCE if table else 0,
                                  table=TABLES[table] if table else None, roots=roots,
                                  backdrop=THRONE_BG if throne else SHRINE_BG,
                                  extra={"no_static_chokepoints": True, **(extra or {})})
