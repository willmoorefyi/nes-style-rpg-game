# assets-src/gen (art generation and import)

Before changing anything here, read the guide of what you touch (not all of them):

- Hero battle / field sheets (`hero_user*.py`, `puppet*.py`, `anim/<class>.yaml`, `hero_hw*`): `docs/agents/heroes.md`; pass HW: `docs/HERO_WEAPON_PLAN.md`.
- Monster sheets, rigs, MSR, sprite lint, hi-res textures, kneel, locks (`monster_*.py`, `anim/monsters/`, `kneel_*`, `sprite_lint*`): `docs/agents/monsters.md`.
- Item card pictures (`item_portrait*.py`, `portrait_cut.py`, `weapon_portrait.py`, `item_art.yaml`, `user_art/items/`): `docs/agents/item-art.md`; pass IA: `docs/ITEM_ART_PLAN.md`.
- Stages, palettes, Gemini / Bedrock rules, `selftest.py`, cutters for terrain / props / landmarks / towns: `docs/agents/art-pipeline.md` (landmarks and NPC sheets: `docs/agents/landmarks-npc-art.md`; town sheets: `docs/agents/towns.md`; site art: `docs/agents/classic-sites.md`).

Rules: run tools as `python3 -I`; approved sheets are never edited (retire before regenerating); untracked output goes under `$TF_WIP_DIR` through `wip.py`.
