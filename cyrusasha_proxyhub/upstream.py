from __future__ import annotations

import base64
import ipaddress
import socket
from typing import Any


class ProxyConnectError(OSError):
    pass


def read_exact(sock: socket.socket, count: int) -> bytes:
    parts = bytearray()
    while len(parts) < count:
        chunk = sock.recv(count - len(parts))
        if not chunk:
            raise ProxyConnectError("The upstream proxy closed the connection during negotiation.")
        parts.extend(chunk)
    return bytes(parts)


def _wire_host(host: str) -> str:
    try:
        return ipaddress.ip_address(host.strip("[]")).compressed
    except ValueError:
        try:
            return host.encode("idna").decode("ascii")
        except UnicodeError as exc:
            raise ProxyConnectError("The destination host name is invalid.") from exc


def _authority(host: str, port: int) -> str:
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
        name = f"[{ip.compressed}]" if ip.version == 6 else ip.compressed
    except ValueError:
        name = _wire_host(host)
    return f"{name}:{int(port)}"


def domain_matches(host: str, patterns: list[str] | tuple[str, ...]) -> bool:
    name = host.strip("[]").rstrip(".").lower()
    try:
        name = name.encode("idna").decode("ascii")
    except UnicodeError:
        pass
    for pattern in patterns:
        candidate = str(pattern).strip().lower().lstrip(".").rstrip(".")
        if not candidate:
            continue
        try:
            candidate = candidate.encode("idna").decode("ascii")
        except UnicodeError:
            continue
        if name == candidate or name.endswith("." + candidate):
            return True
    return False


def _read_header(sock: socket.socket, max_bytes: int = 65536) -> bytes:
    data = bytearray()
    while len(data) < max_bytes:
        part = sock.recv(1)
        if not part:
            break
        data.extend(part)
        if data.endswith(b"\r\n\r\n"):
            return bytes(data)
    if len(data) >= max_bytes:
        raise ProxyConnectError("The upstream proxy response headers are too large.")
    raise ProxyConnectError("The upstream proxy closed before completing its response headers.")


def _proxy_authorization(upstream: dict[str, Any]) -> str:
    username = str(upstream.get("username", ""))
    password = str(upstream.get("password", ""))
    if not username and not password:
        return ""
    token = base64.b64encode(f"{username}:{password}".encode()).decode("ascii")
    return "Proxy-Authorization: Basic " + token + "\r\n"


def _socks5_negotiate(sock: socket.socket, upstream: dict[str, Any]) -> None:
    username = str(upstream.get("username", ""))
    password = str(upstream.get("password", ""))
    methods = b"\x02" if username or password else b"\x00"
    sock.sendall(b"\x05\x01" + methods)
    version, method = read_exact(sock, 2)
    if version != 5 or method == 0xFF:
        raise ProxyConnectError("The upstream SOCKS5 proxy rejected all authentication methods.")
    if method == 0x02:
        if len(username.encode("utf-8")) > 255 or len(password.encode("utf-8")) > 255:
            raise ProxyConnectError("SOCKS5 upstream credentials exceed the protocol limit.")
        user_bytes = username.encode("utf-8")
        pass_bytes = password.encode("utf-8")
        sock.sendall(b"\x01" + bytes([len(user_bytes)]) + user_bytes + bytes([len(pass_bytes)]) + pass_bytes)
        auth_version, auth_status = read_exact(sock, 2)
        if auth_version != 1 or auth_status != 0:
            raise ProxyConnectError("The upstream SOCKS5 proxy rejected the configured credentials.")
    elif method != 0x00:
        raise ProxyConnectError("The upstream SOCKS5 proxy selected an unsupported authentication method.")


def _socks5_connect(sock: socket.socket, host: str, port: int) -> None:
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
        atyp = 1 if ip.version == 4 else 4
        address = ip.packed
    except ValueError:
        encoded = _wire_host(host).encode("ascii")
        if not encoded or len(encoded) > 255:
            raise ProxyConnectError("The destination domain is too long for SOCKS5.")
        atyp = 3
        address = bytes([len(encoded)]) + encoded
    sock.sendall(b"\x05\x01\x00" + bytes([atyp]) + address + int(port).to_bytes(2, "big"))
    version, reply, _reserved, reply_atyp = read_exact(sock, 4)
    if version != 5:
        raise ProxyConnectError("The upstream SOCKS5 proxy returned an invalid response.")
    if reply_atyp == 1:
        read_exact(sock, 4)
    elif reply_atyp == 4:
        read_exact(sock, 16)
    elif reply_atyp == 3:
        size = read_exact(sock, 1)[0]
        read_exact(sock, size)
    else:
        raise ProxyConnectError("The upstream SOCKS5 proxy returned an unknown address type.")
    read_exact(sock, 2)
    if reply != 0:
        reasons = {
            1: "general failure", 2: "connection not allowed", 3: "network unreachable",
            4: "host unreachable", 5: "connection refused", 6: "TTL expired",
            7: "command not supported", 8: "address type not supported",
        }
        raise ProxyConnectError("The upstream SOCKS5 proxy could not connect: " + reasons.get(reply, "unknown error") + ".")


def _open_tcp(host: str, port: int, timeout: int) -> socket.socket:
    try:
        return socket.create_connection((host, int(port)), timeout=timeout)
    except (OSError, OverflowError) as exc:
        raise ProxyConnectError(f"Could not connect to {host}:{port} ({exc.__class__.__name__}).") from exc


def _is_bypassed(host: str, upstream: dict[str, Any]) -> bool:
    return domain_matches(host, list(upstream.get("bypassDomains", [])))


def _selected_type(host: str, upstream: dict[str, Any]) -> str:
    return "direct" if upstream.get("type", "direct") == "direct" or _is_bypassed(host, upstream) else str(upstream["type"])


def open_tunnel(host: str, port: int, upstream: dict[str, Any]) -> socket.socket:
    """Connect to host:port through the selected upstream, or through the OS route."""
    proxy_type = _selected_type(host, upstream)
    timeout = int(upstream.get("timeoutSeconds", 12))
    if proxy_type == "direct":
        connection = _open_tcp(host, port, timeout)
        connection.settimeout(None)
        return connection
    proxy = _open_tcp(str(upstream["host"]), int(upstream["port"]), timeout)
    proxy.settimeout(timeout)
    try:
        if proxy_type == "socks5":
            _socks5_negotiate(proxy, upstream)
            _socks5_connect(proxy, host, port)
            proxy.settimeout(None)
            return proxy
        if proxy_type == "http":
            authority = _authority(host, port)
            request = (
                f"CONNECT {authority} HTTP/1.1\r\n"
                f"Host: {authority}\r\n"
                "Proxy-Connection: keep-alive\r\n"
                + _proxy_authorization(upstream)
                + "\r\n"
            )
            proxy.sendall(request.encode("ascii"))
            response = _read_header(proxy).split(b"\r\n", 1)[0]
            parts = response.decode("latin-1", "replace").split()
            if len(parts) < 2 or not parts[1].isdigit():
                raise ProxyConnectError("The upstream HTTP proxy returned an invalid CONNECT response.")
            status = int(parts[1])
            if status != 200:
                if status == 407:
                    raise ProxyConnectError("The upstream HTTP proxy rejected the configured credentials (407).")
                raise ProxyConnectError(f"The upstream HTTP proxy refused CONNECT (HTTP {status}).")
            proxy.settimeout(None)
            return proxy
        raise ProxyConnectError("Unsupported upstream proxy type.")
    except Exception:
        proxy.close()
        raise


def open_http_request_socket(host: str, port: int, upstream: dict[str, Any]) -> tuple[socket.socket, bool]:
    """Return (socket, use_absolute_form); only HTTP upstreams use absolute-form requests."""
    proxy_type = _selected_type(host, upstream)
    if proxy_type == "http":
        connection = _open_tcp(str(upstream["host"]), int(upstream["port"]), int(upstream.get("timeoutSeconds", 12)))
        connection.settimeout(int(upstream.get("timeoutSeconds", 12)))
        return connection, True
    return open_tunnel(host, port, upstream), False


def test_upstream(upstream: dict[str, Any]) -> dict[str, Any]:
    proxy_type = str(upstream.get("type", "direct"))
    if proxy_type == "direct":
        return {
            "ok": True,
            "message": "Direct mode selected. Outbound connections follow the operating system's active route, including an enabled VPN.",
        }
    timeout = int(upstream.get("timeoutSeconds", 12))
    connection = _open_tcp(str(upstream.get("host", "")), int(upstream.get("port", 0)), timeout)
    try:
        if proxy_type == "socks5":
            _socks5_negotiate(connection, upstream)
            return {"ok": True, "message": "The upstream SOCKS5 proxy is reachable and accepted the configured authentication method."}
        if proxy_type == "http":
            authority = "example.com:443"
            request = (
                f"CONNECT {authority} HTTP/1.1\r\nHost: {authority}\r\n"
                + _proxy_authorization(upstream)
                + "\r\n"
            )
            connection.settimeout(timeout)
            connection.sendall(request.encode("ascii"))
            status_line = _read_header(connection).split(b"\r\n", 1)[0].decode("latin-1", "replace")
            parts = status_line.split()
            status = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            if status == 200:
                return {"ok": True, "message": "The upstream HTTP proxy accepted a CONNECT check to example.com:443."}
            if status == 407:
                raise ProxyConnectError("The upstream HTTP proxy rejected the configured credentials (407).")
            raise ProxyConnectError(f"The upstream HTTP proxy answered HTTP {status or 'unknown'} to the CONNECT check.")
        raise ProxyConnectError("Unsupported upstream proxy type.")
    finally:
        connection.close()
