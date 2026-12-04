"""The people of Lufenia (docs/WORLD_PLAN.md 4.0.1, 4.7; WND-O): every line is written new.

The sky-folk keep the old tongue of their ancestors, the builders of the castle in the sky. Until Dr. Unne teaches
the party to read it (LUFENIAN_LEARNED, S25), every outdoor line is unreadable speech; afterwards it is plain. Each
person here is a `ConditionalDialog` list: the plain lines under LUFENIAN_LEARNED (or a later flag), the old tongue as
the default. The hint people (`*_hint`) point at the Mirage Tower and the warp cube (4.0.1 keywords).
"""
from __future__ import annotations

LEARNED, CHIME = "LUFENIAN_LEARNED", "CHIME_GIVEN"
TINT = "#dfe6f5"                                 # the sky-folk's pale robes over the stock sheets (QUEST 4.2 tint)
OWN = {"luf_citizen_m", "luf_citizen_f", "luf_senator", "boy"}   # AR / PT: sheets drawn in their own colours: no tint

# the old tongue: a few fixed phrases, never real words (one per speaker, so the town sounds like many voices)
TONGUE = [
    "Ae'lun soveth, ira tal'qessen.", "Hru omaine vey, sallatir. Ka'vel?", "Quessa lo, quessa lo! Nai thrim.",
    "Iveth an-sorai, vel tunnemar.", "Osk'ra paleth, marrun ei sedd.", "Tiel vasso? Tiel vasso an'dur.",
    "Vaelin, vaelin... horu sae'qat.", "Emmerai! Lun dosk paravi.", "Sorr tal'iquen, avesh mor.",
    "Ka'thera ulun, si ven doloth.", "Pell'e an-myrr, sathi.", "Uvo... uvo restal ka'nem.",
    "Miradh oss'en, kal vethar ilun.", "Teo, teo! Sarrin an'quel?", "Hesh. Doru lai mennath sor.",
    "Aun'tirel... aun'tirel vasso.",
    # LUFENIA (2026-12-04): the voices of the expanded town (the forum, the Hall of Copies, the terraces, the watch)
    "Silv'en dorai, mok tessaral.", "Brae lunith? Ohm, ohm sevai.", "Taliss'qor, veneth um.",
    "Nyr ossaleth, dru kai.", "Fen'dral... fen'dral omir.", "Corru vey, sallen tiq.", "Ilvass! Rhun dar'em.",
    "Pehl osso, mira vanth.", "Qorr'en tal, sei vosk.", "Ulmira, ulmira... hesk.", "Deveth an-qual, rosh.",
    "Yssen loq? Varra mul.", "Orrin'sa, teth dravai.", "Kesh vallum, ithri sor.", "Lomm'ae... baruth vel.",
    "Zair ventoss, omu qel.",
]


def talk(plain: list[str], n: int, after_chime: list[str] | None = None) -> list[dict]:
    """A Lufenian's dialog: plain speech once learned (and other lines once the chime is given), else the tongue."""
    out = [{"condition": CHIME, "text": after_chime}] if after_chime else []
    return out + [{"condition": LEARNED, "text": plain}, {"text": [TONGUE[n % len(TONGUE)]]}]


def npc(nid: str, sprite: str, x: int, y: int, dialog: list, **kw) -> dict:
    return {"id": nid, "sprite": sprite, "x": x, "y": y, "dialog": dialog, **({} if sprite in OWN else {"tint": TINT}),
            **kw}


def outdoor() -> list[dict]:
    """The outdoor people (20; none is a keeper). Coordinates are lufenia.yaml cells (layouts/wind/lufenia_town.py)."""
    return [
        npc("lufenia_gatewarden", "guard", 22, 38, talk([
            "You read our letters now? Then the doctor in Melmond kept his word to us.",
            "Be welcome on the mesa, travellers. Few climb up here who are not carried by the wind."], 0)),
        npc("lufenia_mirage_hint", "old_man", 20, 15, talk([
            "North and west of the mesa, out in the sands, stands the Mirage Tower.",
            "Its door has no lock and no handle. It answers to one note only, and our elder keeps the bell that sounds it."], 1,
            ["You carry the chime. Ring it before the Mirage's inner door and the tower will let you climb."])),
        npc("lufenia_cube_hint", "mage", 27, 15, talk([
            "The top of the Mirage is not the end of the road. Our makers rode a beam of light from there to the sky.",
            "To ride it you need a warp cube. The makers built a keeper for theirs, behind a waterfall far to the west."], 2)),
        npc("lufenia_orrery_tender", "luf_senator", 23, 13, talk([
            "This orrery has followed the four lights for six hundred years without one error.",
            "This year the wind light stopped turning. We oil it every morning. It does not help."], 3)),
        npc("lufenia_lens_grinder", "luf_citizen_m", 8, 14, talk([
            "I grind lenses for the sky-glasses. Without them we would not have seen the castle at all.",
            "Some nights it hangs right over the mesa, black against the stars. It used to shine."], 4), wander=True),
        npc("lufenia_weaver", "luf_citizen_f", 30, 19, talk([
            "We dress in white so the wind can find us. It has not come looking for a long time."], 5), wander=True),
        npc("lufenia_child", "boy", 21, 29, talk([
            "Grandmother says our people came down from the sky in a boat made of light.",
            "I want to go back up. Will you take me? No? Then tell me what it looks like."], 6,
            ["You're going up there, aren't you? Bring me back a feather from a sky bird!"])),
        npc("lufenia_archivist", "luf_senator", 14, 14, talk([
            "Every word we write is copied twice, once in stone and once in the stars' order.",
            "When Melmond's doctor came he copied our alphabet onto a stone slab. Was it you who brought it back?"], 7)),
        npc("lufenia_shepherd", "luf_citizen_m", 6, 20, talk([
            "The mesa goats graze the moor below the domes. They do not like the silence any more than we do."], 8),
            wander=True),
        npc("lufenia_bellwright", "luf_citizen_m", 33, 38, talk([
            "I cast the elder's chime anew every hundred years, from the same bronze.",
            "It must never be rung in town. Here it only hums, as if it remembered the tower."], 9,
            ["So the chime has gone with you. Mind it on the road. I am too old to cast another."])),
        npc("lufenia_watcher", "luf_citizen_m", 35, 8, talk([
            "I keep the tally of falling stars. Last month there were none. None at all.",
            "The sky is waiting for something. Perhaps for you."], 10)),
        npc("lufenia_gardener", "luf_citizen_f", 15, 36, talk([
            "Moon-lilies only open in a breeze. Mine have been shut since spring."], 11), wander=True),
        # LUFENIA (2026-12-04): the forum, the scholars' lane, the sky-watch and the terraces. User ruling 2026-12-04:
        # every Lufenian wears the sky-folk sheets, which the PT-5 variety guard treats as Lufenia's uniform until the
        # user's extra citizen sheets arrive (packs in ~/temp/ff-game/playtest/art/packs/luf_*), then they share out
        npc("lufenia_tribune", "luf_senator", 26, 25, talk([
            "The senate sits on this forum in the open, as our makers did, so the wind can hear every vote.",
            "For six hundred years the vote has been the same: keep the chime, keep the letters, and wait."], 16,
            ["The senate voted again this morning. For the first time in six hundred years, it voted to hope."])),
        npc("lufenia_orator", "luf_citizen_m", 17, 28, talk([
            "I speak from the rostrum on feast days. Lately nobody comes; there is nothing to feast.",
            "Our makers wrote that the wind is a promise kept. Somebody up there has stopped keeping it."], 17)),
        npc("lufenia_copyist", "luf_citizen_f", 10, 14, talk([
            "I copy the star charts twice, once on vellum and once on stone. The vellum is for the living.",
            "The stone goes into the Hall of Copies, so that no one who comes after has to begin again."], 18)),
        npc("lufenia_skyglass_keeper", "luf_citizen_m", 45, 8, talk([
            "From this edge I watched a brass ship lift out of the far sands and turn toward the north.",
            "Our songs say the makers' hulls had brass keels and sails that never needed wind. Was it yours?"], 19)),
        npc("lufenia_terrace_wife", "luf_citizen_f", 39, 20, talk([
            "We built our houses in steps so every family can see the sky over the next roof.",
            "My husband says the castle comes closer every year. I say the air is only clearer with the wind gone."], 20),
            wander=True),
        npc("lufenia_aqueduct_tender", "luf_citizen_m", 25, 22, talk([
            "The aqueduct carries light, not water. Our makers drew it down from the sky to warm the mesa.",
            "Since the wind died the channel has dimmed to a thread. I polish its stones anyway."], 21)),
        npc("lufenia_stonecutter", "luf_citizen_m", 43, 34, talk([
            "I cut the steps of the terraces. Every stair on the mesa is mine, or my father's, or his father's.",
            "The makers left one stair I could never cut: the beam of light at the top of the Mirage Tower."], 22)),
        npc("lufenia_mother", "luf_citizen_f", 20, 30, talk([
            "My son wants to fly. I tell him our people did once, and came down again for a reason.",
            "Nobody remembers the reason now. Only the coming down."], 23)),
    ]


# LANDMARKS (user ruling 2026-12-03): the town's written words (the gate sign, the orrery's plate, a lectern) read as
# the old tongue until LUFENIAN_LEARNED, plain afterwards. The script is TONGUE's own words: each plain word becomes
# one of them, picked by its letters (no hash(): the source must not depend on PYTHONHASHSEED), punctuation kept.
_WORDS = sorted({w.strip(".,!?").lower() for p in TONGUE for w in p.split() if w.strip(".,!?")})


def in_tongue(plain: str) -> str:
    out = []
    for word in plain.split():
        core = word.strip(".,!?:;\"'")
        if not core:
            out.append(word)
            continue
        w = _WORDS[(sum(ord(c) * (i + 1) for i, c in enumerate(core.lower())) + len(core)) % len(_WORDS)]
        w = w.capitalize() if core[0].isupper() else w
        out.append(word.replace(core, w, 1))
    return " ".join(out)


def written(x: int, y: int, lines: list[str]) -> dict:
    """An inspect cell whose text is Lufenian script until the party can read it."""
    return {"x": x, "y": y, "text": [{"condition": LEARNED, "text": lines},
                                     {"text": ["The letters are Lufenian. You cannot read them.",
                                               *[in_tongue(t) for t in lines]]}]}


def landmarks(sign: tuple[int, int], orrery: tuple[int, int], lectern: tuple[int, int], forum: tuple[int, int],
              skyglass: tuple[int, int]) -> list[dict]:
    return [
        written(*sign, ["LUFENIA. The mesa of the sky-folk.",
                        "Walk softly in the star-court: the orrery is counting."]),
        written(*orrery, ["The plate beneath the orrery reads: THE FOUR LIGHTS. EARTH, FIRE, WATER, WIND.",
                          "As they turn, so turns the world. Set in their courses by the makers, six hundred years past."]),
        written(*lectern, ["An armillary lectern. Its brass rings are fixed on one night of the year:",
                           "the night the makers' boat of light came down to the mesa."]),
        written(*forum, ["The fountain's basin reads: THE SENATE OF LUFENIA. HERE EVERY VOICE IS HEARD.",
                         "Below, smaller: Keep the letters. Keep the chime. Wait for the ones who read."]),
        written(*skyglass, ["A sky-glass on a brass mount, aimed at one point of the north-east sky.",
                            "Its plate reads: THE CASTLE OF THE WIND. LOOK, AND REMEMBER WHO BUILT IT."]),
    ]
