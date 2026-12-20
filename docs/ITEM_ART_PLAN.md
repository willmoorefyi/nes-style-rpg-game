# Item art (pass IA): plan

Approved by the user on 2026-12-18 after two plan reviews. This document is the plan as approved, with the second review's edits and the user's decisions folded into the body. The working guide for agents is `docs/agents/item-art.md`.

## 1. Goal

The user (2026-12-18), after accepting the item detail card (pass ID, merged): "we'll generate higher resolution images for everything, including the old weapons and other things (potions, armor, etc) so the item sheet doesn't look so barren in the shop."

The pass draws a card picture for every item of `assets/data/items.yaml`: 43 weapons, 45 armour, 9 consumables and 17 key items, 114 pictures in all.

Rulings carried over from earlier passes: renders come from the ChatGPT web UI through the user's Chrome (new chats in the "game" project, one browser session, never bringToFront, stop on a sign-in or a usage limit); sources are retired, never deleted; approved sheets are never edited; a nunchaku is shown laid out straight.

## 2. Facts at the start of the pass

- The card (`src/ui/itemDetail/ItemDetailCard.ts`) kept a picture area only for a weapon. The pictures were two pages: a pixel page (21 weapons from sheets w1 to w4, drawn at whole-number scales, `src/ui/itemDetail/portraitScale.ts`) and a soft page (22 weapons from w5 to w8b), with an index of exactly two pages (version 1), the loader `src/rendering/WeaponPortraits.ts` and the tool `assets-src/gen/weapon_portrait.py` (429 lines; stage `weapon_portraits`). Picture area: 648 x 150 in the shop, 796 x 220 in the Item menu (the tool said 832, which was wrong).
- The portrait tool cut the `shape` row of `weapons.yaml` (both nunchaku forced to `nunchaku_snap`). `weapon_cut.py record` names shapes through its `NAMES` table and writes `weapon_shapes.yaml` `shapes.<name>`: recording a new sheet with a label such as `LONG SWORD` would overwrite the battle shape and move the size reference of 10 other weapons.
- Every weapon sheet so far (w1 to w8b) was drawn to the same budget: 8 screen px per art px (w3: 6), no anti-aliasing asked, at most 10 colours. The newer 22 look smoother but hold no more detail than the older 21.
- Battle: the overlay atlas `weapons-ai` is cut from the same sheets; the nunchaku is five frames (the two-stick renderer takes its stick from `wind`); ruling U1 of D-HW46 keeps the iron nunchaku a recolour in battle; axes and hammers are cut at 1.5x.
- D-HW46 took 7 renders for 4 sheets (0.75 redos per sheet). ChatGPT kept each weapon in place because each row held a drawing to replace, with its name beside it.
- Shop: an item shop showed no panel while buying; consumables reached the card only on a sell list. Item menu: the card was hidden for anything that is not gear; `ItemMenuScene.ts` was 237 of 250 lines.
- Items: body armour 20, shields 9, helmets 8, hands 8; consumables 9; key items 17 (never sold; one is called `rod`, like a weapon shape).

## 3. Design

### 3.1 Card pictures are their own art, separate from the battle weapons

All pictures of this pass are card-only: they are recorded in a new file and never enter `weapon_shapes.yaml`, `weapons.yaml` or the battle atlas. The heroes' weapons in battle do not change. This removes every constraint the battle format put on the drawing (art-pixel grid, 10 colours, grip dot, size envelope), which is what lets the pictures be more detailed.

### 3.2 Detail level: style D

The user chose style D for all 114 pictures: detailed pixel art at about 4 screen px per art px (twice the detail of the present sheets each way), about 24 colours per item, shading and highlights, a dark outline. The grain and colour figures are descriptions for the prompt and are judged by eye, not measured. Because the 22 newer weapons would otherwise be the odd ones out, they are redrawn too.

On-card scale: every picture is shown at 1x to 2x of its stored size and never shrunk. An item is drawn to a placeholder 150 px tall, so an item stored at about 150 px shows at 1x in the shop (150 px area) and up to 1.47x in the Item menu (220 px). Weapons keep their present size (about 280 x 90, shown at 1.67x to 2x). On screen style D is then 4 to 8 screen px per art px.

All card pictures of this pass use the soft cut (no grid or palette reduction) and go on linear pages. A scale mode belongs to a page.

### 3.3 Sheets

One file per sheet, 1536 x 1024, flat magenta. Every cell or row holds a placeholder to replace and the item's name beside or above it (the D-HW46 lesson). Every placeholder is flat mid green (#3CB043), so no 8 px grain of an old drawing can be copied and a placeholder left in a render can be measured.

- Weapon sheets, rows: up to 6 rows. Each row's box holds the solid green silhouette of the weapon's present card picture (so pose, length and place are kept), its name to the right. No grip dot.
- Item sheets, 3 x 3 grid: 9 cells of 512 x 341. Each cell has a 40 px name strip at its top and, at least 24 px below it (the cut grows a box by 12 px), a box holding a green hatched silhouette of the kind (bottle, hut, body armour, robe, shield, helmet, glove, ring, generic object), 150 px tall and centred. The cell borders are not drawn (the prompt says no frames).

| Sheet | Contents |
|---|---|
| pw1 | small_knife, large_dagger, short_sword, long_sword, rapier, sabre |
| pw2 | katana, masamune, giant_sword, sun_blade, defender, excalibur |
| pw3 | hand_axe, great_axe, light_axe, hammer, thor_hammer, staff |
| pw4 | cat_claw, wooden_nunchaku, iron_nunchaku (each its own drawing, laid out straight) |
| pw5 | iron_sword, mythril_sword, coral_sword, flame_sword, ice_brand, were_sword |
| pw6 | falchion, scimitar, dragon_sword, rune_sword, vorpal_sword, bane_sword |
| pw7 | mythril_knife, rune_knife, silver_axe, mythril_hammer, dragon_claw (one spare row) |
| pw8 | power_staff, iron_staff, wizard_staff, heal_staff, mage_staff |
| pi1 | the 9 consumables |
| pi2, pi3, pi4 | body armour (7, 7, 6) |
| pi5 | the 9 shields |
| pi6 | the 8 helmets |
| pi7 | the 8 hands items |
| pi8, pi9 | key items (9, 8) |

17 sheets. Items of one slot share a sheet so scale and view agree. The style reference attached to a prompt is an accepted sheet of the same kind once one exists (pi1 for item sheets, pw1 for weapon sheets); the pilot sheets carry the style in words only.

### 3.4 Briefs and the record file

`assets-src/gen/item_art.yaml` (tracked):

```
sheets:
  pi1:
    file: user_art/items/pi1.png
    sha256: ...
    boxes: {potion: [x0, y0, x1, y1], ...}
items:
  potion: {sheet: pi1, brief: "small round glass flask of red liquid, cork stopper"}
pending: [ ...item ids with no card-only picture yet... ]
```

- Keys are item ids (so the key item `rod` and the weapon shape `rod` never meet).
- `record <sheet> <render> <layout.json>` copies the render to `user_art/items/`, writes its sha256 and boxes; the cut refuses a file whose sha256 differs.
- A redo sheet (`pi5b`) holds only the redone items; recording it moves those items' `sheet` to it. The first sheet stays in place (retired in the sense that nothing reads those cells). A recorded sheet is never recorded again.
- A weapon whose sheet is recorded takes its card picture from there; otherwise from its battle shape as before. The battle tools never read this file.
- Briefs: one line per item (material, colours, the one feature that tells it from its neighbours), written from the `name`, `description` and effect fields of `items.yaml` only.
- `pending` lists every item with no card-only picture yet: all 114 at the start, none at the end.

### 3.5 Tools and code

Tools repo, folder `items/` (not `hw/`): `ilayout.py` (guide image and layout for either sheet kind from `item_art.yaml`), `iprompt.py` (the prompt file per sheet: plain markdown, no hard wraps), `icheck.py` (the render checks of 3.6, run before `record`). The web-UI helpers `hw/webui/classes/mkfix.py --new` and `mkjob.py` are used as they are. Packs, guides, prompts and renders: `$TF_WIP_DIR/packs/item-art/`; review pages: `$TF_WIP_DIR/review/item-art/`.

Game repo:

- `assets-src/gen/portrait_cut.py` holds the shared cut. `weapon_portrait.py` is kept as the source of frames from battle shapes, cut down to that. `item_portrait.py` holds record, the `item_art.yaml` frames, the pages, build, check, selftest and review. Each file is under 250 lines and pinned in `tests/data/fileCeilings.test.ts`. The Item menu's picture area in the tool is corrected to 796.
- The grip-dot fill and the cyan check run only on frames cut from battle shapes, never on `item_art.yaml` frames. Selftest: a cyan item (a synthetic crystal) comes through unchanged.
- Built art: `assets/sprites/item-portraits-<n>.png` pages (each at most 2048 x 2048, about 3 pages) and `item-portraits.json` (`version: 2`, `pages: string[]`, each frame names its page and its scale mode). The weapon pages and index are folded into it; the stage is renamed `item_portraits`.
- Loader `src/rendering/ItemPortraits.ts` (replaces `WeaponPortraits.ts`). The index is small and is fetched when a shop or the Item menu is entered, before the first card is shown; each page is loaded only when a card needs a frame on it.
- `ItemDetailCard`: a picture area for any item with a frame. The area is decided from the index, so nothing moves when a page loads. An item without a frame (still in `pending`) gets no area.
- Shop (decision B2): the panel also shows while buying in an item shop (picture and title; the description stays on the help bar).
- Item menu (decision B3): on a consumable or key-item row the party rows stay and the picture is drawn in the lower part of the right-hand window (area 796 x 220, bottom-aligned, below the result line). The picture stays during target choice and the Tent / Cabin confirm: the party rows and the result line end near y 228 of the window's 804 px content, so a 220 px picture at the bottom meets neither them nor the confirm box. It is a separate small view (`src/scenes/itemMenu/ItemMenuPicture.ts`), not a mode of `ItemDetailCard`. `ItemMenuScene.ts` changes by a few lines only: it shows the picture view on non-gear rows; the gear behaviour is unchanged.
- After the user's final sign-off only: the pixel page, `portraitScale.ts`'s whole-number rule and its Python twin `fit_scale`, and their tests (among them the pixel page's binary-alpha test) are removed, and the "Weapon portraits" entry of `docs/agents/heroes.md` is reduced to a pointer at `docs/agents/item-art.md`. Sheets w1 to w4 stay: the battle atlas reads them.

Tests that change (each named in its commit): `tests/ui/ItemDetailCard.test.ts` (the no-picture test; the test that the area is kept while the pages load, rewritten for the index; the px-page scale test); `tests/data/weaponPortraits.test.ts` (renamed `itemPortraits.test.ts`); `tests/data/weaponPortraitsRebuild.test.ts` (renamed `itemPortraitsRebuild.test.ts`, calling the new tool, in `tests/tiers.ts`); `tests/helpers/portraitStub.ts`; `tests/scenes/ShopDetailPanel.test.ts` (the item shop's panel while buying; the Potion row; the worst-case fit, re-measured for the longest armour cards with a picture: `white_robe`, `ribbon`, `procape` with four comparison rows inside 536 px); `tests/scenes/ItemMenuScene.test.ts` (the consumable and key-item rows); `docs/agents/field-engine.md`.

The frame test: every item of `items.yaml` has a frame or is in `pending`; a card-only frame may not be in `pending`; the number of frames is asserted (43 at the start, rising with each recorded sheet, 114 at the end with `pending` empty).

### 3.6 Checks per render (before it is recorded)

Measured by `items/icheck.py`, each cell cut as the game cuts it:

1. Item sheets: each box holds a drawing of at least 2,000 non-background px whose height or width is 80 % to 110 % of the placeholder's, and no drawing crosses into a neighbour's box.
2. No part-transparent pink pixel after the cut (alpha < 255 and R > 150, B > 150, G < 120). No placeholder left: a cell fails if more than 1 % of its cut pixels are within 30 (RGB distance) of the placeholder green.
3. The name strips are outside every cut.
4. Weapon sheets: checks 2 and 3; each drawing's length is within 15 % of its placeholder's; and at least 35 % of the box's non-background pixels differ from the guide by more than 40 (RGB distance). A row under that is a copy of the placeholder and is redone.

By eye (listed in the review notes, not automated): each picture is the item its name says (a swap passes every measured check); two items of one sheet are not confusable at shop size; the style is style D. They are checked on a contact sheet at shop display size on the window blue, with the names.

A failed picture goes to a redo sheet; at most two redo rounds per sheet, then the best attempt is kept and listed for the user.

## 4. Order and review

1. Tooling for sheets, record, cut and the card (no renders): the code and test changes of 3.5 except the removals, with `pending` holding every id.
2. Pilot, 2 renders: pw1 and pi1 in style D. A contact sheet and screenshots (weapon shop, item shop buying, Item menu) go to the user. Nothing else is rendered before the user has seen them.
3. Weapons pw2 to pw8.
4. Armour pi2 to pi7.
5. Key items pi8, pi9.
6. Final contact sheet to the user; then the removals of 3.5, docs, `npm run play`, merge to `mainline` (not pushed).

## 5. Render count

17 first renders. At the D-HW46 rate of 0.75 redos per sheet, about 30 renders. The grid format is new, so the pilot also measures its redo rate; if a 3 x 3 sheet comes back with small or swapped pictures twice, item sheets drop to 6 per sheet (about 5 more sheets). A usage limit stops the run and is reported; the run resumes from the next unrecorded sheet.

## 6. The user's decisions (2026-12-18)

- B1 Detail level: style D for everything, chosen outright (no two-style pilot). The 22 newer weapons are redrawn too. All weapon placeholders are flat green silhouettes.
- B2 Item shops: yes, the picture panel shows while buying in item shops too.
- B3 Item menu on potions and key items: yes, the party rows are kept and the picture is drawn below them.
- B4 Battle weapons: left as they are. Redrawing them is a separate job with every hero's grip to re-check.
- B5 Key items: yes, last.
- B6 Review: the user reviews the pilot and the final contact sheet; in between sheets are approved against 3.6 and anything doubtful is listed.

## 7. Not in this pass

Battle weapon art; the Equip menu and the battle Item command; pictures for spells; the 22 Remix weapons.

## 8. Review history

The first review (verdict: revise, 17 findings) led to the card-only route (3.1, 3.4), the item shop panel (B2), a stated resolution target (3.2), placeholders and names on every sheet (3.3), measurable checks (3.6), the render count (section 5), the generalised index, loader and pages, the named tests and the `pending` list (3.5), the 796 px correction and the Item menu picture (B3). The second review (approve with minor edits) added the on-card scale rule, the cyan rule for card-only frames, the index fetched on entering a scene, the unchanged-placeholder check, the green placeholders, the separate Item menu view and the file split.

## 9. Step 1 as built (2026-12-18)

Differences from the text above, each small:

- The selftest of `item_portrait.py` is its own file, `assets-src/gen/item_portrait_selftest.py`, so that every file stays under 250 lines. It is pinned with the other three.
- Each frame of `item-portraits.json` also carries `src` (`shape` or `art`), so the built-page checks know which frames had a grip dot.
- `pending` and the frame test: a weapon is in `pending` until its own picture is recorded and meanwhile still shows its battle shape. So the rule tested is "pending exactly while the frame is not card-only", with 43 frames and 114 pending ids at the start.
- Shop: the panel is shown for every buy list (any shop with stock). A sell list keeps the old rule (the panel when the bag holds gear), so a bag of only potions still sells without a panel. Whether to show it there too is open for the pilot review.
- The scenes fetch the index on entering and show the open card again when it arrives. On the very first Item menu of a session the card can therefore be laid out once more a moment after it opens; later openings know the index at once.
- `iprompt.py` writes `PROMPT.md` into the sheet's pack folder (the folder names the sheet).

## 10. Result (2026-12-19)

All 114 pictures are recorded: 17 sheets (pw1..pw8, pi1..pi9), 18 renders, no redo sheet.

- pw1 was rendered twice. The first render was at the old small size; the weapon placeholders were then enlarged to fill the row, so the card shows weapons near 1x, and the second render was recorded.
- The boxes of defender (pw2) and great_axe (pw3) were fitted to the drawing in their layout before the sheet was recorded.
- The check thresholds in the tools repo changed: the span of a drawing is 70 to 130 % of its placeholder, the placeholder-green share 10 %.
- The soft cut (`portrait_cut.py`) now drops an edge px that is still pink after the magenta is taken out (a violet item on magenta); the selftest has the case.
- Built: 114 frames, all `src: art` and soft, on three pages; `pending` is empty and no frame is on a pixel page. The frame test pins 114 and 0; tests that need an item without a picture use a stub index that lacks the id (`missing` of `tests/helpers/portraitStub.ts`).
- Layout, re-measured with the committed pictures: the shop panel's worst cases with four comparison rows use 452 px (white_robe) and 420 px (ribbon, procape) of the 536 px content. The picture area is a fixed 150 px, so a taller picture is shrunk to it: 54 of the 114 are shown below 1x in the shop (lowest: black_robe, 201 px tall, at 0.746); none in the Item menu (lowest: heal_staff at 1.07). This differs from the "never shrunk" aim of 3.2 and is open for the sign-off.
- Done after the sign-off (2026-12-19): the shop's picture area was raised from 150 to 190 px (15 of the 114 are now below 1x, all width-limited staves and nunchaku, lowest heal_staff at 0.870; the panel's worst case is 492 of 536 px), and the removals of 3.5 were made, together with the battle-shape fallback that fed the pixel page (`weapon_portrait.py`, the grip-dot fill, the hard cut) and the index fields `mode`, `src` and `artPx` (index version 3). The pages did not change by a byte.
