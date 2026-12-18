"""Which files belong to the delivered package. Repo tooling (git, Sebs .map logging, Claude hooks,
local launchers) lives in the same folder but is not package content - manifest and validator skip it."""
from pathlib import PurePosixPath

TOOLING_DIRS = {'.git', '.superpowers', '.map', '.claude', '.ai2ai', '_sebs', '.playwright-mcp', '.pytest_cache', '__pycache__'}
TOOLING_ROOT_FILES = {'CLAUDE.md', '.gitattributes'}
TOOLING_NAMES = {'.DS_Store'}
CACHE_DIRS = {'__pycache__', '.pytest_cache'}


def in_package(rel: str) -> bool:
    parts = PurePosixPath(rel).parts
    if not parts or parts[0] in TOOLING_DIRS or parts[-1] in TOOLING_NAMES or CACHE_DIRS & set(parts):
        return False
    return not (len(parts) == 1 and parts[0] in TOOLING_ROOT_FILES)
