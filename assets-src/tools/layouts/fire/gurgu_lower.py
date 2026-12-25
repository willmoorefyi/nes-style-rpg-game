"""Gurgu Volcano B3 to B5 (docs/WORLD_PLAN.md 4.4, stage S15; FIR-D1), original layouts -> assets-src/maps/gurgu-b3.yaml,
gurgu-b4.yaml, gurgu-b5.yaml.

  python3 -I assets-src/tools/layouts/fire/gurgu_lower.py && python3 -I assets-src/tools/build_map.py gurgu-b3 gurgu-b4 gurgu-b5

  gurgu-b3  the lower lava gallery, running north to south under B2's: three reaches that snake east, west and east
            again, each with its lava; blind cuts off them hold chests; in the west, walled off from the gallery, the
            cult's forge (hearth, racks, an anvil altar), reached only by B2's west stair: a dead end with treasure
  gurgu-b4  the basalt maze: from the north-west landing a field of open lava, broken by basalt pillars, runs
            straight to the south-east stair (the short way, every step a burn); the dry way is a corridor round the
            north and down the east side that doubles back once (at most 1.5x the short way, WORLD 4.0.2)
  gurgu-b5  the queen's ash court (`canSave: false`): the stair arrives in the north, a gallery runs east and back
            west along the court's north wall and drops into its north-west corner; a path of bare basalt leads due south
            between four lava pools to the Ashen Queen, kneeling in a cleft before the crystal's sanctum; her fall (`fir_ashen_falls`)
            relights the fire crystal (FIRE_CRYSTAL_LIT); three alcoves and two gallery notches hold chests

Pass S1 (S1-4c): the original's size and chance (8/256), as gurgu_upper.py; the queen and her altar stay where they were.

Classic pass tranche C (CS-L261..CS-L264): ClassicFloor (gurgu_common.Floor). Every stair down is walked into from the
south, so B3's and B4's stand one step north of their arrivals; B4's basalt pillars are drawn columns standing in the
lava (no 2-row face in the field); B5's queen kneels in the one cleft through a wall of rock between the court and the
crystal's sanctum, met single file from the path (rule 37), the altar behind her.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gurgu_common import LAVA, LOWER, WON, Floor, chest, place  # noqa: E402
from gurgu_lava import dry_crossing, limit_runs, pool, shore  # noqa: E402

SCRIPT = "fire/gurgu_lower.py"

# ════════════════════════════ B3: the lower lava gallery and the forge ════════════════════════════
b3 = Floor("gurgu-b3", "Gurgu Volcano B3", 42, 46, SCRIPT)
g = b3.g
g.carve(19, 4, 24, 8)                            # the north landing (from B2's east stair)
g.carve(12, 9, 34, 15)                           # the first reach, east to its neck ...
pool(g, 12, 10, 16, 14, 301)                      # ... its west end lava (CS-L280: every pool a ragged outline)
g.carve(31, 16, 33, 18)
g.carve(10, 19, 34, 26)                          # the second reach, back west ...
pool(g, 23, 20, 30, 25, 302)                      # ... a lava pool in its middle, dry along both walls
g.carve(10, 27, 12, 29)
g.carve(10, 30, 34, 37)                          # the third reach, east again ...
pool(g, 14, 31, 21, 36, 303)                      # ... its own lava pool
limit_runs(g, 304, barrier=False, keep=[(x, y) for x in range(10, 35) for y in (9, 15, 19, 26, 30, 37)])
g.carve(31, 38, 33, 41)                          # the stair down to B4, round its east side
g.rect(31, 38, 32, 38, "W")
g.carve(29, 3, 29, 8)                            # a dry cut north of the first reach (blind)
g.carve(35, 11, 39, 11)                          # the first reach's east cut (blind)
g.carve(35, 22, 39, 22)                          # the east cut off the second reach (blind)
g.carve(22, 27, 22, 28)                          # a south notch off the second reach (blind)
g.carve(5, 33, 9, 33)                            # the west cut off the third reach (blind)
g.carve(35, 34, 39, 34)                          # its east cut (blind)
g.carve(11, 38, 11, 43)                          # a drop off its south-west corner (blind)
g.carve(13, 4, 13, 8)                            # a cut north of the first reach's lava (blind)
g.carve(2, 12, 7, 21)                            # the forge, walled off from the gallery
g.carve(2, 22, 2, 25)                            # the forge's quench pit passage (blind)
g.faces(2)
b3.stairs_up(21, 2, "gurgu-b2", "down")
b3.stairs_up(3, 10, "gurgu-b2", "forge")
b3.stairs_down(31, 39, "gurgu-b4", "arrival")      # walked into from the south (row 41)
b3.prop("forge_hearth", 5, 10, 2, 2, on_wall=True)  # the cult's forge
b3.prop("tool_rack", 2, 10, 1, 2, on_wall=True)
b3.prop("ingots", 7, 13)
b3.prop("anvil", 4, 17)
b3.prop("quench_trough", 5, 17, 2, 1)
place(b3, "brazier_tall", 19, 8)
place(b3, "brazier_tall", 16, 29)
b3.prop("priestess_statue", 33, 18, 1, 2)
b3.look(33, 19, "A statue of a sun-priestess with her hands cupped over a flame.",
        "Someone has scratched a crown on her head, and under it: THE QUEEN OF ASH.")
for pid, x, y in [("magma_mound", 15, 25), ("fire_idol", 26, 8), ("brazier_tall", 22, 18), ("obsidian_spire", 27, 8),
                  ("wall_torch", 16, 8), ("wall_torch", 25, 18), ("lava_vent", 3, 20), ("barrels", 13, 36),
                  ("bone_pile", 22, 24)]:
    place(b3, pid, x, y)                           # the AR props (moved from props_ar_dress/gurgu.py, CS-L263)
b3.npcs += [
    chest("forge_anvil", "sun_blade", "a Sun Blade", 6, 20),
    chest("forge_pit", "opal_armlet", "an Opal Armlet", 2, 25),
    chest("gallery_east", "hi_potion", "a Hi-Potion", 39, 22),
    chest("gallery_west", "phoenix_down", "a Phoenix Down", 5, 33),
    chest("gallery_north_cut", "potion", "a Potion", 29, 3),                # pass S1 (S1-4c): the original's size, more chests
    chest("gallery_first_east", "soft", "a Soft", 39, 11),
    chest("gallery_notch", "antidote", "an Antidote", 22, 28),
    chest("gallery_third_east", "ether", "an Ether", 39, 34),
    chest("gallery_drop", "tent", "a Tent", 11, 43),
    chest("gallery_lava_cut", "hi_potion", "a Hi-Potion", 13, 4),
]
b3.write_gurgu("Gurgu Volcano B3: the lower lava gallery, north to south in three reaches; the sealed forge lies west "
               "of it.", {"arrival": [21, 5], "down": [31, 41], "forge": [3, 13]}, table=LOWER, bg="magma_temple",
               roots=["forge"])                 # the forge is reached only by B2's west stair: a reach root

# ════════════════════════════ B4: the basalt maze ════════════════════════════
b4 = Floor("gurgu-b4", "Gurgu Volcano B4", 52, 44, SCRIPT)
g = b4.g
g.carve(2, 4, 8, 9)                              # the north-west landing (from B3)
g.carve(2, 10, 2, 14)                            # the landing's blind alcove
g.carve(9, 6, 48, 7)                             # the dry way: the north corridor ...
g.carve(47, 8, 48, 15)                           # ... down the east side ...
g.carve(41, 15, 48, 16)                          # ... doubling back west ...
g.carve(41, 17, 42, 23)
g.carve(41, 23, 48, 24)                          # ... and east again ...
g.carve(47, 25, 48, 33)                          # ... down to the stair hall
g.carve(26, 3, 26, 5)                            # a blind cut north of the corridor
g.carve(16, 3, 16, 5)                            # another, further west
g.carve(37, 3, 37, 5)                            # and one further east
g.carve(31, 3, 31, 5)                            # and one between them (pass CG-2: the Flame Shield)
g.carve(44, 17, 44, 20)                          # a blind cut in the doubling
g.carve(49, 11, 50, 11)                          # a blind notch off the east side
g.carve(38, 34, 48, 40)                          # the stair hall
g.carve(49, 37, 50, 37)                          # its blind notch
g.carve(10, 10, 34, 36, LAVA)                    # the lava field (the short way)
PILLARS = [(13, 13), (20, 11), (27, 15), (15, 20), (22, 19), (30, 22), (12, 27), (26, 26), (19, 30), (24, 33), (31, 31)]
FIELD = (10, 10, 34, 36)
CHESTS = [(22, 24), (11, 35), (34, 11)]          # the field's chests (and their neighbours) stay clear of the rock
CLEAR = {(x + dx, y + dy) for x, y in CHESTS for dx in (-1, 0, 1) for dy in (-1, 0, 1)} | {(10, 10), (10, 11), (34, 35), (34, 36)}
pool(b4.g, 23, 9, 30, 17, 401, only=LAVA, keep=CLEAR, ch="W", amp=2.2, freq=(3, 4, 7))    # two rock shelves standing in the field (pass
pool(b4.g, 12, 27, 21, 35, 402, only=LAVA, keep=CLEAR, ch="W", amp=2.2, freq=(3, 4, 7))   # S1-4c: the open lava trimmed), ragged (CS-L280)
for _ in range(4):                               # a shelf column under three rows of rock is lava (no thin stack)
    for x in range(FIELD[0], FIELD[2] + 1):
        y = FIELD[1]
        while y <= FIELD[3]:
            if g[x, y] != "W":
                y += 1
                continue
            y2 = y
            while y2 + 1 <= FIELD[3] and g[x, y2 + 1] == "W":
                y2 += 1
            if y2 - y < 2 and y > FIELD[1] and (x, y) not in CLEAR:
                g.rect(x, y, x, y2, LAVA)
            y = y2 + 1
shore(g, *FIELD, 403, keep=CLEAR | {(x + i, y + j) for x, y in PILLARS for i in (0, 1) for j in (0, 1)})  # a ragged basalt shore, cut by lava inlets (CS-L280)
limit_runs(g, 404, barrier=False, keep=CLEAR)
x0, y0, x1, y1 = FIELD                           # a scrap of shore the shelves closed off is rock
for x, y in [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if g[x, y] != "W"]:
    if not dry_crossing(g, (x, y), (10, 10), FIELD, dry="-%+_"):
        g.set(x, y, "W")
assert not dry_crossing(g, (10, 10), (34, 35), FIELD), "gurgu-b4: the lava field has a dry way across"
g.carve(7, 10, 9, 11)                            # the stone ramp from the landing onto the field
g.carve(35, 35, 37, 36)                          # the stone lip from the field into the stair hall
g.faces(2)
b4.stairs_up(3, 2, "gurgu-b3", "down")
b4.stairs_down(43, 36, "gurgu-b5", "arrival")      # walked into from the south (row 38)
for x, y in PILLARS:
    if all(g[x + i, y + j] == LAVA for i in (0, 1) for j in (0, 1)):
        b4.prop("basalt_stack", x, y, 2, 2)        # basalt pillars standing in the lava (drawn columns, no wall face)
place(b4, "brazier_tall", 39, 33)
b4.prop("scorched_bones", 7, 8, 2, 1)
b4.look(7, 8, "Bones, black and brittle, at the lip of the lava field. A melted buckle lies among them.",
        "Whoever it was chose the short way.")
for pid, x, y in [("magma_mound", 6, 6), ("obsidian_spire", 47, 5), ("fire_idol", 41, 33), ("wall_torch", 29, 5),
                  ("lava_vent", 47, 35), ("cauldron_fire", 40, 38), ("skull", 4, 8)]:
    place(b4, pid, x, y)                           # the AR props (moved from props_ar_dress/gurgu.py, CS-L263)
b4.npcs += [
    chest("maze_north", "ether", "an Ether", 26, 3),
    chest("maze_doubling", "cabin", "a Cabin", 44, 20),
    chest("maze_alcove", "hi_potion", "a Hi-Potion", 2, 14),
    chest("lava_field", "opal_helm", "an Opal Helm", 22, 24),
    chest("maze_north_west", "potion", "a Potion", 16, 3),                  # pass S1 (S1-4c): the original's size, more chests
    chest("maze_east_notch", "soft", "a Soft", 50, 11),
    chest("maze_hall_notch", "phoenix_down", "a Phoenix Down", 50, 37),
    chest("lava_field_south", "hi_potion", "a Hi-Potion", 11, 35),
    chest("maze_north_east", "antidote", "an Antidote", 37, 3),
    chest("lava_field_east", "ether", "an Ether", 34, 11),
    chest("maze_flame_shield", "flame_shield", "a Flame Shield", 31, 3),     # pass CG-2 (C5): the original's Gurgu B4 Flame Shield
]
b4.write_gurgu("Gurgu Volcano B4: the basalt maze; the short way wades the lava field, the dry way winds round it.",
               {"arrival": [3, 5], "down": [43, 38]}, table=LOWER, bg="magma_temple")

# ════════════════════════════ B5: the queen's ash court ════════════════════════════
b5 = Floor("gurgu-b5", "Gurgu Volcano B5", 34, 32, SCRIPT)
g = b5.g
g.carve(11, 3, 24, 4)                            # the stair landing (from B4) and the east gallery ...
g.carve(23, 5, 24, 7)
g.carve(3, 8, 24, 9)                             # ... back west along the court's north wall ...
g.carve(4, 10, 5, 11)                            # ... and down into its north-west corner
g.carve(4, 12, 25, 27)                           # the ash court
SHUN = {(x + dx, y + dy) for x, y in [(4, 13), (25, 13), (4, 25), (25, 25), (6, 19), (6, 20), (23, 19), (23, 20)]
        for dx in (-1, 0, 1) for dy in (-1, 0, 1)}  # the alcove mouths and the pilgrims' statues stay dry, and so do
SHUN |= {(x, 13) for x in range(4, 26)} | {(x, 14) for x in range(8, 22)}  # the court's north rows: the dry way in
for i, (x0, y0, x1, y1) in enumerate([(4, 13, 9, 18), (20, 13, 25, 18), (4, 21, 8, 27), (21, 21, 25, 27)]):
    pool(g, x0, y0, x1, y1, 501 + i, keep=SHUN)  # four lava pools, ragged (CS-L280)
limit_runs(g, 505, barrier=False, keep=SHUN)
# tranche C (CS-L264): a wall of rock across the court's south end, cleft once at the path's foot; the queen kneels
# in the cleft (met single file from the runner, rule 37) and the crystal's sanctum lies behind her
g.rect(9, 21, 20, 23, "W")
g.rect(9, 24, 9, 27, "W")
g.rect(20, 24, 20, 27, "W")
g.carve(14, 21, 14, 23)                          # the cleft
g.carve(1, 25, 3, 25)                            # the west alcove (blind)
g.carve(26, 25, 28, 25)                          # the east alcove (blind)
g.carve(26, 13, 28, 13)                          # a north-east alcove (blind)
g.carve(1, 13, 3, 13)                            # a north-west alcove (blind; pass CG-2: the Flame Armor)
g.carve(25, 3, 26, 3)                            # a notch at the east gallery's end (blind)
g.faces(2)
b5.keep([(14, 20), (14, 21), (14, 22), (14, 23), (14, 24)])
b5.stairs_up(13, 1, "gurgu-b4", "down")
ALTAR = (14, 25)                                 # the fire crystal's altar (its top-left cell)
b5.prop("altar_cold", ALTAR[0], ALTAR[1], 2, 2)
b5.patch("gurgu_b5_altar", WON, [(ALTAR[0] + i, ALTAR[1] + j) for j in (0, 1) for i in (0, 1)], ground="-",
         terrain=1, objects=[{"type": "deco", "parts": b5.art("altar_lit", 2, 2), "x": ALTAR[0], "y": ALTAR[1]}])
b5.inspect.append({"x": ALTAR[0], "y": ALTAR[1], "text": [
    {"condition": WON, "text": ["The crystal on the altar burns clear and steady, a small sun that gives light without "
                                "smoke."]},
    {"text": ["A crystal sits on the altar, dull as a coal gone cold. Something has been drinking its fire."]}]})
for x in (11, 18):
    place(b5, "brazier_tall", x, 25)
for x in (9, 20):
    b5.prop("priestess_statue", x, 12, 1, 2)
for x, y in [(6, 20), (23, 20), (11, 13)]:
    b5.prop("ash_statue", x, y - 1, 1, 2)          # pilgrims who came to the queen and stayed
b5.exit_pad(16, 26, WON, style="fire")            # CS-L344 (rule 46): once the crystal burns, a pad out to the volcano
b5.prop("offering_bowl", 16, 19)
b5.look(16, 19, "A shallow bowl of bronze at the path's edge. In it, burnt to black, something that was once a gift.",
        "Beyond it the rock closes in, and the cleft is dark.")
for pid, x, y in [("fire_idol", 17, 2), ("fire_idol", 24, 11), ("brazier_tall", 8, 11), ("wall_torch", 12, 23),
                  ("wall_torch", 17, 23), ("lava_vent", 16, 14)]:
    place(b5, pid, x, y)                           # the AR props (moved from props_ar_dress/gurgu.py, CS-L263)
b5.npcs += [
    chest("court_west", "opal_armor", "Opal Armor", 1, 25),
    chest("court_east", "hi_potion", "a Hi-Potion", 28, 25),
    chest("court_north_east", "ether", "an Ether", 28, 13),                 # pass S1 (S1-4c): the original's size, more chests
    chest("court_gallery_notch", "potion", "a Potion", 26, 3),
    chest("court_gallery_west", "soft", "a Soft", 3, 8),
    chest("court_flame_armor", "flame_armor", "Flame Armor", 1, 13),        # pass CG-2 (C6): the original's Gurgu B5 Flame Armor
    {"id": "ashen_queen", "sprite": "princess", "tint": "#b8573a", "x": 14, "y": 22, "hideIf": WON,
     "dialog": ["A woman in a scorched sun-priest's robe kneels in the cleft, her back to you. Ash settles on her "
                "shoulders and does not melt.",
                "Ashen Queen: They built this house to keep the fire. I am the fire now. Come closer and be kept."]},
]
b5.encounters_.append({
    "x": 14, "y": 22, "npc": "ashen_queen", "enemyIds": ["ashen_queen", "fire_lizard"], "flag": WON,
    "isBoss": True, "postVictoryCutscene": "fir_ashen_falls", "preBattleMusic": "tension",
    "message": "She rises, and keeps rising: six arms unfold from the robe, a serpent's coil pours out beneath it, "
               "and a salamander crawls from the altar's coals to her side."})
b5.write_gurgu("Gurgu Volcano B5: the queen's ash court; she waits in the cleft due south of the stair, before the "
               "crystal's sanctum.", {"arrival": [13, 3], "boss": [14, 20]}, table=LOWER, bg="throne_kary",
               extra={"canSave": False})
print("gurgu-b3, gurgu-b4, gurgu-b5 written")
