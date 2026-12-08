from __future__ import annotations

import ipaddress
import socket
import threading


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


def detect_system_ipv4() -> str:
    """Detect this computer's primary private IPv4 address for the listener.

    Prefers the address the OS would route through. Only private RFC1918
    addresses are suggested because the listener refuses to bind public or
    wildcard addresses; loopback is the safe fallback when no private address
    is available. The routing probe never sends a packet; the hostname scan is
    skipped entirely when the probe already yielded a private address.
    """
    routed = _routed_local_ipv4()
    if routed and _is_private_ipv4(routed):
        return routed
    candidates = [routed] if routed else []
    candidates.extend(_hostname_ipv4_addresses())
    for candidate in candidates:
        if _is_private_ipv4(candidate):
            return candidate
    return "127.0.0.1"
