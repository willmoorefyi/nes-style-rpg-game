"""Onrac's pass-TD dressing (docs/TOWN_DRESS_PLAN.md): where the new harbour props stand, by intent.

Each row is (prop id, x, y), the prop's top-left cell (sizes from approved/town/props_td.json). Nothing stands on a
lane, a door's approach, a transition, an inspect cell's approach or a pier's walk; the compiler's map checks prove
reachability and the NPC chokepoints. Placed by town_onrac.py after the theme (town_dress.place).
"""
from __future__ import annotations

# the cod-drying ground between Tar Lane and Salt Row (in place of the old fence racks), the whale-jaw arch over it
DRYING = [("onr_codrack", 4, 16), ("onr_codrack", 6, 16), ("onr_codrack", 10, 16), ("onr_codrack", 12, 16),
          ("onr_netframe", 8, 15), ("onr_fishbasket", 4, 18), ("onr_fishbasket", 14, 18), ("onr_kelpbarrel", 15, 17)]
# the north tar yard under the cliffs: tar kettles, kelp, a boat laid up for the winter, oars, the anchor
TAR_YARD = [("onr_tarpot", 7, 6), ("onr_tarpot", 18, 7), ("onr_kelpbarrel", 10, 7), ("onr_ropecoil", 14, 7),
            ("onr_rowboat", 5, 7), ("onr_anchor", 20, 4), ("onr_oars", 18, 3),
            ("onr_whalebone", 27, 4), ("onr_tarpot", 33, 6), ("onr_rowboat", 41, 7), ("onr_crabpots", 37, 7),
            ("onr_oars", 45, 4), ("onr_kelpbarrel", 25, 8)]
# the fish market by Bell Square: the stall, its baskets and an anchor by the inn yard
MARKET = [("onr_fishstall", 31, 16), ("onr_fishbasket", 33, 17), ("onr_fishbasket", 34, 18), ("onr_anchor", 37, 18),
          ("onr_buoys", 36, 16)]
# Bell Square and the lane corners: the mermaid figurehead faces the sea; pilgrim shrines at the corners (TDR: the
# shrine grew to 2x2, so three stand where four 1x1 ones did; the healer's corner had no room)
SHRINES = [("onr_figurehead", 29, 20), ("onr_shrine", 27, 25), ("onr_shrine", 26, 15),
           ("onr_shrine", 46, 9)]
# the quay yards above the shingle: nets, pots and rope by the netmender's, the stores and the tanner's
QUAY_YARD = [("onr_netframe", 17, 24), ("onr_crabpots", 12, 25), ("onr_crabpots", 13, 25), ("onr_ropecoil", 20, 26),
             ("onr_kelpbarrel", 9, 25), ("onr_netframe", 30, 25), ("onr_crabpots", 34, 25), ("onr_oars", 22, 26)]
# the shingle: boats hauled out, bollards and buoys beside both piers, pots and rope
SHORE = [("onr_rowboat", 3, 33), ("onr_rowboat", 34, 33), ("onr_bollard", 11, 33), ("onr_bollard", 14, 33),
         ("onr_bollard", 28, 33), ("onr_bollard", 31, 33), ("onr_crabpots", 16, 33), ("onr_crabpots", 26, 33),
         ("onr_ropecoil", 8, 33), ("onr_anchor", 24, 33), ("onr_buoys", 10, 33), ("onr_buoys", 32, 33)]
# the dry dock's walkways and the east shore: rope, bollards and the shipwright's anchor
DRY_DOCK = [("onr_ropecoil", 46, 24), ("onr_anchor", 46, 28), ("onr_bollard", 44, 25), ("onr_bollard", 44, 31),
            ("onr_ropecoil", 35, 24), ("onr_oars", 35, 30), ("onr_kelpbarrel", 48, 25),
            ("onr_buoys", 46, 17)]

# pass TDN (user ruling 2026-12-04): the six net heaps became three nets hung to dry on their frames (onr_netframe,
# 2x2, its base row where the heap stood): between the cod racks and in both quay yards; the tar yard's two, the
# market's and the dry dock's heaps went with no replacement, and the basket on the east yard's frame went too

# round 2 (review of the first compile): the open grass of the east tar yard, the market lawn and the quay yards
MORE = [("onr_crabpots", 36, 3), ("onr_ropecoil", 40, 5), ("onr_kelpbarrel", 44, 7), ("onr_codrack", 10, 4),
        ("onr_codrack", 40, 15), ("onr_ropecoil", 32, 27),
        ("onr_codrack", 6, 25)]

ROWS = DRYING + TAR_YARD + MARKET + SHRINES + QUAY_YARD + SHORE + DRY_DOCK + MORE
