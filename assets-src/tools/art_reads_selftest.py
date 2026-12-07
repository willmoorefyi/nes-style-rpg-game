"""OWA-D selftest: a compile's recorded art reads (`build.art_reads`, kit.Kit.track) are complete and the digest over
them is right.

1. Completeness: each map is compiled twice, once with its whole kit and once with a kit cut down to exactly the
   names the first compile recorded (every other part, material and approved name removed). The pixels and the
   collision must be byte-identical, and the second compile reads no name outside the first's; a repeat compile in
   the same process (warm memos, e.g. terrain/peaks.py's variants) records the same names. So no lookup escapes the
   recorder (an escaped lookup would find nothing in the cut kit and paint differently, or raise).
2. The digest: changing a kit image the map never reads leaves `compiler_digest(kit, reads)` alone; changing one
   it reads, or removing it, changes it; and a compile that walks a whole table falls back to the whole kit.

Run by `build_map.py --selftest` (the organic NW selftest world and five real maps: two towns, a castle, two
dungeons; Elfheim's recoloured `style` decos add `name@style` parts during its compile, which the digest must not see).
"""
from __future__ import annotations

import yaml
from PIL import Image

REAL = ("onrac", "cornelia-castle", "temple-of-fiends", "sea-shrine-b2", "elfheim")   # elfheim: `style` decos


def _cut(kit, reads: list[str]):
    import kit as K
    u = kit.untracked()
    keep = {r.split(":", 1)[1] for r in reads if not r.startswith("ok:")}
    ok = {r.split(":", 1)[1] for r in reads if r.startswith("ok:")}
    return K.Kit(u.id, {n: v for n, v in dict.items(u.parts) if n in keep},
                 {n: v for n, v in dict.items(u.materials) if n in keep},
                 {n for n in set.copy(u.approved) if n in ok})


def _complete(B, R, src: dict) -> int:
    kit = B.load_map_kit(src, track=True)
    c1 = B.compile_map(src, kit)
    reads = R.art_reads(kit)
    assert reads is not None, f"{src['id']}: the compile walked a whole kit table (no art reads)"
    cut = _cut(kit, reads)
    cut.track()
    c2 = B.compile_map(src, cut)
    assert B.hashes(c1) == B.hashes(c2), f"{src['id']}: a cut kit of its {len(reads)} recorded reads paints otherwise"
    again = B.load_map_kit(src, track=True)                    # a memo hit in the same process must still record
    B.compile_map(src, again)
    assert R.art_reads(again) == reads, f"{src['id']}: a second compile in this process records other reads"
    assert R.compiler_digest(kit, reads) == R.compiler_digest(B.load_map_kit(src), reads), \
        f"{src['id']}: the digest after its compile differs from a fresh process's (art the compile added leaked in)"
    extra = set(R.art_reads(cut) or ["walked"]) - set(reads)    # a subset: a short-circuit may skip a check
    assert not extra, f"{src['id']}: the cut kit's compile reads names the first did not: {sorted(extra)}"
    return len(reads)


def selftest() -> int:
    import build_map as B
    from terrain import region as R
    from terrain.region_chunk_selftest import nw_world
    sizes = {"nw selftest world": _complete(B, R, nw_world())}
    for mid in REAL:
        sizes[mid] = _complete(B, R, yaml.safe_load((B.SRC / f"{mid}.yaml").read_text()))
    print("art reads: OK (cut kits of the recorded reads paint byte for byte: "
          + ", ".join(f"{k} {v}" for k, v in sizes.items()) + ")")

    src = nw_world()
    kit = B.load_map_kit(src, track=True)
    B.compile_map(src, kit)
    reads = R.art_reads(kit)
    assert reads is not None
    base = R.compiler_digest(kit, reads)
    unread = next(n for n in sorted(dict.keys(kit.parts)) if f"part:{n}" not in reads)
    read = next(r.split(":", 1)[1] for r in reads if r.startswith("part:") and r.split(":", 1)[1] in dict.keys(kit.parts))
    u = kit.untracked()
    u.parts[unread] = Image.new("RGBA", u.parts[unread].size, (1, 2, 3, 255))
    assert R.compiler_digest(u, reads) == base, f"an unread part ({unread}) changed the digest"
    u = kit.untracked()
    u.parts[read] = Image.new("RGBA", u.parts[read].size, (1, 2, 3, 255))
    assert R.compiler_digest(u, reads) != base, f"a read part ({read}) left the digest alone"
    u = kit.untracked()
    del u.parts[read]
    assert R.compiler_digest(u, reads) != base, f"removing a read part ({read}) left the digest alone"
    walked = B.load_map_kit(src, track=True)
    list(walked.parts)
    assert R.art_reads(walked) is None, "a walked table still reports art reads"
    fresh = B.load_map_kit(src)                       # the digest written after a compile (derived `@style` parts
    assert R.compiler_digest(fresh, reads) == base, \
        "the digest after a compile differs from a fresh process's (art added during the compile leaked into it)"
    print(f"art digest: OK (unread {unread} ignored; read {read} changed or removed counts; a walk falls back; "
          "a fresh process recomputes the compile's digest)")
    return 2
