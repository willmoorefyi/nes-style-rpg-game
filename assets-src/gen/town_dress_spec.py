"""Pass TD (docs/TOWN_DRESS_PLAN.md): the new static town props of Onrac and Gaia.

RENDERS: every Stable Image Ultra request of the pass (gen/town_dress_gen.py sends them; unledgered, user ruling
2026-12-04): tag -> (town label, seed, subject). Two tags were refused by Stability's prompt filter and have no
render: gai_ropecoil and gai_ropecoil_2 (the word "hemp", most likely); gai_ropecoil_3 replaced them. Each render is a 2x2 grid of four variations of one prop on white (the AR-P method),
in the town's approved palette and building language (docs/TOWN_THEMES.md sections 8 and 9). A re-roll is a new tag
(`<tag>_2`, `_3`): a new seed and, where the first try failed, new wording.

SPEC: the picks, cut by gen/town_dress_cut.py into approved/town/props_td: id -> (render tag, object # in reading
order, (cells w, h), cut options). Options: fill (the figure's share of its box, landmark_pix.pix), clean (extra
landmark_pix.clean keywords). Cells are named td_<id>_<r>_<c>.
"""
from __future__ import annotations

GRID = ("Game sprite sheet on a pure white background: four different variations of {subject}, arranged in a two by "
        "two grid with wide empty white space between them, each one isolated like a sticker cut out, none touching. "
        "16-bit SNES JRPG {town} town map prop sprites, detailed pixel art, three-quarter top-down view, light from "
        "the top left, dark outline, rich colours, {palette}, no floor, no ground, no grass, no cast shadow, no text")
NEG = ("photo, photorealistic, 3d render, blurry, soft focus, text, letters, watermark, signature, logo, people, "
       "characters, frame, border, scenery, background, floor, grass, ground")
TOWN = {
    "td_onrac": ("cold northern fishing harbour", "a palette of whitewash, pale coral pink, sea-glass teal, weathered "
                 "dark driftwood brown, tarred black and tidal sand"),
    "td_gaia": ("highland wind", "a palette of grey fieldstone, mossy turf green, shutter blue, polished brass, heather "
                "purple and red, yellow, green, blue and white cloth"),
}

ON, GA = "td_onrac", "td_gaia"
RENDERS: dict[str, tuple[str, int, str]] = {
    # ── Onrac: the tidal pilgrim harbour, a cold fishing port ──
    "onr_codrack": (ON, 101, "a wooden drying frame of two posts and two cross poles hung with rows of split dried "
                    "cod fish, grey-brown driftwood timber"),
    "onr_netpile": (ON, 102, "a heap of brown fishing net piled up with round cork floats and teal glass floats "
                    "tangled in it"),
    "onr_crabpots": (ON, 103, "a stack of three wicker and rope lobster pots and crab traps, dark tarred frames"),
    "onr_ropecoil": (ON, 104, "a thick coil of tarred hemp ship rope lying flat in a spiral"),
    "onr_anchor": (ON, 105, "a big old iron ship anchor lying on its side, rusty and crusted with white barnacles"),
    "onr_buoys": (ON, 106, "a short wooden post hung with painted teal and white fishing buoys and floats"),
    "onr_figurehead": (ON, 107, "a carved wooden ship figurehead of a mermaid with sea-glass teal eyes standing "
                       "upright on a whitewashed coral-stone plinth, a tall narrow statue"),
    "onr_whalebone": (ON, 108, "a tall arch made of two curved bleached white whale jaw bones standing upright and "
                      "meeting at the top, on small stone footings"),
    "onr_fishstall": (ON, 109, "a fish market stall: a wooden counter with a teal and white striped canvas awning, "
                      "silver fish laid on crushed ice, a hanging scale"),
    "onr_shrine": (ON, 110, "a small whitewashed coral-stone pilgrim wayside shrine with a little arched niche holding "
                   "a teal sea-glass scallop shell and two lit candles, a sea-green tiled cap"),
    "onr_tarpot": (ON, 111, "a black iron tar kettle steaming on a small stone hearth with a ladle"),
    "onr_bollard": (ON, 112, "a short black iron harbour mooring bollard with a rope looped around it"),
    "onr_rowboat": (ON, 113, "a small wooden rowing boat lying upside down on two trestles, its hull painted teal and "
                    "white, wide and low"),
    "onr_fishbasket": (ON, 114, "a round wicker basket full of shiny silver herring fish"),
    "onr_kelpbarrel": (ON, 115, "an open wooden barrel full of dried dark green kelp seaweed spilling over the rim"),
    "onr_oars": (ON, 116, "a tall narrow wooden rack holding three long oars and a boat hook standing upright"),
    # ── Gaia: the highland wind town of weather-watchers ──
    "gai_cairn": (GA, 201, "a stacked cairn of grey fieldstones with a small red cloth flag on a stick at the top"),
    "gai_chimes": (GA, 202, "a small wooden frame on two legs hung with long brass wind chime tubes and a blue "
                   "glass bead, tall and narrow"),
    "gai_vane": (GA, 203, "a tall wooden post with a spinning brass cup anemometer and a brass weather vane arrow on "
                 "top, tall and narrow"),
    "gai_windsock": (GA, 204, "a tall wooden pole with a red and white striped windsock flying sideways at its top, "
                     "tall and narrow"),
    "gai_heather": (GA, 205, "a low square planter of grey fieldstone filled with purple heather flowers"),
    "gai_drystone": (GA, 206, "a short straight piece of dry stone wall of stacked grey fieldstones with a mossy "
                     "green turf cap, wide and low"),
    "gai_skep": (GA, 207, "two dome-shaped woven straw beehive skeps sitting on a small wooden bench"),
    "gai_wool": (GA, 208, "a big woven basket heaped with cream white sheep fleece wool"),
    "gai_spinwheel": (GA, 209, "an old wooden spinning wheel with a spool of cream wool yarn"),
    "gai_kiterack": (GA, 210, "a wooden A-frame rack with three colourful diamond kites in red, yellow and blue "
                     "leaning on it, their tails hanging, tall"),
    "gai_ropecoil": (GA, 211, "a wooden peg stand hung with coils of pale hemp rope"),
    "gai_ropecoil_2": (GA, 217, "a ropemaker's wooden peg stand with neat skeins of pale hemp cord wound on its pegs"),
    "gai_ropecoil_3": (GA, 218, "a wooden stand of pegs with three big coils of pale twisted rope resting on them"),
    "gai_millstone": (GA, 212, "a round grey millstone leaning upright against two bulging flour sacks"),
    "gai_barometer": (GA, 213, "a fieldstone pedestal topped with a round brass storm barometer dial with a glass "
                      "face, tall and narrow"),
    "gai_trough": (GA, 214, "a long wooden water trough for sheep with a bundle of hay beside it, wide and low"),
    "gai_flagline": (GA, 215, "two short wooden posts with a sagging string of small prayer flags in red, yellow, "
                     "green, blue and white between them, wide and low"),
    "gai_herbs": (GA, 216, "a small raised herb garden bed edged with fieldstone with green herbs and a little "
                  "wooden rack of drying herb bundles"),
}



def request(tag: str) -> tuple[str, dict]:
    """The Bedrock request (model, body) of render `tag`; its cache key is bedrock.cache_key(*request(tag))."""
    purpose, seed, subject = RENDERS[tag]
    town, palette = TOWN[purpose]
    return "ultra", {"prompt": GRID.format(subject=subject, town=town, palette=palette), "negative_prompt": NEG,
                     "seed": seed, "aspect_ratio": "1:1", "output_format": "png"}


# the planned cells (w, h) of each prop (docs/TOWN_DRESS_PLAN.md 2): the review cuts every variant at this size
CELLS: dict[str, tuple[int, int]] = {
    "onr_codrack": (2, 2), "onr_netpile": (1, 1), "onr_crabpots": (1, 1), "onr_ropecoil": (1, 1), "onr_anchor": (1, 1),
    "onr_buoys": (1, 1), "onr_figurehead": (1, 2), "onr_whalebone": (2, 2), "onr_fishstall": (2, 2),
    "onr_shrine": (1, 2), "onr_tarpot": (1, 1), "onr_bollard": (1, 1), "onr_rowboat": (2, 1), "onr_fishbasket": (1, 1),
    "onr_kelpbarrel": (1, 1), "onr_oars": (1, 2),
    "gai_cairn": (1, 1), "gai_chimes": (1, 2), "gai_vane": (1, 2), "gai_windsock": (1, 2), "gai_heather": (1, 1),
    "gai_drystone": (2, 1), "gai_skep": (1, 1), "gai_wool": (1, 1), "gai_spinwheel": (1, 1), "gai_kiterack": (1, 2),
    "gai_ropecoil": (1, 1), "gai_millstone": (1, 1), "gai_barometer": (1, 2), "gai_trough": (2, 1),
    "gai_flagline": (2, 1), "gai_herbs": (1, 1),
}
RENDERS.update({
    # ── re-rolls (review round 1, docs/TOWN_DRESS_PLAN.md 5) ──
    "onr_figurehead_2": (ON, 121, "a carved and painted wooden ship's figurehead of a mermaid queen in a teal shell "
                         "bodice with a long curling green fish tail and flowing hair, standing upright on a short "
                         "whitewashed coral-stone plinth, a tall narrow statue"),
    "onr_netpile_2": (ON, 122, "a big tangled heap of dark brown knotted fishing net mesh draped in folds, with only "
                      "three small cork floats, mostly net"),
    "onr_whalebone_2": (ON, 123, "one single archway made of two bleached white whale rib bones whose tips are lashed "
                        "together with rope at the top, forming one closed pointed arch standing on two stone "
                        "footings, a single connected object"),
    "gai_chimes_2": (GA, 124, "a small standing wooden post with a short arm at the top, and a cluster of brass wind "
                     "chime tubes hanging close under the arm, the post and chimes one connected object, tall and "
                     "narrow"),
    "gai_kiterack_2": (GA, 125, "three colourful diamond shaped paper kites in red, yellow and blue with long ribbon "
                       "tails, leaning against a short wooden fence rail, one connected object"),
    "gai_millstone_2": (GA, 126, "a big round flat grey stone grinding wheel with a square hole in its centre, standing "
                        "upright on its edge, with a plump burlap flour sack leaning against it"),
    "gai_wool_2": (GA, 127, "a big woven wicker basket heaped with fluffy oatmeal brown and grey sheep fleece wool"),
})

# id: (render tag, object #, (cells w, h), cut options)     filled in from the review (docs/TOWN_DRESS_PLAN.md 5)
SPEC: dict[str, tuple[str, int, tuple[int, int], dict]] = {
    # Onrac
    "onr_codrack": ("onr_codrack", 5, (2, 1), {}),          # the tan split cod; 2x1 reads better than the planned 2x2
    "onr_netpile": ("onr_netpile_2", 3, (1, 1), {}),
    "onr_crabpots": ("onr_crabpots", 1, (1, 1), {}),
    "onr_ropecoil": ("onr_ropecoil", 0, (1, 1), {}),
    "onr_anchor": ("onr_anchor", 0, (1, 1), {}),
    "onr_buoys": ("onr_buoys", 0, (1, 1), {}),
    "onr_figurehead": ("onr_figurehead_2", 0, (1, 2), {}),
    "onr_whalebone": ("onr_whalebone_2", 3, (2, 2), {}),
    "onr_fishstall": ("onr_fishstall", 0, (2, 2), {}),
    "onr_shrine": ("onr_shrine", 1, (1, 1), {}),            # squat: 1x1 instead of the planned 1x2
    "onr_tarpot": ("onr_tarpot", 2, (1, 1), {}),
    "onr_bollard": ("onr_bollard", 2, (1, 1), {}),
    "onr_rowboat": ("onr_rowboat", 1, (2, 1), {}),
    "onr_fishbasket": ("onr_fishbasket", 1, (1, 1), {}),
    "onr_kelpbarrel": ("onr_kelpbarrel", 2, (1, 1), {}),
    "onr_oars": ("onr_oars", 3, (1, 2), {}),                # an oar post (one oar and a boat hook), not a rack
    # Gaia
    "gai_cairn": ("gai_cairn", 1, (1, 1), {}),
    "gai_chimes": ("gai_chimes_2", 2, (1, 2), {}),
    "gai_vane": ("gai_vane", 1, (1, 2), {}),
    "gai_windsock": ("gai_windsock", 1, (1, 2), {}),
    "gai_heather": ("gai_heather", 0, (1, 1), {}),
    "gai_drystone": ("gai_drystone", 1, (2, 1), {}),
    "gai_skep": ("gai_skep", 2, (1, 1), {}),
    "gai_wool": ("gai_wool_2", 3, (1, 1), {"tol": 12, "pocket": 0}),   # white fleece on white: keep its pockets
    "gai_spinwheel": ("gai_spinwheel", 0, (1, 1), {}),
    "gai_ropecoil": ("gai_ropecoil_3", 3, (1, 1), {}),
    "gai_millstone": ("gai_millstone_2", 0, (1, 1), {}),
    "gai_barometer": ("gai_barometer", 0, (1, 2), {}),
    "gai_trough": ("gai_trough", 2, (2, 1), {}),
    "gai_flagline": ("gai_flagline", 0, (2, 1), {}),
    "gai_herbs": ("gai_herbs", 3, (1, 1), {}),
}
