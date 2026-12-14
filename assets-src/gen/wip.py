"""The work folder (AGENTS.md "Where things live"): the one place a tool of gen/ writes what is not tracked: review
pages and sheets, generated job packs, fetched renders. Nothing in it is a source of truth, and no gate reads it.

  TF_WIP_DIR   the root (default $HOME/personal/terminal-fantasy-wip); scripts/verify.sh exports it

The layout is the tools repo's (terminal-fantasy-tools/tfconfig.py):
  review/<pipeline>/...    review pages, comparison sheets, reports     wip_dir("review", "msr", sid)
  packs/<pipeline>/...     generated job packs                          wip_dir("packs", "class_field_packs")
  renders/<pipeline>/...   renders fetched or saved, awaiting import    wip_dir("renders", "class_field_packs")

wip_dir() only names a path; the caller creates it (every writer already does its own mkdir).
"""
from __future__ import annotations

import os
from pathlib import Path

ENV = "TF_WIP_DIR"
DEFAULT = ("personal", "terminal-fantasy-wip")          # under the home directory


def wip_dir(*parts: str) -> Path:
    """`$TF_WIP_DIR/<parts...>`, or the default root when the variable is unset or empty (`~` expanded)."""
    # The environment is read on every call; this function caches nothing. Most callers, though, store the result in
    # a module constant when they are imported, so TF_WIP_DIR (and HOME) must be set before gen's modules are
    # imported: a wrapper (scripts/verify.sh, the nightly) exports it first, and a test that changes it later must
    # also re-point the constants of the modules it uses.
    root = os.environ.get(ENV)
    return (Path(root).expanduser() if root else Path.home().joinpath(*DEFAULT)).joinpath(*parts)
