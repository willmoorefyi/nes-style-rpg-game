"""Pass IA: the selftest of gen/item_portrait.py (`item_portrait.py selftest` runs it after weapon_portrait's): the
page packer, the frame checks, and a synthetic card-only sheet recorded into a scratch item_art.yaml with a redo sheet.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from gen import item_portrait as IP
from gen import portrait_cut as P

CYAN = (0, 255, 255)


def _sheet(potion: tuple[int, int, int]) -> Image.Image:
    """A 600 x 300 magenta sheet: a pure-cyan crystal (left box) and a flask (right box), each under a name strip."""
    im = Image.new("RGB", (600, 300), (255, 0, 255))
    dr = ImageDraw.Draw(im)
    dr.text((90, 12), "CRYSTAL", fill=(0, 0, 0))
    dr.text((400, 12), "POTION", fill=(0, 0, 0))
    dr.polygon([(150, 80), (210, 150), (150, 230), (90, 150)], fill=CYAN, outline=(10, 30, 60), width=4)
    dr.ellipse((390, 110, 490, 220), fill=potion, outline=(20, 20, 20), width=4)
    dr.rectangle((425, 80, 455, 115), fill=(150, 110, 60), outline=(20, 20, 20), width=3)
    return im.filter(ImageFilter.GaussianBlur(0.8))


def _cyan(img: np.ndarray) -> int:
    return int(((img[..., 3] == 255) & (img[..., 0] < 40) & (img[..., 1] > 215) & (img[..., 2] > 215)).sum())


def selftest() -> list[str]:
    fails = []
    a, b, c = (np.full(s, 255, np.uint8) for s in ((4, 6, 4), (9, 5, 4), (9, 7, 4)))
    (page, pos), = P.pack_pages([("a", a), ("b", b)], 20, 100)
    if pos != {"b": (2, 2), "a": (9, 2)} or page.shape[:2] != (13, 20) or page[:, 7:9].any():
        fails.append(f"pack: {pos}, page {page.shape[:2]}")
    two = P.pack_pages([("a", a), ("b", b), ("c", c)], 12, 20)       # 12 wide: one frame a shelf; 20 tall: c starts page 2
    if [p for _, p in two] != [{"b": (2, 2)}, {"c": (2, 2), "a": (2, 13)}] or [pg.shape[:2] for pg, _ in two] != [(13, 12), (19, 12)]:
        fails.append(f"pack_pages: {[(pg.shape[:2], p) for pg, p in two]}")
    f = {"page": 0, "mode": "px", "src": "shape", "x": 0, "y": 0, "w": 40, "h": 4, "artPx": 8}
    if P.frame_faults("x", f, np.zeros((8, 16, 4), np.uint8)) != ["x: its frame leaves the page"]:
        fails.append("frame_faults: a frame that leaves its page")
    got = IP.art_faults({"items": {"p": {"sheet": "s", "brief": "b"}, "q": {"sheet": "s", "brief": " "}}, "pending": ["p"]},
                        ["p", "r"], {"p": "art"})
    if len(got) != 5 or "r: an item of items.yaml without a row" not in got[0] or not got[3].startswith("pending:"):
        fails.append(f"art_faults: {got}")
    # a violet item with a white part on magenta: where the two meet the background, an edge px under half alpha takes
    # the mean of its violet and white neighbours, a pink; soft_rgba drops it (4 such px without the drop), the body stays
    im = Image.new("RGB", (240, 240), (255, 0, 255))
    ImageDraw.Draw(im).ellipse((40, 60, 160, 180), fill=(142, 6, 224))
    ImageDraw.Draw(im).ellipse((110, 70, 200, 170), fill=(247, 247, 253))
    o = P.cut(np.asarray(im), [20, 20, 220, 220], 4.0, False, dot=False).astype(int)
    pink = int(((o[..., 3] > 0) & (o[..., 3] < 255) & (o[..., 0] > 150) & (o[..., 2] > 150) & (o[..., 1] < 120)).sum())
    if pink or int((o[..., 3] == 255).sum()) < 14000 or o.shape[:2] != (121, 161):
        fails.append(f"a violet and white item on magenta: {pink} pink edge px, {int((o[..., 3] == 255).sum())} opaque px, {o.shape[:2]}")
    with tempfile.TemporaryDirectory() as t:
        base, path = Path(t), Path(t) / "item_art.yaml"
        IP.dump({"sheets": {}, "items": {"crystal": {"sheet": "t1", "brief": "a cyan crystal"},
                                         "potion": {"sheet": "t1", "brief": "a red flask"}}, "pending": ["crystal", "potion"]}, path)
        lay = {"sheet": "t1", "canvas": [600, 300], "boxes": {"crystal": [60, 60, 240, 250], "potion": [360, 60, 520, 250]}}
        (base / "lay.json").write_text(json.dumps(lay))
        _sheet((200, 30, 30)).save(base / "r1.png")
        IP.record("t1", base / "r1.png", base / "lay.json", path, base)
        art = IP.load(path)
        fs = IP.art_frames(art, base)
        if art["pending"] or sorted(fs) != ["crystal", "potion"]:
            fails.append(f"record: pending {art['pending']}, frames {sorted(fs)}")
        drawn = _cyan(np.dstack([np.asarray(_sheet((0, 0, 0))), np.full((300, 600), 255, np.uint8)]))
        img = fs["crystal"][1]
        if _cyan(img) < 0.97 * drawn or img.shape[0] < 150 or img.shape[0] > 162:
            fails.append(f"a cyan item: {_cyan(img)} of {drawn} cyan px kept, {img.shape[0]} px tall (the name strip left out)")
        meta = {"page": 0, "mode": "soft", "src": "art", "x": 0, "y": 0, "w": img.shape[1], "h": img.shape[0], "artPx": 4}
        if P.frame_faults("crystal", meta, img) or not P.frame_faults("crystal", {**meta, "src": "shape"}, img):
            fails.append("a cyan item: flagged as a card-only frame, or not flagged as a battle shape")
        if fs["potion"][1][..., 0].max() < 150 or fs["potion"][1].shape[0] > 152:
            fails.append("the potion of the first sheet is not the red flask alone")
        # the redo sheet: only the potion; the crystal still comes from the first sheet, which is not touched
        first = (base / "user_art/items/t1.png").read_bytes()
        (base / "lay2.json").write_text(json.dumps({**lay, "sheet": "t1b", "boxes": {"potion": lay["boxes"]["potion"]}}))
        _sheet((30, 60, 220)).save(base / "r2.png")
        IP.record("t1b", base / "r2.png", base / "lay2.json", path, base)
        art = IP.load(path)
        fs2 = IP.art_frames(art, base)
        red, blue = fs2["potion"][1][..., 0].astype(int), fs2["potion"][1][..., 2].astype(int)
        if art["items"]["potion"]["sheet"] != "t1b" or art["items"]["crystal"]["sheet"] != "t1" or (blue - red).max() < 100 \
                or not np.array_equal(fs2["crystal"][1], img) or (base / "user_art/items/t1.png").read_bytes() != first:
            fails.append("redo sheet: the potion moves to t1b, the crystal and the first sheet stay")
        for what, call in (("a recorded sheet is recorded again", lambda: IP.record("t1", base / "r2.png", base / "lay.json", path, base)),
                           ("an edited render is cut", lambda: ((base / "user_art/items/t1b.png").write_bytes(first), IP.art_frames(art, base)))):
            try:
                call()
                fails.append(f"not refused: {what}")
            except SystemExit:
                pass
    return fails
