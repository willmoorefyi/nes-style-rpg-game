"""Pass CS-7 site 25, Castle Nocturne (docs/CLASSIC_SITES_PLAN.md 7.1, cs25; band B7): what its six floors share
(`nocturne_lower.py` 1F-3F, `nocturne_upper.py` 4F-6F). The moon doors (design sheet ~/temp/ff-game/cs7/design/
site_25.md 3): a mirror hall has two mirrors under two moon windows; a mirror turned to its window (M2 toggle) throws
a beam of moonlight across the floor (a patch per mirror, L4); the moon door in the hall's north wall opens only while
both beams fall on it (its look's `requiredFlags`, M2 with linked flags, either order), and then stays open (its flag,
once). A gate on the door's cells and the stair beyond it read the door's flag.
"""
from __future__ import annotations

from cs_wnd_common import cs7, deco_at

N = 25
EXIT = ("overworld", "wnd_nocturne")
NOTE = ("Concept: a castle on a black isle in the far north whose lords drank moonlight and then blood; its halls open "
        "only to the moon, which its mirrors catch and turn.\n"
        "Distinct: grey stone and crimson carpet, moon windows of blue glass, tall mirrors on swivels, beams of "
        "moonlight across the floor, moon doors, knight armour, portraits, a pipe organ, coffins, a rose altar, a "
        "throne of blood-red stone.\n"
        "Topology: the gate -> 1F the great hall -> 2F the first mirror hall (the moon door) -> 3F the portrait "
        "gallery -> 4F the second mirror hall (the moon door) -> 5F the chapel -> 6F the throne -> Lord Nocturne.\n")
DOOR_X = 23                                    # the moon door's column (its two cells at rows 12-13)


def mirror(f, flag: str, x: int, y: int, beam: list[tuple[int, int, str]], side: str) -> None:
    """A mirror (1x2) at (x, y), its look on the foot; turned (`flag`, a toggle) it throws `beam` (cell, `ew` / `ns`)."""
    f.objects.append(deco_at("mirror", x, y, 1, 2, behind_rows=0))
    f.patch(f"{flag.lower()}_m", flag, [(x, y), (x, y + 1)], terrain=1,
            objects=[deco_at("mirror_on", x, y, 1, 2, behind_rows=0)])
    f.patch(f"{flag.lower()}_beam", flag, [(bx, by) for bx, by, _ in beam],
            objects=[deco_at(f"beam_{d}", bx, by, block=False) for bx, by, d in beam])
    f.look(x, y + 1, {"condition": flag, "text": [f"The {side} mirror faces its moon window. Moonlight runs from it.",
                                                  "Turn it away?"]},
           {"text": [f"A tall mirror on a swivel, turned to the wall. Above it the {side} moon window glows.",
                     "Turn it to the window?"]},
           toggleFlag=flag, onText=["The mirror swings round and catches the moon. A beam of light runs over the floor."],
           offText=["The mirror swings back to the wall, and its beam goes out."])
    f.deco(cs7("moon_window", 1, 2), x, y - 6, on_wall=True)


def hall_beams(y: int, x0: int, x1: int) -> list[tuple[int, int, str]]:
    """A beam along row `y` from x0 to x1 (exclusive of the door's column), then up the door's column."""
    return [(x, y, "ew") for x in range(min(x0, x1), max(x0, x1) + 1) if x != DOOR_X]


def moon_door(f, flag: str, needs: list[str], to: tuple[str, str]) -> None:
    """The moon door at (DOOR_X, 12-13) in the hall's north wall: its look (both beams) sets `flag`; a gate on its cells
    and the stair it leads to read it. `to` is the stair's target, laid by the caller."""
    cells = [(DOOR_X, 12), (DOOR_X, 13)]
    f.objects.append(deco_at("moon_door", DOOR_X, 12, 1, 2, block=False, behind_rows=0))
    # open, the door is gone: the bare passage north (the lit-moon art differed only under the hero's head, so the
    # change did not show in play, CS-L139)
    f.patch(f"{flag.lower()}_open", flag, cells, ground=f.g[DOOR_X, 13])
    msg = [{"condition": flag, "text": ["The moon door stands open, silver light on its threshold."]},
           {"text": ["A door of black iron with a full moon worked on it. It is cold, and it will not open."]}]
    # the look's own cell (the door's foot) keeps only its open line (empty while shut), so a
    # bump there says nothing and a press reaches the look first
    f.gates += [{"x": x, "y": y, "requiredFlag": flag, "permanent": False, "message": msg if y == 12 else msg[:1]}
                for x, y in cells]
    f.look(DOOR_X, 13, {"condition": flag, "text": ["The moon door stands open."]},
           {"text": ["A moon door. Over it is written: \"I OPEN TO THE MOON, AND TO NOTHING ELSE.\"",
                     "Push it?"]}, setFlag=flag, once=True, requiredFlags=needs,
           blockedText=["The door is cold and still. Over it is written: \"TWO BEAMS OF THE MOON, OR NONE.\""],
           onText=["Both beams of moonlight fall on the door, and its silver moon begins to shine.",
                   "Without a sound, the moon door swings open."])
    f.look(DOOR_X + 1, 13, "Words cut beside the moon door: \"TURN BOTH MIRRORS TO ME, AND I WILL OPEN.\"")


def mirror_floor(f, mirrors: tuple[str, str], door: str, up: tuple[str, str], down: tuple[str, str]) -> dict:
    """A mirror hall floor (2F, 4F): the south stair foot (`down`) -> the hall with its two mirrors and the moon door
    in its north wall -> the north landing with the stair up (`up`). Returns its entrances."""
    g = f.g
    for r in ((14, 3, 33, 7), (DOOR_X, 8, DOOR_X, 13),        # the north landing, the moon door's passage
              (6, 14, 41, 28), (23, 29, 24, 31), (16, 32, 31, 37)):   # the hall, the south passage, the stair foot
        g.carve(*r, "-")
    g.carve(21, 21, 26, 28, "_")                               # the crimson carpet up from the south door
    g.faces(2)
    f.stairs_down(17, 35, *down)
    f.stairs_up(26, 1, *up)
    mirror(f, mirrors[0], 10, 18, hall_beams(19, 11, 22) + [(DOOR_X, y, "ns") for y in range(14, 20)], "west")
    mirror(f, mirrors[1], 37, 18, hall_beams(19, 24, 36), "east")
    moon_door(f, door, list(mirrors), up)
    f.look(23, 26, "A long hall under two moon windows. Two mirrors stand turned to the wall below them,",
           "and between them, in the north wall, a door with a moon on it.")
    for x in (8, 39):
        f.deco(cs7("knight_armour", 1, 2), x, 26)
    for x in (16, 30):
        f.deco(cs7("portrait", 1, 2), x, 12, on_wall=True)
    f.deco(cs7("candelabra", 1, 2), 15, 4)
    f.deco(cs7("candelabra", 1, 2), 32, 4)
    return {"arrival": [19, 34], "from_up": [26, 4]}
