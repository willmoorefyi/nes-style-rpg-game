"""World regions in the map compiler (docs/QUEST_PLAN.md 3.5 with the pass W deltas of docs/WORLD_PLAN.md 2.9):
the regions of a map source, the build digests that make `--region` safe, and the world-compile lock.

- **Regions.** A source lists them as `regions: {name: [[x0, y0, x1, y1], ...]}` (inclusive cells, chunk-aligned;
  one or more rects each, GAP-19), `{name: {rects: [...]}}` or, for the composed world, `{name: {raster: [...]}}` (pass
  NW; pass W's box fallback retired at NW-5). A map without regions compiles as before.
- **Build digests.** A compiled map with regions records `build: {compiler, boxes, runtime}`: a digest of the
  compiler (the files of its recorded module closure, the kit art it painted with and the runtime versions; TS-D,
  docs/TEST_SPEED_PLAN.md 6.3, R9) and one per region of what its pixels depend on (the region's ground
  cells, the objects anchored in it, and the map-wide painting keys). `--region r` repaints only r's chunks, so it
  refuses a base whose compiler or any other region's digest differs (`--region: stale base, run a full compile`).
- **Chunk digests (pass NW 3.4, NW-4).** A source whose regions are owner-grid rasters (`regions: {r: {raster:
  [...]}}`, the NW world; its regions share chunks) records `build: {compiler, chunks: {"col,row": digest}}`
  instead: each digest covers what that chunk's pixels read (its cells plus a CHUNK + RING_PAD ring, the objects
  that reach it, the painting keys). `--region r` repaints r's raster plus **every chunk whose digest differs from
  the base's** (a neighbour's coast edit is repainted, not refused); `check_base` checks only the size, the compiler
  and that the base has chunk digests. Over PAINT_LIMIT painted chunks (with their ring) it refuses: run a full
  compile.
- **The world-compile lock.** One world compile at a time across all worktrees: an exclusive `fcntl.flock` on
  LOCK_PATH, taken by the top-level CLI for any compile of a map with regions (and `overworld`). A waiter prints
  `waiting for the world-compile lock` and polls; after 30 min (`FFG_WORLD_LOCK_TIMEOUT` s) it prints
  `world-compile lock timeout after 30 min; holder pid <n>` and exits 3. Children run with FFG_WORLD_LOCK_HELD=1
  and skip it (the determinism check's subprocesses).
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from .closure import (ASSETS_SRC, REPO, compiler_closure, guard_closure, loaded_closure,  # noqa: F401
                      record_closure, runtime_versions, snapshot_closure)
from .frame import CHUNK
from .region_chunks import (OBJ_REACH, PAINT_KEYS, RING_PAD, RegionError, changed_chunks, chunk_digests,  # noqa: F401
                            chunked, painted)

TOOLS = Path(__file__).resolve().parent.parent
LOCK_PATH = Path("/tmp/ff-game-world-compile.lock")
LOCK_TIMEOUT = 30 * 60
WORLD_IDS = ("overworld",)                     # compiled under the lock even before they have regions

Rect = tuple[int, int, int, int]


def regions_of(src: dict, wid: int | None = None, hgt: int | None = None) -> dict[str, list[Rect]] | None:
    """{region: [rect, ...]} of a map source, or None for a map without regions."""
    spec = src.get("regions")
    if not spec and not src.get("world"):
        return None
    regions = {}
    for name, v in (spec or {}).items():
        if isinstance(v, dict) and ("rects" in v or "raster" in v):
            v = v.get("rects", v.get("raster"))
        if not isinstance(v, list):                 # pass W's box fallback retired at NW-5
            raise RegionError(f"region {name}: no rects (a region names its `rects` or `raster`)")
        regions[str(name)] = [tuple(int(c) for c in r) for r in v]
    for name, rects in regions.items():
        for r in rects:
            if len(r) != 4 or r[0] % CHUNK or r[1] % CHUNK or r[0] > r[2] or r[1] > r[3]:
                raise RegionError(f"region {name}: rect {list(r)} is not a chunk-aligned [x0, y0, x1, y1]")
            if wid is not None and not (r[2] < wid and r[3] < hgt):
                raise RegionError(f"region {name}: rect {list(r)} is outside the {wid}x{hgt} map")
    return regions


def region_of_cell(regions: dict[str, list[Rect]], x: int, y: int) -> str | None:
    for name, rects in regions.items():
        if any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in rects):
            return name
    return None


def region_chunks(rects: list[Rect]) -> set[tuple[int, int]]:
    """(col, row) of every chunk the rects touch."""
    return {(c, r) for x0, y0, x1, y1 in rects
            for r in range(y0 // CHUNK, y1 // CHUNK + 1) for c in range(x0 // CHUNK, x1 // CHUNK + 1)}


def _anchor(o: dict) -> tuple[int, int] | None:
    if o.get("x") is not None and o.get("y") is not None:
        return int(o["x"]), int(o["y"])
    if o.get("from"):
        return int(o["from"][0]), int(o["from"][1])
    return None


def compiler_digest(kit, reads: list[str] | None = None) -> str:
    """The compiler's code (the files of `compiler_closure`), the runtime versions and the kit art it paints with.
    OWA-D: with `reads` (the compile's recorded art lookups, `build.art_reads`) only that art: each "part:<n>" /
    "mat:<n>" as present-or-absent plus its pixels, each "ok:<n>" as approved or not; so a change to a kit image the
    map never looks at (a town prop on the world map) leaves the digest alone. Without `reads` (a map compiled
    before OWA-D, or a compile that walked a whole table) every part and material of the kit, as before."""
    if getattr(kit, "reads", None) is not None:
        kit = kit.untracked()                          # hashing must not record reads of its own
    h = hashlib.sha256()
    for rel in compiler_closure():
        h.update(rel.encode() + b"\0" + (REPO / rel).read_bytes() + b"\0")
    h.update(json.dumps(runtime_versions(), sort_keys=True).encode())
    if reads is not None:
        h.update(b"art-reads\0")
        for entry in sorted(set(reads)):
            kind, name = entry.split(":", 1)
            table = {"part": kit.parts, "mat": kit.materials}.get(kind)
            if kind == "ok":
                h.update(f"ok {name} {name in kit.approved}".encode())
            elif table is None:
                raise ValueError(f"compiler_digest: unknown art read {entry!r}")
            elif name not in table:
                h.update(f"{kind} {name} absent".encode())
            elif kind == "part":
                im = table[name]
                h.update(f"part {name} {im.mode} {im.size}".encode() + im.tobytes())
            else:
                arr = table[name]
                h.update(f"mat {name} {arr.shape}".encode() + arr.tobytes())
        return h.hexdigest()[:16]
    for name in sorted(n for n in kit.parts if "@" not in n):
        im = kit.parts[name]
        h.update(f"part {name} {im.mode} {im.size}".encode() + im.tobytes())
    for name in sorted(kit.materials):
        arr = kit.materials[name]
        h.update(f"mat {name} {arr.shape}".encode() + arr.tobytes())
    h.update(" ".join(sorted(kit.approved)).encode())
    return h.hexdigest()[:16]


def art_reads(kit) -> list[str] | None:
    """The recorded art lookups of a tracked kit, sorted; None when untracked or when the compile walked a table."""
    log = getattr(kit, "reads", None)
    return None if log is None or log.all else sorted(log.names)


def reads_of(doc: dict | None) -> list[str] | None:
    """A compiled map's recorded art lookups (`build.art_reads`), or None (compiled before OWA-D)."""
    b = (doc or {}).get("build")
    return list(b["art_reads"]) if isinstance(b, dict) and isinstance(b.get("art_reads"), list) else None


def digests(src: dict, kit, wid: int, hgt: int, footprint=None, reads: list[str] | None = None) -> dict:
    """`build: {compiler, boxes: {region: digest}, runtime}` for a map with regions (recorded in the compiled map); in
    chunk-digest mode (`chunked`) `build: {compiler, chunks: {"col,row": digest}, runtime}` (`footprint`:
    build_map's)."""
    if chunked(src):
        out = {"compiler": compiler_digest(kit, reads), "chunks": chunk_digests(src, wid, hgt, footprint),
               "runtime": runtime_versions()}
        if reads is not None:
            out["art_reads"] = sorted(set(reads))
        return out
    regions = regions_of(src, wid, hgt) or {}
    rows = src["ground"].rstrip("\n").split("\n")
    paint = json.dumps({k: src.get(k) for k in PAINT_KEYS}, sort_keys=True)
    objs: dict[str | None, list[dict]] = {}
    for o in src.get("objects") or []:
        a = _anchor(o)
        objs.setdefault(region_of_cell(regions, *a) if a else None, []).append(o)
    boxes = {}
    for name, rects in regions.items():
        h = hashlib.sha256(paint.encode())
        for x0, y0, x1, y1 in rects:
            h.update(f"rect {x0} {y0} {x1} {y1}\n".encode())
            for y in range(y0, y1 + 1):
                h.update(rows[y][x0:x1 + 1].encode() + b"\n")
        h.update(json.dumps(objs.get(name, []) + objs.get(None, []), sort_keys=True).encode())
        boxes[name] = h.hexdigest()[:16]
    out = {"compiler": compiler_digest(kit, reads), "boxes": boxes, "runtime": runtime_versions()}
    if reads is not None:
        out["art_reads"] = sorted(set(reads))
    return out


def check_base(base: dict | None, new: dict, region: str, wid: int, hgt: int) -> set[tuple[int, int]]:
    """Raise unless the compiled base can take a `--region` compile of `region` (every other region and the
    compiler unchanged since the base was compiled). In chunk-digest mode only the size and the compiler must match;
    returns the (col, row) chunks whose digests differ from the base's (empty in box mode)."""
    why = None
    if base is None:
        why = "no compiled map"
    elif (base.get("width"), base.get("height")) != (wid, hgt):
        why = f"the base is {base.get('width')}x{base.get('height')}, the source {wid}x{hgt}"
    elif not isinstance(base.get("build"), dict):
        why = "the base has no build digests"
    elif base["build"].get("compiler") != new["compiler"]:
        why = "the compiler or the kit art changed"
    elif "chunks" in new:
        changed = changed_chunks(base["build"], new)
        if changed is not None:
            return changed
        why = "the base has no chunk digests"
    else:
        other = [r for r in new["boxes"] if r != region and base["build"].get("boxes", {}).get(r) != new["boxes"][r]]
        if other:
            why = f"region {', '.join(other)} changed"
    if why:
        raise RegionError(f"--region: stale base, run a full compile ({why})")
    return set()


@contextmanager
def world_lock():
    """The exclusive world-compile lock (see the module docstring)."""
    if os.environ.get("FFG_WORLD_LOCK_HELD") == "1":
        yield
        return
    timeout = float(os.environ.get("FFG_WORLD_LOCK_TIMEOUT", LOCK_TIMEOUT))
    fd = os.open(LOCK_PATH, os.O_RDWR | os.O_CREAT, 0o666)
    start, waiting = time.monotonic(), False
    try:
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if not waiting:
                    print("waiting for the world-compile lock", flush=True)
                    waiting = True
                if time.monotonic() - start >= timeout:
                    holder = os.pread(fd, 32, 0).decode(errors="replace").strip() or "?"
                    print(f"world-compile lock timeout after {timeout / 60:g} min; holder pid {holder}", flush=True)
                    raise SystemExit(3)
                time.sleep(min(2.0, max(0.05, timeout / 20)))
        os.ftruncate(fd, 0)
        os.pwrite(fd, f"{os.getpid()}\n".encode(), 0)
        os.environ["FFG_WORLD_LOCK_HELD"] = "1"
        try:
            yield
        finally:
            os.environ.pop("FFG_WORLD_LOCK_HELD", None)
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)
