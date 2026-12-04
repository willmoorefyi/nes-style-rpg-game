"""Minimal Stability-on-Bedrock client with a content-addressed response cache (unledgered and uncapped since 2026-12-04).

Every request body is hashed; the decoded PNG is stored under assets-src/gen/cache/<hash>.png.
Re-running with the same prompt, seed and guide image is free and returns identical pixels,
which is what makes the pipeline repeatable.

User ruling 2026-12-04: Bedrock image calls are functionally free, so they are **unledgered and uncapped**:
  - a cache hit returns before any check;
  - an uncached call needs only the explicit opt-in `paid=True` (so a selftest or an offline tool never sends one by
    accident); it may run from any checkout, a linked worktree included, under any `purpose` (or none), with no
    budget block, no cap and no ledger row;
  - its provenance is the render's own sidecar, cache/<key>.json: model, seed, prompt, the sha256 of the prompt, the
    purpose and the model id that served it, plus the png's sha256. An approved sheet records the same per render
    (model, seed, prompt sha256, cache key, render sha256), and the gen selftests check it against the cached render.
The BR ledger cache/bedrock_ledger.jsonl is **frozen history**: the closed passes C .. EF6 were gated by it (pass cap,
per-purpose caps, a row before the first try, main checkout only, the B7 reserve rule) and their approved sheets are
still checked against it. That gate (`gate`) runs only while budget.json carries a live `bedrock` block, which no pass
adds any more; the closed passes' selftests sandbox one to keep their tooling honest.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
BR_LEDGER = CACHE / "bedrock_ledger.jsonl"
BUDGET = HERE / "budget.json"
REGION = "us-west-2"
PROFILE = "bedrock"

MODELS = {
    "structure": "us.stability.stable-image-control-structure-v1:0",
    "ultra": "stability.stable-image-ultra-v1:1",
    "core": "stability.stable-image-core-v1:1",
    "sd35": "stability.sd3-5-large-v1:0",
    "style_guide": "us.stability.stable-image-style-guide-v1:0",
    "remove_bg": "us.stability.stable-image-remove-background-v1:0",
    "search_replace": "us.stability.stable-image-search-replace-v1:0",
    "inpaint": "us.stability.stable-image-inpaint-v1:0",  # masked inpaint (colossus.py inpaint, F4; AWS Bedrock docs)
    "outpaint": "us.stability.stable-outpaint-v1:0",      # inference profile only (us-west-2, ROSTER_LOG Pass C - C2)
    # upscale (colossus.py upscale; listed read-only in us-west-2 by the orchestrator, FW-C rim fix)
    "upscale_conservative": "us.stability.stable-conservative-upscale-v1:0",
    "upscale_creative": "us.stability.stable-creative-upscale-v1:0",
    "upscale_fast": "us.stability.stable-fast-upscale-v1:0",
    # pass KA (docs/KNEEL_AI_PLAN.md D-KA4; inference profiles listed read-only in us-west-2, plan section 1)
    "style_transfer": "us.stability.stable-style-transfer-v1:0",
    "control_sketch": "us.stability.stable-image-control-sketch-v1:0",
    "control_structure": "us.stability.stable-image-control-structure-v1:0",     # = structure (the KA fallback of c1)
    "search_recolor": "us.stability.stable-image-search-recolor-v1:0",
    "erase_object": "us.stability.stable-image-erase-object-v1:0",
}

# USD per call (docs/CHAOS_FORMS_PLAN.md 5.6 / 18.9 estimates; KA0b confirmations, docs/KNEEL_AI_PLAN.md 13). The
# reserve rule reads them (B7: reserve calls <= $0.08, so every upscale is priced above that), and kneel_ai.py gen
# refuses an arm whose model is not in PRICE_CONFIRMED. Confirmed (us-west-2, 2026-11-17): sd35 0.08, core 0.04, ultra
# 0.14 from the AWS Price List API (`aws pricing get-products --service-code AmazonBedrockFoundationModels`, read-only:
# "AWS Marketplace software usage|us-west-2|Output image"); style_transfer 0.08, style_guide / control_sketch /
# structure / inpaint 0.07 from the AWS Bedrock pricing page (user ruling, plan "User rulings"). search_recolor and
# erase_object have no price on record (unused; refused by the reserve rule, fail-closed).
COST_USD = {"core": 0.04, "sd35": 0.08, "ultra": 0.14, "structure": 0.07, "style_guide": 0.07, "remove_bg": 0.07,
            "search_replace": 0.07, "inpaint": 0.07, "outpaint": 0.07, "style_transfer": 0.08, "control_sketch": 0.07,
            "control_structure": 0.07,
            "upscale_conservative": 0.40, "upscale_creative": 0.60, "upscale_fast": 0.25}
PRICE_CONFIRMED = {"sd35", "core", "ultra", "style_transfer", "style_guide", "control_sketch", "structure",
                   "control_structure", "inpaint"}
RESERVE_MAX_USD = 0.08          # used when budget.json has no reserve_max_usd

_client = None


def client():
    global _client
    if _client is None:
        import boto3          # imported lazily: the gate and the selftests never need it
        _client = boto3.Session(profile_name=PROFILE, region_name=REGION).client("bedrock-runtime")
    return _client


def png_b64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def cache_key(model: str, body: dict) -> str:
    return hashlib.sha256(json.dumps({"model": model, "body": body}, sort_keys=True).encode()).hexdigest()[:24]


def is_cached(key: str) -> bool:
    return (CACHE / f"{key}.png").exists()


# ───────────────────────────── the BR ledger and the gate ─────────────────────────────

def git_dirs() -> tuple[Path, Path]:
    """(git-dir, git-common-dir) of the checkout holding this file; they differ in a linked worktree."""
    out = []
    for flag in ("--git-dir", "--git-common-dir"):
        r = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", flag],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"refused: cannot tell whether this is the main checkout (git rev-parse {flag}: "
                             f"{r.stderr.strip()[:120]})")
        out.append(Path(r.stdout.strip()).resolve())
    return out[0], out[1]


def read_br_ledger(path: Path | None = None) -> list[dict]:
    path = path or BR_LEDGER
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _append(entry: dict) -> None:
    BR_LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with BR_LEDGER.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def bedrock_block(budget: dict | None = None) -> dict:
    """budget.json's `bedrock` block {pass, cap, per_purpose_caps, gemini_before}; refuses (fail-closed) without it."""
    if budget is None:
        budget = json.loads(BUDGET.read_text()) if BUDGET.exists() else {}
    br = budget.get("bedrock")
    if not isinstance(br, dict) or not {"pass", "cap", "per_purpose_caps"} <= set(br):
        raise SystemExit("refused: budget.json has no bedrock block (pass, cap, per_purpose_caps); every paid Bedrock "
                         "call needs one")
    return br


def pass_view(budget: dict, name: str) -> dict:
    """`budget` with the `bedrock` block of pass `name`: the live block while that pass runs, else its closed entry in
    `bedrock_history` (documentation that the gate never reads; colossus.py budget --check reads pass C from it)."""
    if (budget.get("bedrock") or {}).get("pass") == name:
        return budget
    h = [x for x in budget.get("bedrock_history") or [] if x.get("pass") == name]
    return {**budget, "bedrock": h[-1]} if h else budget


def purpose_key(purpose: str) -> str:
    """`reserve:<reason>` -> `reserve`; any other purpose is its own key."""
    return purpose.split(":", 1)[0]


def reserve_max(br: dict) -> float:
    return float(br.get("reserve_max_usd", RESERVE_MAX_USD))


def reserve_cost_breach(model: str, br: dict) -> bool:
    """True when `model` may not be paid from the reserve (no estimate, or above reserve_max_usd)."""
    return COST_USD.get(model, float("inf")) > reserve_max(br)


def gate(model: str, body: dict, key: str, *, paid: bool, purpose: str) -> dict:
    """Refuse (SystemExit 'refused: ...') or return the ledger row for one uncached logical request."""
    if not paid:
        raise SystemExit(f"refused: an uncached Bedrock request ({model}, {purpose}) needs paid=True (--paid)")
    gd, cd = git_dirs()
    if gd != cd:
        raise SystemExit(f"refused: paid Bedrock calls only come from the main checkout, not a linked worktree ({gd})")
    br = bedrock_block()
    caps, pkey = br["per_purpose_caps"], purpose_key(purpose)
    if pkey not in caps:
        raise SystemExit(f"refused: purpose {purpose!r} is not in pass {br['pass']}'s per_purpose_caps "
                         f"({', '.join(caps)})")
    if pkey == "reserve" and not purpose.partition(":")[2].strip():
        raise SystemExit("refused: the reserve purpose needs an orchestrator note: reserve:<reason>")
    if pkey == "reserve" and reserve_cost_breach(model, br):
        raise SystemExit(f"refused: the reserve only takes calls <= ${reserve_max(br):.2f} (B7); {model} is about "
                         f"${COST_USD.get(model, float('nan')):.2f}: use its own purpose (e.g. f3_upscale)")
    rows = [r for r in read_br_ledger() if r.get("event") == "request" and r.get("pass") == br["pass"]]
    if len(rows) >= br["cap"]:
        raise SystemExit(f"refused: pass {br['pass']} reached its cap of {br['cap']} Bedrock calls ({len(rows)} used); "
                         "only the user may approve more")
    used = sum(purpose_key(r.get("purpose", "")) == pkey for r in rows)
    if used >= caps[pkey]:
        raise SystemExit(f"refused: purpose {pkey} reached its cap of {caps[pkey]} calls in pass {br['pass']} "
                         f"({used} used)")
    return {"event": "request", "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "tool": Path(sys.argv[0]).name or "python",
            "model": model, "purpose": purpose, "seed": body.get("seed"), "key": key, "pass": br["pass"]}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def live_block() -> dict | None:
    """budget.json's live `bedrock` block, or None (the normal case since the 2026-12-04 ruling: no gate)."""
    budget = json.loads(BUDGET.read_text()) if BUDGET.exists() else {}
    br = budget.get("bedrock")
    return br if isinstance(br, dict) else None


def invoke(model: str, body: dict, *, paid: bool, purpose: str | None = None,
           model_ids: tuple[str, ...] | None = None) -> Image.Image:
    CACHE.mkdir(exist_ok=True)
    key = cache_key(model, body)
    path = CACHE / f"{key}.png"
    if path.exists():
        return Image.open(path).convert("RGBA")
    if not paid:
        raise SystemExit(f"refused: an uncached Bedrock request ({model}, {purpose}) needs paid=True (--paid)")
    gated = live_block() is not None              # a legacy ledgered pass only (frozen since 2026-12-04)
    if gated:
        _append(gate(model, body, key, paid=paid, purpose=purpose or ""))   # before the first try: a failure is spent
    ids = model_ids or (MODELS[model], MODELS[model].removeprefix("us."))
    last: Exception | None = None
    errs: list[str] = []                                           # every id's error (diagnosis)
    try:
        for mid in ids:
            try:
                resp = client().invoke_model(modelId=mid, body=json.dumps(body), accept="application/json",
                                             contentType="application/json")
                break
            except client().exceptions.ValidationException as err:   # e.g. inference-profile id not accepted
                last = err
                errs.append(f"{mid}: {str(err)[:140]}")
        else:
            raise RuntimeError(f"Bedrock rejected every model id for {model}: {' | '.join(errs) or last}")
        out = json.loads(resp["body"].read())
        reasons = out.get("finish_reasons") or [None]
        if reasons[0] not in (None, "SUCCESS"):
            raise RuntimeError(f"{model} finished with {reasons[0]} (content filter or error)")
        img = Image.open(io.BytesIO(base64.b64decode(out["images"][0]))).convert("RGBA")
    except BaseException as err:
        if gated:
            _append({"event": "result", "key": key, "ok": False, "error": str(err)[:300]})
        raise
    img.save(path)
    side = {"model": model, "seed": body.get("seed"), "prompt": body.get("prompt")}
    if not gated:                                  # the render's own provenance (no ledger row)
        side.update({"prompt_sha256": hashlib.sha256(str(body.get("prompt")).encode()).hexdigest(),
                     "purpose": purpose, "served": mid, "render_sha256": _sha(path)})
    (CACHE / f"{key}.json").write_text(json.dumps(side, indent=2))
    if gated:
        _append({"event": "result", "key": key, "ok": True, "served": mid})
    return img


def provenance_ok(rec: dict, cache: Path | None = None) -> bool:
    """An unledgered render recorded by an approved sheet (model, seed, prompt_sha256, cache_key, render_sha256): its
    cached png has that sha256 and its sidecar names the same model, seed and prompt hash."""
    cache = cache or CACHE
    key = rec.get("cache_key")
    png, js = cache / f"{key}.png", cache / f"{key}.json"
    if not key or not png.is_file() or _sha(png) != rec.get("render_sha256"):
        return False
    side = json.loads(js.read_text()) if js.is_file() else {}
    sha = side.get("prompt_sha256") or hashlib.sha256(str(side.get("prompt")).encode()).hexdigest()
    return (side.get("model"), side.get("seed"), sha) == (rec.get("model"), rec.get("seed"), rec.get("prompt_sha256"))
