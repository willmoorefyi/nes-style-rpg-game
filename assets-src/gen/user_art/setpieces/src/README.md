# Sources of `../cornelia-castle.png`

The tracked Cornelia Castle render (`assets-src/gen/user_art/setpieces/cornelia-castle.png`, variant C, 2026-12-08;
read by `gen/setpiece_user.py`) is not one render: it was composed from the two user renders kept here.

| File | What the composer takes from it |
|---|---|
| `cornelia-overlay2-3a099cbbc0de.png` | the end tower and the keep: its left 1152 x 720 px |
| `cornelia-kit2-b84de9be74f8.png` | the wing: the box (192, 264)-(672, 696), pasted at (1176, 264); the magenta streak on the roof's top course (rows 270-271) is filled from the course above / below |

The composing tool is `packs/compose_cornelia_castle.py` of the separate tools repo `terminal-fantasy-tools`
(before the closeout: `~/temp/ff-game/tools/compose_cornelia_castle.py`). It reads the two renders from the castle job
folders `cornelia-overlay2/result/` and `cornelia-kit2/result/` of its packs directory (copy these files there to
re-run it) and writes the 1680 x 720 canvas on magenta.

Checked at the closeout (2026-12-13): composing these two files gives `../cornelia-castle.png` byte for byte.

These files were copied from `~/temp/ff-game/castles/cornelia-{overlay2,kit2}/result/`. The other renders of those
job folders were superseded and are not kept here.
