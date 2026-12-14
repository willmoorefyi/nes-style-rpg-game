# Source renders of the CS-2 place-type textures

The 13 textures one folder up (`../<name>.png`, 192 px wide, recorded in `../../recipe.yaml` and cut into the CS-2
sheet by `gen/cs2_art_cut.py`) were made from Stability-on-Bedrock renders (Stable Image Ultra; the CS-2 art pack's
Bedrock first pass and its s9 wrap revision, user-approved 2026-12-06/07) and then quilted and pixelized offline.

Each texture has one provenance sidecar per source render beside it: `../<name>_<attempt>_<key>.json` (model, seed,
prompt, `prompt_sha256`, `render_sha256`), as `bedrock.py` wrote it. This folder holds those renders, one per sidecar,
under the sidecar's name: `<name>_<attempt>_<key>.png`. 29 renders, 57.1 MB.

Checked at the closeout (2026-12-13): the sha256 of every file here equals the `render_sha256` of its sidecar.

Nothing in the build reads this folder: the textures themselves are the tracked inputs of the cutter. The renders
are kept so that a texture can be re-made from its recorded source.

They were copied from `~/temp/ff-game/cs2_art_pack/bedrock/renders/`, which held 220 files (every attempt of every
piece of the pack); only the 29 that a tracked sidecar records are kept.
