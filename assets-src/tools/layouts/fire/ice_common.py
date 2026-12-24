"""Shared parts of the Ice Cavern floors (docs/WORLD_PLAN.md 4.4, stage S16; FIR-D2; rebuilt by playtest fix 4,
docs/CLASSIC_SITES_PLAN.md "Playtest fix 4 (ice-cavern)", CS-L190+): the encounter tables, the chests, the props and
the floor writer. The floors are `ice_b1.py`, `ice_b2.py` and `ice_b3.py`.

  python3 -I assets-src/tools/layouts/fire/ice_b1.py   (and _b2, _b3)
  python3 -I assets-src/tools/build_map.py ice-cavern-b1 ice-cavern-b2 ice-cavern-b3

Playtest fix 4 (CS-L190, CS-L196): the floors are built by `ClassicFloor` (layouts/classic/classic_floor.py), the
Classic sites' `SiteFloor` (place type `ice_cave`, its matched
texture set `icet_ice_cave_*`, site_places_ice.py), so they obey the sites' construction rules: every wall a wall top
over a 2-row face (site_walls), faces phased to their band and every edge made in code (site_paint), every prop posed
(site_props.json) and every interactive prop answering. The ground chars: `-` the rimed rock floor, `+` sheet ice, `_`
packed snow, `≈` meltwater. Thin ice (B2's pits) is sheet ice under a thin-ice prop (`ice_thin_ice*`, walkable), each
cell a one-way drop through the ice into a sealed pocket of B3 (CS-L191) whose stair climbs back to B2's arrival.
Props are the ice-cavern pack's (`gen/approved/town/ice_props`, cells `ice_<piece>_<r>_<c>`, gen/ice_art_cut.py) and
the AR sheet's ice props. Chests use `CHEST_FIR_D2_*`; the shelf on B2 opens on FIR_D2_SHELF (a patch, cutscene
`fir_d2_shelf`); the eye's fight sets EVIL_EYE_DEFEATED and `fir_evil_eye_falls` gives the levistone.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401
from sites.site_floor import art  # noqa: E402

EXIT = ("overworld", "fir_ice")
DONE = "EVIL_EYE_DEFEATED"
SHELF = "FIR_D2_SHELF"
BACKDROP = "ice_cave"
WALL = 1                                 # TerrainType.Wall: a patch that keeps a repainted prop's cells solid


def group(*ids_counts) -> list[dict]:
    return [{"id": i, "min": lo, "max": hi} for i, lo, hi in ids_counts]


# The original's chance per floor (orig-travel.yaml chances.maps; table 4.3 of docs/STEPS_ORIG_PLAN.md): 8/256 per step
CHANCE = {"b1": 8, "b2": 8, "b3": 8}
# the S16 roster (WORLD 3.2): wolves and the frost giant near the mouth, the dead and the casters deeper in
TABLES = {
    "b1": [{"groups": group(("winter_wolf", 2, 4)), "weight": 3},
           {"groups": group(("ice_gigas", 1, 1)), "weight": 2},
           {"groups": group(("specter", 2, 3)), "weight": 2},
           {"groups": group(("winter_wolf", 1, 2), ("remorazz", 1, 1)), "weight": 2}],
    "b2": [{"groups": group(("remorazz", 1, 2)), "weight": 3},
           {"groups": group(("specter", 2, 4)), "weight": 2},
           {"groups": group(("ice_gigas", 1, 1), ("winter_wolf", 1, 2)), "weight": 2},
           {"groups": group(("dark_wizard", 1, 2), ("winter_wolf", 0, 2)), "weight": 2},
           {"groups": group(("white_dragon", 1, 1)), "weight": 1}],
    "b3": [{"groups": group(("mindflayer", 1, 2)), "weight": 3},
           {"groups": group(("white_dragon", 1, 1), ("specter", 0, 2)), "weight": 2},
           {"groups": group(("dark_wizard", 2, 3)), "weight": 2},
           {"groups": group(("ice_gigas", 1, 1), ("specter", 1, 2)), "weight": 2},
           {"groups": group(("mindflayer", 1, 1), ("remorazz", 1, 1)), "weight": 1}],
}


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_fir_d2_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_FIR_D2_{cid.upper()}", "dialog": [f"You found {label}!"]}


def talk(*steps: tuple[str | None, list[str]]) -> list[dict]:
    """Conditional lines, first match wins: (flag, lines) pairs, the last one with flag None (the default)."""
    return [{"condition": f, "text": t} if f else {"text": t} for f, t in steps]


def ice(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of an ice-cavern pack piece (gen/approved/town/ice_props: `ice_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="ice")


class Floor(ClassicFloor):
    """One Ice Cavern floor (a ClassicFloor of place type `ice_cave`, the `ice` prop pack): its encounter table, the
    exit to the Rime Hollow, the cave's props and its stairs cut in the ice. `roots` are the more entrances the
    reachability checks start from (B2's stair hall behind the shelf, B3's pockets); the routes are proved by
    `tests/quest/fire/fir_d2_ice.test.ts`."""

    def __init__(self, map_id: str, name: str, w: int, h: int, script: str):
        super().__init__(map_id, name, w, h, script=script, place="ice_cave", exit_to=EXIT, pack="ice")

    def column(self, x: int, y: int, watcher: bool = False) -> None:
        """A column of cave ice (or one with a watcher frozen inside), standing on (x, y + 1)."""
        self.prop("watcher_column" if watcher else "ice_column", x, y, 1, 2)

    def thin_ice(self, cells, to) -> None:
        """B2's thin ice (CS-L192): a drawn hole of crazed ice on every cell, each a one-way drop `to(x, y)`, and (T0,
        CS-L206, rule 21) a look on each that says it will give way."""
        self.holes(cells, to, small=("thin_ice_b", "thin_ice"), wide="thin_ice_wide",
                   cue=["The ice here is crazed and paper-thin. There is only darkness beneath it."])

    def stairs_down(self, x, y, to_map, to_entrance, piece="ice_stair_down"):
        super().stairs_down(x, y, to_map, to_entrance, piece)

    def stairs_up(self, x, y, to_map, to_entrance, piece="ice_stair_up"):
        super().stairs_up(x, y, to_map, to_entrance, piece)

    def write_ice(self, table: str, header: str, entrances: dict, extra: dict | None = None, roots: list | None = None):
        return self.write_classic(header, entrances, chance=CHANCE[table], table=TABLES[table], roots=roots,
                                  backdrop=BACKDROP, extra=extra)
