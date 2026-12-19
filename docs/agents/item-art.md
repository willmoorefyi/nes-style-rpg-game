# Item art (pass IA)

The pictures of the item card (shop panel, Item menu). Plan, decisions and what is still to do: `docs/ITEM_ART_PLAN.md`. Pack tools: the tools repo's `items/` (its README).

## What a picture is

Every item of `assets/data/items.yaml` gets one card-only picture in style D (detailed pixel art, about 4 screen px per art px, about 24 colours, shading). Card-only means the battle never sees it: nothing of this pass enters `weapon_shapes.yaml`, `weapons.yaml` or the `weapons-ai` atlas, and the battle tools never read `item_art.yaml`.

All 114 pictures are recorded ("Result" below): every frame is `src: art`, `pending` is empty and the build emits no pixel page. The fallback stays in the code until the sign-off: an item whose sheet is not recorded shows, for a weapon, the picture cut from its battle shape (pass ID), and otherwise no picture.

## Files

| File | Holds |
|------|-------|
| `assets-src/gen/item_art.yaml` | `items.<id> = {sheet, brief}` for all 114 items (the order is the order on each sheet), `sheets.<id> = {file, sha256, boxes}` for each recorded sheet, `pending` = every id with no card-only picture yet. Written by the tool; edit only briefs and, before a sheet is recorded, an item's planned sheet. |
| `assets-src/gen/user_art/items/<sheet>.png` | The recorded renders. Never edited. |
| `assets-src/gen/portrait_cut.py` | The shared cut (box grown by 12 px, the pieces that touch the box, soft or hard), the page packer, the checks on one built frame. |
| `assets-src/gen/weapon_portrait.py` | The frames cut from battle shapes (grip dot redrawn), `fit_scale`, the contact sheet. |
| `assets-src/gen/item_portrait.py` | `record`, `build`, `check`, `selftest` (in `item_portrait_selftest.py`), `review`. |
| `assets/sprites/item-portraits-<n>.png`, `item-portraits.json` | Built. Version 2: `pages` is a list of files; `frames.<item id> = {page (index), mode (px or soft), src (shape or art), x, y, w, h, artPx}`. A page holds one scale mode and is at most 2048 px a side. |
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

- The grip-dot fill and the cyan check apply only to `src: shape` frames. A card-only picture keeps its own cyan (a crystal, the Warp Cube).
- Briefs are written from the name, description and effect fields of `items.yaml` only, one line each.
- Card-only pictures are soft frames on linear pages, shown at a uniform fit of at most 2x. The aim was 1x to 2x (items drawn about 150 px tall); as recorded, the shop's 648 x 150 area shows 54 of the 114 below 1x (lowest: black_robe, 201 px tall, at 0.746), the Item menu's 796 x 220 area none (lowest: heal_staff at 1.07). Pinned in `tests/ui/ItemDetailCard.test.ts`.
- The soft cut drops an edge px that is still pink after the magenta is taken out (part transparent, R and B over 150, G under 120): it would read as a fringe (selftest: a violet and white item on magenta).
- Placeholders on the guides are flat green `#3CB043`; a brief should not ask for that green.
- The scenes fetch the index on entering (`loadIndex`) and show the open card again when it arrives; the card decides its picture area from `has(id)`, so a page load never moves the text. Scene tests pass `stubPortraits()` (`tests/helpers/portraitStub.ts`; `extra` gives a picture a chosen size, `missing` leaves ids out of the index (the only way to test an item with no picture, since every item has one), `index: false` and `loaded: false` hold back the index and the pages).
- Shop: the panel shows for every buy list and for a sell list with gear in the bag. Item menu: gear rows show the card; other rows keep the party rows and show the picture bottom-aligned in the party window, also during target choice and the Tent / Cabin confirm.

## Kept until the user's final sign-off

The pixel-page code (no frame uses it any more), the whole-number scale rule of `portraitScale.ts` and its twin `fit_scale`, and their tests (the px-page test passes over zero px frames). They go when the 114 pictures are signed off.

## Result (2026-12-19)

- 17 sheets recorded (pw1..pw8, pi1..pi9), 18 renders, no redo sheet. pw1 was rendered twice: the first at the old small size; then the weapon placeholders were enlarged to fill the row, so the card shows weapons near 1x.
- The boxes of defender (pw2) and great_axe (pw3) were fitted to the drawing in their layout before the sheet was recorded.
- The check thresholds in the tools repo changed: span 70 to 130 % of the placeholder, placeholder-green share 10 %.
- Built: 114 frames, all `src: art` and soft, on three pages; `pending` is empty.
- Layout re-measured with the committed pictures: the shop panel's worst cases with four comparison rows use 452 px (white_robe) and 420 px (ribbon, procape) of DETAIL_RECT's 536 px content.
