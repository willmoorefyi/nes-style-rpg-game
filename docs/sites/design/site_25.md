# Site 25, Castle Nocturne (cs25, WIND, B7), self-approved 2026-12-10

1. Concept: a ruined moon castle on a new northern isle (at least 4 cells from the seam), airship only
   (`wnd_s_nocturne_airship`); its lords drank moonlight, then blood.
2. Door: `wnd_nocturne` (the 3x3 castle icon; its empty top-right corner is crag rock) -> 1F `arrival`.
3. Mechanic (M2 toggles, linked flags): each mirror hall (2F, 4F) has two mirrors under two moon windows; a mirror
   turned (toggle, mirror / mirror on) throws a beam of moonlight over the floor (a patch per mirror, L4). The moon door
   in the north wall opens (once, `CS25_MOON_A` / `_B`) only while both of its hall's beams fall on it (its look's
   `requiredFlags`); gates on its two cells and the stair beyond read the flag. The door's words are the hint; the
   watcher in Lufenia says "both mirrors", the door's look on the isle "moonlight".
4. 1F great hall, 2F mirror hall A, 3F portrait gallery, 4F mirror hall B, 5F chapel (the necromancer's anchor), 6F
   the throne: boss 154 Lord Nocturne (vampire lord recoloured, 2.35) with two bloodbones. 16 chests; boss level 32;
   tables NOCT / NOCT_2; backdrop abandoned_castle.
