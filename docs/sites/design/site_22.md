# Site 22, Cairnmoor (cs22, WIND, B6 hub / B7 deep), self-approved 2026-12-10

1. Concept: the barrows of the moor's old kings east of Gaia: four mounds over one moot hall, the last thane below.
2. Doors: four world doors on the moors (`wnd_cairn_1` N .. `_4` W, spots `wnd_s_cairn_1..4`), each a stair into its
   own barrow chamber (`from_n`, `from_e`, `from_s`, `from_w`) of B1.
3. Mechanic (M2, linked flags): the east and west chambers hold a ward stone and its lever (`CS22_WARD_E`, `_W`, once);
   each lights its ward lamp by the capstone in the hall (L4). The capstone's look needs both (`requiredFlags`, either
   order) and sets `CS22_CAPSTONE`; a gate on its four cells and the stair under it read the flag. The sigil stone by
   each lever is the hint (L5); the shepherd in Gaia and the north mouth's look say "both wards".
4. B1 (52x40, B6): the four chambers, four chests, the moot hall with the capstone and two ward lamps.
5. B2 (44x34, B7): the gallery of kings across the peat pools, the ossuary, four chests, the necromancer's anchor.
   B3 (44x34): the thane's hall; boss 151 Barrow Thane (death knight recoloured, 2.35) with two ghasts; three chests,
   the warlock's anchor.
6. Chests 11; boss level 28; table CAIRN_1 (B6) / CAIRN_2 (B7); backdrop evil_temple.
