"""Act 1's pins (docs/NATURAL_WORLD_PLAN.md 3.6.2). Derived by NW-3's `a1/world_a1_derive.py` from pass W's world;
since NW-5 (pass W's world and the derive script retired) this file is the source: edit it by hand, under review.

Act 1's pins and stamps, every cell **Cornelia-relative** (rel = p_today - (92, 111); its NW world cell is
CORNELIA_NW + rel, `worldgen.spec.world`). `TEMPLATE` is act 1's template grid from `TEMPLATE_AT` (today's outline
and its kept cells): a legend char is a kept cell (copied as is), `#` regenerated land, a space regenerated sea.
`ROADS` are routed (2.4 rule 8) through their points, each gate road starting on its gate's warp cell; `TODAY_WALKS`
is 3.6.3's feel table measured on today's ground.
"""
# flake8: noqa: E501
TEMPLATE_AT = (-34, -58)
ENTRANCES = {"cornelia": (0, 0), "cornelia_west": (-3, -2), "cornelia_east": (3, -2), "cornelia_north": (0, -5), "castle": (0, -5), "north_shore": (1, -19), "temple": (-22, -39), "a1_matoya": (16, -45), "a1_pravoka": (58, -10)}
TRANSITIONS = [
    {"x": 0, "y": -4, "targetMap": "cornelia", "targetEntrance": "castle"},
    {"x": -2, "y": -2, "targetMap": "cornelia", "targetEntrance": "west_gate"},
    {"x": 2, "y": -2, "targetMap": "cornelia", "targetEntrance": "east_gate"},
    {"x": 0, "y": -1, "targetMap": "cornelia", "targetEntrance": "south_gate"},
    {"x": -22, "y": -40, "targetMap": "temple-of-fiends", "targetEntrance": "entry"},
    {"x": 16, "y": -46, "targetMap": "matoya-cave", "targetEntrance": "arrival"},
    {"x": 58, "y": -11, "targetMap": "pravoka", "targetEntrance": "gate"},
]
GATES = [
    {"id": "a1_bridge_gate_w", "x": 1, "y": -15, "requiredFlag": "BRIDGE_BUILT", "message": [{"condition": "INTRO_COMPLETE", "text": ["The King's builders are at work on the bridge, but it isn't finished yet."]}, {"text": ["The bridge has collapsed into the sea. Only the King's builders could repair it."]}], "permanent": False},
    {"id": "a1_bridge_gate_e", "x": 2, "y": -15, "requiredFlag": "BRIDGE_BUILT", "message": [{"condition": "INTRO_COMPLETE", "text": ["The King's builders are at work on the bridge, but it isn't finished yet."]}, {"text": ["The bridge has collapsed into the sea. Only the King's builders could repair it."]}], "permanent": False},
]
OBJECTS = [
    {"type": "deco", "parts": [["city_0_0", "city_0_1", "city_0_2", "city_0_3", None], ["city_1_0", "city_1_1", "city_1_2", "city_1_3", None], ["city_2_0", "city_2_1", "city_2_2", "city_2_3", None], ["city_3_0", "city_3_1", "city_3_2", "city_3_3", None]], "x": -2, "y": -4, "offset": [24, 0], "collide": "alpha", "walk_cells": [[2, 0], [0, 2], [4, 2], [2, 3]]},
    {"type": "deco", "name": "temple", "x": -23, "y": -41, "offset": [13, 0], "collide": "alpha", "style": "brighter", "parts": [["temple_ruin_0_0", "temple_ruin_0_1", None], ["temple_ruin_1_0", "temple_ruin_1_1", None]], "walk_cells": [[1, 1]]},
    {"type": "deco", "parts": [["altar_l", "altar_r"]], "x": 22, "y": -4, "style": "stone"},
    {"type": "deco", "parts": [["tpillar_broken_top"], ["tpillar_broken_bottom"]], "x": 21, "y": -5},
    {"type": "deco", "parts": [["tpillar_broken_top"], ["tpillar_broken_bottom"]], "x": 24, "y": -5},
    {"type": "flowers", "x": 21, "y": -3},
    {"type": "flowers", "x": 24, "y": -3},
    {"type": "deco", "parts": [["bridge_gap_0_0", "bridge_gap_0_1"], ["bridge_gap_1_0", "bridge_gap_1_1"]], "name": "broken_bridge", "x": 1, "y": -17, "block": False, "on_water": True, "style": "pale_stone"},
    {"type": "deco", "parts": [["boulder"]], "x": -8, "y": 0, "collide": "alpha"},
    {"type": "deco", "parts": [["boulder"]], "x": 9, "y": -6, "collide": "alpha"},
    {"type": "deco", "parts": [["boulder"]], "x": -17, "y": 4, "collide": "alpha"},
    {"type": "deco", "name": "matoya_cave", "parts": [["cave_mouth_icon_0_0", "cave_mouth_icon_0_1"], ["cave_mouth_icon_1_0", "cave_mouth_icon_1_1"]], "x": 16, "y": -47, "offset": [-24, 0], "walk_cells": [[0, 1]]},
    {"type": "deco", "name": "pravoka", "parts": [["town_pravoka_icon_0_0", "town_pravoka_icon_0_1", "town_pravoka_icon_0_2"], ["town_pravoka_icon_1_0", "town_pravoka_icon_1_1", "town_pravoka_icon_1_2"], ["town_pravoka_icon_2_0", "town_pravoka_icon_2_1", "town_pravoka_icon_2_2"]], "x": 57, "y": -13, "walk_cells": [[1, 2]], "collide": "alpha", "on_water": True},
    {"type": "deco", "name": "lighthouse", "parts": [["lighthouse_icon_0_0", "lighthouse_icon_0_1"], ["lighthouse_icon_1_0", "lighthouse_icon_1_1"], ["lighthouse_icon_2_0", "lighthouse_icon_2_1"]], "x": 65, "y": -15, "collide": "alpha"},
    {"type": "deco", "name": "cairn", "parts": [["boulder"]], "x": 53, "y": -15},
    # PT-4 (docs/PLAYTEST_ELFHEIM_PLAN.md): Pravoka's berth, marked by two mooring posts in the water (non-blocking:
    # the ship sails past them); since PT3 R4 (docs/PLAYTEST_PT3_PLAN.md item 7) at the two ends of the harbour's mouth
    # on the channel (x 59), as every harbour's posts (`world_harbours.content`)
    {"type": "deco", "name": "pravoka_mooring", "parts": [["dock_post_icon_0_0"]], "x": 59, "y": -9, "on_water": True, "block": False},
    {"type": "deco", "name": "pravoka_mooring", "parts": [["dock_post_icon_0_0"]], "x": 59, "y": -7, "on_water": True, "block": False},
]
INSPECT = [
    {"x": 22, "y": -4, "text": ["Here lies Erdrick."]},
    {"x": 23, "y": -4, "text": ["Here lies Erdrick."]},
    {"x": 0, "y": 10, "text": ["The pier runs out into the bay. No ship calls at Cornelia while pirates rule the seas."]},
    {"x": 53, "y": -15, "text": ["Travellers have stacked stones on this saddle, one for each safe crossing.", "Someone has scratched an arrow on the topmost stone. It points down the slope, east, to the harbour."]},
]
NPCS = [
    {"id": "chest_tomb", "sprite": "chest", "x": 25, "y": -4, "chestItem": "iron_shield", "chestFlag": "CHEST_ERDRICK_TOMB", "dialog": ["You found an Iron Shield!"]},
    {"id": "bridge_worker_w", "sprite": "farmer", "x": 0, "y": -14, "showIf": "INTRO_COMPLETE", "dialog": [{"condition": "BRIDGE_BUILT", "text": ["Every stone in that span came off the old quarry road. It'll outlast the lot of us.", "North of the strait the land climbs. Keep to the open ground and you'll see the coast soon enough."]}, {"condition": "item:lute", "text": ["The King's own warriors! Then the span's waiting on nobody. Stand back a moment."]}, {"text": ["Nearly there. But the princess sent word from the castle: she has a gift for you before you cross.", "Go and see her, and the span will be ready when you're back."]}], "requiredItem": "lute", "cutscene": {"id": "a1_bridge_finished", "requiredFlag": "INTRO_COMPLETE", "onceFlag": "BRIDGE_BUILT"}},
    {"id": "bridge_worker_e", "sprite": "villager", "x": 3, "y": -14, "showIf": "INTRO_COMPLETE", "dialog": [{"condition": "BRIDGE_BUILT", "text": ["We worked by lantern three nights running. The King wanted you on your way.", "They say a harbour town lies east of the mainland's hills, under a lighthouse."]}, {"text": ["The King's orders: the north bridge before the harvest. Mind the scaffolding!"]}]},
]
VEHICLES = [
    {"type": "ship", "x": 58, "y": -9, "requiredFlag": "BIKKE_DEFEATED"},
]
SPOTS = {"a1_s_cornelia": {"at": (0, 0), "kind": "land"}, "a1_s_temple": {"at": (-22, -39), "kind": "land"}, "a1_s_temple_road": {"at": (-22, -36), "kind": "land"}, "a1_s_bridge": {"at": (1, -13), "kind": "land"}, "a1_s_bridge_foot": {"at": (1, -14), "kind": "land"}, "a1_s_north_shore": {"at": (1, -19), "kind": "land"}, "a1_s_east": {"at": (20, -1), "kind": "land"}, "a1_s_matoya": {"at": (16, -45), "kind": "land"}, "a1_s_pravoka": {"at": (58, -10), "kind": "land"}, "a1_s_pravoka_ship": {"at": (58, -9), "kind": "dock"}, "a1_s_pravoka_berth": {"at": (56, -9), "kind": "dock"}, "a1_s_airship": {"at": (1, 0), "kind": "landing"}, "a1_s_airship_se": {"at": (2, 1), "kind": "landing"}, "a1_s_temple_airship": {"at": (-16, -33), "kind": "landing"}}
BRIDGE_PATCH = [(1, -17), (2, -17), (1, -16), (2, -16), (1, -15), (2, -15)]
BRIDGE_GATE = (1, -15)
BRIDGE_FOOT = (1, -14)
NORTH_SHORE = (1, -19)
JETTY = [(0, 7), (0, 8), (0, 9)]
ALDI_SEED = (0, 10)
# PT3 R4: Pravoka's harbour (TEMPLATE, by hand; `world_harbours.HARBOURS`): the bay x 55-58, y -9..-7 open east on
# the channel, the cobble quay round its head (x 54) and along the town's waterfront (y -10), the plank pier
# PRAVOKA_QUAY into it from the head, the canonical berth PRAVOKA_DOCK under the town's gate (was (59, -9), its old
# plank quay (58, -9), (58, -8) is bay now); (58, -6) is rock, the scarp's end, so the bay is closed on the south
PRAVOKA_DOCK = (58, -9)
PRAVOKA_QUAY = [(55, -8), (56, -8)]      # PT-4's plank quay; since PT3 R4 the harbour's pier (TEMPLATE `=`)
CITY_ICON = [(-2, -4), (-2, -3), (-2, -2), (-2, -1), (-1, -4), (-1, -3), (-1, -2), (-1, -1), (0, -4), (0, -3), (0, -2), (0, -1), (1, -4), (1, -3), (1, -2), (1, -1), (2, -4), (2, -3), (2, -2), (2, -1)]
PRAVOKA_ICON = [(57, -13), (57, -12), (57, -11), (58, -13), (58, -12), (58, -11), (59, -13), (59, -12), (59, -11)]
TEMPLE_ICON = [(-23, -41), (-23, -40), (-22, -41), (-22, -40), (-21, -41), (-21, -40)]
PONDS = [(-2, -4), (-1, -4), (-2, -3), (1, -4), (2, -4), (2, -5), (3, -5), (2, -1)]
FOOTBRIDGE = [(17, -2), (18, -2)]
CITY_FOOTBRIDGE = (-2, 1)
TOMB = (22, -4)
TOMB_END = (22, -3)
BOULDERS = [(-8, 0), (9, -6), (-17, 4)]
CHANNEL = (59, -16, 63, -1)
SOUND_LINE = [(-4, -16.4), (1, -16.2), (6, -17.5), (11, -18.5), (13, -19)]   # pass S1: its west part is the temple arm's land
SPINE = [(14.8, -19.5), (17, -16), (20, -12.4), (23.5, -9.5), (27, -6.5), (29, -3.4), (31.2, -0.6)]
ROADS = [[(0, -4), (0, -5), (0, -10), (1, -10), (1, -14)], [(-5, -2), (-5, -5), (-2, -8), (3, -8), (6, -5), (6, 1), (3, 4), (0, 4)], [(-2, -2), (-3, -2), (-4, -2)], [(-6, -5), (-10, -8), (-12, -16), (-16, -26), (-20, -32), (-22, -35), (-22, -39)], [(2, -2), (3, -2), (5, -2)], [(7, -2), (16, -2), (19, -2), (20, -2), (22, -2), (22, -3)], [(0, -1), (0, 0), (0, 6)], [(0, 1), (-1, 1), (-2, 1)]]
# pass S1 (5.3.5): act 1's kept walls in TEMPLATE (rel x0, y0, x1, y1), the barriers of its approaches from the original; since PT3
# R3 only Pravoka's scarp (inside the kept harbour rectangle) and the temple hollow's floor (8 cells: its entry from
# the south-west is the temple corridor's detour, which a massif, never painted on the corridor, would open) are kept
A1_WALLS = {"a1_pravoka_scarp": [(52, -6, 57, -5)], "a1_temple_hollow": [(-23, -35, -16, -34)]}
# PT3 R3 (docs/PLAYTEST_PT3_PLAN.md item 3): the other walls are natural ranges drawn by the massif pass
# (`worldgen/massif.py`) along these rel polylines, through pass S1's corridors (a line's point is the middle of its
# old rectangle; an end at the channel or the sea runs into the water, so the core meets it): the north shore ridge
# (its pass at x 15-20, the junction of the original's three mainland ways), the vale's north wall (rounded at its east end),
# Matoya's cliffs (a horseshoe open to the south, her cave entered from the south), the spur (Cornelia - Pravoka
# rounds its foot) and the temple hollow's east wall (onto its kept floor)
A1_RANGES = {
    "a1_north_shore_ridge": [[(-6.5, -27), (0, -27.8), (6, -26.6), (11, -27.4), (14.5, -27)],
                             [(21.5, -27), (27, -26.4), (33, -27.6), (40, -26.8), (47, -27.8), (54, -26.6),
                              (61, -27.5), (66, -26.8), (71.5, -27.2)]],
    "a1_vale_wall": [[(-6.5, -33), (1, -33.8), (8, -32.6), (14, -33.6), (19, -32.4), (23, -33.6), (25.5, -33)]],
    "a1_matoya_cliffs": [[(13, -38.5), (12.6, -43), (13.2, -48), (13.8, -51.2), (16.5, -52.4), (19.2, -51.4),
                          (20.2, -47), (19.6, -42.5), (20, -38.5)]],
    "a1_spur": [[(35, -27.5), (35.6, -21), (34.4, -15), (35.4, -9.5), (35, -5.5)]],
    "a1_temple_hollow": [[(-16, -46.5), (-15.6, -42), (-16.4, -38), (-16, -34.5)]],
}
KEEP_RECTS = {"bridge": (-4, -22, 7, -13), "pravoka": (51, -16, 63, -6), "jetty": (-1, 3, 2, 11)}
# pass S1 (D-S3): the original's act-1 walks (assets/data/orig-travel.yaml, table 4.1): (from, to, the original's steps), arrival to door
ORIG_WALKS = {"cornelia south gate -> temple door": ("cornelia", "temple", 65), "cornelia south gate -> pravoka gate": ("cornelia", "a1_pravoka", 104), "cornelia south gate -> matoya door": ("cornelia", "a1_matoya", 83), "pravoka gate -> matoya door": ("a1_pravoka", "a1_matoya", 109)}
TEMPLATE = (
    "                           ooo                                                                           ",
    "                           oooo                                                                          ",
    "                           oooo                                                                          ",
    "                           ooo                                                                           ",
    "   #######################oooo #####################################################                     ",
    "   ########################ooo #####################################################                     ",
    "   ########################oooo#####################################################                     ",
    "   ########################ooo #####################################################                     ",
    "   #######################oooo #####################################################                     ",
    "   #######################oooo ###################.#################################                     ",
    "   ########################ooo #################.mmmm###############################                     ",
    "   ########################oooo#################.mmmm###############################                     ",
    "   ########################oooo#################.m.mm###############################                     ",
    "   ########################ooo #################.....###############################                     ",
    "   ####   mmmms############ooo #################f...f###############################                     ",
    "   ####  mmmmmmf##########oooo ###################f#################################                     ",
    "   #### ommmmmmmf##########ooo #####################################################                     ",
    "   #####..mmmmm..##########oooo#####################################################                     ",
    "   #####.....mm..##########ooo #####################################################                     ",
    "   #####....,....#########oooo######################################################                     ",
    "   #####....,,...##########ooo######################################################                     ",
    "   ######....,,.###########oooo#####################################################                     ",
    "   #######....,############oooo#####################################################                     ",
    "   ########mmmmmmmm########ooo######################################################                     ",
    "   ########mmmmmmmm#######oooo######################################################                     ",
    "   ########################ooo######################################################                     ",
    "   ########################oooo#####################################################                     ",
    "   ########################ooo######################################################                     ",
    "   #######################oooo######################################################################     ",
    "   #######################oooo######################################################################     ",
    "   ########################ooo###########################################################################",
    "###########################ooo###########################################################################",
    "###########################oooo#####################################################################     ",
    "###########################ooo######################################################################     ",
    "###########################ooo######################################################################     ",
    "##########################oooo######################################################################     ",
    "###########################ooofffff.......##########################################################     ",
    "###########################oooo...........##########################################################     ",
    "###########################ooooo.........o##########################################################     ",
    "##########################ooooooo.....oooo##########################################################     ",
    "###########################oooooooo==ooooo##########################################################     ",
    "###########################ooooooooooooooo###############################################          #     ",
    "###########################ooooooooooooooo###########################################fmmmoooooooooo#     ",
    "###########################ooo.oooo==oooo.###########################################fmmmoooooooooomm    ",
    "##############################.oo..,...oof###########################################.....mmmoooooomm    ",
    "                ##############.....,...fff###########################################mmmm.mmmoooooomm    ",
    "                ######################################mm#############################mmmm.mmmoooooo#     ",
    "                #####################################mmmm############################mmmm....oooooo#     ",
    "                ####################################..≈≈mm###########################.mm:::..oooooo#     ",
    "                ####################################..≈≈≈mm##########################...:oooooooooo#     ",
    "                ################,,,,,###############..rrmmm##########################...:==oooooooo#     ",
    "               ###############.,,.,...,###...######..rrrmmmm#########################...:oooooooooo#     ",
    "               ##############.,,..,....,##...######..rrrmmmmm########################.mmmmmmmoooooo#     ",
    "               ##############,,...,.≈≈..##...#####..rrrmmmmmm#########################mmmmmm             ",
    "              ##############.,..≈≈,≈≈...,########..rrrr.....m###############################             ",
    "              ##############.,..≈..rr...,########..rr...,...m###############################             ",
    "               #############.,,,,rrr,,,,,########,,==,,,,..ff###############################             ",
    "               ##########.......rr,.≈...,########..rr.ffffff################################             ",
    "               ##########.......r.,.....,#######..rrrffffff#################################             ",
    "              ###########fff#...=,,....,########..rrrff########   #####       ##                         ",
    "              ###############...r.,...,,########..rrff####        ####         #                         ",
    "              ##...###########.rr.,..,,########..rrrff##         #####         #                         ",
    "             ###...##########.rr..,,,##########..rrrff          ######         #                         ",
    "             ###...########..rr...,..#########..rrr..#         #######         #                         ",
    "              #############.rr..#.,oo    #####..rrr..#         #######         #                         ",
    "              ############.rr.#  o=oo     ####..rr..##        ########        ##                         ",
    "              ############.r.#   o=oo     ####..rr..##        #######         ##                         ",
    "              ############.oo    o=oo          oo..##        #######          ##                         ",
    "              ############       oooo           o.###        #######           #                         ",
    "             #############       oooo            ###         #######           #                         ",
    "            ##############                                   ######            #                         ",
    "            ###############                                  ######            #                         ",
    "            ################                                  ####             #                         ",
    "             ###############                                   ##                                        ",
    "             ###############                                                                             ",
    "              #############                                                                              ",
    "               #####                                                           #                         ",
    "                                                                               #                         ",
    "                                                                              ##                         ",
    "                                                                              ##                         ",
    "                                                                              ##                         ",
    "                                                                              ##                         ",
    "                                                                               #                         ",
    "                                                                               #                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
    "                                                                                                         ",
)
