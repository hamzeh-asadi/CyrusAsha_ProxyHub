from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
BUILD = ROOT / "build" / "pyinstaller"

# Unused, sizeable stdlib modules that PyInstaller can pull in through its hooks.
# Everything the app imports directly (http.server, urllib, mimetypes, email for
# mimetypes, socketserver, csv, tkinter, zlib, bz2, lzma) stays available.
UNUSED_STDLIB_EXCLUDES = (
    "asyncio",
    "concurrent",
    "curses",
    "distutils",
    "doctest",
    "ensurepip",
    "ftplib",
    "idlelib",
    "imaplib",
    "lib2to3",
    "multiprocessing",
    "nntplib",
    "pip",
    "pkg_resources",
    "poplib",
    "pydoc",
    "pydoc_data",
    "readline",
    "rlcompleter",
    "setuptools",
    "smtplib",
    "sqlite3",
    "telnetlib",
    "test",
    "tkinter.test",
    "turtle",
    "unittest",
    "venv",
    "xmlrpc",
)


def has_tk_runtime() -> bool:
    try:
        import tkinter as tk
    except ImportError:
        return False
    return hasattr(tk, "Tk")


def output_filename() -> str:
    machine = platform.machine().lower()
    if sys.platform == "win32":
        return "CyrusAsha_ProxyHub-Windows-x64.exe" if machine in {"amd64", "x86_64"} else f"CyrusAsha_ProxyHub-Windows-{machine}.exe"
    if sys.platform == "darwin":
        suffix = "arm64" if machine in {"arm64", "aarch64"} else "x64"
        return f"CyrusAsha_ProxyHub-macOS-{suffix}"
    suffix = "arm64" if machine in {"arm64", "aarch64"} else "x64"
    return f"CyrusAsha_ProxyHub-Linux-{suffix}"


def build_command(
    *,
    tkinter_available: bool,
    platform_name: str | None = None,
    path_separator: str | None = None,
) -> list[str]:
    """Create a PyInstaller command with only assets needed on the target OS."""
    platform_name = platform_name or sys.platform
    path_separator = path_separator or os.pathsep
    command = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
        "--name", "CyrusAsha_ProxyHub",
        "--distpath", str(DIST), "--workpath", str(BUILD), "--specpath", str(BUILD),
        "--optimize", "2",
        # TLS is deliberately a byte tunnel only; the app has no TLS client/server stack.
        "--exclude-module", "ssl",
    ]
    if platform_name == "win32":
        # Windows proxy auth uses hmac.compare_digest only. CPython uses its
        # constant-time _operator fallback without the optional OpenSSL module.
        # TLS is tunneled as bytes, never terminated by ProxyHub.
        command.extend(["--exclude-module", "_hashlib"])
    for module in UNUSED_STDLIB_EXCLUDES:
        command.extend(["--exclude-module", module])
    data_files = [
        (ROOT / "cyrusasha_proxyhub" / "web", "cyrusasha_proxyhub/web"),
        (ROOT / "assets" / "CyrusAsha-Banner-256.png", "assets"),
        (ROOT / "assets" / "CyrusAsha-Icon-16.png", "assets"),
        (ROOT / "assets" / "CyrusAsha-Icon-32.png", "assets"),
        (ROOT / "assets" / "CyrusAsha-Icon-48.png", "assets"),
        (ROOT / "assets" / "CyrusAsha-Icon-128.png", "assets"),
        (ROOT / "LICENSE", "licenses"),
        (ROOT / "assets" / "CYRUSASHA-ARTWORK-LICENSE.txt", "licenses"),
    ]
    if platform_name == "win32":
        # Tk needs the ICO at runtime, and PyInstaller embeds it in the PE executable too.
        data_files.append((ROOT / "assets" / "CyrusAsha-Icon.ico", "assets"))
    for source, destination in data_files:
        command.extend(["--add-data", f"{source}{path_separator}{destination}"])

    if tkinter_available:
        # PyInstaller's Tk hook bundles Tcl/Tk and all imports used by the simple desktop window.
        command.extend([
            "--hidden-import", "tkinter",
            "--hidden-import", "tkinter.ttk",
            "--hidden-import", "tkinter.messagebox",
        ])
    if platform_name == "win32":
        command.extend(["--icon", str(ROOT / "assets" / "CyrusAsha-Icon.ico"), "--windowed"])
    elif platform_name == "darwin":
        command.extend(["--icon", str(ROOT / "assets" / "CyrusAsha-Icon.icns")])
    elif platform_name == "linux":
        # Remove native symbol tables from ELF components; the runtime smoke test guards this.
        command.append("--strip")
    command.append(str(ROOT / "launcher.py"))
    return command


def main() -> int:
    executable = "CyrusAsha_ProxyHub.exe" if sys.platform == "win32" else "CyrusAsha_ProxyHub"
    tkinter_available = has_tk_runtime()
    if sys.platform == "win32" and not tkinter_available:
        raise RuntimeError("A Windows build requires Python with Tkinter so the package can open its desktop window.")
    command = build_command(tkinter_available=tkinter_available)
    print("Packaging CyrusAsha ProxyHub as a single-file executable…")
    subprocess.run(command, cwd=ROOT, check=True)
    source = DIST / executable
    target = DIST / output_filename()
    if not source.exists():
        raise FileNotFoundError(f"PyInstaller did not produce {source}")
    if source != target:
        shutil.copy2(source, target)
        source.unlink()
    print(f"Built: {target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
