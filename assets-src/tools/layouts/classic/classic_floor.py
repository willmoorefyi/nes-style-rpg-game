"""The classic (main-quest) dungeon floor on the Classic sites' construction path (playtest fix 4, CS-L196;
docs/CLASSIC_SITES_PLAN.md "Playtest fix 4 (ice-cavern)"; ~/temp/ff-game/classic_pass/audit.md section 3).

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
- **Per-map encounters.** `chance` (FF1's, `ff1-travel.yaml` `chances.maps`: 0 quiet, 8-12 the floors, 24 the Sky
  Castle's 5F) and the map's own table are required; no site flags, no site boss (the bosses stay the scripts' own
  scripted encounters).
- **Drawn drops and cut stairs.** `holes()` puts a drawn, walkable hole prop on each one-way drop cell (rule 21: a drop
  reads as one, never a stone), with its transition; `stairs_down()` / `stairs_up()` a pack's 2x2 stair cut into the
  floor (entered from the south) or into a 2-row face.

The map's id joins `CLASSIC_MAP_IDS` (tests/helpers/sitesRepo.ts), so the site construction tests guard it.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from sites import site_walls as WALLS  # noqa: E402
from sites.site_floor import SiteFloor, art  # noqa: E402


class ClassicFloor(SiteFloor):
    """One floor of a classic dungeon. `pack` names the prop pack of its art (`<pack>_<piece>_<r>_<c>` cells)."""
    site = False                       # not a site map: no site-only map field (D-CS18) but the water shimmer

    def __init__(self, map_id: str, name: str, w: int, h: int, *, script: str, place: str, exit_to: tuple[str, str],
                 pack: str):
        super().__init__(0, map_id, name, w, h, script=script, place=place, exit_to=exit_to)
        self.pack = pack
        self.g.rect(0, 0, w - 1, h - 1, "W")

    def art(self, piece: str, w: int = 1, h: int = 1) -> list[list[str]]:
        return art(piece, w, h, pack=self.pack)

    def prop(self, piece: str, x: int, y: int, w: int = 1, h: int = 1, **kw) -> dict:
        """One of the pack's props at (x, y), w x h cells (kw: the deco options, e.g. `on_wall`, `block`)."""
        self.deco(self.art(piece, w, h), x, y, **kw)
        return self.objects[-1]

    def holes(self, cells, to: callable, small: tuple[str, ...], wide: str | None = None) -> None:
        """One-way drops (rule 21): a walkable drawn hole on every cell (`wide`, 2x2, where a 2x2 block of cells
        fits; else the `small` pieces in turn) and its transition `to(x, y) -> (map, entrance)`."""
        left = set(map(tuple, cells))
        for x, y in sorted(left, key=lambda c: (c[1], c[0])):
            blk = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
            if wide and blk <= left:
                self.prop(wide, x, y, 2, 2, block=False)
                left -= blk
        for x, y in sorted(left, key=lambda c: (c[1], c[0])):
            self.prop(small[(x + y) % len(small)], x, y, block=False)
        for x, y in sorted(map(tuple, cells), key=lambda c: (c[1], c[0])):
            m, e = to(x, y)
            self.transitions.append({"x": x, "y": y, "targetMap": m, "targetEntrance": e})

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
        if (k := WALLS.top_deficit(self.g)):
            raise SystemExit(f"{self.id}: the top floor row leaves {k} wall row(s) too few for a wall top over a 2-row "
                             "face; a classic floor never pads (its cells are pinned): move the top rooms down "
                             "in the script")
        return self.write_floor(header, entrances, table=table, roots=roots, backdrop=backdrop,
                                extra=dict(extra or {}), music=music, chance=chance)
