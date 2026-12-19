# Item art (pass IA)

The pictures of the item card (shop panel, Item menu). Plan, decisions and what is still to do: `docs/ITEM_ART_PLAN.md`. Pack tools: the tools repo's `items/` (its README).

## What a picture is

Every item of `assets/data/items.yaml` gets one card-only picture in style D (detailed pixel art, about 4 screen px per art px, about 24 colours, shading). Card-only means the battle never sees it: nothing of this pass enters `weapon_shapes.yaml`, `weapons.yaml` or the `weapons-ai` atlas, and the battle tools never read `item_art.yaml`.

Until an item's sheet is recorded, a weapon shows the picture cut from its battle shape (pass ID) and any other item shows no picture.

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
3. Re-pin `FRAMES` and `PENDING` in `tests/data/itemPortraits.test.ts` (43 and 114 before any sheet; 114 and 0 at the end).
4. A redo goes on its own sheet id (`pi5b`) holding only the redone items; `record` moves those items' `sheet` to it. A recorded sheet is never recorded again and its file is never edited.

## Rules

- The grip-dot fill and the cyan check apply only to `src: shape` frames. A card-only picture keeps its own cyan (a crystal, the Warp Cube).
- Briefs are written from the name, description and effect fields of `items.yaml` only, one line each.
- Card-only pictures are soft frames on linear pages, shown at 1x to 2x of their stored size and never shrunk: items are drawn about 150 px tall, weapons at their present size.
- Placeholders on the guides are flat green `#3CB043`; a brief should not ask for that green.
- The scenes fetch the index on entering (`loadIndex`) and show the open card again when it arrives; the card decides its picture area from `has(id)`, so a page load never moves the text. Scene tests pass `stubPortraits()` (`tests/helpers/portraitStub.ts`; `extra` adds pictures the committed index does not hold yet, `index: false` and `loaded: false` hold back the index and the pages).
- Shop: the panel shows for every buy list and for a sell list with gear in the bag. Item menu: gear rows show the card; other rows keep the party rows and show the picture bottom-aligned in the party window, also during target choice and the Tent / Cabin confirm.

## Kept until the user's final sign-off

The pixel page (21 weapons at one px per art px), the whole-number scale rule of `portraitScale.ts` and its twin `fit_scale`, and their tests. They go when all 114 pictures are recorded and signed off.
