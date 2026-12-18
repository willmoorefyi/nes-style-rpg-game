# assets-src/tools (map compiler, layouts, world generator)

Before changing anything here, read the guide of what you touch (not all of them):

- Any layout script or compiled map, deco options, props, beds: `docs/agents/maps.md`.
- The world map (`layouts/world*.py`, `world_specs/`, `worldgen/`, `terrain/`, `mode7_atlas.py`): `docs/agents/world.md`; quest data, spots and the verifier: `docs/agents/progression.md`; travel and encounter chances: `docs/agents/steps-encounters.md`.
- Classic sites (`layouts/sites/`, region `*_cs*` scripts): `docs/agents/classic-sites.md`; main-quest dungeons on `ClassicFloor` (`layouts/classic/`): `docs/agents/classic-dungeons.md`.
- Towns (`town_theme.py`, `town_dress.py`, `town_*`): `docs/agents/towns.md`.

Rules: edit the script, never the generated YAML; run as `python3 -I`; re-running a script must leave `git diff --exit-code assets-src/maps` clean.
