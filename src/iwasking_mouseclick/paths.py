from __future__ import annotations

import sys
from pathlib import Path


def application_dir() -> Path:
    """Return the writable directory beside the source tree or packaged EXE."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def resource_path(name: str) -> Path:
    """Return a bundled, read-only asset in source and packaged builds."""
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        return Path(bundle_dir) / "iwasking_mouseclick" / "assets" / name
    return Path(__file__).resolve().parent / "assets" / name
