# Battle background sources

The 32 source images (1536 x 1024) of `STAGES` in `assets-src/tools/stage_backgrounds.py`, the stager's default
`--src` folder. The stager scales a source to the 1920 px screen width, puts its horizon on the stage line and writes
`assets/backgrounds/<id>.webp`; it is not a build stage (run it only when a source or a horizon changes, naming the ids):

    python3 -I assets-src/tools/stage_backgrounds.py [ID ...]

They are the user's hand-made backgrounds (`docs/ART_BATTLE_PLAN.md`, "Outcome (2026-11-12)"), copied at the closeout
(2026-12-13) from `~/temp/ffgame-assets/tiles/backgrounds/hd/`. Only the files `STAGES` names are kept (33 ids, 32
files: `temple` and `evil_temple` share one). The Chaos arena's sources are one folder up (`rim-src*.png`,
`tools/stage_rim.py`).

Checked at the closeout: the 29 staged images that are committed (`assets/backgrounds/<id>.webp`; `chaos`,
`magic_forest`, `red_forest` and `town` are not, no map uses them yet) rebuild from these files byte for byte.

Provenance note (closeout): these are repaintings at 1536 x 1024, not rips, but each follows the composition of a
240 x 128 battle background of the original's GBA release that sat beside it in the old folder (compared at the closeout:
grassland by eye; every file's 30 x 16 thumbnail correlates 0.63-0.93 with one of those crops). The small originals
and the sheet they were cut from are third-party and are not kept in the repo.
