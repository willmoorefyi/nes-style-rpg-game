"""Shared parts of the Cavern of Earth floors (docs/WORLD_PLAN.md 4.3; ERT-D): the design note (every floor's source
opens with it), the encounter tables' helper, the chests and the floor writer. The floors are written by
`cavern_upper.py` (B1-B3, stage S11) and `cavern_lower.py` (B4-B5, stage S13).

Classic pass tranche B (docs/CLASSIC_SITES_PLAN.md "Classic pass tranche B", CS-L240+): the floors are built by
`ClassicFloor` (layouts/classic/classic_floor.py), the Classic sites' `SiteFloor`, on the matched texture sets of the
place types `earth_cave` (B1-B3: the ochre upper galleries, `clt_earth_cave_*`) and `earth_deep` (B4-B5: the dark
maroon rock veined with amber crystal, `clt_earth_deep_*`; the old `ar_ice` floor is gone), so they obey the sites'
construction rules: every wall a wall top over a 2-row face, faces phased to their band and every edge made in code,
every prop posed and every interactive prop answering. The ground chars: `-` the rock floor, `_` the set's second
ground (packed earth), `%` rubble (the floor with the set's decals), `≈` B2's still lake (the AR calm water, with the
shimmer). Props are the Cavern of Earth pack's (`gen/approved/town/erc_props`, cells `erc_<piece>_<r>_<c>`,
gen/earth_art_cut.py) and the AR sheet's cave props (layouts/props_ar.py, the rows of the retired
props_ar_dress/earth_cavern.py now in the scripts).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402,F401
from sites.site_floor import art  # noqa: E402

EXIT = ("overworld", "ert_earth_cave")
CHANCE = 8                                   # pass S1 (S1-4b): FF1's dungeon chance, 8/256
WALL = 1                                     # TerrainType.Wall: a patch that keeps a repainted prop's cells solid
NOTE = ("Concept: a cavern under the grey badlands that the earth's rot drains into; the upper galleries are a "
        "vampire's larder, and under them lies the crystal undercroft of the Rime Sovereign's drowned-in-stone fortress.\n"
        "Distinct: an ore annex reached by its own stair from B1 and walled off from the rest of B2; a still cave lake "
        "with a miners' stair on its north shore that climbs (one way, the shaft caves in behind you) back up to B1; a "
        "seal of fused stone that only Sarda's rod breaks, below the vampire's chamber and reached only past him; a "
        "crystal ring where one of two ward circles is a trap that throws intruders into a sealed pocket; the "
        "Sovereign on a crystal throne at the top of a one-cell dais stair, the crystal's altar behind him.\n"
        "Topology: B1 -> B2 (2 stairs: the main way and the ore annex, a dead end) -> B3 boss (the vampire; the rod "
        "seal bars the stair down, behind him) -> B4 (a ring, 2 ward circles: one a one-way warp to a pocket) -> B5 "
        "boss (the Rime Sovereign, then the altar behind him); one-way climb B2 -> B1.")


# B3's crypt ghost and the rod seal's lines (cavern_upper.py)
GHOST = [
    {"condition": "EARTH_SEAL_BROKEN", "text": [
        "The seal is broken. Below it the cold is older than the crypt. Mind the wards on the ring."]},
    {"condition": "VAMPIRE_DEFEATED", "text": [
        "The blood-drinker is ash. But the seal at the foot of his charnel stair still holds, and the rot comes "
        "from below it.",
        "Only a sage's rod could break that stone. Ask in the west, beyond the range."]},
    {"text": ["I was a gravedigger here, before the crypt filled with the wrong kind of sleeper.",
              "He keeps a red stone on his bier, warm as a coal. He sits by it in the notch of his chamber, and "
              "nobody gets past him to the stair behind."]}]
SEAL_TEXT = [
    {"condition": "item:rod", "text": [
        "The rod hums in your hand. The fused stone of the seal cracks along a hair-thin line."]},
    {"text": ["A plug of stone, fused smooth as glass, fills the doorway.",
              "Carved over it: \"Sealed by the sages. Opened by their rod alone.\""]}]


def table(*rows: tuple[int, list[tuple[str, int, int]]]) -> list[dict]:
    """Encounter rows: (weight, [(enemy id, min, max), ...])."""
    return [{"groups": [{"id": i, "min": lo, "max": hi} for i, lo, hi in g], "weight": w} for w, g in rows]


def erc(piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
    """The parts grid of a Cavern of Earth pack piece (gen/approved/town/erc_props: `erc_<piece>_<r>_<c>`)."""
    return art(piece, w, h, pack="erc")


class Floor(ClassicFloor):
    """One Cavern of Earth floor: a ClassicFloor of place type `earth_cave` (B1-B3) or `earth_deep` (B4-B5), the `erc`
    prop pack, the exit to the badlands and the stairs cut in its rock (the deep pair below B3)."""

    def __init__(self, map_id: str, name: str, w: int, h: int, script: str):
        self.deep = map_id[-1] in "45"
        super().__init__(map_id, name, w, h, script=script, place="earth_deep" if self.deep else "earth_cave",
                         exit_to=EXIT, pack="erc")

    def path(self, *pts: tuple[int, int], width: int = 2, ch: str = "-") -> None:
        """A corridor along the polyline `pts` (`width` cells, anchored top-left)."""
        self.g.line(list(pts), ch, width=width)

    def chest(self, cid: str, item: str, label: str, x: int, y: int) -> None:
        self.npcs.append({"id": f"chest_ert_d_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
                          "chestFlag": f"CHEST_ERT_D_{cid.upper()}", "dialog": [f"You found {label}!"]})

    def stairs_down(self, x, y, to_map, to_entrance, piece=None):
        super().stairs_down(x, y, to_map, to_entrance, piece or ("deep_stair_down" if self.deep else "stair_down"))

    def stairs_up(self, x, y, to_map, to_entrance, piece=None):
        super().stairs_up(x, y, to_map, to_entrance, piece or ("deep_stair_up" if self.deep else "stair_up"))

    def wall_prop(self, piece: str, x: int, y: int, *lines: str) -> None:
        """A 1x2 pack prop hung on a 2-row wall face at (x, y) (rule 18: it faces the floor south of it), with its own
        look on its foot when `lines` are given (else its kind's shared line)."""
        self.prop(piece, x, y, 1, 2, on_wall=True)
        if lines:
            self.look(x, y + 1, *lines)

    def floor_prop(self, piece: str, x: int, y: int) -> None:
        """A flat pack prop walked over (bone paving, a rot seep, dais steps): no cell is lost to it."""
        self.prop(piece, x, y, block=False)

    def write_earth(self, header: str, entrances: dict, table_rows: list[dict], *, backdrop: str = "cave",
                    can_save: bool = True, extra: dict | None = None, roots: list | None = None):
        return self.write_classic(f"{header}\n{NOTE}", entrances, chance=CHANCE, table=table_rows, roots=roots,
                                  backdrop=backdrop, extra={**(extra or {}), "canSave": can_save})


def preview(r: Floor) -> str:
    """The ground with NPCs (N), transitions (T) and entrances (E) marked, for checking a layout by eye."""
    rows = [list(row) for row in r.g.g]
    for t in r.transitions:
        rows[t["y"]][t["x"]] = "T"
    for n in r.npcs:
        rows[n["y"]][n["x"]] = "N"
    return "\n".join("".join(row) for row in rows)
