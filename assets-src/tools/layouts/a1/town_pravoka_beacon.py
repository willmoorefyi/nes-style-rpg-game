"""Pravoka's clues to site 3, the beacon tower and the cove (docs/CLASSIC_SITES_PLAN.md 7.1 site 3; CS-1 fix, user
playtest 2026-12-05: "make sure something people in the town say points towards this"). Two townsfolk, back in town
once the pirates are gone (as every Pravoka townsfolk, PT-2; under the pirates the tower's own sign is the clue): an old lamplighter on the meadow under the cliffs and a net-mender above
the fish market. They point to the old signal tower on the shore below the harbour, dark since the pirates came, and
to the causeway that rose to the cove islet whenever it burned. Their lines change once the beacon is lit
(CS03_BEACON, the site's own flag: text only). `town_pravoka.py` calls `npcs`."""
from __future__ import annotations

FLAG = "CS03_BEACON"


def said(lit: list[str], dark: list[str]) -> list[dict]:
    return [{"condition": FLAG, "text": lit}, {"text": dark}]


def npcs() -> list[dict]:
    return [
        {"id": "cs03_lamplighter", "sprite": "old_man", "x": 20, "y": 4, "showIf": "BIKKE_DEFEATED", "dialog": said(
            ["Old Wick: You lit her! I saw the glow from my window and wept like a child.",
             "Mind the causeway below the tower. The sea only gives it back while the fire burns."],
            ["Old Wick: I kept the signal tower on the shore below the harbour, forty years.",
             "Its beacon has been dark since the pirates came. When it burned, the sea drew back from an old causeway "
             "out to the little islet.", "Smugglers' work, that islet. There's a cave in it, and nothing good inside."])},
        {"id": "cs03_netmender", "sprite": "vendor_f", "x": 22, "y": 37, "showIf": "BIKKE_DEFEATED", "dialog": said(
            ["Netta: The old light is burning! My grandmother said it would, when someone brave came along.",
             "They say the stones out to the islet are dry again. Don't let the tide catch you on them."],
            ["Netta: See the squat tower south of the harbour, past the scarp? The old Pravoka light.",
             "Grandmother said its brazier is still up top, waiting for oil and a spark.",
             "When it burned, a road of stones rose out of the sea to the islet. The pirates keep that islet now."])},
    ]
