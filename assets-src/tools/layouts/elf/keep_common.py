"""The Western Keep's shared pieces (layouts/elf/keep.py writes both floors; the 2F plan is keep_2f.py): the keep_ruin
`ClassicFloor`, its prop helpers, chests, rubble and bats (classic pass tranche A, CS-L220..CS-L239)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from common import Room  # noqa: E402
from props_ar import place  # noqa: E402

NOTE = ("Concept: an elven border keep fallen to ruin, taken by a dark elf who sits its one whole throne in the "
        "king's shape; bats and dust are its only other tenants.\n"
        "Distinct: a long hall that loops the two wings together; twin stairs that each reach their own gallery; a "
        "throne room with a whole throne and a broken one, its roof fallen in round the dais; gargoyle sentinels on "
        "the plinths that wake with the false king.\n"
        "Topology: 1F -> 2F (twin stairs from the two wings, so 1F's loop closes through 2F too; the grand stair "
        "from the courtyard to the throne room) -> 2F boss.")
EXIT = ("overworld", "elf_keep")
BACKDROP = "abandoned_castle"
QUIET = {"no_static_chokepoints": True}


class Floor(ClassicFloor):
    """A Western Keep floor: place type keep_ruin, the keep pack; quiet (the original's keep has no random battles, chance 0)."""

    def __init__(self, map_id: str, name: str, w: int, h: int):
        super().__init__(map_id, name, w, h, script="elf/keep.py", place="keep_ruin", exit_to=EXIT, pack="keep")

    def stairs_down(self, x, y, to_map, to_entrance, piece="stair_down"):
        super().stairs_down(x, y, to_map, to_entrance, piece)

    def stairs_up(self, x, y, to_map, to_entrance, piece="stair_up"):
        super().stairs_up(x, y, to_map, to_entrance, piece)

    def broken_pillar(self, x, y) -> None:
        """A pillar snapped at mid-height (the temple's broken column, 1x2, in the keep's pale stone)."""
        self.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], x, y, style="pale_stone", collide="alpha")

    def fallen(self, x, y) -> None:
        """A toppled column lying east-west over two floor cells (a lying prop: blocks both)."""
        self.deco([["fallen_l", "fallen_r"]], x, y, style="pale_stone")

    def gargoyle(self, x, y) -> None:
        """A gargoyle sentinel on its plinth (it wakes with the false king: Astos's three gargoyles)."""
        self.deco([["fiend_statue_top"], ["fiend_statue_bottom"]], x, y)
        self.look(x, y + 1, "A stone gargoyle crouches on its plinth, wings folded, its claws sunk in the stone.",
                  "Its eyes follow you. You are almost sure they follow you.")

    def write_keep(self, header: str, entrances: dict, extra: dict | None = None):
        return self.write_classic(header, entrances, chance=0, table=None, backdrop=BACKDROP,
                                  extra={**QUIET, "canSave": False, **(extra or {})})


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_ELF_O_{cid.upper()}", "dialog": [f"You found {label}!"]}


def rubble(g, cells, keep=()) -> None:
    """Fallen masonry (`%`, walkable: the set's rubble decals) on the floor cells of `cells`, never on `keep`."""
    for x, y in cells:
        if (x, y) not in keep and g[x, y] in "-_+":
            g.set(x, y, "%")


BAT_LINES = {                              # every NPC says its own lines (tests/data/actOneDialog.test.ts, CT-10)
    "courtyard": ["Eek! Eek!", "The bat wheels once round your head and flits up into the broken arches."],
    "hall": ["Skree!", "It hangs from a rusted chain, folds its wings, and watches you with two red pinpricks."],
    "west_gallery": ["Chit-chit-chit...", "A bat darts out of a cobweb, scattering dust over the rotten floorboards."],
    "east_gallery": ["Eeeee!", "The bat swoops low over the toppled armour racks and is gone into the dark."],
}


def bat(bid: str, x: int, y: int) -> dict:
    """One of the keep's bats: it wanders and only squeaks (the original's Northwest Castle has bats and Astos, nobody else)."""
    return {"id": f"keep_bat_{bid}", "sprite": "bat", "x": x, "y": y, "wander": True, "dialog": BAT_LINES[bid]}


# ════════════════════════════ 1F: courtyard, wings, the long hall ════════════════════════════
