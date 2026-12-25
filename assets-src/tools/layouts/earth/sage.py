"""Sarda's cave on the coast beyond the western range (docs/WORLD_PLAN.md 4.0.1 small sites, 4.3; ERT-O) ->
assets-src/maps/sage-cave.yaml. One 20x28 map: the hermit Sarda and his two pupils in a room at the top of a
winding tide passage (pass S1, S1-4b: the original's walk in, 41-55 steps). Once VAMPIRE_DEFEATED is set his
cutscene `ert_sarda_rod` gives the `rod` (ERT_O_ROD_GIVEN); the flag check is non-load-bearing (6.3 GT-16: the cave is
behind the giant, who needs the ruby, which needs the vampire).

  python3 -I assets-src/tools/layouts/earth/sage.py && python3 -I assets-src/tools/build_map.py sage-cave

Classic pass tranche B (CS-L240+): on ClassicFloor (place type `cave_dwelling`, the dwelling set: no dwarf masonry),
dressed with the Sarda pieces of the Cavern of Earth pack (`erc_*`): driftwood shelves, the reading lectern and orb, the
pupils' copying desk, a tide pool, a window on the sea; the shelves, lectern and orb answer (rule 6).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from classic.classic_floor import ClassicFloor  # noqa: E402
from props_ar import place  # noqa: E402

NOTE = ("Concept: a hermit's sea cave above the surf of Sarda's coast, half library, half tide pool.\n"
        "Distinct: the sage reads by the light of a white orb on a sunken reading floor; drift timber shelves "
        "hold the books his two pupils copy; a tide pool where the sea once came in.\n"
        "Topology: one map, no stairs: overworld (ert_sarda) -> the tide passage -> the cave; exit south.")


def build() -> ClassicFloor:
    r = ClassicFloor("sage-cave", "Sarda's Cave", 20, 28, script="earth/sage.py", place="cave_dwelling",
                     exit_to=("overworld", "ert_sarda"), pack="erc")
    npc = lambda i, s, x, y, d, **kw: r.npcs.append({"id": i, "sprite": s, "x": x, "y": y, "dialog": d, **kw})  # noqa: E731
    g = r.g
    g.carve(2, 4, 13, 10)
    g.carve(5, 4, 10, 6, "+")                            # the reading floor
    g.line([(16, 26), (16, 21), (2, 21), (2, 15), (11, 15), (11, 11)], "-", width=2)   # pass S1: the tide passage
    g.carve(16, 27, 17, 27)
    g.carve(2, 9, 3, 10, "%")
    g.carve(6, 21, 8, 22, "%")                           # where the sea once came in
    g.faces(2)
    for x in (2, 12):
        r.prop("drift_shelf", x, 3, 1, 2, on_wall=True)
    r.prop("sea_window", 7, 2, 1, 2, on_wall=True)
    r.prop("star_chart", 4, 2, 1, 2, on_wall=True)
    r.prop("reading_orb", 9, 3, 1, 2, on_wall=True)
    r.look(9, 4, "A milk-white orb on a stand of grey stone. Its light is cool and steady.",
           "Sarda reads by nothing else; he says a flame would only flatter the page.")
    r.prop("sage_lectern", 6, 4)
    r.look(6, 4, "Sarda's great book lies open: star charts, and a page in his own cramped hand.",
           "\"The rot is the earth's fever. Burn out its cause, and the crystal below will wake.\"")
    r.prop("copy_desk", 10, 7, 2, 1)
    r.look(11, 7, "A half-copied page, held flat with pebbles. The copy is careful and the ink still wet.",
           "In the margin, small: \"Ask the master about the giant.\"")
    r.prop("tide_pool", 2, 9, 2, 1)
    r.prop("book_pile", 13, 9, block=False)
    for pid, x, y in (("skull", 8, 22), ("cobweb", 14, 19)):
        place(r, pid, x, y)
    sarda = [
        {"condition": "ERT_O_ROD_GIVEN", "text": [
            "Strike the seal in the Cavern with the rod. What sleeps under it is older than the rot, and colder.",
            "The fen-folk's wardens still watch the causeways on the wet side of the cape. Wait in their blind side till the eyes close, then go."]},
        {"condition": "VAMPIRE_DEFEATED", "text": [
            "So the thing that drank the earth's blood is dust. I felt the land breathe when it fell.",
            "But the rot runs deeper than one beast. Listen, and take what I have kept.",
            "The fen-folk's wardens still watch the causeways on the wet side of the cape. Wait in their blind side till the eyes close, then go."]},
        {"text": ["Go away. I have watched too many brave fools walk into the Cavern of Earth.",
                  "Come back when the creature that drinks the land is gone, and not before.",
            "The fen-folk's wardens still watch the causeways on the wet side of the cape. Wait in their blind side till the eyes close, then go."]}]
    npc("ert_sarda", "sage_earth", 7, 5, sarda,
          cutscene={"id": "ert_sarda_rod", "requiredFlags": ["VAMPIRE_DEFEATED"], "onceFlag": "ERT_O_ROD_GIVEN"})
    npc("ert_sarda_pupil_a", "healer", 4, 7, [
        {"condition": "ERT_O_ROD_GIVEN", "text": ["The master hasn't parted with that rod in my lifetime. Be worthy of it."]},
        {"text": ["The master speaks to the stones. Mostly they don't answer."]}])
    npc("ert_sarda_pupil_b", "townsman", 11, 9, [
        "We reached this coast before the giant blocked the tunnel. Now no one visits. You came through him?"])
    r.transitions += [{"x": x, "y": 27, "targetMap": "overworld", "targetEntrance": "ert_sarda"} for x in (16, 17)]
    print(r.write_classic(NOTE, {"arrival": [16, 26]}, chance=0, table=None, backdrop="cave", music="town"))
    return r


if __name__ == "__main__":
    build()
