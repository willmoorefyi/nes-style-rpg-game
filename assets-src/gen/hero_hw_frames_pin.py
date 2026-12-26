"""Pass HW P2 repair: the frame-regression manifest's pins (gen/hero_hw_frames.py; batch F/L, the approved review
suggestion). A settled batch's figures are its whole entry, not its counts: `PINS` holds, per settled batch id, the
sha256 of the canonical JSON (sorted keys, no spaces) of the baseline and every batch up to and including it. An edit
anywhere in that block (a frame's digest, a row, a reason, a caveat, the baseline) fails `check` even when the counts
a test prints (600 / 109 / 491) still hold; only a reviewed re-pin changes it. Settling a new batch adds its pin.
"""
from __future__ import annotations

import hashlib
import json

PINS = {"D": "5830921c6b5074f6d4a3089b7da1e0d6227d28be84b9b1e16c8242551a73b858",
        "G1P": "726775b17fc8deceba00fece9a2a93a0e302c7cfefda805ce9d03bb5041cfa16",   # G1P: HW2-01, 04, 02 grip rows (docs/HERO_WEAPON_PLAN.md D-HW33)
        # hw-weapons-all: the pose review's five grip rows (docs/HERO_WEAPON_PLAN.md D-HW36)
        "hw-weapons-all": "8f343c18a5c30d9dac796ec3c6d28d5e09157b53a12a9baf32b113bf952fe9f3",
        # hw-weapons-v2-ninja: the fix round's ninja grip rows, R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-ninja": "8a3c2c2c4ff96d95efb8118275bcc7eb98c7f5591ec4b1a2107ae714b0f21356",
        # hw-weapons-v2-monk: the fix round's monk grip rows, R3 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-monk": "54fc8920d0fcdcaa4367e80ca865a7f17ffe9cff44dda8e8780da59e8b1c1c30",
        # hw-weapons-v2-master: the fix round's master grip rows, R3 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-master": "727719de193b7d66c92a960c3b422250ce4f5404d445b8069ee0ef837912b95c",
        # hw-weapons-v2-white_wizard: the fix round's white_wizard grip rows, R3 / R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-white_wizard": "2915685f182d4e3c3a71d66fe1d4745125ae36a04bd436aa605a036a22909ff3",
        # hw-weapons-v2-black_wizard: the fix round's black_wizard grip rows, R3 / R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-black_wizard": "f8d8719bd4ab4c2c1d648851bf5518f4c6ecafefda37313031e3640b8cec4f55",
        # hw-weapons-v2-red_wizard: the fix round's red_wizard grip rows, R7 (docs/HERO_WEAPON_PLAN.md D-HW37)
        "hw-weapons-v2-red_wizard": "af4252d9c747207de2ac31583028f657b85c5e753811f77af8d04ef2504dd58a",
        # hw-weapons-v3-warrior: the weapon hand rules' warrior grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-warrior": "ff74f8ca0cd0a24a33faa1436b8dd260553d9bc80804250341b4fb8eaf55aec1",
        # hw-weapons-v3-knight: the weapon hand rules' knight grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-knight": "823bd74c660a4e3ce0ecd559101475722634c401ffe4619b5e6bde81e5171c35",
        # hw-weapons-v3-thief: the weapon hand rules' thief grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-thief": "b94b866e6e50f42627e16ec6330e7e6cab401bde190bfe053aed55b225ab36dd",
        # hw-weapons-v3-ninja: the weapon hand rules' ninja grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-ninja": "fe0636a7adbdf051e0ef8e628eeefd48c40870fed52edc938d9c67de795ff24b",
        # hw-weapons-v3-monk: the weapon hand rules' monk grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-monk": "35e52607c7c4a87e398413d2de0c0be63a60ed08a5775a184865f803f56ea869",
        # hw-weapons-v3-master: the weapon hand rules' master grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-master": "3056919e5d2f9b339a68080de3860409bf147da99509656210fc061b60a0a43d",
        # hw-weapons-v3-white_mage: the weapon hand rules' white_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-white_mage": "e26afa9ec3872d3eda55817222310060e3e68d30637e2cc9392eb2665639b547",
        # hw-weapons-v3-white_wizard: the weapon hand rules' white_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-white_wizard": "4a19983e642e5a946149b6242359a209423ce7be7c0df4af3d173f4305b7e818",
        # hw-weapons-v3-black_mage: the weapon hand rules' black_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-black_mage": "4bbaea636469d346f55bca341af144666c32222f018d493865ba3bd90a5db1f1",
        # hw-weapons-v3-black_wizard: the weapon hand rules' black_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-black_wizard": "3b0e1b9f920af710d5fdbf4e05a621e1a4916e1dc74db3e765adb3236025817e",
        # hw-weapons-v3-red_mage: the weapon hand rules' red_mage grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-red_mage": "8f39af5d0b29944070e27d182e21f413cb93b430f6d68299cd0b1871b94d58f6",
        # hw-weapons-v3-red_wizard: the weapon hand rules' red_wizard grip rows (docs/HERO_WEAPON_PLAN.md D-HW38)
        "hw-weapons-v3-red_wizard": "f956d18027115913836f4ce80ec258febfece4d3f6813c8b979f4ad5c51eb399"}


def digest(man: dict, bid: str) -> str | None:
    """The canonical sha256 of the baseline plus the batches up to and including bid; None if bid is absent."""
    ids = [b.get("id") for b in man.get("batches", [])]
    if bid not in ids:
        return None
    block = {"baseline": man.get("baseline"), "batches": man["batches"][:ids.index(bid) + 1]}
    return hashlib.sha256(json.dumps(block, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# D-HW42: a class imported anew from rod copies; its `reimport` entry of the manifest (id, doc, entry, frames)
REIMPORT: dict[str, str] = {"knight": "0a146f2888eb59adb7ffae0e906f8535b3a1f285118f0976f359427a9d1b9ddb", "monk": "375ed568b4a57aa5a8bb1745c104e0d7781c4df89953d052baad85d0eda89fde", "master": "86e34273753bafaf527e826fc6ed19626bb734464e5a3ebe1dccaef44233cc1d", "white_mage": "c1ab98e4d01535445eeea44726cbda373a5c0f10e3a44234eaafe85813565cc8", "white_wizard": "dd09f04c66394c9bd70d1b672055e250d9a7483efae25515bf2092917871b265", "red_mage": "4cc2cf327c04d751feede1642c7eb0e5ade5dc130c7d1a7f0879ee5edc729a23", "red_wizard": "e26a4506871f25de2493bf3eeb726dd6af2fa88daeb88167604943ac0e99bfd2", "ninja": "9c93c653960aa98ee85c6ff0311ebba5eb35431c7d355d514b230a14cb196a65", "thief": "843f5460468bdbe6a22900df711e45fbb2eea4ff0fe4b0b9c566e177ebca0d58", "black_wizard": "131bff940bd788b416e6ce036248f5df55e7de202c813dcff243129415bebe86", "warrior": "6f7d18ed34366303777f8a944b8959873a3edabc978a0a877c22d226f0f94428", "black_mage": "6702ade398d685368135c4c19fb3de64ed7ddee68043ef2e0da6c6907a27d74d",
                            # pass RA (docs/REMIX_ATTACK_PLAN.md 6): the classes imported in the new-class form
                            "legionnaire": "282f6ab360e0cdd6ec2364d840d4dbbf0038700e332f19cc5c279c573fe25427",
                            "centurion": "fd1b7a52a7a49ff2270bb4f44befa1bbfe97790c7647d5f099f8558bdeadf6cf",
                            "hunter": "9dfdb445d5c11618285e264b787a940242938baf07cf9c6579ea95942c86f611",
                            "ranger": "d6aba062d49c940e0717595bbbca7bc3a5253b4baa5d9a779ea4efec287ead38",
                            "barbarian": "e2e6ff9783750c44e3359cd8a18133ee28f038a3c4ed36a1553050e46f3d479f",
                            "berserker": "a7d0994cf272a5070321671f2bd096a5b7f8489a4731c56d47f2cf9fa890b82c",
                            "beastmaster": "936bed4deb35be70de4c1cac3bad068c50e52e97555bbcc36b70eb7f28412983",   # RA-I-116: the unplayed cut left out
                            "summoner": "bce3ec100b442fc92557dc93910a7768089195549bb284e846c1eb02f3556d45",   # RA-I-116: the unplayed cut left out
                            "arquebusier": "09447d134f0aea065206777a7195db01ae0e288e2160036dce07b4f6625dd172",
                            "rifleman": "a71ebd41cb16dcaafa3cd13de10ec8d604e70aaa530756e127a651ec986b7d7d",   # tf-riim: KNEEL and OFFHAND of the knife group in front (the nunchaku was hidden)
                            "ronin": "333b1a30251745f2eee9370302e7f279d1038bef6db0c2ae493633c32e32619b",
                            "samurai": "5f2174e073393c18b0b9939c6178686a23a5d2ec497652cdc03b5e4b847d974e",
                            "fencer": "6831d7b75ff4656d53d23592cd7aec5c51a7c60c8245e41fdefa2183bcfd5fb0",
                            "duelist": "2f716e613cca5d818d053a060caff449d0934479b987066bc72fc941cee9d579",
                            "aeronaut": "e5272362cde8fb5bf14991a8758be8a9d90fbe86d0e38c593d4101fead8f2f5f",   # tf-k5ii: the shot's key 1 in front (the pistol in the raised fist)
                            "sky_captain": "c08e55e8450f9c837884ab50a86215ad86155966793128bed0f6ed2415af9253",   # tf-0cx: KNEEL redrawn with one rod in each fist (the key and its three derived frames gain an off grip; kneel_in1 in front)
                            "witch_hunter": "af55e0af99ad0096d00e156ce70852833644046c35495b0afc828f3685c3f7d6",
                            "inquisitor": "4ec238a5a74c3a12c3b352cf8a27eb5d9d13e5cbdd5f6a35a37f89c5d746dd3f",   # tf-t01g: the lash's key 2 handle row in front, with the fist
                            "dancer_hero": "727e0f6100a90426194cd23920a7ac4972e39c7ab6ab0e3c434274a025fd6848",
                            "blade_dancer": "8403987c8433511ebd04c23fcc659250c66d04680ee12556fbe189442be7c232",
                            "diver": "f846ab59fea82e5fd5a9eb7a4132c7f206507bf8f7c8c1684b4599cf50244723",
                            "abyssal_knight": "5879b0ef678f4a92c4cbb75daf50e93e41784ae12bfcd57fbcbbd5266fb929f5",   # tf-47s7: VICTORY_B's grip hand-marked at the drawn fist (was on the breastplate); behind as drawn since tf-vcd9
                            "landsknecht": "3747f211fc149a320e26d4e7d2f3c1e41707c3f0081c8b5e0690bbbc63beceed",   # tf-mjaj: VICTORY_B's heavy group raised in the fist (types_grip), in front since tf-dhbq; the pole behind as drawn
                            "dragoon": "f2753a3b21548e31c22fa3354e50e98e747e3f845d27cdb3341707a7d07dc201",   # tf-mjaj: VICTORY_B's heavy group raised in the fist (types_grip), in front since tf-dhbq; the pole behind as drawn
                            "shieldmaiden": "f8411d87bbc8055eebd8c25507079471548ddd5d9fd2571daf973d494f92cfe2",
                            "valkyrie": "c1e06041ead5105b746efa4e28b1118e87e0c85e414ecfce6c97a225822e33cf",
                            "tinker": "e93c26f09150d7735eba56a85233a3ca4e06576204caa2e7bb46cd0313101655",
                            "machinist": "3d527632a4fe98089d597fd08be7bfc66ba5ae26c201a0794a6f4790d3abb85c",
                            "cleric": "0d62b9c9ff89e66322536deed034a4b1bbf457acd677de2bf21b49ccfba7abdf",   # RA-I-072: CHANT_B's grip on the casting hand
                            "paladin": "dd76cac9d5e2acdd24d5bf2843b013767a6826709b418fc5e44d01ba9c38c99b",
                            "clockmaker": "e9b94dc046fa7cd6b8b53b3b15688ab2c5747f0e9db9027984f87c11d6cbb5ba",
                            "chronomancer": "53acbed2fb0ed0d7a97f7901d46e057010ba9f98a4123866975da3727ed97c0b",
                            "apothecary": "396f2c53477a289de9559e52792cd2e9ef3f3e90c131e2ec94a2a2f068f4a39f",   # tf-cqt: WALK_C redrawn, the far leg forward (RA-I-081)
                            "plague_doctor": "17f7fd514e423b8ab715cce2d12df85b1af317f68b37a1b723f48d285df73c9b",   # tf-5wyq: the staff takes sheet W's pole copy's own grip on the walk (RA-I-083; the types hand-set dropped; the pole group's mid kept at 0.4 by types_mid)
                            "shaman": "5d0c6195928499adb0a2ef1ebcd4626950a078f28efea1731128351ec094ed4a",
                            "bard": "fd38561f0020a1c6f61bfa17fd995c156aaf937af8f625bf9dae1718f24f8907",   # tf-k5ii: the flourish cut's key 1 in front (the blade fist before the cap)
                            "druid": "e807db8eb273f51a44e9bf2e0f6b52d51c411d5bf696c82a5d13c66b612c33cc",
                            "virtuoso": "8c64fa34c8aa31eaca0b77c5aea22b79f9259c3a2b9c873b75d58d45b1f1a04e",
                            "rune_knight": "551b31f5c59b268512ad3516c8827c646a51e304480d3cc3038b948f8dfe36bc",
                            "mystic_warrior": "481d837cd7d6ff4fa21fa6405e21948fdd548a57268225ea499af84d206b8ce8",   # tf-99cy: the pole row of the salute sweep's first bridge upright as key 1 (types_grip)
                            "warlock": "b53c93f282aeae4c3952ff564810501c97b6c40e60e3a4a822968fa97b469a55",
                            "necromancer": "92f5806a21bb2df95793c80b9101ea204fe8ae1ca44cdf4836c15a4ab3cc465c",
                            "scholar_hero": "da4f8f807f962f5ef40549e247d39b67f88ef81ae714806c9a2fab51223352e1",
                            "sage_hero": "9d7af9b3af52ddf2c473c707caedc815b1103cfc4e5754a6018987e4fe6856e8",
                            "automaton": "60eb9d359fd30009bf265ec36d7c67167cc2b169d4245bb0caba44cff3f0649b",
                            "android": "2616077697dd7fd45383d5af49cb7a9d4e722112b0cd9aab01516adbf4718f42",
                            "dark_fighter_hero": "fcb903bf0860cf840838bf36278ce2174a64c2ab91ba3cd9202cd0c32e895d15",
                            "death_knight_hero": "7cca0dc0b9f10345bd4462c742bee82be861bd1b38afee4612e4b77d25c275ec",
                            "gravity_adept": "6ecff8ecd7de74d7927674769091d239842f69a37161c8cae0968ed162dbd356",
                            "void_walker": "3eea60078010fc5066d50d1424b2da309a73f9ef2206b8cb27fe51172a302c94"}


def reimport_digest(man: dict, cls: str) -> str | None:
    e = man.get("reimport", {}).get(cls)
    return None if e is None else hashlib.sha256(json.dumps(e, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(man: dict, pins: dict | None = None) -> list[str]:
    fails = []
    if pins is None:
        for cls in sorted(set(REIMPORT) | set(man.get("reimport", {}))):
            if reimport_digest(man, cls) != REIMPORT.get(cls):
                fails.append(f"pin reimport {cls}: the manifest's entry is {str(reimport_digest(man, cls))[:12]}, "
                             f"pinned {str(REIMPORT.get(cls))[:12]}; a reimport is re-pinned only on review")
    for bid, want in sorted((PINS if pins is None else pins).items()):
        got = digest(man, bid)
        if got is None:
            fails.append(f"pin {bid}: batch {bid} is missing from the manifest")
        elif got != want:
            fails.append(f"pin {bid}: the baseline or a batch up to {bid} changed (canonical sha256 {got[:12]} !="
                         f" pinned {want[:12]}); a settled batch is never rewritten")
    return fails


def selftest() -> None:
    man = {"baseline": {"sheets": {"c": {"frames": {"a": "1.1.1"}}}},
           "batches": [{"id": "D", "changed": {"c": {"a": {"post": "2.1.1", "why": "redrawn"}}}}]}
    pins = {"D": digest(man, "D")}
    assert not check(man, pins)
    later = json.loads(json.dumps(man))
    later["batches"].append({"id": "FL", "changed": {"c": {"a": {"post": "3.1.1", "why": "regripped"}}}})
    assert not check(later, pins), "a later batch must not move an earlier pin"
    for mut in (lambda m: m["batches"][0]["changed"]["c"]["a"].update(post="9.9.9"),   # a digest, same counts
                lambda m: m["batches"][0]["changed"]["c"]["a"].update(why="derived"),  # a reason, same counts
                lambda m: m["baseline"]["sheets"]["c"]["frames"].update(a="0.0.0"),     # the baseline
                lambda m: m["batches"][0].update(doc="x"),                              # any field of the entry
                lambda m: m["batches"].pop(0)):                                         # the batch itself
        bad = json.loads(json.dumps(later))
        mut(bad)
        assert check(bad, pins), "a pinned block edit passed"
    print("hero_hw_frames_pin selftest: OK")
