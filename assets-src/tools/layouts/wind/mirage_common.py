"""The Mirage Tower's shared parts (docs/WORLD_PLAN.md 4.7, stage S27; WND-D1; classic pass tranche D,
docs/CLASSIC_SITES_PLAN.md "Classic pass tranche D", CS-L280..): the design note, the per-floor encounter tables, the
chest helper and the floor class. `mirage_floors.py` draws the three floors.

Classic pass D (CS-L280, CS-L290): every floor is a `ClassicFloor` of place type `mirage`, on its matched texture set
(`clt_mirage_*`: `-` bleached sandstone, `+` the blue-and-teal star tiles of the paths, the bridge and the dais, `%`
fallen masonry, `W` / `F` the ceiling and the turquoise-frieze face) with the Mirage's prop pack
(`gen/approved/town/mrg_props`, cells `mrg_<piece>_<r>_<c>`, gen/cld_art_cut.py). The shaft on 2F is open void (`x`)
over two depth layers made from the set's fifth piece (assets/sprites/depth/mirage_far, _mid; gen/cld_depth_art.py),
its rock lip painted in code by the compiler (tools/depth_bake.py, CS-L291).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.tranche_d import DFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401
from sites.site_floor import art  # noqa: E402

NOTE = ("Concept: a tower that was raised in one night by people who left the ground for good; each floor is a stage of "
        "a machine for going up, and the last stage still waits for the key they took with them.\n"
        "Distinct: a spiral gallery round the shaft's foot, the outer ring climbing to the inner at its north side and "
        "the inner walled off just past where it is entered; a sealed well of fallen masonry at the shaft's foot, reached only from above (its own stair down from "
        "2F, or the fall) and left by its own stair back up; two half-floors either side of the open shaft, joined only "
        "by one bronze bridge, with a cracked span off it that drops the walker into that well; the console's dais of "
        "bronze inlay between two globes, with a reading stand.\n"
        "Topology: 1F (the chime door, then the spiral) -> 2F (one stair; a second stair from the well; the bridge; a "
        "one-way fall down the shaft 2F -> 1F) -> 3F the console, which lifts the party to the sky castle.")
ENCOUNTERS = {
    "1f": [{"groups": [{"id": "stone_golem", "min": 1, "max": 2}], "weight": 3},
           {"groups": [{"id": "guardian", "min": 1, "max": 2}], "weight": 3},
           {"groups": [{"id": "chimera", "min": 1, "max": 2}], "weight": 2},
           {"groups": [{"id": "stone_golem", "min": 1}, {"id": "chimera", "min": 1}], "weight": 1}],
    "2f": [{"groups": [{"id": "black_knight", "min": 1, "max": 3}], "weight": 3},
           {"groups": [{"id": "green_dragon", "min": 1}], "weight": 2},
           {"groups": [{"id": "guardian", "min": 1, "max": 2}, {"id": "black_knight", "min": 0, "max": 1}], "weight": 2},
           {"groups": [{"id": "chimera", "min": 1, "max": 2}], "weight": 2}],
    "3f": [{"groups": [{"id": "blue_dragon", "min": 1}], "weight": 2},
           {"groups": [{"id": "black_knight", "min": 2, "max": 3}], "weight": 3},
           {"groups": [{"id": "green_dragon", "min": 1}, {"id": "black_knight", "min": 0, "max": 1}], "weight": 2},
           {"groups": [{"id": "stone_golem", "min": 1, "max": 2}], "weight": 1}],
}
EXIT = {"map": "overworld", "entrance": "wnd_mirage"}
OPEN = "SKY_FORTRESS_OPEN"
CHANCE = 8                                     # pass S1 (S1-4f): the original's dungeon chance, 8/256


WALL = 1                                       # TerrainType.Wall: a patch that keeps a repainted prop's cells solid


def mrg(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a Mirage pack piece (gen/approved/town/mrg_props: `mrg_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="mrg")


class Floor(DFloor):
    """One Mirage Tower floor (a ClassicFloor of place type `mirage`, the `mrg` prop pack)."""

    def __init__(self, map_id: str, name: str, w: int, h: int, floor: str):
        super().__init__(map_id, name, w, h, script="wind/mirage_floors.py", place="mirage",
                         exit_to=(EXIT["map"], EXIT["entrance"]), pack="mrg")
        self.floor = floor

    def write_mirage(self, header: str, entrances: dict, extra: dict | None = None, roots: list | None = None):
        return self.write_classic(header + "\n" + NOTE, entrances, chance=CHANCE, table=ENCOUNTERS[self.floor],
                                  backdrop="tower_of_babel", roots=roots,
                                  extra={"canSave": True, "no_static_chokepoints": True, **(extra or {})})


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_WND_D1_{cid.upper()}", "dialog": [f"You found {label}!"]}
