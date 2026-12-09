"""AR-W2: the approved town themes on the town exteriors (docs/TOWN_THEMES.md, user rulings 2026-11-21).

Each town script calls `apply(doc, town, grid)` once before it writes its source. The theme's art is the sheet
assets-src/gen/approved/town/theme_<town>.{png,json} (gen/town_theme_cut.py): every house takes roof=<theme> and a
wall style picked from its old wall colour (the theme or one of its tints), the inn its themed prefab (same 4x5
footprint, door column and sign row), named houses whole-house prefabs of the same footprint, and the set pieces are
decos. Doors, names, signs, `enter` transitions and every NPC stay as the town script made them. Exteriors only:
the shop and house interiors keep their art. Crescent's terrace rock bands become canals and their stairs bridges.
"""
from __future__ import annotations

ALPHA, WATER = {"collide": "alpha"}, {"on_water": True}
HOUSE_KEYS = ("roof", "wall", "storeys", "windows", "chimney")
# the old wall colours -> the theme's wall (base, tint 1, tint 2)
WALL_SLOT = {"plaster": 0, "white": 0, "ochre": 1, "rose": 2, "stone": 2}


def cells(name: str, w: int, h: int) -> list[list[str]]:
    return [[f"{name}_{r}_{c}" for c in range(w)] for r in range(h)]


# town: theme, its walls (base first), the house -> prefab swaps {name: (prefab, w, h, door)}, the decos
# (cells name, w, h, x, y, extra keys)
TOWNS: dict[str, dict] = {
    "cornelia": dict(theme="cor_timber", walls=["cor_timber", "cor_timber_ochre", "cor_timber_rose"],
                     drop=[("deco", 23, 46), ("flowers", 24, 49)],   # the market hall stands in for a stall
                     decos=[("cor_hall", 4, 4, 22, 46, ALPHA), ("cor_well", 2, 2, 17, 53, ALPHA),
                            ("cor_haycart", 2, 2, 42, 63, ALPHA), ("cor_board", 2, 1, 27, 61, ALPHA)],
                     # town-houses (2026-12-08): every house a bespoke building, signs drawn in the art
                     swaps={**{f"house_{n}": (f"cor_h_{n}", 5, h, 2) for n, h in (
                                ("scholar", 5), ("knight", 5), ("fisher", 4), ("farm", 4), ("weaver", 4),
                                ("gardener", 4), ("family", 4), ("apprentice", 4))},
                            **{f"house_{n}": (f"cor_h_{n}", 5, h, 2, "no_sign") for n, h in (
                                ("shrine", 5), ("tavern", 4))},
                            **{n: (f"cor_h_{n}", 5, h, 2, "no_sign") for n, h in (
                                ("weapon_shop", 5), ("armor_shop", 5), ("white_magic", 5), ("black_magic", 5),
                                ("item_shop", 4))},
                            # castles (2026-12-08): the castle's five masses, bespoke; the keep's top corners open
                            # variant C: the keep and end towers are drawn oversized (`overhang`), over the wings
                            "castle": ("cor_castle_keep", 15, 14, 7,
                                       {"open": [[i, j] for j in (1, 2, 3) for i in (*range(4), *range(11, 15))],
                                        "overhang": [1, 1]}),
                            **{f"castle_wing_{s}": ("cor_castle_wing" + ("_e" if s == "e" else ""), 10, 9, None)
                               for s in "we"},
                            **{f"castle_tower_{s}": ("cor_castle_tower" + ("_e" if s == "e" else ""), 3, 12, None,
                                                     {"overhang": [1, 1]}) for s in "we"}},
                     inn_no_sign=True),
    "pravoka": dict(theme="pra_tar", walls=["pra_tar", "pra_tar_drift", "pra_tar_red"],
                    decos=[("pra_stall", 2, 2, 23, 31, ALPHA), ("pra_cargo", 2, 1, 17, 18, ALPHA),
                           ("pra_stall", 2, 2, 21, 4, ALPHA)],
                    swaps={"pirates_den": ("pra_tavern", 5, 4, 3), "house_harbormaster": ("pra_house_a5", 5, 5, 2),
                           "house_cooper": ("pra_house_a4", 5, 4, 2),
                           # PVU (user ruling 2026-12-08): every other house a bespoke building; a shop's art draws
                           # its own picture sign, so the pasted sign is dropped
                           **{f"house_{n}": (f"pra_h_{n}", 5, h, 2) for n, h in (
                               ("chandler", 5), ("netmaker", 4), ("lighthouse", 4), ("loft", 4), ("cottage", 4),
                               ("warehouse", 4), ("storehouse", 4))},
                           **{n: (f"pra_h_{n}", 5, h, 2, "no_sign") for n, h in (
                               ("weapon_shop", 5), ("white_magic", 5), ("black_magic", 5), ("armor_shop", 5),
                               ("item_shop", 4))}},
                    inn_no_sign=True),   # PVU: the inn's art draws its own tankard sign
    "elfheim": dict(theme="elf_moon", walls=["elf_moon", "elf_moon_jade", "elf_moon_lilac"],
                    decos=[("elf_tree", 3, 4, 37, 28, ALPHA), ("elf_moongate", 2, 2, 39, 34, ALPHA),
                           ("elf_pool", 2, 1, 31, 40, ALPHA), ("elf_lamp", 1, 2, 16, 24, ALPHA),
                           ("elf_lamp", 1, 2, 24, 35, ALPHA)],
                     # town-houses (2026-12-08): every house bespoke, signs drawn in the art
                     swaps={"north_gate": ("elf_castle", 15, 10, 7),     # castles: the castle front, bespoke
                            "weapon_shop": ("elf_h_weapon_shop", 5, 5, 2, "no_sign"),
                            "armor_shop": ("elf_h_armor_shop", 5, 5, 2, "no_sign"),
                            "item_shop": ("elf_h_item_shop", 5, 5, 2, "no_sign"),
                            "white_magic": ("elf_h_white_magic", 5, 5, 2, "no_sign"),
                            "black_magic": ("elf_h_black_magic", 5, 5, 2, "no_sign"),
                            "house_scribe": ("elf_h_scribe", 5, 5, 2),
                            "house_healer": ("elf_h_healer", 5, 4, 2, "no_sign"),
                            "house_herbalist": ("elf_h_herbalist", 5, 4, 2),
                            "house_bowyer": ("elf_h_bowyer", 5, 4, 2),
                            "house_bard": ("elf_h_bard", 5, 4, 2),
                            "house_warden": ("elf_h_warden", 5, 4, 2)},
                     inn_no_sign=True),
    "melmond": dict(theme="mel_siege", walls=["mel_siege", "mel_siege_ash", "mel_siege_rot"],   # static (ruling 3)
                    decos=[("mel_barricade", 3, 2, 26, 26, ALPHA), ("mel_cross", 1, 1, 37, 31, ALPHA),
                           ("mel_stone", 1, 1, 34, 31, ALPHA), ("mel_stone", 1, 1, 31, 31, ALPHA),
                           ("mel_brazier", 1, 1, 16, 31, ALPHA), ("mel_brazier", 1, 1, 27, 11, ALPHA)],
                     # town-houses (2026-12-08): every house bespoke, signs drawn in the art
                     swaps={"weapon_shop": ("mel_h_weapon_shop", 5, 5, 2, "no_sign"),
                            "armor_shop": ("mel_h_armor_shop", 5, 5, 2, "no_sign"),
                            "white_magic": ("mel_h_white_magic", 5, 5, 2, "no_sign"),
                            "black_magic": ("mel_h_black_magic", 5, 5, 2, "no_sign"),
                            "house_unne": ("mel_h_unne", 5, 5, 2),
                            "house_healer": ("mel_h_healer", 5, 5, 2, "no_sign"),
                            "item_shop": ("mel_h_item_shop", 5, 4, 2, "no_sign"),
                            "house_vintner": ("mel_h_vintner", 5, 4, 2),
                            "house_miller": ("mel_h_miller", 5, 4, 2),
                            "house_ploughman": ("mel_h_ploughman", 5, 4, 2),
                            "house_boarded": ("mel_h_boarded", 5, 4, None)},
                     inn_no_sign=True),
    "crescent": dict(theme="cre_venice", walls=["cre_venice", "cre_venice_ochre", "cre_venice_sienna"],
                     decos=[("cre_wellhead", 1, 2, 11, 33, ALPHA), ("cre_gondola", 2, 2, 8, 10, WATER),
                            ("cre_gondola2", 1, 2, 35, 24, WATER), ("cre_gondola", 2, 2, 16, 24, WATER)],
                     materials={"bridge_v": "cre_bridge_v"},
                     # town-houses (2026-12-08): every house bespoke, signs drawn in the art
                     swaps={"weapon_shop": ("cre_h_weapon_shop", 5, 4, 2, "no_sign"),
                            "armor_shop": ("cre_h_armor_shop", 5, 4, 2, "no_sign"),
                            "item_shop": ("cre_h_item_shop", 5, 4, 2, "no_sign"),
                            "white_magic": ("cre_h_white_magic", 5, 4, 2, "no_sign"),
                            "black_magic": ("cre_h_black_magic", 5, 4, 2, "no_sign"),
                            "house_healer": ("cre_h_healer", 5, 4, 2),
                            "house_potter": ("cre_h_potter", 5, 4, 2),
                            "house_boatwright": ("cre_h_boatwright", 5, 4, 2),
                            "house_tutor": ("cre_h_tutor", 5, 5, 2),
                            "house_archivist": ("cre_h_archivist", 5, 5, 2),
                            "observatory": ("cre_h_observatory", 5, 5, 2),
                            "reading_room": ("cre_h_reading_room", 5, 4, 2),
                            "house_astronomer": ("cre_h_astronomer", 5, 4, 2),
                            "scriptorium": ("cre_h_scriptorium", 5, 4, 2),
                            "pilgrims_hostel": ("cre_h_pilgrims_hostel", 5, 4, 2),
                            "boathouse_east": ("cre_h_boathouse_east", 5, 4, None),
                            "boathouse_south": ("cre_h_boathouse_south", 5, 4, None)},
                     inn_no_sign=True),
    "lufenia": dict(theme="luf_roman", walls=["luf_roman", "luf_roman_azure", "luf_roman"],   # AR-W3, LUFENIA
                    swaps={"house_stargazer": ("luf_villa_m4", 5, 4, 2), "house_healer": ("luf_villa_t4", 5, 4, 2),
                           "white_magic": ("luf_villa_t4", 5, 4, 2), "black_magic": ("luf_villa_m4", 5, 4, 2),
                           "house_skywatch": ("luf_villa_m5", 5, 5, 2), "house_senator": ("luf_villa_t5", 5, 5, 2),
                           # town-houses (2026-12-08): the rest bespoke too (the rows show their blank street sides)
                           "house_elder": ("luf_h_elder", 8, 5, 4), "house_archive": ("luf_h_archive", 7, 5, 3),
                           "house_terrace": ("luf_h_terrace", 6, 5, 2),
                           "row_middle": ("luf_h_row_middle", 5, 4, None), "row_lower_w": ("luf_h_row_lower_w", 5, 5, None),
                           "row_lower_e": ("luf_h_row_lower_e", 6, 4, None), "row_west": ("luf_h_row_west", 5, 4, None)},
                    inn_no_sign=True,
                    decos=[("luf_cupola", 2, 1, 23, 4, ALPHA),         # the dome cap behind the elder hall's ridge
                           ("luf_forum", 2, 3, 23, 26, ALPHA),         # the forum fountain on the gate road
                           ("luf_pylon", 1, 2, 15, 24, ALPHA), ("luf_pylon", 1, 2, 32, 24, ALPHA),
                           ("luf_pylon", 1, 2, 15, 30, ALPHA), ("luf_pylon", 1, 2, 32, 30, ALPHA),
                           ("luf_pylon", 1, 2, 22, 10, ALPHA), ("luf_pylon", 1, 2, 25, 10, ALPHA),
                           ("luf_legionary", 1, 2, 19, 26, ALPHA), ("luf_legionary", 1, 2, 28, 26, ALPHA),
                           ("luf_legionary", 1, 2, 22, 32, ALPHA), ("luf_legionary", 1, 2, 25, 32, ALPHA),
                           ("luf_aqueduct", 3, 2, 27, 21, ALPHA), ("luf_aqueduct", 3, 2, 3, 17, ALPHA)],
                    # LUFENIA: the streets paved in the makers' pale sky-marble (the Sky Castle's walks, sky_common)
                    materials={"cobble": {"from": "ar_marble", "hue": 15, "sat": 0.6, "shade": 1.05}}),
    "onrac": dict(theme="onr_coral", walls=["onr_coral", "onr_coral_pink", "onr_coral_sea"],
                  decos=[("onr_netrack", 1, 2, 22, 11, ALPHA), ("onr_shells", 1, 1, 11, 25, ALPHA),
                         ("onr_lantern", 1, 2, 36, 19, ALPHA), ("onr_lantern", 1, 2, 16, 21, ALPHA)],
                     # town-houses (2026-12-08): every house bespoke, signs drawn in the art
                     swaps={"weapon_shop": ("onr_h_weapon_shop", 5, 5, 2, "no_sign"),
                            "armor_shop": ("onr_h_armor_shop", 5, 5, 2, "no_sign"),
                            "item_shop": ("onr_h_item_shop", 5, 4, 2, "no_sign"),
                            "white_magic": ("onr_h_white_magic", 5, 5, 2, "no_sign"),
                            "black_magic": ("onr_h_black_magic", 5, 5, 2, "no_sign"),
                            "house_healer": ("onr_h_healer", 5, 5, 2, "no_sign"),
                            "house_bellringer": ("onr_h_bellringer", 5, 4, 2),
                            "house_netmender": ("onr_h_netmender", 5, 4, 2),
                            "house_smoker": ("onr_h_smoker", 5, 4, 2),
                            "house_tanner": ("onr_h_tanner", 5, 4, 2),
                            "net_store": ("onr_h_net_store", 5, 4, 2),
                            "salt_store": ("onr_h_salt_store", 5, 4, 2),
                            "house_shipwright": ("onr_h_shipwright", 5, 5, 2)},
                     inn_no_sign=True),
    "gaia": dict(theme="gai_turf", walls=["gai_turf", "gai_turf_sand", "gai_turf_slate"],
                 decos=[("gai_kite", 2, 3, 7, 25, ALPHA), ("gai_flagpole", 1, 3, 17, 36, {**ALPHA, "alpha_min": 0.1}),
                        ("gai_shrine", 1, 2, 14, 6, ALPHA)],
                 # town-houses (2026-12-08): every house bespoke, signs drawn in the art
                 swaps={"weapon_shop": ("gai_h_weapon_shop", 5, 5, 2, "no_sign"),
                        "armor_shop": ("gai_h_armor_shop", 5, 5, 2, "no_sign"),
                        "item_shop": ("gai_h_item_shop", 5, 5, 2, "no_sign"),
                        "white_magic": ("gai_h_white_magic", 5, 5, 2, "no_sign"),
                        "black_magic": ("gai_h_black_magic", 5, 5, 2, "no_sign"),
                        "house_healer": ("gai_h_healer", 5, 4, 2, "no_sign"),
                        "house_windmiller": ("gai_h_windmiller", 5, 4, 2),
                        "house_ropemaker": ("gai_h_ropemaker", 5, 5, 2),
                        "house_spinner": ("gai_h_spinner", 5, 5, 2),
                        "house_beekeeper": ("gai_h_beekeeper", 5, 4, 2),
                        "house_shepherd": ("gai_h_shepherd", 5, 4, 2),
                        "house_windreader": ("gai_h_windreader", 4, 5, None)},
                 inn_no_sign=True),
}


def canals(grid) -> None:
    """Crescent: the two rock bands between the terraces (rows 10-11, 24-25, x 2..44) become canals, and the stairs
    through them bridges; the east road (rows 10-11, x 44-45) stays a road."""
    for y in (10, 11, 24, 25):
        for x in range(2, 45):
            ch = grid[x, y]
            if ch == "m":
                grid.set(x, y, "~")
            elif ch == ":" and not (y < 20 and x >= 44):
                grid.set(x, y, "=")


def apply(doc: dict, town: str, grid=None) -> dict:
    t = TOWNS[town]
    theme, walls = t["theme"], t["walls"]
    for o in doc["objects"]:
        if o["type"] == "house":
            swap = (t.get("swaps") or {}).get(o.get("name"))
            if swap:
                prefab, w, h, door = swap[:4]
                if "no_sign" in swap[4:]:            # PVU: the bespoke art draws its own sign
                    o.pop("sign", None)
                assert (o["w"], o["h"]) == (w, h), f"{town}: {o.get('name')} is not {w}x{h}"
                for k in HOUSE_KEYS:
                    o.pop(k, None)
                o.update({"type": "prefab", "prefab": prefab, "ridge_rows": 1})
                if door is None:
                    o.pop("door", None)
                else:
                    o["door"] = door                 # PT-3: the prefab's drawn door column (the den's is 3)
                continue
            o["roof"] = t.get("roof", theme)
            o["wall"] = walls[WALL_SLOT.get(o.get("wall"), 0)]
        elif o["type"] == "facade" and (o.get("name") in (t.get("swaps") or {})):
            # pass castles: a castle mass drawn whole; its gate stays a plain fade (`gate`), its open cells walkable
            prefab, w, h, door, *extra = t["swaps"][o["name"]]
            fh = sum(b["rows"] for b in o["bands"])
            assert (o["w"], fh) == (w, h), f"{town}: {o['name']} is not {w}x{h}"
            assert (o.get("door") or [door, h - 1]) == [door, h - 1] if door is not None else not o.get("door")
            for k in ("bands", "parts"):
                o.pop(k)
            o.update({"type": "prefab", "prefab": prefab, "h": h, "ridge_rows": 1, "gate": True})
            if door is not None:
                o["door"] = door
            for e in extra:
                if isinstance(e, dict):
                    o.update(e)
        elif o["type"] == "prefab" and o.get("prefab") == "inn":
            o["prefab"] = f"inn_{theme}"
            if t.get("inn_no_sign"):
                o.pop("sign", None)
    drop = set(t.get("drop", []))
    doc["objects"] = [o for o in doc["objects"] if (o["type"], o.get("x"), o.get("y")) not in drop]
    for name, w, h, x, y, extra in t["decos"]:
        doc["objects"].append({"type": "deco", "parts": cells(name, w, h), "x": x, "y": y, **extra})
    if t.get("materials"):
        doc["materials"] = {**doc.get("materials", {}), **t["materials"]}
    if town == "crescent" and grid is not None:
        canals(grid)
    return doc
