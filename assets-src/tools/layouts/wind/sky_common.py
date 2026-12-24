"""Shared parts of the sky castle's floors (docs/WORLD_PLAN.md 4.7, stage S28; WND-D2): the materials (pale marble
walks, light-bridges as the glowing `+`, amber conveyor belts as `%`, the open sky as the wall top), the encounter
tables (the engine halls' own zone `wnd_d2_engine` holds the rare Warmech, 1 in 64), the design note every floor
carries, the chest helper and the conveyor helper (a belt of same-map transitions: every belt cell carries the
walker to the belt's far end, so a belt is walked one way only).

sky_lower.py writes 1F and 2F, sky_upper.py 3F to 5F; both import this module.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401

EXIT = ("overworld", "wnd_mirage")
WON = "WIND_CRYSTAL_LIT"
NOTE = ("Concept: a castle the sky folk built to hold the wind still while they charted the stars; when they left, its "
        "steward, a hollow seraph of brass, kept the engines turning and the wind of the world locked in its spire.\n"
        "Distinct: a dock ring of empty sky berths round a hub, joined to it by four spokes over open air; amber "
        "conveyor belts that carry the walker one way between floating islands of a light-bridge maze; an archive of "
        "star charts whose sealed vault keeps a lump of adamant; engine halls whose watchman, a war machine, walks "
        "the stokers' aisles; a spire whose wind has stopped, the seraph waiting straight up the nave from the "
        "stair.\n"
        "Topology: 1F -> 2F (twin stairs: the hub's to the arrival island, the east berth's to the east island; "
        "the islands joined by bridges and one-way belts) -> 3F -> 4F -> 5F boss; a beam on 1F's south berth "
        "drops back to the Mirage Tower's top.")
LOWER = [{"groups": [{"id": "air_elemental", "min": 1, "max": 2}], "weight": 3},
         {"groups": [{"id": "earth_medusa", "min": 2, "max": 4}], "weight": 3},
         {"groups": [{"id": "black_flan", "min": 1, "max": 3}], "weight": 2},
         {"groups": [{"id": "soldier", "min": 1}, {"id": "earth_medusa", "min": 0, "max": 2}], "weight": 2},
         {"groups": [{"id": "spirit_naga", "min": 1, "max": 2}], "weight": 1}]
UPPER = [{"groups": [{"id": "death_knight", "min": 1, "max": 3}], "weight": 3},
         {"groups": [{"id": "vampire_lord", "min": 1, "max": 2}], "weight": 3},
         {"groups": [{"id": "dark_fighter", "min": 1, "max": 2}], "weight": 2},
         {"groups": [{"id": "spirit_naga", "min": 1}, {"id": "death_knight", "min": 0, "max": 2}], "weight": 2},
         {"groups": [{"id": "soldier", "min": 1, "max": 2}], "weight": 1}]
# 4F's zone: 63 parts of engine-hall formations and 1 of the Warmech with the whirlwind its fans draw in (WORLD 3.2)
ENGINE = [{"groups": [{"id": "soldier", "min": 1, "max": 2}], "weight": 20},
          {"groups": [{"id": "black_flan", "min": 2, "max": 3}], "weight": 12},
          {"groups": [{"id": "death_knight", "min": 1, "max": 2}], "weight": 12},
          {"groups": [{"id": "air_elemental", "min": 1, "max": 2}], "weight": 10},
          {"groups": [{"id": "dark_fighter", "min": 1}, {"id": "soldier", "min": 0, "max": 1}], "weight": 9},
          {"groups": [{"id": "warmech", "min": 1}, {"id": "air_elemental", "min": 1}], "weight": 1}]
ENGINE_ZONE = "wnd_d2_engine"
CHANCE = 8                                     # pass S1 (S1-4f): the original's dungeon chance, 8/256
SPIRE_CHANCE = 24                              # The original's Sky Castle 5F, 24/256 (D-S2)


SKY = "~"                                      # classic pass E (CS-L300): the open sky, sky_tech's fifth piece
PLACE = "sky_tech"
PACK = "clsky"
BACKDROP = "sky_palace"


class Floor(ClassicFloor):
    """One floor of the Sky Castle on the Classic sites' construction path (classic pass E, CS-L300): place type
    `sky_tech` (its matched set `clt_sky_tech_*`: pale marble walks `-`, light-bridges `+`, the open sky `~`, riveted
    steel masonry `W` over its plate face `F`), the castle's prop pack `clsky` (gen/approved/town/clsky_props). A floor
    open to the air starts as sky and carves its masonry (`mass`) where a stair, a building or a wall stands; an
    indoor floor starts as masonry. Every warp of a floor is a pad (rule 43), every stair the pack's."""

    def __init__(self, map_id: str, name: str, w: int, h: int, script: str, *, open_air: bool = False):
        super().__init__(map_id, name, w, h, script=script, place=PLACE, exit_to=EXIT, pack=PACK)
        if open_air:
            self.g.rect(0, 0, w - 1, h - 1, SKY)

    def mass(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """A block of the castle's masonry standing in the sky (a stair tower, a building, a pier)."""
        self.g.rect(x0, y0, x1, y1, "W")

    def sky(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.g.rect(x0, y0, x1, y1, SKY)

    def write_sky(self, header: str, entrances: dict, *, table: list, chance: int = CHANCE, extra: dict | None = None,
                  backdrop: str = BACKDROP, roots: list | None = None):
        extra = {**(extra or {}), **self.open_sky()}
        return self.write_classic(header + "\n" + NOTE, entrances, chance=chance, table=table, backdrop=backdrop,
                                  roots=roots, extra=extra)


    def open_sky(self) -> dict:
        """CS-L352 (classic playtest 2026-12-12): the open sky is a parallax cloudscape. Every sky cell `~` becomes a
        depth void `x` (impassable, as the sky was; never canoe water) over the depth layers SKY_LAYERS (the far
        blue with its distant clouds, then two cloud banks nearer, each moving with a larger share of the map's
        motion: tools/depth_bake.py, src/rendering/DepthLayers.ts). Returns the floor's `depth` entry, or {}."""
        cells = [(x, y) for y in range(self.g.h) for x in range(self.g.w) if self.g[x, y] == SKY]
        if not cells:
            return {}
        for x, y in cells:
            self.g.set(x, y, "x")
        return {"depth": {"rects": [[0, 0, self.g.w - 1, self.g.h - 1]], "layers": [dict(L) for L in SKY_LAYERS]}}


# CS-L352: the Sky Castle's cloudscape, far to near (gen/sky_depth_art.py composes them)
SKY_LAYERS = ({"image": "skycastle_far", "factor": 0.2}, {"image": "skycastle_mid", "factor": 0.45},
              {"image": "skycastle_near", "factor": 0.7})


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_WND_D2_{cid.upper()}", "dialog": [f"You found {label}!"]}
