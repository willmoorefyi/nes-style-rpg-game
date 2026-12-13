"""Run a Python rebuild check and record what it read (tests/helpers/rebuildCache.ts, CS-L374).

    python3 -I tests/helpers/rebuild_trace.py MANIFEST SCRIPT [ARGS ...]

Runs SCRIPT as `__main__` with sys.argv = [SCRIPT, *ARGS] (as `python3 -I SCRIPT ARGS` would: -I implies -P, so no
script directory is put on sys.path either way) under an audit hook, then writes MANIFEST (json): every file it opened
for reading and every directory it listed (glob and Path.iterdir list through os.scandir) under the roots (REBUILD_TRACE_ROOTS, os.pathsep-separated;
default the cwd and the home directory), every loaded module's source file there, and the runtime (Python, Pillow,
numpy, PyYAML). The interpreter's own prefix and site-packages, __pycache__ files and writes are left out. The exit
status and stdout are the script's.
"""
import json
import os
import runpy
import site
import sys

MANIFEST, SCRIPT, ARGS = sys.argv[1], sys.argv[2], sys.argv[3:]
ROOTS = [os.path.realpath(r) for r in (os.environ.get("REBUILD_TRACE_ROOTS") or
                                       os.pathsep.join([os.getcwd(), os.path.expanduser("~")])).split(os.pathsep) if r]
SKIP = sorted({os.path.realpath(p) for p in [sys.prefix, sys.base_prefix, sys.exec_prefix, *site.getsitepackages(),
                                              site.getusersitepackages()] if p})
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
files: set[str] = set()
dirs: set[str] = set()


def under(path: str, roots: list[str]) -> bool:
    return any(path == r or path.startswith(r + os.sep) for r in roots)


def keep(p) -> str | None:
    if isinstance(p, int) or p is None:
        return None
    try:
        path = os.path.realpath(os.fsdecode(p))
    except (TypeError, ValueError):
        return None
    if f"{os.sep}__pycache__{os.sep}" in path or not under(path, ROOTS) or under(path, SKIP):
        return None
    return path


def hook(event: str, args: tuple) -> None:
    if event == "open":
        path, mode, flags = (list(args) + [None, None, None])[:3]
        if isinstance(mode, str) and any(c in mode for c in "wax+"):
            return
        if mode is None and isinstance(flags, int) and flags & WRITE_FLAGS:
            return
        p = keep(path)
        if p and os.path.isfile(p):
            files.add(p)
    elif event in ("os.listdir", "os.scandir"):
        p = keep(args[0] if args and args[0] is not None else ".")
        if p:
            dirs.add(p)


def runtime() -> dict:
    out = {"python": sys.version.split()[0]}
    for name, mod in (("pillow", "PIL"), ("numpy", "numpy"), ("pyyaml", "yaml")):
        m = sys.modules.get(mod)
        if m is None:
            try:
                m = __import__(mod)
            except ImportError:
                out[name] = None
                continue
        out[name] = getattr(m, "__version__", None)
    return out


def write() -> None:
    for m in list(sys.modules.values()):
        p = keep(getattr(m, "__file__", None))
        if p and os.path.isfile(p):
            files.add(p)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump({"files": sorted(files), "dirs": sorted(dirs), "runtime": runtime()}, f)


sys.argv = [SCRIPT, *ARGS]
files.add(os.path.realpath(SCRIPT))
sys.addaudithook(hook)
try:
    runpy.run_path(SCRIPT, run_name="__main__")
finally:
    sys.stdout.flush()
    write()
