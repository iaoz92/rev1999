"""Shared working-directory resolution for the extraction scripts.

Nothing here is hard-coded to one machine.  Every directory can be pointed
elsewhere with an environment variable, so the pipeline runs from any checkout:

    REV1999_ROOT              repository root                 (default: parent of scripts/)
    REV1999_STAGE             scratch dir for extracted data  (default: <root>/_stage)
    REV1999_MEDIA             media output dir                (default: <root>/_media)
    REV1999_CONFIGS_RAW       encrypted config bundles        (default: <stage>/configs)
    REV1999_DECRYPTED_CONFIGS decrypted config bundles        (default: <stage>/decrypted_configs)
    REV1999_STORY_RAW         story TextAssets pulled from bundles
                                                             (default: <stage>/story_raw)
    REV1999_BUNDLES           junk-prefixed bundles/*.dat    (default: <stage>/bundles_raw/bundles)
    REV1999_LUA_FULL          decrypted LuaJIT bytecode      (default: <stage>/lua_full)
    REV1999_BUNDLE_TEXT       output of scan_bundle_text.py  (default: <stage>/bundle_text)

The defaults keep the big, re-derivable inputs *outside* the repository, which is
why `_stage/` and `_media/` are git-ignored.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ROOT = Path(os.environ.get("REV1999_ROOT") or HERE.parent)
STAGE = Path(os.environ.get("REV1999_STAGE") or ROOT / "_stage")
MEDIA = Path(os.environ.get("REV1999_MEDIA") or ROOT / "_media")

CONFIGS_RAW = Path(os.environ.get("REV1999_CONFIGS_RAW") or STAGE / "configs")
DECRYPTED_CONFIGS = Path(os.environ.get("REV1999_DECRYPTED_CONFIGS") or STAGE / "decrypted_configs")
STORY_RAW = Path(os.environ.get("REV1999_STORY_RAW") or STAGE / "story_raw")
BUNDLES_RAW = Path(os.environ.get("REV1999_BUNDLES_RAW") or STAGE / "bundles_raw")
BUNDLES = Path(os.environ.get("REV1999_BUNDLES") or BUNDLES_RAW / "bundles")
LUA_FULL = Path(os.environ.get("REV1999_LUA_FULL") or STAGE / "lua_full")
BUNDLE_TEXT = Path(os.environ.get("REV1999_BUNDLE_TEXT") or STAGE / "bundle_text")

# Outputs that live inside the repository.
REFERENCE = ROOT / "reference"
STORY_DIR = ROOT / "story"
TABLES_DIR = ROOT / "tables"
REVIEW_DIR = ROOT / "review"
ASSETS_DIR = ROOT / "assets"

# Backwards-compatible aliases.
STORY = STORY_DIR
TABLES = TABLES_DIR

# Shared CJK Unified Ideographs regex reused across extraction scripts.
CJK_RE: re.Pattern[str] = re.compile(r"[\u4e00-\u9fff]")


def configure_utf8_stdout() -> None:
    """Safely configure sys.stdout for UTF-8 output (errors='replace').

    Compatible with environments or stream wrappers that do not expose
    ``reconfigure()``.
    """
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def describe() -> str:
    """Human-readable summary, printed by the scripts on startup."""
    return (
        f"ROOT      {ROOT}\n"
        f"STAGE     {STAGE}\n"
        f"MEDIA     {MEDIA}\n"
        f"STORY_RAW {STORY_RAW}\n"
        f"BUNDLES   {BUNDLES}\n"
        f"LUA_FULL  {LUA_FULL}"
    )
