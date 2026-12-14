# Site 27, the Tusk Barrens (cs27, WIND, B7), self-approved 2026-12-10

1. Concept: the tundra east of Lufenia where mammoths graze, its frozen lake over the ice caves of the herd's king.
2. Door: `wnd_barrens` (the tusk arch, walked in from Lufenia's landing) -> the barrens' tusk gate (`arrival`).
3. M10 (herd NPCs, `MapNPC.placements`): four mammoths (sprite `mammoth`), each with four grazing cells; each entry
   picks a seeded placement that advances with the map's entry count, never on an entrance or the hero's cell; the
   solver blocks every placement at once (`siteLoad.herdBlocked`). Scenario `cs0_herd`.
4. M9 thin ice: six dark-ice cells by the frozen pool; the first step cracks one (its cracked tile a patch on its
   display flag), the second drops the party to B1 (`from_ice`). The trappers' skull by the shore is the hint; the
   trapper in Lufenia and the gate's sign say "thin ice".
5. B1: the drop's snow heap, the ice hall; the crevasse and the old rope (`CS27_ROPE`, once: crevasse / crevasse with
   rope, on both B1 and the shore): the only way back up (gate + transition on the flag). B2 the ice galleries; the
   calving ground: boss 155 Tusk King (hill gigas recoloured, 3.5, cropped) with two sabertooths. 13 chests; boss
   level 31; tables BARRENS / ICE_CAVE; backdrop ice_cave. The caves take the CS-4 frost set.
