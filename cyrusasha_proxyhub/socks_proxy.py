from __future__ import annotations

import hmac
import ipaddress
import socket
import time
from typing import Any

from .http_proxy import ProxyRequestHandler, ThreadedTCPServer
from .transport import relay_bidirectional
from .upstream import ProxyConnectError, domain_matches, open_tunnel, read_exact


class SOCKSProxyHandler(ProxyRequestHandler):
    client_protocol = "SOCKS"

    def handle(self) -> None:
        client: socket.socket = self.request
        client.settimeout(30)
        started = time.monotonic()
        remote: socket.socket | None = None
        target_label = ""
        protocol = "SOCKS5"
        command = "CONNECT"
        status: int | str = 1
        level = "INFO"
        message = ""
        bytes_in = 0
        bytes_out = 0
        try:
            version = read_exact(client, 1)[0]
            current = self.server.config_provider()
            proxy_cfg = current["proxies"]["socks5"]
            if version == 5:
                protocol = "SOCKS5"
                remote, target_label, bytes_in, bytes_out, status, message = self._handle_v5(
                    client, proxy_cfg, current
                )
            elif version == 4:
                protocol = "SOCKS4/4a"
                remote, target_label, bytes_in, bytes_out, status, message = self._handle_v4(
                    client, proxy_cfg, current
                )
            else:
                message = "Unsupported SOCKS protocol version."
                status = 400
                raise ProxyConnectError(message)
            level = "WARN" if isinstance(status, int) and status >= 400 else "INFO"
        except TimeoutError:
            status, level, message = 504, "WARN", "SOCKS handshake timed out."
        except (OSError, ProxyConnectError, ValueError) as exc:
            status = 502
            level = "ERROR"
            message = str(exc) or exc.__class__.__name__
        except Exception as exc:  # noqa: BLE001 -- isolate an unexpected client failure to this worker.
            status, level, message = 502, "ERROR", exc.__class__.__name__
        finally:
            if remote is not None:
                try:
                    remote.close()
                except OSError:
                    pass
            self.server.events.publish(
                level=level,
                component="CyrusAsha.Proxy",
                protocol=protocol,
                client=str(self.client_address[0]),
                method=command,
                target=target_label,
                status=status,
                duration_ms=(time.monotonic() - started) * 1000,
                bytes_in=bytes_in,
                bytes_out=bytes_out,
                message=message,
            )

    def _handle_v5(
        self, client: socket.socket, proxy_cfg: dict[str, Any], current: dict[str, Any]
    ) -> tuple[socket.socket | None, str, int, int, int | str, str]:
        method_count = read_exact(client, 1)[0]
        methods = read_exact(client, method_count)
        required_auth = bool(proxy_cfg.get("authEnabled"))
        selected = 2 if required_auth and 2 in methods else (0 if not required_auth and 0 in methods else 0xFF)
        client.sendall(b"\x05" + bytes([selected]))
        if selected == 0xFF:
            return None, "", 0, 0, 401, "SOCKS5 client did not offer the required authentication method."
        if selected == 2:
            auth_version = read_exact(client, 1)[0]
            user_size = read_exact(client, 1)[0]
            username = read_exact(client, user_size).decode("utf-8", "replace")
            pass_size = read_exact(client, 1)[0]
            password = read_exact(client, pass_size).decode("utf-8", "replace")
            authenticated = (
                auth_version == 1
                and hmac.compare_digest(username, str(proxy_cfg.get("username", "")))
                and hmac.compare_digest(password, str(proxy_cfg.get("password", "")))
            )
            client.sendall(b"\x01\x00" if authenticated else b"\x01\x01")
            if not authenticated:
                return None, "", 0, 0, 401, "SOCKS5 client authentication failed."
        version, cmd, _reserved, atyp = read_exact(client, 4)
        if version != 5:
            raise ProxyConnectError("Invalid SOCKS5 request version.")
        if cmd != 1:
            self._send_v5_reply(client, 7)
            return None, "", 0, 0, 501, f"SOCKS5 command {cmd} is not supported; CONNECT only is implemented."
        if atyp == 1:
            host = str(ipaddress.IPv4Address(read_exact(client, 4)))
        elif atyp == 4:
            host = str(ipaddress.IPv6Address(read_exact(client, 16)))
        elif atyp == 3:
            size = read_exact(client, 1)[0]
            if size == 0:
                self._send_v5_reply(client, 8)
                return None, "", 0, 0, 400, "SOCKS5 destination domain is empty."
            raw_host = read_exact(client, size)
            try:
                host = raw_host.decode("ascii").encode("ascii").decode("idna")
            except (UnicodeError, UnicodeDecodeError):
                self._send_v5_reply(client, 8)
                return None, "", 0, 0, 400, "SOCKS5 destination domain is invalid."
        else:
            self._send_v5_reply(client, 8)
            return None, "", 0, 0, 400, "SOCKS5 address type is not supported."
        port = int.from_bytes(read_exact(client, 2), "big")
        if not 1 <= port <= 65535:
            self._send_v5_reply(client, 1)
            return None, f"{host}:{port}", 0, 0, 400, "SOCKS5 destination port is invalid."
        target = f"[{host}]:{port}" if ":" in host else f"{host}:{port}"
        self.server.events.publish(
            level="INFO", component="CyrusAsha.Core", protocol="SOCKS5",
            client=str(self.client_address[0]), method="CONNECT", target=target,
            status="pending", message="Proxy request accepted.",
        )
        if domain_matches(host, current["filter"].get("blockedDomains", [])):
            self._send_v5_reply(client, 2)
            return None, target, 0, 0, 403, "Destination blocked by the local domain filter."
        try:
            remote = open_tunnel(host, port, current["upstream"])
        except (ProxyConnectError, OSError, TimeoutError):
            self._send_v5_reply(client, 5)
            raise
        self._send_v5_reply(client, 0)
        sent, received, _ = relay_bidirectional(client, remote, capture_status=False)
        return remote, target, sent, received, 200, ""

    def _handle_v4(
        self, client: socket.socket, proxy_cfg: dict[str, Any], current: dict[str, Any]
    ) -> tuple[socket.socket | None, str, int, int, int | str, str]:
        # The version byte was consumed by handle(); read CD, DSTPORT and DSTIP exactly.
        request = read_exact(client, 7)
        command = request[0]
        port = int.from_bytes(request[1:3], "big")
        ip_bytes = request[3:7]
        self._read_cstring(client, 255)  # SOCKS4 user ID is consumed but not used for authentication.
        address = ipaddress.IPv4Address(ip_bytes)
        host = str(address)
        if ip_bytes[:3] == b"\x00\x00\x00" and ip_bytes[3] != 0:
            domain = self._read_cstring(client, 255)
            if not domain:
                client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
                return None, "", 0, 0, 400, "SOCKS4a destination domain is empty."
            try:
                host = domain.decode("ascii").encode("ascii").decode("idna")
            except UnicodeError:
                client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
                return None, "", 0, 0, 400, "SOCKS4a destination domain is invalid."
        target = f"{host}:{port}"
        self.server.events.publish(
            level="INFO", component="CyrusAsha.Core", protocol="SOCKS4/4a",
            client=str(self.client_address[0]), method="CONNECT", target=target,
            status="pending", message="Proxy request accepted.",
        )
        if command != 1:
            client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
            return None, target, 0, 0, 501, f"SOCKS4 command {command} is not supported; CONNECT only is implemented."
        if proxy_cfg.get("authEnabled"):
            client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
            return None, target, 0, 0, 401, "SOCKS4 does not support this proxy's username/password authentication."
        if domain_matches(host, current["filter"].get("blockedDomains", [])):
            client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
            return None, target, 0, 0, 403, "Destination blocked by the local domain filter."
        try:
            remote = open_tunnel(host, port, current["upstream"])
        except (ProxyConnectError, OSError, TimeoutError):
            client.sendall(b"\x00\x5b\x00\x00\x00\x00\x00\x00")
            raise
        client.sendall(b"\x00\x5a\x00\x00\x00\x00\x00\x00")
        sent, received, _ = relay_bidirectional(client, remote, capture_status=False)
        return remote, target, sent, received, 200, ""

    @staticmethod
    def _read_cstring(sock: socket.socket, limit: int) -> bytes:
        value = bytearray()
        while len(value) < limit:
            byte = read_exact(sock, 1)
            if byte == b"\x00":
                return bytes(value)
            value.extend(byte)
        raise ProxyConnectError("A SOCKS4 string exceeded the protocol limit.")

    @staticmethod
    def _send_v5_reply(sock: socket.socket, code: int) -> None:
        try:
            sock.sendall(b"\x05" + bytes([code]) + b"\x00\x01\x00\x00\x00\x00\x00\x00")
        except OSError:
            pass


class SOCKSProxyServer(ThreadedTCPServer):
    pass
