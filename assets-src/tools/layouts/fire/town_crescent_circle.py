"""The Sages' Grove: the Circle of Sages in the woods north of Crescent Lake (docs/WORLD_PLAN.md 4.0.1, 4.4; FIR-T;
playtest 2026-12-03). A library of `town_crescent.py`, which runs it; it writes no map of its own.

Until 2026-12-03 the Circle stood on an islet map of its own (`crescent-circle`), reached by a causeway off the
town's south edge that playtesters never found. Like the original's Circle in the forest, it is now part of the town map: a
gap in the town's north wall, flanked by two turrets at the head of a worn lane from the Star Walk, opens into a
hollow in the crags filled with dense woods. In the clearing at its heart the twelve sages stand in a ring about an
old urn of lake water. The retired map's saves load at the grove's `grove` entrance (src/systems/retiredMaps.ts).
- The elder stands at the ring's south point, where the path from the gap comes in. Talking to him plays
  `fir_sages_canoe` once EARTH_CRYSTAL_LIT is set (its `onceFlag` CANOE_GIVEN): the cutscene gives the `canoe` and sets
  CANOE_GIVEN. Before that, he says the earth must heal first.
- Lukahn, opposite the elder, speaks the prophecy in his own words.
- Every sage's line follows the story: before the earth crystal they speak of the rotting earth, after it of fire and
  frost, and after the gift of the rivers the canoe opens.
The grove's cells are in the grove's own rows (0 .. GROVE_H - 1 of the town map, the wall below them); x as the town.
"""
from __future__ import annotations

CANOE, LIT = "CANOE_GIVEN", "EARTH_CRYSTAL_LIT"
GROVE_H = 18                         # the grove's rows above the town wall
CENTRE = (30, 9)                     # the ring's heart (the urn)
CLEAR = (8.6, 6.6)                   # the clearing's half axes (cells)
SHORE_X = 45                         # the lake from here east (as the wall's east end)
PATH = (30, 31)                      # the worn path from the wall's gap up to the elder
ARRIVAL = (30, 16)                   # the `grove` entrance (retired-save relocation, debug start)
TURRETS = (28, 32)                   # the turrets either side of the gap (2x3, top row in the grove's last row)
CLUMPS = ("ar_tree_clump", "conifer_clump", "ar_tree_clump", "bush")


def _ell(x: float, y: float, ax: tuple[float, float]) -> float:
    return ((x - CENTRE[0]) / ax[0]) ** 2 + ((y - CENTRE[1]) / ax[1]) ** 2


def ground(g) -> None:
    """The grove's rows of the town grid: crags, the woods (forest floor), the clearing, the path and the lake."""
    for y in range(GROVE_H):
        for x in range(g.w):
            if x >= SHORE_X + (1 if y % 4 in (1, 2) else 0):
                ch = "~"
            elif _ell(x, y, CLEAR) < 1.0:
                ch = "."
            elif x < 2:
                ch = "m"                     # the headland's crags along the west edge, as below the wall
            else:
                ch = "f"
            g.set(x, y, ch)
    for y in range(CENTRE[1] + 4, GROVE_H):
        for x in PATH:
            g.set(x, y, ",")


# the ring: (dx, dy) from the urn, clockwise from the elder at the south point; 12 places on an ellipse 6 x 5
RING = [(0, 5), (-3, 4), (-5, 2), (-6, 0), (-5, -2), (-3, -4), (0, -5), (3, -4), (5, -2), (6, 0), (5, 2), (3, 4)]
# trees standing in the clearing's rim (crowns walk behind): oaks (top-left), firs (trunk), and the small things
OAKS = [(23, 6), (36, 4), (22, 10), (37, 10)]
FIRS = [(27, 4), (33, 4), (24, 13), (36, 14), (25, 5), (38, 9)]
BUSHES = [(27, 15), (34, 15), (21, 8)]
STONES = [(23, 9), (38, 7), (29, 2), (35, 13)]          # mossy boulders: the old stones the sages keep
MUSHROOMS = [(26, 14), (34, 12)]
FLOWERS = [(28, 8), (32, 8), (28, 10), (32, 10)]
LILIES = [(47, 3), (50, 9), (48, 14)]


def place(g, obj, deco, oak, fir, turret) -> None:
    """The grove's objects (grove rows; the caller has not moved the town yet, so these are final cells)."""
    taken: set[tuple[int, int]] = set()

    def mark(cells):
        taken.update(cells)

    for (x, y) in OAKS:
        oak(x, y)
        mark((x + i, y + j) for i in range(2) for j in range(3))
    for (x, y) in FIRS:
        fir(x, y)
        mark([(x, y), (x, y - 1)])
    for (x, y) in BUSHES:
        obj(type="bush", x=x, y=y)
        mark([(x, y)])
    for (x, y) in STONES:
        deco([["boulder"]], x, y)
        mark([(x, y)])
    for (x, y) in MUSHROOMS:
        deco([["ar_mushrooms_glow_0_0"]], x, y)
        mark([(x, y)])
    for (x, y) in FLOWERS:
        obj(type="flowers", x=x, y=y)
        mark([(x, y)])
    obj(type="deco", parts=[["urn"]], x=CENTRE[0], y=CENTRE[1])
    for tx in TURRETS:                                   # the turrets either side of the wall's gap
        deco(turret, tx, GROVE_H - 1, on_wall=True)
        mark((tx + i, GROVE_H - 1) for i in range(2))
    for (x, y) in LILIES:
        deco([["lilies"]], x, y, on_water=True)
    # the woods: every forest cell holds a tree clump (they block; the forest floor shows between their crowns)
    for y in range(GROVE_H):
        for x in range(g.w):
            if g[x, y] == "f" and (x, y) not in taken:
                h = (x * 73856093 ^ y * 19349663) % 1009     # a fixed scatter (no rows or stripes of one kind)
                deco([[CLUMPS[h % len(CLUMPS)]]], x, y)


def said(canoe: list[str], lit: list[str], before: list[str]) -> list[dict]:
    return [{"condition": CANOE, "text": canoe}, {"condition": LIT, "text": lit}, {"text": before}]


def sage(pid: str, sprite: str, place_: int, dialog, **kw) -> dict:
    dx, dy = RING[place_]
    return {"id": pid, "sprite": sprite, "x": CENTRE[0] + dx, "y": CENTRE[1] + dy, "dialog": dialog, **kw}


def npcs() -> list[dict]:
    return [
        sage("sage_elder", "sage_star", 0, [
            {"condition": CANOE, "text": [
                "Elder: The canoe is yours, and the rivers with it. One runs to the fire mountain, one to the frozen hollow.",
                "Go to both in whatever order your courage likes. The crystals do not wait on our patience."]},
            {"condition": LIT, "text": [
                "Elder: The earth breathes again. We felt it here, through the stones, the night its crystal woke.",
                "Then you are the ones the Circle has waited for. Hear us, and take what we have kept."]},
            {"text": [
                "Elder: You have come far to stand in our ring. The Circle sees you, and is glad.",
                "But the earth is rotting under the western lands, and while it rots we can give you nothing.",
                "Heal the earth first. Light its crystal. Then come back to the grove."]}],
            cutscene={"id": "fir_sages_canoe", "requiredFlags": [LIT], "onceFlag": CANOE}, tint="#e8e0c8"),
        sage("sage_lukahn", "scholar", 6, [
            "Lukahn: Long ago I wrote down what the stones told me, and the town has copied it ever since.",
            "\"When the four lights fail, four will walk out of the dark carrying them. Each fallen light they lift will "
            "show them the next.\"",
            "\"And when the last is lifted, the road will turn back on itself, and at its end the one who broke the "
            "lights will be waiting.\"",
            "I never knew what the last part meant. Looking at you, I begin to."], tint="#f0f0ff"),
        sage("sage_west", "old_man", 3, said(
            ["The canoe floats lighter than it did when I last paddled it. Perhaps it knows where it is going."],
            ["The earth is mended. Now the fire under the south swells, as if the land had to breathe out somewhere."],
            ["Put your hand on the stone behind me. Cold, isn't it? It used to be warm. The earth is dying under it."]),
            tint="#c0b8a8"),
        sage("sage_east", "sage_star", 9, said(
            ["Rivers are roads that move. You have the canoe; keep to the middle, where the current is honest."],
            ["Fire and frost lie side by side south of the ring. One crystal sleeps in each, I think. Or one in neither."],
            ["Under the western plain something drinks the earth's strength. We feel it as a chill in the stones."])),
        sage("sage_moss", "sage_earth", 2, said(
            ["I have nothing to add. The elder said it all. That doesn't happen often; enjoy it."],
            ["Last night the urn's water steamed on one side and froze on the other. We did not sleep."],
            ["Moss is dying on the stones. In three hundred years it has never died. I count the patches each dawn."])),
        sage("sage_tide", "pilgrim", 10, said(
            ["When you reach the fire, remember: it was here before the world, and it will be here after. Respect it."],
            ["The lake has warmed by a finger's breadth along its south shore. The fire mountain is stirring."],
            ["The lake's level falls each year, and the fish grow fewer. The land beneath is thirsty and sick."])),
        sage("sage_reed", "sage_earth", 1, said(
            ["The frozen hollow keeps something that was never meant to be found. Go armed, and go warm."],
            ["Frost has a voice in the south. It is not a kind one. Something in the ice is watching."],
            ["The roots of the trees on the western shore have gone soft as rope. The earth has a fever."])),
        sage("sage_ash", "sage_flame", 11, said(
            ["We have given away our oldest boat. I feel lighter. Sages should own less, I always said."],
            ["The fire crystal sleeps in the mountain's heart, under a tyrant made of ash. So the stones say."],
            ["The earth crystal is dimming. The stones are certain. We are only less certain how long it has."])),
        sage("sage_north", "healer", 5, said(
            ["From the grove's edge I watched you go down to the water. The ripples are still reaching the far shore."],
            ["Look south over the water: smoke by day, a pale light by night. Two shrines are waking."],
            ["I watch the western sky. Each evening it is greyer. The earth's colour is leaving it."]), tint="#d8d0e8"),
        sage("sage_south", "sage_earth", 7, said(
            ["A sage gave me a canoe when I was young. It took me here. Let it take you farther."],
            ["The volcano's grumble crosses the lake at night. The stones hum back at it."],
            ["The earth has been sick before. Never this sick. The stones remember everything, and they are afraid."])),
        sage("sage_shore", "pilgrim", 4, said(
            ["Rivers branch. If one way is shut, paddle another. That is the whole of my wisdom, and it took sixty years."],
            ["Pilgrims come through the gap in the wall every day now, asking about fire. I tell them to ask you."],
            ["We fast for the earth, and the earth goes on rotting. Still, it is something to do with our hands."]),
            tint="#b0a090"),
        sage("sage_lantern", "sage_flame", 8, said(
            ["Paddle well. Come back and tell us what the rivers said. We love a story, here."],
            ["I lit a lamp for the earth when its crystal shone. Now I light two more: one red, one white."],
            ["I keep the lamp at the grove's edge for the earth. While it burns, we have not given up."]),
            tint="#c8b490"),
    ]


ROAD_END = [PATH[0], CENTRE[1] + 4]       # the worn path ends at the elder's feet


def no_wander() -> list[list[int]]:
    """The path up from the wall's gap: the town's wanderers keep out of the grove (the lane below is the town's)."""
    return [[x, y] for y in range(CENTRE[1] + 6, GROVE_H) for x in PATH]


assert len(set(RING)) == 12
