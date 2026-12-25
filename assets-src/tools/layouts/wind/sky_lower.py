"""The sky castle 1F and 2F (docs/WORLD_PLAN.md 4.7, stage S28; WND-D2), original layouts -> assets-src/maps/
sky-castle-1f.yaml, sky-castle-2f.yaml.

  python3 -I assets-src/tools/layouts/wind/sky_lower.py && python3 -I assets-src/tools/build_map.py sky-castle-1f sky-castle-2f

  sky-castle-1f  the dock ring: an octagonal walk round a well of open sky, four spokes over the air to a central
                 hub whose north stair climbs to 2F's arrival island; the Mirage console's beam sets the party down
                 on the south berth (entrance `arrival`), whose tip drops back to the Mirage Tower's top; the east
                 berth holds a second stair up (to 2F's east island), three blind berths a chest each; two dock stairs off the
                 ring's south side lead down to the chandlery and the sail loft, two chests each (S1-4f)
  sky-castle-2f  the light-bridge maze: six floating islands over the sky, joined by narrow light-bridges and by
                 amber conveyor belts that carry the walker one way only (B to D, C to F, D to the stair island E, and
                 E back to C); the stair up stands on E, reached only by a belt; three blind bridge stubs hold chests;
                 a bridge east off E reaches G, the lantern island, with two more (S1-4f)

Classic pass E (CS-L300..): both floors are open to the air on `sky_tech` (the open sky `~` all round, the castle's
masonry only where a stair tower, a pier or a building stands); 2F's belts are warp pads (rule 43), one at each belt's
head, so the islands keep their one-way links.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
from common import polygon_mask  # noqa: E402
from sky_common import LOWER, Floor, chest, place  # noqa: E402

SCRIPT = "wind/sky_lower.py"


def octagon(x0: int, y0: int, x1: int, y1: int, cut: int) -> list[tuple[int, int]]:
    """An octagon on the cell box [x0, x1) x [y0, y1) with corners cut by `cut` cells (polygon_mask points)."""
    return [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1),
            (x0, y1 - cut), (x0, y0 + cut)]


# ════════════════════════════ 1F: the dock ring ════════════════════════════
f1 = Floor("sky-castle-1f", "Sky Castle 1F", 40, 44, SCRIPT, open_air=True)
g = f1.g
f1.mass(16, 10, 20, 14)                          # the hub's stair tower (its face holds the stair to 2F)
f1.mass(35, 15, 38, 19)                          # the east berth's stair tower
f1.mass(0, 32, 39, 43)                           # the south dock block: the dock stairs, the two dock rooms
outer = polygon_mask(g.w, g.h, octagon(5, 6, 35, 32, 5))
inner = polygon_mask(g.w, g.h, octagon(8, 9, 32, 29, 4))
for y in range(g.h):
    for x in range(g.w):
        if outer[y][x] and not inner[y][x]:
            g.set(x, y, "-")                     # the ring walk round the well of sky
g.carve(16, 15, 24, 23)                          # the hub
g.carve(21, 9, 22, 14, "+")                      # the north spoke (light-bridge over the sky)
g.carve(19, 24, 20, 28, "+")                     # the south spoke
g.carve(8, 18, 15, 19, "+")                      # the west spoke
g.carve(25, 20, 31, 21, "+")                     # the east spoke
g.carve(19, 32, 20, 36)                          # the south berth: the beam's landing, its tip the beam down
g.carve(35, 20, 38, 21)                          # the east berth, its stair up to 2F's east island
g.carve(20, 3, 20, 5)                            # the north berth (blind; classic pass E: from row 3, CS-L302)
g.carve(1, 18, 4, 18)                            # the west berth (blind)
g.carve(35, 26, 38, 26)                          # the south-east berth (blind)
g.carve(15, 32, 16, 35)                          # S1-4f: the south-west dock stair ...
g.carve(4, 36, 16, 42)                           # ... down to the chandlery
g.carve(23, 32, 24, 35)                          # and the south-east dock stair ...
g.carve(23, 36, 36, 42)                          # ... down to the sail loft
g.faces(2)
f1.stairs_up(17, 13, "sky-castle-2f", "arrival")
f1.stairs_up(36, 18, "sky-castle-2f", "east")
for x in (19, 20):                               # int-classic (CS-L322): the beam down to the Mirage drawn as a
    f1.pad(x, 36, "mirage-3f", "ring")           # pad on the berth's last plank (D built mirage-3f: a drop now)
f1.deco([["map_table_l", "map_table_r"]], 19, 19)  # the berth chart on the hub
for x, y in [(16, 22), (24, 22), (24, 15)]:
    f1.deco([["brazier"]], x, y)
for x in (13, 26):
    f1.statue(x, 29)
f1.npcs += [
    chest("berth_north_ring", "pro_ring", "a ProRing", 20, 3),
    chest("berth_west", "phoenix_down", "a Phoenix Down", 1, 18),
    chest("berth_southeast", "ether", "an Ether", 38, 26),
    chest("chandlery_helmet", "heal_helmet", "a Heal Helmet", 16, 37),             # pass CG-2 (C16): the original's Sky 1F
    chest("chandlery_b", "phoenix_down", "a Phoenix Down", 13, 36),
    chest("loft_sword", "bane_sword", "a Bane Sword", 23, 37),   # pass CG-2 (C17): the original's Sky 1F
    chest("loft_b", "cabin", "a Cabin", 26, 36),
]
for x, y in ((5, 41), (6, 41), (35, 41)):
    f1.deco([["crate"]], x, y)
for pid, x, y in (("light_pylon", 12, 6), ("pipes", 32, 10), ("light_pylon", 8, 27), ("console", 29, 29),
                  ("robot_husk", 21, 7)):
    place(f1, pid, x, y)
f1.npcs.append({"id": "wnd_sentry_hub", "sprite": "robot_sentry", "x": 23, "y": 17, "dialog": [   # AR: flavour only
    "The sentry's lens turns to follow you. A thin voice crackles: \"BERTH... UNASSIGNED. AWAIT... THE STEWARD.\""]})
# PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U26, U27): the original's door rooms, unlocked
f1.room("chandlery", [(4, 36, 16, 42)], [(15, 35), (16, 35)])
f1.room("loft", [(23, 36, 36, 42)], [(23, 35), (24, 35)])
# the berth's ward opens for those the console sent up (it is always open in play: mirage_ascent sets the flag before
# its warp; in assume mode it keeps S28's requirement load-bearing, proof (b))
f1.gates += [{"x": x, "y": 32, "requiredFlag": "SKY_FORTRESS_OPEN", "permanent": True,
              "message": "A ward of still air closes the berth. Only the Mirage's console can open the castle."}
             for x in (19, 20)]
f1.look(19, 19, "A chart of the castle's berths is cut into the table. Every berth is marked with a ship's name, and "
        "every name has been scratched through.")
f1.look(19, 36, "The berth ends in empty air. Far below, through the clouds, the Mirage Tower's top glints.",
        "A ring of light on the last plank hums under your feet: the console's beam, ready to set you down again.")
f1.write_sky("Sky Castle 1F: the dock ring round a well of sky; four spokes to the hub, whose stair climbs to 2F.",
             {"arrival": [19, 34], "up": [17, 16], "up_east": [37, 21]}, table=LOWER)

# ════════════════════════════ 2F: the light-bridge maze ════════════════════════════
f2 = Floor("sky-castle-2f", "Sky Castle 2F", 46, 34, SCRIPT, open_air=True)
g = f2.g
f2.mass(17, 0, 30, 3)                            # the stair island's back wall (its face holds the stair to 3F)
f2.mass(35, 0, 45, 11)                           # the lantern house round G
g.carve(3, 24, 11, 30)                           # A, the arrival island (1F's hub stair)
g.carve(34, 24, 42, 30)                          # B, the east island (1F's east berth stair)
g.carve(3, 5, 11, 12)                            # C, the north-west island
g.carve(17, 4, 30, 8)                            # E, the stair island
g.carve(29, 13, 37, 19)                          # D, the east-centre island
g.carve(16, 12, 23, 18)                          # F, the centre island
g.carve(12, 27, 33, 27, "+")                     # A - B, the long south bridge
g.carve(22, 28, 22, 31, "+")                     # ... and its blind stub
g.carve(7, 13, 7, 23, "+")                       # A - C
g.carve(8, 18, 10, 18, "+")                      # ... and its blind stub
g.carve(24, 16, 28, 16, "+")                     # F - D
g.carve(38, 14, 41, 14, "+")                     # a blind stub off D
g.carve(31, 5, 35, 5, "+")                       # S1-4f: E - G, a bridge east off the stair island ...
g.carve(36, 3, 43, 8)                            # ... to G, the lantern island (classic pass E: from row 3, CS-L302)
g.faces(2)
# the belts are pads now (rule 43, CS-L303): each at its belt's head, carrying the walker to the same far island
f2.pad(35, 24, "sky-castle-2f", "d_belt")        # B => D
f2.pad(11, 12, "sky-castle-2f", "f_belt")        # C => F
f2.pad(30, 13, "sky-castle-2f", "e_belt")        # D => E
f2.pad(17, 6, "sky-castle-2f", "c_belt")         # E => C
# a mooring post beside each pad carries its glyph (rule 21, CS-L317): a hint within reach, never the route
for x, y in ((11, 10), (29, 13), (17, 4)):
    f2.prop("mooring_post", x, y)
f2.look(11, 10, "A frayed rope hangs from the post. Glyphs on its ring say: \"The light takes you where it was "
        "sent, and never back.\"")
f2.look(29, 13, "The post's brass ring is worn bright on one side, as if many ropes were tied here. Under it: \"From "
        "here the light runs on toward the stair.\"")
f2.look(17, 4, "An empty mooring post. Scratched on it: \"This light runs back toward the west. Step on only if you "
        "mean to go.\"")
f2.stairs_down(5, 28, "sky-castle-1f", "up")
f2.stairs_down(38, 28, "sky-castle-1f", "up_east")
f2.stairs_up(21, 2, "sky-castle-3f", "arrival")
for x, y in [(4, 25), (10, 25), (34, 25), (42, 25), (17, 13), (23, 13)]:
    f2.deco([["brazier"]], x, y)
f2.npcs += [
    chest("bridge_south", "diamond_helm", "a Diamond Helm", 22, 31),
    chest("bridge_ribbon", "ribbon", "a Ribbon", 10, 18),   # pass CG-2 (C18): the original's Sky 2F Ribbon (was a Cabin)
    chest("bridge_east_opal", "opal_gauntlet", "an Opal Gauntlet", 41, 14),
    chest("lantern_a", "hi_potion", "a Hi-Potion", 37, 4),                          # S1-4f
    chest("lantern_b", "ether", "an Ether", 37, 7),
]
for pid, x, y in (("light_pylon", 40, 24), ("console", 8, 29), ("robot_husk", 4, 6), ("console", 21, 17)):
    place(f2, pid, x, y)
f2.npcs.append({"id": "wnd_sentry_east", "sprite": "robot_sentry", "x": 41, "y": 30, "dialog": [  # AR: flavour only
    "Rust has fused the sentry's joints. Somewhere inside it a gear ticks once, and stops."]})
# PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U28): the original's door rooms, unlocked
f2.room("lantern_room", [(36, 3, 43, 8)], [(35, 5)])
# a pad carries one way only: chart them before trusting one (no pad is named here)
f2.look(10, 25, "Amber light runs from pad to pad like water in a gutter. The glyphs at this brazier say: \"Each pad "
        "carries one way. The stair's island is fed from the east, and the pad that leaves it runs back toward the "
        "north-west.\"")
f2.look(34, 25, "Scratched under the brazier's rim: \"A pad does not carry you back. Look for the island that feeds "
        "the stair before you trust a bridge.\"")
f2.write_sky("Sky Castle 2F: the light-bridge maze; islands over the sky, joined by bridges and one-way pads.",
             {"arrival": [8, 26], "east": [36, 26], "up": [21, 5], "c_belt": [7, 8], "d_belt": [31, 15],
              "e_belt": [24, 6], "f_belt": [19, 15]}, table=LOWER, roots=["east", "c_belt", "d_belt", "e_belt", "f_belt"])
print("sky-castle-1f, sky-castle-2f written")
