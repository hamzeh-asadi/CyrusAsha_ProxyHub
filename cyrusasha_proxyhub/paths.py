from __future__ import annotations

import os
import sys
from pathlib import Path


def app_data_dir() -> Path:
    """Return a per-user data directory without touching system-wide settings."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if base:
            return Path(base) / "CyrusAsha" / "ProxyHub"
        return Path.home() / "AppData" / "Local" / "CyrusAsha" / "ProxyHub"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "CyrusAsha" / "ProxyHub"
    base = os.environ.get("XDG_CONFIG_HOME")
    if base:
        return Path(base) / "cyrusasha" / "proxyhub"
    return Path.home() / ".config" / "cyrusasha" / "proxyhub"


def resource_root() -> Path:
    """Find bundled UI/artwork both in a source checkout and a PyInstaller build."""
    frozen_root = getattr(sys, "_MEIPASS", None)
    if frozen_root:
        return Path(frozen_root)
    return Path(__file__).resolve().parent.parent
