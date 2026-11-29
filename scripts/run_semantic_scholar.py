#!/usr/bin/env python3
"""CLI wrapper for the Semantic Scholar bibliographic connector."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
SCRIPTS_DIR = REPO_ROOT / "scripts"
for p in (str(SRC_DIR), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from biblio_cli import main

if __name__ == "__main__":
    raise SystemExit(main(default_source="semantic_scholar", tool_name="run_semantic_scholar"))
