"""Marsh Cave B3, the drowned barrow (docs/WORLD_PLAN.md 4.2, stage S5; ELF-D) -> assets-src/maps/marsh-cave-b3.yaml.

  python3 -I assets-src/tools/layouts/elf/marsh_b3.py && python3 -I assets-src/tools/build_map.py marsh-cave-b3

The barrow under the bog. The stair from B2's west half comes down into the flooded antechamber (south-east); the
pit from B2's ledge drops into the fallen gallery (north-east). Two ways run west: the long south passage, half drowned
in peat, to the burial gallery and its niches; or the fog-dark crypt of pillars in the middle. The burial gallery
climbs north to the bier hall (north-west), where the crown lies and its three keepers wait (piscodemon x3; the
cutscene `elf_d_crown` gives the crown). The crypt's north door leads to the vault and the embalmers' room, the
fallen gallery's way down to the ossuary (pass S1, S1-4a: FF1's size; the bier stays at (7, 4)). The whole floor is
the boss approach (`canSave: false`).

Classic pass tranche A (rule 37, CS-L22x): the bier hall is flooded. Its door opens on a strip of bank, and one
causeway of barrow stones (x 7) runs north through the black water to the bier: the keepers are met single file on
it, and the bier's carving (7, 3) behind the crown is reached only past them.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marsh_b1 import NOTE  # noqa: E402
from marsh_common import DONE, Floor, chest, dress_ar, place, talk  # noqa: E402

W, H = 60, 56
BIER = (7, 4)                          # the crown on its bier: talking to it wakes the keepers
GUARD = ["piscodemon", "piscodemon", "piscodemon"]


def build() -> Floor:
    f = Floor("marsh-cave-b3", "Marsh Cave B3", W, H, "elf/marsh_b3.py")
    g = f.g
    g.rect(44, 42, 57, 51, "-")          # the flooded antechamber (the stair from B2)
    g.rect(51, 48, 55, 50, "≈")          # its sump
    g.rect(8, 48, 43, 49, "-")           # the long south passage ...
    g.rect(16, 48, 30, 49, "w")          # ... half drowned in peat
    g.rect(4, 12, 7, 49, "-")            # the burial gallery, south to north
    for y, x0, x1 in ((16, 1, 3), (30, 1, 3), (22, 8, 10), (40, 8, 12)):
        g.rect(x0, y, x1, y, "_")        # burial niches off the gallery (dead ends)
    g.rect(2, 3, 13, 9, "≈")             # the bier hall, flooded (tranche A, rule 37) ...
    g.rect(2, 8, 13, 9, "+")             # ... but for the bank inside its door, in fog
    g.rect(BIER[0], BIER[1], BIER[0], 7, "-")   # ... and the causeway of barrow stones up to the bier
    g.rect(5, 10, 6, 11, "-")            # the bier hall's door
    g.rect(18, 18, 36, 36, "+")          # the crypt of pillars, in fog
    g.rect(8, 26, 17, 27, "-")           # crypt <-> burial gallery
    g.rect(26, 16, 26, 17, "-")          # the crypt's north door ...
    g.rect(23, 12, 29, 15, "-")          # ... to the vault (a dead end)
    g.rect(30, 13, 31, 14, "-")          # ... and on through the vault
    g.rect(32, 4, 37, 14, "-")           # ... to the embalmers' room (a dead end)
    g.line([(36, 34), (45, 34), (45, 41)], "-", width=2)   # crypt <-> antechamber
    g.rect(40, 5, 54, 15, "%")           # the fallen gallery (the pit from B2 lands here)
    g.rect(43, 8, 51, 13, "-")
    g.rect(55, 10, 57, 10, "_")          # its east niche (a dead end)
    g.line([(46, 16), (46, 24), (37, 24)], "-", width=2)   # fallen gallery -> crypt
    g.rect(48, 20, 48, 21, "-")          # off it ...
    g.rect(49, 18, 57, 31, "-")          # ... the ossuary (a dead end)
    g.rect(26, 37, 26, 41, "_")          # a dead-end drain below the crypt
    g.rect(5, 50, 5, 53, "_")            # the cist below the gallery's foot (a dead end)
    g.faces(2)
    f.stairs_up(49, 40, "marsh-cave-b2", "down")             # back up to B2's west half
    g.rect(7, 3, 8, 3, "-")              # the bier's dais, behind the crown
    f.prop("bier_crown", 7, 3, 2, 1)     # the bier (the marsh pack): the crown on it until the keepers fall ...
    f.patch("elf_d_bier_taken", DONE, [(7, 3), (8, 3)], ground="-", terrain=1,
            objects=[{"type": "deco", "parts": f.art("bier_empty", 2, 1), "x": 7, "y": 3}])   # ... then bare
    dress_ar(f, (("brazier_tall", 2, 8), ("brazier_tall", 13, 8)))   # the braziers by the door
    for x, y in ((21, 21), (33, 21), (21, 32), (33, 32)):
        f.deco([["tpillar_top"], ["tpillar_bottom"]], x, y)
    f.deco([["tpillar_broken_top"], ["tpillar_broken_bottom"]], 27, 26)
    for x, y in ((5, 14), (6, 32), (46, 50), (52, 7)):
        f.deco([["skulls"]], x, y)
    f.deco([["vines"]], 53, 40, on_wall=True)
    # tranche A: the barrow's dead in their oak coffins (lying props that block every cell; each speaks)
    for x, y in ((9, 22), (11, 40), (33, 6), (35, 6), (33, 10), (35, 10), (51, 20), (54, 20), (51, 25), (54, 25),
                 (51, 29), (24, 13)):
        f.coffin(x, y)
    f.prop("drowned_escort", 5, 21, 2, 1)
    dress_ar(f, (("sealed_coffin", 56, 41), ("cage_hanging", 20, 17), ("wall_torch", 52, 4),
                 ("wall_chains", 10, 46), ("cobweb", 36, 47), ("bone_pile", 6, 17), ("mushrooms_glow", 10, 5),
                 ("cage_floor", 48, 12)))
    f.look(56, 42, "A coffin sealed with lead, the seams black with age. Whoever sealed it did not want it opened.")
    f.look(20, 18, "An iron cage hangs from the roof on a chain gone green. Its door is open.")
    f.look(48, 13, "A cage on the floor, its bars bent outward from inside.")
    f.npcs += [
        chest("b3_niche", "scimitar", "a Scimitar", 1, 16),
        chest("b3_cist", "soft", "a Soft", 5, 53),
        chest("b3_fallen", "hi_potion", "a Hi-Potion", 57, 10),
        chest("b3_niche_south", "iron_helm", "an Iron Helm", 1, 30),     # pass S1 (S1-4a): FF1's size
        chest("b3_vault", "cabin", "a Cabin", 26, 12),
        chest("b3_drain", "antidote", "an Antidote", 26, 41),
        chest("b3_ossuary", "iron_armor", "Iron Armor", 57, 31),
        {"id": "elf_d_bier", "sprite": "none", "x": BIER[0], "y": BIER[1], "hideIf": DONE,
         "dialog": ["On the bier lies a slim crown of elven silver, green with marsh-rot."]},
        # P1-1-09 (FX-S): the last word before the keepers, on the gallery both ways to the bier hall share
        {"id": "elf_d_last_escort", "sprite": "knight", "tint": "#8fa38a", "x": 7, "y": 13, "dialog": talk(
            ["A knight of the king's escort leans on the wall, his blade notched to the hilt.",
             "\"Three keepers wait by the bier, and they strike together. Our swords alone were not enough.\"",
             "\"Let your mages cast from the first breath, fire and the white healing both, and keep potions to "
             "hand. Do not count on steel.\""],
            ["The knight has slid down the wall to rest. \"The keepers are gone? Then the king will have his "
             "crown. Go on, I will follow when I can.\""])},
    ]
    # PT3-R2 (docs/PLAYTEST_PT3_PLAN.md R1 table L6): FF1's locked room at the bottom of B3, the vault and the
    # embalmers' room behind one Mystic Key door at the foot of their passage
    f.room("vault", [(23, 12, 29, 15), (30, 13, 31, 14), (32, 4, 37, 14), (26, 16, 26, 16)], [(26, 17)])
    # PT3-R3 (PLAYTEST_PT3_PLAN.md R1 table U11, U12): FF1's door rooms, unlocked
    f.room("bier_hall", [(2, 3, 13, 9)], [(5, 10), (6, 10)])
    f.room("ossuary", [(49, 18, 57, 31)], [(48, 20), (48, 21)])
    return f


VAULT_DOOR = Floor.door_gate(26, 17, "An iron door seals the barrow's vault. Its lock is of a curious make, and "
                             "no rust has touched it.")


def main() -> None:
    f = build()
    f.inspect += [{"x": 7, "y": 3, "text": [
        "Reeds are carved along the bier's edge, and a line in the old elven hand: HE WHO RULES THE KEEP WEARS THIS, "
        "AND NO ONE ELSE.", "Someone has scratched a newer line under it, shallow and hurried: OR WHO HOLDS IT."]}]
    encounter = {"x": BIER[0], "y": BIER[1], "npc": "elf_d_bier", "enemyIds": list(GUARD), "flag": DONE,
                 "isBoss": True, "postVictoryCutscene": "elf_d_crown",
                 "message": "As your hand closes on the crown, the braziers gutter out. Three hunched shapes unfold "
                            "from the fog behind the bier, tentacles where their mouths should be, eyes like lamps."}
    f.encounters_.append(encounter)
    f.gates.append(VAULT_DOOR)
    print(f.write_marsh("b3", "Marsh Cave B3: the drowned barrow; the bier hall lies north-west of the antechamber.\n"
                        + NOTE, {"arrival": [49, 42], "pit": [47, 10], "boss": [BIER[0], BIER[1] + 3]},
                        extra={"canSave": False}))


if __name__ == "__main__":
    main()
