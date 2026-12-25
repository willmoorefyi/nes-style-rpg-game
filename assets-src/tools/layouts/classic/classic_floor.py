"""The classic (main-quest) dungeon floor on the Classic sites' construction path (playtest fix 4, CS-L196;
docs/CLASSIC_SITES_PLAN.md "Playtest fix 4 (ice-cavern)"; the old scratch folder's classic_pass/audit.md section 3).

`ClassicFloor` is a `SiteFloor` (layouts/sites/site_floor.py) for a dungeon of the main quest: it takes the site rules
(a wall top over a 2-row face everywhere, faces phased and edges made in code, every prop posed, every interactive
prop answering) but keeps what the main quest pins:

- **Coordinates stay put.** A classic map's cells are referenced from outside (quest.yaml `nonLoadBearing at:`, the
  debug scenarios, cutscene warps, the region and chest tests), so `write_classic` refuses a floor whose top rooms
  leave no room for a wall top over a 2-row face (SiteFloor would `pad_top` it and move every cell). The script keeps
  its topmost floor on row 3 or lower itself. `tests/data/classicPins.test.ts` diffs every pinned cell against
  `tests/fixtures/classicPins/<map>.json`, the map's mainline pins taken before its conversion
  (`python3 -I assets-src/tools/layouts/classic/classic_pins.py <map>`); a pin that moves on purpose is listed in the
  fixture's `moved` with its reason.
- **Per-map encounters.** `chance` (the original's, `orig-travel.yaml` `chances.maps`: 0 quiet, 8-12 the floors, 24 the Sky
  Castle's 5F) and the map's own table are required; no site flags, no site boss (the bosses stay the scripts' own
  scripted encounters).
- **Drawn drops and cut stairs.** `holes()` puts a drawn, walkable hole prop on each one-way drop cell (rule 21: a drop
  reads as one, never a stone), with its transition; `stairs_down()` / `stairs_up()` a pack's 2x2 stair cut into the
  floor (entered from the south) or into a 2-row face; `pad()` a teleport pad with the warp effect (rule 43). Both
  pieces are layouts/sites/site_holes.py, usable by any floor (T0, CS-L206).

The map's id joins `CLASSIC_MAP_IDS` (tests/helpers/sitesRepo.ts), so the site construction tests guard it.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from sites import site_holes as HOLES  # noqa: E402
from sites import site_walls as WALLS  # noqa: E402
from sites.site_floor import SiteFloor, art  # noqa: E402


class ClassicFloor(SiteFloor):
    """One floor of a classic dungeon. `pack` names the prop pack of its art (`<pack>_<piece>_<r>_<c>` cells)."""
    site = False                       # not a site map: no site-only map field (D-CS18) but the water shimmer

    def __init__(self, map_id: str, name: str, w: int, h: int, *, script: str, place: str, exit_to: tuple[str, str],
                 pack: str):
        super().__init__(0, map_id, name, w, h, script=script, place=place, exit_to=exit_to)
        self.pack = pack
        self.kept: set[tuple[int, int]] = set()
        self.g.rect(0, 0, w - 1, h - 1, "W")

    @property
    def thicken_kw(self) -> dict:
        """T0 (CS-L201): site_walls.thicken grows a classic floor's walls up or down only (a push would move its
        pinned NPCs and entrances) and never over a kept cell (`keep`), a room door or a place of `extra`."""
        doors = {(d["x"], d["y"]) for r in self.rooms for d in r["doors"]}
        return {"ways": ("up", "down"), "keep": frozenset(self.kept | doors)}

    def keep(self, cells) -> None:
        """Cells the wall growth must leave walkable (the story route's narrow places, a pinned cell)."""
        self.kept |= {(c[0], c[1]) for c in cells}

    def art(self, piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
        return art(piece, w, h, pack=self.pack)

    def prop(self, piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
        """One of the pack's props at (x, y), w x h cells (kw: the deco options, e.g. `on_wall`, `block`)."""
        self.deco(self.art(piece, w, h), x, y, **kw)
        return self.objects[-1]

    def holes(self, cells, to: callable, small: tuple[str, ...], wide: str | None = None,
              cue: list[str] | None = None) -> None:
        """One-way drops (rule 21): site_holes.drop_holes with this floor's pack (`cue`: a look on each hole)."""
        HOLES.drop_holes(self, cells, to, self.art, small=small, wide=wide, cue=cue)

    def pad(self, x: int, y: int, to_map: str, to_entrance: str, piece: str = "warp_pad", **kw) -> dict:
        """A teleport pad (rule 43): site_holes.warp_pad with this floor's pack (effect warp, an idle glow)."""
        return HOLES.warp_pad(self, x, y, to_map, to_entrance, self.art, piece=piece, **kw)

    def exit_pad(self, x: int, y: int, flag: str, piece: str = "exit_pad", **kw) -> None:
        """A crystal's quick exit (CS-L344, rule 46): site_holes.exit_pad with this floor's pack, out to its `exit`."""
        HOLES.exit_pad(self, x, y, flag, self.art, piece=piece, **kw)

    def stairs_down(self, x: int, y: int, to_map: str, to_entrance: str, piece: str = "stair_down") -> None:
        """A 2x2 stairway cut down into the floor at (x, y), its steps going down northward: the south row is walked
        onto from the south and leads down, the north row is the solid stairwell (rule 39)."""
        self.deco(self.art(piece, 2, 2), x, y, walkable_rows=[1])
        self.transitions += [{"x": x + i, "y": y + 1, "targetMap": to_map, "targetEntrance": to_entrance} for i in (0, 1)]

    def stairs_up(self, x: int, y: int, to_map: str, to_entrance: str, piece: str = "stair_up") -> None:
        """A 2x2 stairway cut up into a 2-row face at (x, y); its bottom row is walkable and leads up."""
        self.deco(self.art(piece, 2, 2), x, y, on_wall=True, walkable_rows=[1])
        self.transitions += [{"x": x + i, "y": y + 1, "targetMap": to_map, "targetEntrance": to_entrance} for i in (0, 1)]

    def write_classic(self, header: str, entrances: dict, *, chance: int, table: list[dict] | None,
                      backdrop: str, roots: list | None = None, extra: dict | None = None, music: str = "dungeon"):
        """Write the floor's source: its own `chance` (an int 0-255) and `table` (None only with chance 0)."""
        if not isinstance(chance, int) or not 0 <= chance <= 255:
            raise SystemExit(f"{self.id}: chance must be an int 0-255, got {chance!r}")
        if bool(chance) != bool(table):
            raise SystemExit(f"{self.id}: chance {chance} with {'a' if table else 'no'} table")
        for r in self.rooms:                    # T0: a room's doors on its border (or just outside it), walkable
            for d in r["doors"]:
                if not any(_on_border(d["x"], d["y"], q) for q in r["rects"]):
                    raise SystemExit(f"{self.id}: room {r['id']} door ({d['x']}, {d['y']}) is not on its border")
        if (k := WALLS.top_deficit(self.g)):
            raise SystemExit(f"{self.id}: the top floor row leaves {k} wall row(s) too few for a wall top over a 2-row "
                             "face; a classic floor never pads (its cells are pinned): move the top rooms down "
                             "in the script")
        return self.write_floor(header, entrances, table=table, roots=roots, backdrop=backdrop,
                                extra=dict(extra or {}), music=music, chance=chance)


def _on_border(x: int, y: int, rect) -> bool:
    """A door on the rect's border cells or on a cell just outside one of its sides (schemaValidationRooms' rule)."""
    x0, y0, x1, y1 = rect
    inside = x0 <= x <= x1 and y0 <= y <= y1
    if inside:
        return x in (x0, x1) or y in (y0, y1)
    return (x0 <= x <= x1 and y in (y0 - 1, y1 + 1)) or (y0 <= y <= y1 and x in (x0 - 1, x1 + 1))
