"""A region's spec bundle and the records `spec.py` lacks (docs/NATURAL_WORLD_PLAN.md 3.2, 3.3; NW-2).

Each `layouts/world_specs/<region>.py` builds one `RegionSpec`; the composer v2 (`layouts/world.py`) merges the
seven in `world_api.REGIONS` order (`merge`) and hands the result to `compose.compose`. Points follow `spec.py`'s
rule: **Cornelia-relative** new-world offsets (east +x, south +y), turned into world coordinates by `spec.poly` in the
generator. Only the act-1 template (`Template`) holds world rasters, and `sites` hold world cells.

A corridor or road end may also be an entrance name (a string): the composer resolves it to the site's cell.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .spec import (Cell, ClimateHint, Continent, Corridor, IsleField, Pass, Point, Range, Ridge, Road, Shrink, WallLine)


@dataclass(frozen=True)
class Cone:
    """A volcanic peak (relief): a round Gaussian of `height`, `width` cells (Gurgu)."""
    at: Point
    height: float
    width: float


@dataclass(frozen=True)
class SeaLine:
    """Forced open water along a polyline (shape): a soft carve of `radius` + 6 round a hard core. `fjord`: the line
    also wins over the wall lines, except the core of `keep_wall` (Pravoka's outer fjord against W_east)."""
    points: tuple[Point, ...]
    radius: float
    fjord: bool = False
    keep_wall: str = ""


@dataclass(frozen=True)
class SeaDisc:
    centre: Point
    radius: float


@dataclass(frozen=True)
class InlandSea:
    """A basin's open water (the Aldi): forced sea inside the polygon, outside the act-1 template's land."""
    name: str
    polygon: tuple[Point, ...]


@dataclass(frozen=True)
class DryDisc:
    """Pass S1: no generated river or pit lake inside the disc (hydro's `banned`), e.g. a basin whose outflow would
    open a canoe way round a gorge (Crescent's basin); `fill`: its ponds and inlets near land become land too."""
    centre: Point
    radius: float
    fill: bool = False


@dataclass(frozen=True)
class Lake:
    centre: Point
    radius: float
    name: str = ""


@dataclass(frozen=True)
class Barrier:
    """A named barrier ridge (world_api.BARRIERS): forced high ground within `base` + `rn` x ridged noise of the
    line. `warped`: the line takes the shared line wobble (the spine does not)."""
    name: str
    points: tuple[Point, ...]
    base: float = 1.7
    rn: float = 1.0
    warped: bool = True


@dataclass(frozen=True)
class Dock:
    """A dock (world_api.DOCKS_ALLOWED id) at a Cornelia-relative cell, its basin, the entrance it serves; `cove`:
    open the water from the dock away from that entrance (8 cells at most) until the basin's forced sea. NW2:
    `toward`, a Cornelia-relative point the dock faces instead of its entrance (the fir_ice dock faces R-ice's
    mouth, not the cave beyond the gorge)."""
    id: str
    at: Point
    basin: str
    town: str
    cove: bool = True
    toward: Point | None = None


@dataclass(frozen=True)
class SpotDef:
    """A spot (5.2) placed relative to a base: an entrance name, a dock id, or "" (then `offset` is an absolute
    world cell). The composer resolves it to the nearest cell of its kind (`spots.resolve`)."""
    name: str
    base: str
    offset: Cell
    kind: str


@dataclass(frozen=True)
class Gorge:
    """NW2 (docs/NW2_EDITS_PLAN.md 4, 8): a canoe gate. `site` (an entrance) is reached from stage `stage`'s starts
    (prewalk's) only by canoe, through the gorge on route cells `i0..i1` of `route` (its banks forced Mountain by the
    gorge stamp); `dock`: a dock whose withholding cuts the site off by foot+canoe too (`canoe_gates` (iii)). The
    checks `canoe_gates` and `gorges` run over these records only."""
    route: str
    i0: int
    i1: int
    site: str
    stage: str
    dock: str = ""


@dataclass(frozen=True)
class Hike:
    """NW2 (7): an airship-only site with no landing within the floor K (foot+canoe) and the spot `landing` within the
    cap U in the site's mode (`world-anchors.yaml` `hike:`); `fill`: what the hike pass paints the near grass with
    (`climate`: taiga / sand / swamp / forest by the local climate). The check `hikes` runs over these only."""
    site: str
    landing: str
    fill: str = "climate"


@dataclass(frozen=True)
class Relation:
    """NW2 (8, `relations`): a placement rule between two entrances (`b` may be `canal`, the canal patch: its centre,
    and for `north_of` its smallest row). `kind`: `north_of` (a.y <= b.y - value), `bearing` (a's compass bearing
    from b within `value` degrees of `deg`, 0 = north, 90 = east), `min_dist` (Euclidean distance >= value)."""
    a: str
    b: str
    kind: str
    value: float
    deg: float = 0.0


@dataclass(frozen=True)
class Apart:
    """NW2 (5, `duergar_south`): `a` and `b` joined neither on foot nor on foot+canoe, with the canal patch on or off
    (`canal`) and the bridge on (the barrier seeds have no canal-shut option)."""
    name: str
    a: str
    b: str
    canal: bool = False


@dataclass(frozen=True)
class Approach:
    """Pass S1 (docs/STEPS_ORIG_PLAN.md 5.3.5, D-S13): an approach of the original, gated by `approaches` (`gates_route.py`): the
    leg `leg` of `assets/data/orig-travel.yaml` is in its window, its last 8 steps come from `side`, and the named
    `barrier` features force the detour (made passable, they cut at least half of it); `about` says what the original does."""
    leg: str
    site: str
    start: str
    modes: tuple[str, ...]
    side: str
    orig_steps: int
    orig_detour: float
    barrier: tuple[str, ...] = ()
    about: str = ""


@dataclass
class Template:
    """Act 1's template (3.6, NW-0): today's outline and the cells copied from today's world, in world rasters."""
    land: np.ndarray                         # today's act-1 land, placed by A1_DELTA
    keep: np.ndarray                         # cells whose chars are copied (the pins and stamps of 3.6.2)
    keepch: np.ndarray                       # today's chars, placed (every cell; read where `keep`)
    sound: tuple[Point, ...]                 # the sound's centre line (forced sea < 1.3, protected < 2.5)
    channel: tuple[int, int, int, int]       # Pravoka's channel rect (world x0, y0, x1, y1): forced Water
    channel_wall: str                        # the wall whose core the channel's jagged east edge never cuts
    warp: float = 0.25                       # share of the continent warp the template outline takes
    road_keep: tuple[Cell, float] = ((0, 0), 0.0)   # today's roads are kept only in this disc (Cornelia's gates)
    icons: tuple[Cell, ...] = ()             # icon cells (exempt, 0.1.1)
    exempt: tuple[Cell, ...] = ()            # the bridge, the footbridge, the jetty (exempt)
    bridge: tuple[Cell, ...] = ()            # the north bridge patch cells (the first 4 are the gap rows)
    seed_cell: Cell = (0, 0)                 # the Aldi seed (world_api.BASIN_SEEDS["aldi"])
    keep_rects: tuple = ()                   # PT3 R3: act 1's kept rectangles (world x0, y0, x1, y1), never massif
    named: dict = field(default_factory=dict)   # pass S1: name -> world cells of a kept wall (an Approach barrier)


@dataclass
class RegionSpec:
    region: str
    continents: list[Continent] = field(default_factory=list)
    ridges: list[Ridge] = field(default_factory=list)
    barriers: list[Barrier] = field(default_factory=list)
    walls: list[WallLine] = field(default_factory=list)
    passes: list[Pass] = field(default_factory=list)
    cones: list[Cone] = field(default_factory=list)
    sea_lines: list[SeaLine] = field(default_factory=list)
    sea_discs: list[SeaDisc] = field(default_factory=list)
    inland_seas: list[InlandSea] = field(default_factory=list)
    lakes: list[Lake] = field(default_factory=list)
    routes: dict[str, tuple[Point, ...]] = field(default_factory=dict)
    isles: list[IsleField] = field(default_factory=list)
    isle_sites: dict[str, tuple[float, float]] = field(default_factory=dict)   # entrance -> (radius, wobble)
    climate: list[ClimateHint] = field(default_factory=list)
    sites: dict[str, Cell] = field(default_factory=dict)          # entrance -> world cell
    towns: tuple[str, ...] = ()
    docks: list[Dock] = field(default_factory=list)
    corridors: list[Corridor] = field(default_factory=list)
    dock_links: tuple[str, ...] = ()        # corridors forced to land (a dock's walk to its town)
    roads: list[Road] = field(default_factory=list)
    spots: list[SpotDef] = field(default_factory=list)
    canal: tuple[tuple[int, ...], tuple[int, int]] | None = None  # (rel rows, rel x range) of the canal patch
    template: Template | None = None
    north: tuple[str, ...] = ()             # airship-only anchors (3.8 `landings`)
    ledges: tuple[str, ...] = ()            # canoe-only sites: a ledge on their pinned route (4.1, `stamps.ledges`)
    # 3.8 `barriers`: barrier -> (seed entrance, [entrances beyond], closed by canoe too, cut by the bridge patch);
    # NW2: a seed may also be `spot:<name>`, a resolved spot's cell (`gates_reach.seed_cell`)
    barrier_seeds: dict[str, tuple[str, tuple[str, ...], bool, bool]] = field(default_factory=dict)
    links: dict[str, tuple[str, str]] = field(default_factory=dict)   # pairs that must join on foot (patches on)
    gorges: list[Gorge] = field(default_factory=list)               # NW2 8: `canoe_gates`, `gorges`
    hikes: list[Hike] = field(default_factory=list)                 # NW2 8: `hikes`
    relations: list[Relation] = field(default_factory=list)         # NW2 8: `relations`
    apart: list[Apart] = field(default_factory=list)                # NW2 8: `duergar_south`
    approaches: list[Approach] = field(default_factory=list)        # pass S1 5.3.5: `approaches`
    dry: list[DryDisc] = field(default_factory=list)                # pass S1: no generated rivers inside
    ranges: list[Range] = field(default_factory=list)               # PT3 R3: massif-only ranges
    shrinks: list[Shrink] = field(default_factory=list)             # PT3 R3: the massif's flank fallback


def empty_template(n: int = 256) -> Template:
    """No act-1 template (the selftests' synthetic worlds): no kept cells, no sound, no channel."""
    return Template(land=np.zeros((n, n), bool), keep=np.zeros((n, n), bool), keepch=np.full((n, n), "o"), sound=(),
                    channel=(0, 0, -1, -1), channel_wall="", road_keep=((0, 0), 0.0), seed_cell=(2, 2))


def merge(specs: list[RegionSpec]) -> RegionSpec:
    """One bundle of every region's records, in the order given (world_api.REGIONS)."""
    out = RegionSpec(region="world")
    for s in specs:
        for f in ("continents", "ridges", "barriers", "walls", "passes", "cones", "sea_lines", "sea_discs",
                  "inland_seas", "lakes", "isles", "climate", "docks", "corridors", "roads", "spots", "gorges", "hikes",
                  "relations", "apart", "approaches", "dry", "ranges", "shrinks"):
            getattr(out, f).extend(getattr(s, f))
        for f in ("routes", "isle_sites", "sites", "barrier_seeds", "links"):
            getattr(out, f).update(getattr(s, f))
        out.towns += s.towns
        out.dock_links += s.dock_links
        out.north, out.ledges = out.north + s.north, out.ledges + s.ledges
        out.canal, out.template = out.canal or s.canal, out.template or s.template
    return out


__all__ = ["Apart", "Approach", "DryDisc", "Barrier", "Cone", "Dock", "Gorge", "Hike", "InlandSea", "Lake", "Range", "RegionSpec", "Relation", "SeaDisc",
           "SeaLine", "SpotDef", "Template", "empty_template", "merge", "Cell", "ClimateHint", "Continent", "Corridor", "IsleField", "Pass", "Ridge",
           "Road", "WallLine"]
