from __future__ import annotations

import ipaddress
import os
import socket
import subprocess
import sys
import threading
from pathlib import Path


def _is_private_ipv4(address: str) -> bool:
    try:
        parsed = ipaddress.IPv4Address(address)
    except ipaddress.AddressValueError:
        return False
    return any(
        parsed in network
        for network in (
            ipaddress.ip_network("10.0.0.0/8"),
            ipaddress.ip_network("172.16.0.0/12"),
            ipaddress.ip_network("192.168.0.0/16"),
        )
    )


def _routed_local_ipv4() -> str | None:
    """Return the source address the OS would use for outbound traffic.

    A UDP ``connect()`` never sends packets, so this works without network
    access and only asks the routing table which local interface would be used.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 80))  # TEST-NET-1: never leaves the local stack
            address = probe.getsockname()[0]
    except OSError:
        return None
    if not address or address.startswith(("127.", "0.")):
        return None
    return address


def _hostname_ipv4_addresses_raw() -> list[str]:
    candidates: list[str] = []
    try:
        _, _, addresses = socket.gethostbyname_ex(socket.gethostname())
        candidates.extend(addresses)
    except OSError:
        pass
    try:
        infos = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
        candidates.extend(str(info[4][0]) for info in infos)
    except OSError:
        pass
    return list(dict.fromkeys(candidates))


def _hostname_ipv4_addresses(timeout: float = 2.0) -> list[str]:
    """Look up this host's own IPv4 addresses without ever blocking for long.

    Some resolver stacks stall for minutes on the machine's own hostname, so the
    lookup runs in a daemon thread and the callers fall back to loopback when it
    does not answer within ``timeout`` seconds.
    """
    result: list[str] = []

    def worker() -> None:
        nonlocal result
        result = _hostname_ipv4_addresses_raw()

    lookup = threading.Thread(target=worker, name="cyrusasha-dns-lookup", daemon=True)
    lookup.start()
    lookup.join(timeout)
    return result


def _windows_physical_ipv4() -> list[str]:
    """Enumerate active hardware adapters using the built-in Windows network API."""
    root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    powershell = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    script = (
        "$ErrorActionPreference='Stop'; "
        "Get-NetAdapter -Physical | Where-Object Status -eq 'Up' | ForEach-Object { "
        "Get-NetIPAddress -AddressFamily IPv4 -InterfaceIndex $_.ifIndex -ErrorAction SilentlyContinue | "
        "Where-Object { $_.AddressState -eq 'Preferred' -and -not $_.SkipAsSource } | "
        "ForEach-Object IPAddress }"
    )
    try:
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, encoding="ascii", errors="ignore", timeout=4,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.strip() for line in result.stdout.splitlines() if _is_private_ipv4(line.strip())]


def _pick_windows_ipv4(physical: list[str], routed: str | None) -> str:
    candidates = [value for value in physical if _is_private_ipv4(value)]
    if routed in candidates:
        return routed
    return candidates[0] if candidates else "127.0.0.1"


def detect_system_ipv4() -> str:
    """Detect this computer's primary private IPv4 address for the listener.

    Prefers the address the OS would route through. Only private RFC1918
    addresses are suggested because the listener refuses to bind public or
    wildcard addresses; loopback is the safe fallback when no private address
    is available. The routing probe never sends a packet; the hostname scan is
    skipped entirely when the probe already yielded a private address.
    """
    routed = _routed_local_ipv4()
    if sys.platform == "win32":
        return _pick_windows_ipv4(_windows_physical_ipv4(), routed)
    if routed and _is_private_ipv4(routed):
        return routed
    candidates = [routed] if routed else []
    candidates.extend(_hostname_ipv4_addresses())
    for candidate in candidates:
        if _is_private_ipv4(candidate):
            return candidate
    return "127.0.0.1"
