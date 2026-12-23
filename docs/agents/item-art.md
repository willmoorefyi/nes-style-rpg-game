# Item art (pass IA)

The pictures of the item card (shop panel, Item menu). Plan, decisions and what is still to do: `docs/ITEM_ART_PLAN.md`. Pack tools: the tools repo's `items/` (its README).

## What a picture is

Every item of `assets/data/items.yaml` gets one card-only picture in style D (detailed pixel art, about 4 screen px per art px, about 24 colours, shading). Card-only means the battle never sees it: nothing of this pass enters `weapon_shapes.yaml`, `weapons.yaml` or the `weapons-ai` atlas, and the battle tools never read `item_art.yaml`.

All 114 pictures are recorded ("Result" below) and `pending` is empty. An item whose sheet is not recorded (a new item) is listed in `pending` and shows no picture; there is no fallback to a battle weapon shape (removed after the sign-off, 2026-12-19).

## Files

| File | Holds |
|------|-------|
| `assets-src/gen/item_art.yaml` | `items.<id> = {sheet, brief}` for all 114 items (the order is the order on each sheet), `sheets.<id> = {file, sha256, boxes}` for each recorded sheet, `pending` = every id with no card-only picture yet. Written by the tool; edit only briefs and, before a sheet is recorded, an item's planned sheet. |
| `assets-src/gen/user_art/items/<sheet>.png` | The recorded renders. Never edited. |
| `assets-src/gen/portrait_cut.py` | The cut (box grown by 12 px, the pieces that touch the box, the magenta share taken out of the edge px), the page packer, the checks on one built frame, the display scale `fit_scale` (twin of `src/ui/itemDetail/portraitScale.ts`) and the contact sheet. |
| `assets-src/gen/item_portrait.py` | `record`, `build`, `check`, `selftest` (in `item_portrait_selftest.py`), `review`. |
| `assets/sprites/item-portraits-<n>.png`, `item-portraits.json` | Built. Version 3: `pages` is a list of files; `frames.<item id> = {page (index), x, y, w, h}`. A page is at most 2048 px a side and is drawn linear. |
| `src/rendering/ItemPortraits.ts` | The loader: `loadIndex()`, `has(id)`, `load(id)` (the page of that id), `frame(id)`. |
| `src/ui/itemDetail/ItemDetailCard.ts` | The card: a picture area for any item the index holds. |
| `src/scenes/itemMenu/ItemMenuPicture.ts` | The Item menu's picture under the party rows on a consumable or key-item row. |

## Commands

```bash
python3 -I assets-src/gen/item_portrait.py record <sheet> <render.png> <layout.json>
python3 -I assets-src/build_assets.py item_portraits
python3 -I assets-src/gen/item_portrait.py check      # rebuild byte for byte, built frames, item_art.yaml
python3 -I assets-src/gen/item_portrait.py selftest
python3 -I assets-src/gen/item_portrait.py review     # $TF_WIP_DIR/review/item-art/item_portraits_contact.png
```

## Recording a sheet

1. Build the pack and send it (tools repo `items/README.md`). Run `items/icheck.py` on the render; it must pass, and the picture must be the named item by eye.
2. `record`, then the `item_portraits` stage, then `check`.
3. Re-pin `FRAMES` and `PENDING` in `tests/data/itemPortraits.test.ts` (43 and 114 before any sheet; 114 and 0 now).
4. A redo goes on its own sheet id (`pi5b`) holding only the redone items; `record` moves those items' `sheet` to it. A recorded sheet is never recorded again and its file is never edited.

## Rules

- A picture keeps its own cyan (a crystal, the Warp Cube): nothing fills or flags it.
- Briefs are written from the name, description and effect fields of `items.yaml` only, one line each.
- Pictures are stored at source size on linear pages and shown at a uniform fit of at most 2x. The shop's area is 648 x 190 (raised from 150 on 2026-12-19, when 54 of the 114 were shown below 1x): 15 are below 1x, all staves and nunchaku limited by the width (lowest: heal_staff at 0.870). The Item menu's 796 x 220 area shows none below 1x (lowest: heal_staff at 1.07). Pinned in `tests/ui/ItemDetailCard.test.ts`.
- The soft cut drops an edge px that is still pink after the magenta is taken out (part transparent, R and B over 150, G under 120): it would read as a fringe (selftest: a violet and white item on magenta).
- Placeholders on the guides are flat green `#3CB043`; a brief should not ask for that green.
- The scenes fetch the index on entering (`loadIndex`) and show the open card again when it arrives; the card decides its picture area from `has(id)`, so a page load never moves the text. Scene tests pass `stubPortraits()` (`tests/helpers/portraitStub.ts`; `extra` gives a picture a chosen size, `missing` leaves ids out of the index (the only way to test an item with no picture, since every item has one), `index: false` and `loaded: false` hold back the index and the pages).
- Shop: the panel shows for every buy list and for a sell list with gear in the bag. Item menu: gear rows show the card; other rows keep the party rows and show the picture bottom-aligned in the party window, also during target choice and the Tent / Cabin confirm.

## Result (2026-12-19)

- 17 sheets recorded (pw1..pw8, pi1..pi9), 18 renders, no redo sheet. pw1 was rendered twice: the first at the old small size; then the weapon placeholders were enlarged to fill the row, so the card shows weapons near 1x.
- The boxes of defender (pw2) and great_axe (pw3) were fitted to the drawing in their layout before the sheet was recorded.
- The check thresholds in the tools repo changed: span 70 to 130 % of the placeholder, placeholder-green share 10 %.
- Built: 114 frames on three pages; `pending` is empty.
- Layout re-measured with the committed pictures and the 190 px picture area: the shop panel's worst cases with four comparison rows use 492 px (white_robe) and 460 px (ribbon, procape) of DETAIL_RECT's 536 px content.
- After the sign-off (2026-12-19): the pixel page, the battle-shape fallback (`weapon_portrait.py`, the grip-dot fill, the hard cut), the whole-number scale rule and the index fields `mode`, `src` and `artPx` were removed; the pages did not change by a byte.

## Remix gear pictures (pass RG, 2026-12-20)

- The 133 Remix gear records (80 weapons, 53 armour pieces; plan: `docs/REMIX_GEAR_PLAN.md`) live in `assets/data/remix/items.yaml`. No game code loads that file yet; `item_portrait.py` (`item_rows()`) and the tools repo's `items/icommon.py` read it beside `items.yaml`, so the pictures exist before the items do.
- Sheets `rw1`..`rw19` (weapons, at most six a sheet; three or fewer for long or chained pieces, since six-row sheets of those merged) and `ri1`..`ri6` (armour, nine a sheet), rendered with Gemini from the same packs (guide, prompt, a classic sheet as the style reference). Names were painted out and the boxes fitted to the drawings before recording, as in pass IA.
- Built: 247 frames on seven pages; `pending` is empty. `tests/data/itemPortraits.test.ts` pins 114 classic + 133 Remix; the card measures in `tests/ui/ItemDetailCard.test.ts` stay on the 114 classic items until the Remix items are in the registry (several Remix pictures, the scythes and chain weapons, will show below 1x in the shop area).
- Pass RP3 (2026-12-21): ten more records (the Labrys on `rw20`, nine armour pieces on `ri7`, drawn by ChatGPT; the Labrys's box fitted to the drawing): 143 Remix records, 257 frames, `pending` empty.
