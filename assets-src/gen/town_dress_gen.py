"""Pass TD (docs/TOWN_DRESS_PLAN.md): send the Stable Image Ultra requests of gen/town_dress_spec.py RENDERS.

    python3 -I assets-src/gen/town_dress_gen.py run <tag> [<tag> ...]     # sends the uncached ones (paid=True)
    python3 -I assets-src/gen/town_dress_gen.py list

Bedrock image calls are unledgered and uncapped (user ruling 2026-12-04; gen/bedrock.py), so this runs from any
checkout: each render lands in assets-src/gen/cache/<key>.png with its provenance sidecar <key>.json. A cached request
is free and returns the same pixels. No Gemini, no OpenAI.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from gen import bedrock as B  # noqa: E402
from gen.town_dress_spec import RENDERS, request  # noqa: E402


def main(argv: list[str]) -> int:
    cmd, tags = (argv[0] if argv else "list"), argv[1:]
    if cmd == "list":
        for t in RENDERS:
            k = B.cache_key(*request(t))
            print(f"{t:18s} {RENDERS[t][0]:9s} {k} {'cached' if B.is_cached(k) else '-'}")
        return 0
    if cmd == "run":
        for t in tags:
            m, b = request(t)
            img = B.invoke(m, b, paid=True, purpose=RENDERS[t][0])
            print(t, B.cache_key(m, b), img.size, flush=True)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
