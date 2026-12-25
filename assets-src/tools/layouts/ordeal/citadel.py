"""The Citadel of Trials (docs/WORLD_PLAN.md 4.5, stage S18; ORD-O), original layouts -> assets-src/maps/citadel-*.yaml.

  python3 -I assets-src/tools/layouts/ordeal/citadel.py && python3 -I assets-src/tools/build_map.py citadel-1f citadel-2f citadel-3f

  citadel-1f  the empty court: a stone steward kneels beside a vacant throne, holding its stone crown out in both hands;
              set the crown back on the throne (cutscene `ord_throne_wakes`, flag ORD_O_THRONE) and the arch to the west
              wing and its stair opens; an east hall with two store nooks; the one-way stair from 3F comes out in the court
  citadel-2f  the start ring round a lattice of six pads (transitions within the map): two lead on into the north hall
              with the stair up, four throw the walker back to the ring; the hall's own pad also returns to the ring
  citadel-3f  the trial hall: the arrival in the east, the guardian (dragon_zombie) far to the west inside a ring of
              statues; its fall gives the ordeal seal (`ord_seal_won`) and opens the stair behind it down to 1F

Pass S1 (S1-4d, docs/STEPS_ORIG_PLAN.md 4.2): the original's walk (the gate to the guardian 149-201 steps, the clear 251-339),
chance 8/256: 1F's approach from the gate runs east under the court and climbs into the east hall (the old gate
passage is the court's south porch); 2F's north hall and ring alcoves drawn in nearer the stairs; 3F's landing lies
beyond an east gallery that doubles back to the hall. The throne arch, the guardian and the stair behind the dais stay
where they were.

Classic pass tranche C (docs/CLASSIC_SITES_PLAN.md "Classic pass tranche C", CS-L265..CS-L267): the floors are built by
`ClassicFloor` (layouts/classic/classic_floor.py), place type `citadel` on its matched set `clt_citadel_*` (pack
`cl_citadel`): `-` the marble flags, `+` the runners (the set's kerbed ground 2), `%` the flags with its rubble decals.
Props are the Citadel pack's (`gen/approved/town/citadel_props`, cells `citadel_<piece>_<r>_<c>`, gen/citadel_art_cut.py)
and the AR sheet's. 1F's arch holds a veil of light until the throne is crowned; 2F's lattice is cut in walls of three
rows (a wall top over a 2-row face), its six rune pads are `ClassicFloor.pad` warps at the blind ends of its two rows
(the two that carry on flank the stairwell, deepest toward it, as the steward says); 3F's guardian kneels in the one
gap of a wall across the hall, met single file (rule 37), the dais, the bones and the stair down behind it.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402

NOTE = ("Concept: a citadel cut into a mountain for one purpose, to test whoever climbs it, and long empty of anyone but "
        "its stone steward and its last guardian.\n"
        "Distinct: a stone steward who holds the empty throne's crown, and the arch opens only when the throne is "
        "crowned again; the pad lattice is an open grid seen whole from the ring, its pads set in blind ends; the "
        "guardian is woken by three mummified keepers who fight beside it; a one-way stair from the trial hall back "
        "down to the court.\n"
        "Topology: 1F -> 2F (one stair; the pad lattice: 2 of 6 pads lead on) -> 3F boss, one-way stair 3F -> 1F.")
ENCOUNTERS = [{"groups": [{"id": "minotaur_zombie", "min": 1, "max": 2}], "weight": 3},
              {"groups": [{"id": "king_mummy", "min": 1, "max": 3}], "weight": 3},
              {"groups": [{"id": "medusa", "min": 1, "max": 2}], "weight": 2},
              {"groups": [{"id": "clay_golem", "min": 1}, {"id": "king_mummy", "min": 0, "max": 1}], "weight": 2},
              {"groups": [{"id": "rakshasa", "min": 1, "max": 2}], "weight": 1}]
CHANCE = 8                                    # pass S1 (S1-4d): the original's 8/256
BACKDROP = "abandoned_castle"
EXIT = ("overworld", "ord_citadel")
WON = "ORDEALS_GUARD_DEFEATED"
THRONE = "ORD_O_THRONE"
CEILING = {"from": "temple_wall_top", "hue": 20, "sat": 1.2, "shade": 0.9}   # tranche C review (CS-L281): the rock
# over the rooms is solid deep-slate stone with no tile grid, far darker than the pale marble flags, so every room's
# shape reads at a glance (the set's own ceiling is the pale gridded marble of its floor)
WALL = 1                                      # TerrainType.Wall: a patch that keeps a repainted prop's cells solid


class Floor(ClassicFloor):
    """One Citadel floor (a ClassicFloor of place type `citadel`, the `citadel` prop pack)."""

    def __init__(self, map_id: str, name: str, w: int, h: int):
        super().__init__(map_id, name, w, h, script="ordeal/citadel.py", place="citadel", exit_to=EXIT,
                         pack="citadel")
        self.mats = {**self.mats, "in_wall_top": CEILING}

    def write_citadel(self, header: str, entrances: dict, extra: dict | None = None, roots: list | None = None):
        return self.write_classic(header + "\n" + NOTE, entrances, chance=CHANCE, table=ENCOUNTERS,
                                  backdrop=BACKDROP, roots=roots, extra=extra)


def chest(cid: str, item: str, label: str, x: int, y: int) -> dict:
    return {"id": f"chest_{cid}", "sprite": "chest", "x": x, "y": y, "chestItem": item,
            "chestFlag": f"CHEST_ORD_O_{cid.upper()}", "dialog": [f"You found {label}!"]}


# ════════════════════════════ 1F: the empty court ════════════════════════════
f1 = Floor("citadel-1f", "Citadel of Trials 1F", 36, 44)
g = f1.g
g.carve(10, 8, 25, 23)                   # the court
g.carve(16, 10, 19, 23, "+")             # the faded runner to the throne
g.carve(16, 24, 19, 27)                  # the court's south porch (a dead end since pass S1)
g.carve(12, 39, 13, 43)                  # pass S1 (S1-4d): from the gate on the meadow, the approach cut in the
g.carve(12, 37, 31, 38)                  # mountain runs east under the court ...
g.carve(30, 20, 31, 36)                  # ... and climbs into the east hall from the south
g.carve(2, 6, 6, 20)                     # the west wing (behind the arch), its stair at the top
g.carve(7, 14, 9, 15)                    # the arch between the court and the west wing (gated)
g.carve(7, 7, 8, 7)                      # the west wing's cistern niche, by its stair (a dead end; pass S1-4d)
g.carve(28, 11, 32, 19)                  # the east hall
g.carve(26, 15, 27, 16)                  # court <-> east hall
g.carve(30, 8, 30, 10)                   # the east hall's north store nook (a dead end)
g.carve(33, 18, 33, 20)                  # the east hall's south store nook (a dead end)
g.carve(11, 24, 11, 26)                  # the court's south-west lamp niche (a dead end)
for x, y in [(12, 21), (13, 22), (23, 10), (24, 19)]:
    g.set(x, y, "%")
g.faces(2)
f1.keep([(x, y) for x in (7, 8, 9) for y in (14, 15)])
f1.stairs_up(3, 4, "citadel-2f", "arrival")
f1.transitions += [{"x": x, "y": 43, "targetMap": "overworld", "targetEntrance": "ord_citadel"} for x in (12, 13)]
f1.prop("throne_empty", 17, 8, 2, 2)     # the empty throne; crowned again on ORD_O_THRONE
f1.patch("ord_o_throne", THRONE, [(17, 8), (18, 8), (17, 9), (18, 9)], ground="+", terrain=WALL,
         objects=[{"type": "deco", "parts": f1.art("throne_crowned", 2, 2), "x": 17, "y": 8}])
f1.prop("light_veil", 7, 14, 1, 2, block=False)   # the veil in the arch (the gate holds it shut) ...
f1.patch("ord_o_veil", THRONE, [(7, 14), (7, 15)], ground="-")   # ... gone once the throne is crowned
for x in (12, 22):
    f1.prop("blue_banner", x, 6, 1, 2, on_wall=True)
for x in (14, 21):
    place(f1, "wall_torch", x, 7)
for x, y in [(11, 10), (24, 10), (11, 18), (24, 18)]:
    f1.prop("marble_pillar", x, y, 1, 2)
for y in (12, 16):
    f1.prop("knight_statue", 6, y, 1, 2)  # two knights flank the arch on the west wing's side
f1.prop("marble_urn", 29, 12)
place(f1, "standing_torch", 31, 11)
f1.prop("broken_statue", 3, 18)
f1.prop("trial_plaque", 20, 7, on_wall=True)
f1.prop("keeper_wraps", 28, 17, 2, 1)
f1.prop("shield_rack", 32, 9, 1, 2, on_wall=True)
for pid, x, y in [("portcullis_closed", 10, 6), ("brazier_tall", 25, 36), ("cage_floor", 17, 26)]:
    place(f1, pid, x, y)                 # the AR props (moved from props_ar_dress/citadel.py, CS-L263)
f1.npcs += [
    chest("cistern", "cabin", "a Cabin", 8, 7),
    chest("north_nook", "opal_helm", "an Opal Helm", 30, 8),
    chest("south_nook", "hi_potion", "a Hi-Potion", 33, 20),
    {"id": "stone_steward", "sprite": "king", "tint": "#9c9a94", "x": 19, "y": 9,
     "cutscene": {"id": "ord_throne_wakes", "onceFlag": "ORD_O_THRONE"},
     "dialog": [{"condition": "ORD_O_THRONE",
                 "text": ["The steward's hands are empty now, and turned palm-down toward the arch in the west.",
                          "Its hem still reads: \"Above, most runes only hand you back to the ring. The ones that "
                          "carry on lie deepest toward the stair you climbed by.\""]},
                {"text": ["A steward carved from grey stone kneels beside the empty throne, a stone crown held out in "
                          "both hands.",
                          "Words are cut into its sleeve: \"No king came back to wear it. Let the one who climbs set it "
                          "where it belongs.\"",
                          "A second line runs down the hem: \"Above, most runes only hand you back to the ring. The "
                          "ones that carry on lie deepest toward the stair you climbed by.\""]}]},
]
f1.gates += [{"x": 7, "y": y, "requiredFlag": THRONE, "permanent": True,
              "message": "A sheet of grey light fills the arch. Somewhere behind you, the empty throne waits."}
             for y in (14, 15)]
f1.write_citadel("Citadel of Trials 1F: the empty court; the crowned throne opens the arch to the west wing and its "
                 "stair.", {"arrival": [12, 41], "up": [3, 6], "chute": [21, 21]})

# ════════════════════════════ 2F: the start ring and the pad lattice ════════════════════════════
f2 = Floor("citadel-2f", "Citadel of Trials 2F", 40, 32)
g = f2.g
A, B = 20, 24                            # the lattice's two rows (3-row walls between them and the ring)
g.carve(4, 15, 35, 16)                   # the start ring: north side
g.carve(4, 28, 35, 29)                   # south side
g.carve(4, 15, 5, 29)                    # west side
g.carve(34, 15, 35, 29)                  # east side
g.carve(7, A, 32, A)                     # the lattice's north row, blind at both ends ...
g.carve(7, B, 18, B)                     # ... and its south row, blind at both ends of both halves
g.carve(21, B, 32, B)
for x in (10, 16, 23, 29):
    g.carve(x, 17, x, 27)                # its columns, ring to ring
g.carve(19, 26, 20, 27)                  # the stairwell down, cut into the ring's north wall
g.carve(16, 30, 16, 30)                  # the ring's two alcoves (dead ends), by the stair
g.carve(23, 30, 23, 30)
g.carve(8, 4, 31, 11)                    # the north hall, beyond the lattice
g.faces(2)
f2.stairs_down(19, 26, "citadel-1f", "up")             # walked into from the ring (row 28), down to 1F
f2.stairs_up(19, 2, "citadel-3f", "arrival")
for x, y in [(7, A), (32, A), (7, B), (32, B)]:
    f2.pad(x, y, "citadel-2f", "ring")   # four pads, at the lattice's outer ends, throw the walker back
f2.pad(18, B, "citadel-2f", "hall_west")  # two, flanking the stairwell, lead on into the north hall
f2.pad(21, B, "citadel-2f", "hall_east")
f2.pad(19, 11, "citadel-2f", "ring")     # the north hall's way back
for x in (11, 28):
    f2.prop("marble_pillar", x, 6, 1, 2)
f2.prop("blue_banner", 13, 2, 1, 2, on_wall=True)
f2.prop("blue_banner", 26, 2, 1, 2, on_wall=True)
f2.prop("lectern", 15, 8)
f2.look(15, 8, "A lectern of white stone. The book on it is open at a drawing of the lattice below, seen from above.",
        "Six circles are drawn on it. Two of them are inked in gold.")
f2.prop("trial_plaque", 20, 14, on_wall=True)
f2.look(20, 14, "A bronze plaque over the ring: THE WAY ON IS NOT THE WAY OUT.", "Under it, smaller: MIND THE STAIR.")
for pid, x, y in [("iron_door", 11, 2), ("candelabra", 34, 17), ("brazier_tall", 5, 17), ("wall_torch", 24, 3),
                  ("cage_floor", 26, 7)]:
    place(f2, pid, x, y)                 # the AR props (moved from props_ar_dress/citadel.py, CS-L263)
f2.prop("broken_statue", 5, 27)
f2.npcs += [
    chest("ring_west", "ether", "an Ether", 16, 30),
    chest("ring_east", "phoenix_down", "a Phoenix Down", 23, 30),
    chest("hall_west", "opal_armlet", "an Opal Armlet", 9, 5),
    chest("hall_east_zeus", "zeus_gauntlet", "a Zeus Gauntlet", 30, 5),
]
f2.write_citadel("Citadel of Trials 2F: the start ring round the pad lattice; two pads lead into the north hall.",
                 {"arrival": [19, 28], "up": [19, 4], "ring": [21, 28], "hall_west": [10, 10], "hall_east": [29, 10]},
                 roots=["hall_west"])    # the north hall is reached by pad only: a reach root

# ════════════════════════════ 3F: the trial hall ════════════════════════════
f3 = Floor("citadel-3f", "Citadel of Trials 3F", 56, 22)
g = f3.g
g.carve(9, 5, 30, 16)                    # the trial hall
g.carve(2, 9, 6, 16)                     # the dais behind the guardian's wall, the stair down at its top
g.carve(7, 10, 8, 10)                    # the one gap in the wall, where the guardian kneels
g.carve(31, 15, 52, 16)                  # the east gallery (pass S1, S1-4d): from the hall's south-east corner ...
g.carve(51, 7, 52, 14)                   # ... up its far end ...
g.carve(36, 7, 52, 8)                    # ... and back west to the landing
g.carve(34, 4, 37, 10)                   # the east landing, the stairwell down
g.carve(12, 17, 12, 19)                  # two south niches (dead ends)
g.carve(22, 17, 22, 19)
g.carve(14, 10, 29, 11, "+")             # the processional runner from the landing
g.faces(2)
f3.keep([(7, 10), (8, 10), (9, 10), (10, 10), (11, 10)])
f3.stairs_down(34, 4, "citadel-2f", "up")
f3.stairs_down(2, 9, "citadel-1f", "chute")
for t in f3.transitions[-2:]:
    t["requiredFlag"] = WON                # the stair behind the dais opens when the guardian falls
f3.prop("dragon_bones", 3, 13, 3, 2)     # the dragon's bones on the dais
for x, y in [(10, 6), (13, 6), (10, 13), (13, 13)]:
    f3.prop("knight_statue", x, y, 1, 2)  # the statues before the guardian's wall
for x in (16, 24):
    f3.prop("marble_pillar", x, 6, 1, 2)
    f3.prop("marble_pillar", x, 14, 1, 2)
f3.prop("blue_banner", 19, 3, 1, 2, on_wall=True)
f3.prop("trial_plaque", 5, 8, on_wall=True)
f3.look(5, 8, "A bronze plaque above the dais: THOSE WHO WOULD BE KNOWN, KNOW YOURSELVES FIRST.",
        "Below, scratched in a different hand: AND THEN GO DOWN.")
f3.prop("keeper_wraps", 26, 6, 2, 1)
f3.prop("keeper_wraps", 26, 14, 2, 1)
for pid, x, y in [("standing_torch", 6, 12), ("standing_torch", 51, 6), ("candelabra", 26, 4),
                  ("wall_torch", 40, 6), ("wall_torch", 15, 4)]:
    place(f3, pid, x, y)                 # the AR props (moved from props_ar_dress/citadel.py, CS-L263)
f3.npcs += [
    chest("niche_west_gauntlet", "iron_gauntlet", "an Iron Gauntlet", 12, 19),
    chest("niche_east_staff", "heal_staff", "a Heal Staff", 22, 19),   # pass CG-2 (C9): the original's Ordeals 3F
    chest("landing", "aegis_shield", "an Aegis Shield", 34, 10),
    # the keeper of the trial, a robed mummy, kneels in the wall's one gap before the dragon's bones; talking to it
    # starts the fight
    {"id": "trial_guardian", "sprite": "old_man", "tint": "#a89a78", "x": 8, "y": 10, "hideIf": WON,
     "dialog": ["A keeper in rotted robes kneels in the gap of the wall. Behind it, bones the size of a ship's ribs lie "
                "coiled on the dais.",
                "Keeper: Three of us were left to wake it. We have waited a long time for someone worth waking it for."]},
]
f3.encounters_.append({
    "x": 8, "y": 10, "npc": "trial_guardian", "enemyIds": ["dragon_zombie", "king_mummy", "king_mummy", "king_mummy"],
    "flag": WON, "isBoss": True, "postVictoryCutscene": "ord_seal_won",
    "message": "Two more keepers rise from the statues' shadows. The bones behind them unfold until a dragon's skull "
               "scrapes the vault, and a voice like wind through ribs says: Climb me."})
f3.write_citadel("Citadel of Trials 3F: the trial hall; the guardian kneels in the one gap of the wall before the "
                 "dais.", {"arrival": [35, 8], "boss": [11, 10]}, extra={"canSave": False})
print("citadel-1f, citadel-2f, citadel-3f written")
