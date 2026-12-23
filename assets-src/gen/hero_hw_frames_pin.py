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
                            "hunter": "7b563d5b84f2f02f68e9cd782f72c755746fcfdd5a0821d55fe075de9de4a48e",
                            "ranger": "02dbeeee1a2c0321aedf2af8973c27b8ae99e0ce4fe1239cedf910800e6df366",
                            "barbarian": "e2e6ff9783750c44e3359cd8a18133ee28f038a3c4ed36a1553050e46f3d479f",
                            "berserker": "1149834d65bafdf849d57d532d18f65ce5b695a5d9d8826a73fe4aacf882a8cb",
                            "beastmaster": "002e8e10e6eae389e936043fe48831bba98778267f25e2eeb42be64d2755aa59",
                            "summoner": "bd50158bc0e25983056051e99cd7d6c9bf766c4ad032e16025f80e05b5a45ecc",
                            "arquebusier": "07e521b27da197329874ae87ef774fdeaabfa054085fe24ce9dc60e086c00b0e",
                            "rifleman": "3e3c04338b9842f72ff84fc20f797ac8fc3cf328601e45450fdd487eac7cf7f3",
                            "ronin": "333b1a30251745f2eee9370302e7f279d1038bef6db0c2ae493633c32e32619b",
                            "samurai": "5f2174e073393c18b0b9939c6178686a23a5d2ec497652cdc03b5e4b847d974e",
                            "fencer": "6831d7b75ff4656d53d23592cd7aec5c51a7c60c8245e41fdefa2183bcfd5fb0",
                            "duelist": "2f716e613cca5d818d053a060caff449d0934479b987066bc72fc941cee9d579",
                            "aeronaut": "4c5795297239e512fe2318045a760d759446d23fb63d241c392bfdb0c355c2e4",
                            "sky_captain": "4e032db157b9027cf2155ea955723ee56cfd17f3c70ec4b8beacffd402170cab",
                            "witch_hunter": "e00389ecad514d43eeabad054898f8f5c0b5e5dd1aa75336950554053c1ec005",
                            "inquisitor": "7ec259ce0194dbf665196759c3703a150b49f428c75388a42f8f715b7f02b164",
                            "dancer_hero": "727e0f6100a90426194cd23920a7ac4972e39c7ab6ab0e3c434274a025fd6848",
                            "blade_dancer": "8403987c8433511ebd04c23fcc659250c66d04680ee12556fbe189442be7c232",
                            "diver": "f846ab59fea82e5fd5a9eb7a4132c7f206507bf8f7c8c1684b4599cf50244723",
                            "abyssal_knight": "d0fee975516f264aabee1153aa45e11f45ac6d5c76c30b2a0debe3b38727da6e",
                            "landsknecht": "72854b640f134df71a9633e8a614390dbddc187e7c376bba8d3c332b8a64265a",
                            "dragoon": "61cb6924401b97a01bf075cd75c2f0e04e7b597ee6b1f9e24d93b9a92054c4e2",
                            "shieldmaiden": "f8411d87bbc8055eebd8c25507079471548ddd5d9fd2571daf973d494f92cfe2",
                            "valkyrie": "9b746970922b63864367f44eeb2286a5272850eb70f54ec10924f4c02870f7bf",
                            "tinker": "3bb18a17aad4ab1a0edb730a2e8d8c82568092a1858f72199f5e1d1b8c2513dc",
                            "machinist": "6e9dba0727c5bca132c7cac2b47d34210b4fcb84d813b27258d077c3ef7b9edf",
                            "cleric": "d65497bb0229e0e3fb85a53c0257520f5ab96301c007a8543ef9e04bdab527f2",
                            "paladin": "34ec5910506f9ce7870bbf1b8e1a3338318466616e004d5d54c93deb66797fed",
                            "clockmaker": "e9b94dc046fa7cd6b8b53b3b15688ab2c5747f0e9db9027984f87c11d6cbb5ba",
                            "chronomancer": "8835d150a48fca427a9a477750184cea1ba8b4d814941d4c2dd43ca8385238d2",
                            "apothecary": "61461f6e7cadd9102305a530a1ea55da4518994c232605f42e21b3e61452d86d",
                            "plague_doctor": "0bef5507eda55c5d94d633398263668215142ce8c9ad20cbba480657e4656d6d",
                            "shaman": "5d0c6195928499adb0a2ef1ebcd4626950a078f28efea1731128351ec094ed4a",
                            "bard": "f4795b63dbb99aa9e6c7dc89ca3798c28f3948a030f62d50025a819594be8810",
                            "druid": "e807db8eb273f51a44e9bf2e0f6b52d51c411d5bf696c82a5d13c66b612c33cc",
                            "virtuoso": "8b898bb316f4567d403fe89d0f33d78c18ab5c4bf70b38e8a735ce3a6cb47b16",
                            "rune_knight": "551b31f5c59b268512ad3516c8827c646a51e304480d3cc3038b948f8dfe36bc",
                            "mystic_warrior": "22ab59a5e6a2835bcb28de6960033c0daa2cc2e30e4f8f7bb8b9249893fc10c1",
                            "warlock": "8ffa9e20eee697d40c14b6108e53b2fab7fbd90a5509985274e3d2e538136f3b",
                            "necromancer": "71b398ff01a15629410d6188d4c2f9704da504bc61c48484ae4bb891d995f765",
                            "scholar_hero": "da4f8f807f962f5ef40549e247d39b67f88ef81ae714806c9a2fab51223352e1",
                            "sage_hero": "9d7af9b3af52ddf2c473c707caedc815b1103cfc4e5754a6018987e4fe6856e8",
                            "automaton": "60eb9d359fd30009bf265ec36d7c67167cc2b169d4245bb0caba44cff3f0649b",
                            "android": "2616077697dd7fd45383d5af49cb7a9d4e722112b0cd9aab01516adbf4718f42",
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
