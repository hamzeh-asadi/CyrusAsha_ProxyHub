from __future__ import annotations

import base64
import binascii
import hmac
import socket
import socketserver
import time
from typing import Any
from urllib.parse import urlsplit

from .events import EventBus
from .transport import (
    HTTPParseError,
    copy_chunked,
    copy_exact,
    header_values,
    parse_http_head,
    read_http_head,
    relay_bidirectional,
    send_http_error,
)
from .upstream import (
    ProxyConnectError,
    domain_matches,
    open_http_request_socket,
    open_tunnel,
)

_TOKEN_CHARS = set("!#$%&'*+-.^_`|~0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
_HOP_BY_HOP = {"connection", "proxy-connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "upgrade"}


class ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    block_on_close = False
    request_queue_size = 128

    def __init__(self, address, handler, config_provider, events: EventBus):
        self.config_provider = config_provider
        self.events = events
        super().__init__(address, handler)


class ProxyRequestHandler(socketserver.BaseRequestHandler):
    """Shared lifecycle logging for client connections to proxy listeners."""

    client_protocol = "Proxy"

    def setup(self) -> None:
        super().setup()
        self._connection_id = self.server.events.client_connected(  # type: ignore[attr-defined]
            str(self.client_address[0]), self.client_protocol
        )

    def finish(self) -> None:
        connection_id = getattr(self, "_connection_id", None)
        if connection_id is not None:
            self.server.events.client_disconnected(connection_id)  # type: ignore[attr-defined]
        super().finish()


def _split_authority(authority: str, default_port: int) -> tuple[str, int]:
    value = authority.strip()
    if not value or any(ch.isspace() or ord(ch) < 33 for ch in value) or "@" in value:
        raise HTTPParseError("The destination authority is invalid.")
    host: str
    port_text: str | None = None
    if value.startswith("["):
        end = value.find("]")
        if end < 0:
            raise HTTPParseError("The IPv6 destination is missing a closing bracket.")
        host = value[1:end]
        suffix = value[end + 1:]
        if suffix:
            if not suffix.startswith(":"):
                raise HTTPParseError("The destination authority is invalid.")
            port_text = suffix[1:]
    elif value.count(":") == 1:
        host, port_text = value.rsplit(":", 1)
    elif value.count(":") > 1:
        # Unbracketed IPv6 is accepted only when the caller supplies a default port.
        host = value
    else:
        host = value
    if not host:
        raise HTTPParseError("The destination host is empty.")
    try:
        port = int(port_text) if port_text is not None and port_text else default_port
    except ValueError as exc:
        raise HTTPParseError("The destination port is invalid.") from exc
    if not 1 <= port <= 65535:
        raise HTTPParseError("The destination port must be between 1 and 65535.")
    return host, port


def _client_authenticated(headers: list[tuple[str, str]], proxy_config: dict[str, Any]) -> bool:
    if not proxy_config.get("authEnabled"):
        return True
    values = header_values(headers, "Proxy-Authorization")
    if not values or not values[-1].lower().startswith("basic "):
        return False
    try:
        raw = base64.b64decode(values[-1].split(None, 1)[1], validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, IndexError):
        return False
    if ":" not in raw:
        return False
    username, password = raw.split(":", 1)
    return hmac.compare_digest(username, str(proxy_config.get("username", ""))) and hmac.compare_digest(
        password, str(proxy_config.get("password", ""))
    )


def _parse_request_target(method: str, target: str, headers: list[tuple[str, str]]) -> tuple[str, int, str, str]:
    """Return host, port, origin-form path, and absolute-form URL (HTTP only)."""
    if method == "CONNECT":
        host, port = _split_authority(target, 443)
        return host, port, "", ""
    if target == "*":
        hosts = header_values(headers, "Host")
        if not hosts:
            raise HTTPParseError("A Host header is required for an HTTP proxy request.")
        host, port = _split_authority(hosts[-1], 80)
        return host, port, "*", ""
    try:
        parsed = urlsplit(target)
    except ValueError as exc:
        raise HTTPParseError("The HTTP request target is invalid.") from exc
    if parsed.scheme:
        if parsed.scheme.lower() != "http" or not parsed.hostname:
            raise HTTPParseError("Use CONNECT for HTTPS requests; only HTTP absolute-form is supported here.")
        if parsed.username is not None or parsed.password is not None:
            raise HTTPParseError("Credentials must not be embedded in a request URL.")
        try:
            port = parsed.port or 80
        except ValueError as exc:
            raise HTTPParseError("The request URL has an invalid port.") from exc
        host = parsed.hostname
        if not 1 <= port <= 65535:
            raise HTTPParseError("The request URL port is invalid.")
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        absolute = f"http://{target.split('://', 1)[1]}"
        if "#" in absolute:
            absolute = absolute.split("#", 1)[0]
        return host, port, path, absolute
    hosts = header_values(headers, "Host")
    if not hosts:
        raise HTTPParseError("A Host header is required for an HTTP proxy request.")
    host, port = _split_authority(hosts[-1], 80)
    if not target.startswith("/"):
        raise HTTPParseError("The HTTP proxy request target must be an absolute URL or origin-form path.")
    return host, port, target.split("#", 1)[0], ""


def _send_auth_required(client: socket.socket) -> None:
    body = b"Proxy authentication required."
    response = (
        b"HTTP/1.1 407 Proxy Authentication Required\r\n"
        b'Proxy-Authenticate: Basic realm="CyrusAsha ProxyHub"\r\n'
        b"Content-Type: text/plain; charset=utf-8\r\n"
        + f"Content-Length: {len(body)}\r\n".encode("ascii")
        + b"Connection: close\r\n\r\n"
        + body
    )
    try:
        client.sendall(response)
    except OSError:
        pass


class HTTPProxyHandler(ProxyRequestHandler):
    client_protocol = "HTTP"

    def handle(self) -> None:
        client: socket.socket = self.request
        client.settimeout(60)
        started = time.monotonic()
        remote: socket.socket | None = None
        method = ""
        target_label = ""
        status: int | str = 502
        bytes_in = 0
        bytes_out = 0
        level = "INFO"
        message = ""
        protocol = "HTTP"
        try:
            raw_head = read_http_head(client)
            if not raw_head:
                return
            method, target, _version, headers = parse_http_head(raw_head)
            current = self.server.config_provider()
            proxy_cfg = current["proxies"]["http"]
            protocol = "CONNECT" if method == "CONNECT" else "HTTP"
            if not _client_authenticated(headers, proxy_cfg):
                _send_auth_required(client)
                status, level, message = 407, "WARN", "Local HTTP proxy authentication failed."
                return
            host, port, origin_path, absolute_url = _parse_request_target(method, target, headers)
            target_label = f"{host}:{port}"
            self.server.events.publish(
                level="INFO", component="CyrusAsha.Core", protocol=protocol,
                client=str(self.client_address[0]), method=method, target=target_label,
                status="pending", message="Proxy request accepted.",
            )
            if domain_matches(host, current["filter"].get("blockedDomains", [])):
                send_http_error(client, 403, "Forbidden", "This destination is blocked by CyrusAsha ProxyHub.")
                status, level, message = 403, "WARN", "Destination blocked by the local domain filter."
                return
            upstream = current["upstream"]
            if method == "CONNECT":
                remote = open_tunnel(host, port, upstream)
                client.sendall(b"HTTP/1.1 200 Connection Established\r\nProxy-Agent: CyrusAsha-ProxyHub\r\n\r\n")
                bytes_in, bytes_out, _ = relay_bidirectional(client, remote, capture_status=False)
                status = 200
            else:
                content_length_values = header_values(headers, "Content-Length")
                transfer_values = header_values(headers, "Transfer-Encoding")
                if len(content_length_values) > 1 and len(set(content_length_values)) != 1:
                    raise HTTPParseError("Conflicting Content-Length headers were rejected.")
                if content_length_values and transfer_values:
                    raise HTTPParseError("A request cannot contain both Content-Length and Transfer-Encoding.")
                body_length = 0
                if content_length_values:
                    raw_length = content_length_values[-1]
                    if not raw_length.isascii() or not raw_length.isdigit():
                        raise HTTPParseError("Content-Length must be a non-negative integer.")
                    body_length = int(raw_length)
                transfer_codings = [
                    coding.strip().lower()
                    for value in transfer_values
                    for coding in value.split(",")
                    if coding.strip()
                ]
                if transfer_values and (
                    not transfer_codings
                    or transfer_codings[-1] != "chunked"
                    or "chunked" in transfer_codings[:-1]
                ):
                    raise HTTPParseError("Only a final chunked Transfer-Encoding is supported.")
                remote, use_absolute_form = open_http_request_socket(host, port, upstream)
                connection_tokens = {
                    item.strip().lower()
                    for value in header_values(headers, "Connection")
                    for item in value.split(",")
                    if item.strip()
                }
                output_headers: list[tuple[str, str]] = []
                saw_host = False
                saw_transfer_encoding = False
                for name, value in headers:
                    lower = name.lower()
                    if lower in _HOP_BY_HOP or lower in connection_tokens or lower == "expect":
                        continue
                    if lower == "host":
                        if not saw_host:
                            output_headers.append(("Host", f"[{host}]:{port}" if ":" in host else (f"{host}:{port}" if port != 80 else host)))
                            saw_host = True
                        continue
                    if lower == "transfer-encoding":
                        saw_transfer_encoding = True
                    output_headers.append((name, value))
                if not saw_host:
                    output_headers.append(("Host", f"[{host}]:{port}" if ":" in host else (f"{host}:{port}" if port != 80 else host)))
                if use_absolute_form and upstream.get("username"):
                    auth = base64.b64encode(
                        f"{upstream['username']}:{upstream['password']}".encode()
                    ).decode("ascii")
                    output_headers.append(("Proxy-Authorization", f"Basic {auth}"))
                output_headers.append(("Connection", "close"))
                request_target = absolute_url if use_absolute_form and absolute_url else origin_path
                request_line = f"{method} {request_target} HTTP/1.1\r\n"
                serialized = request_line + "".join(f"{name}: {value}\r\n" for name, value in output_headers) + "\r\n"
                remote.sendall(serialized.encode("iso-8859-1", "replace"))
                if any(value.lower() == "100-continue" for value in header_values(headers, "Expect")):
                    client.sendall(b"HTTP/1.1 100 Continue\r\n\r\n")
                if saw_transfer_encoding:
                    bytes_in += copy_chunked(client, remote)
                elif content_length_values:
                    bytes_in += copy_exact(client, remote, body_length)
                remote.settimeout(None)
                bytes_to_server, bytes_to_client, response_status = relay_bidirectional(client, remote)
                bytes_in += bytes_to_server
                bytes_out = bytes_to_client
                status = response_status if response_status is not None else "?"
            level = "WARN" if isinstance(status, int) and status >= 400 else "INFO"
        except (HTTPParseError, ValueError) as exc:
            status = 400
            level = "WARN"
            message = str(exc)
            try:
                send_http_error(client, 400, "Bad Request", "The proxy could not parse this request.")
            except OSError:
                pass
        except (ProxyConnectError, OSError, TimeoutError) as exc:
            status = 502
            level = "ERROR"
            message = str(exc) or exc.__class__.__name__
            send_http_error(client, 502, "Bad Gateway", "CyrusAsha ProxyHub could not reach the destination.")
        except Exception as exc:  # noqa: BLE001 -- one malformed peer must not terminate the proxy listener.
            status = 502
            level = "ERROR"
            message = exc.__class__.__name__
            send_http_error(client, 502, "Bad Gateway", "CyrusAsha ProxyHub could not complete the request.")
        finally:
            if remote is not None:
                try:
                    remote.close()
                except OSError:
                    pass
            if method:
                self.server.events.publish(
                    level=level,
                    component="CyrusAsha.Proxy",
                    protocol=protocol,
                    client=str(self.client_address[0]),
                    method=method,
                    target=target_label,
                    status=status,
                    duration_ms=(time.monotonic() - started) * 1000,
                    bytes_in=bytes_in,
                    bytes_out=bytes_out,
                    message=message,
                )


class HTTPProxyServer(ThreadedTCPServer):
    pass
