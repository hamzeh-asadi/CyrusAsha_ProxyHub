from __future__ import annotations

import select
import socket
import time


class HTTPParseError(ValueError):
    pass


def read_socket_line(sock: socket.socket, limit: int = 8192) -> bytes:
    line = bytearray()
    while len(line) < limit:
        value = sock.recv(1)
        if not value:
            raise HTTPParseError("The client closed the connection before finishing the HTTP header.")
        line.extend(value)
        if value == b"\n":
            return bytes(line)
    raise HTTPParseError("An HTTP header line exceeded the 8192-byte limit.")


def read_http_head(sock: socket.socket, limit: int = 65536) -> bytes:
    data = bytearray()
    while len(data) < limit:
        byte = sock.recv(1)
        if not byte:
            if not data:
                return b""
            raise HTTPParseError("The connection ended in the middle of an HTTP header.")
        data.extend(byte)
        if data.endswith(b"\r\n\r\n"):
            return bytes(data)
    raise HTTPParseError("HTTP request headers exceeded the 64 KiB limit.")


def parse_http_head(data: bytes) -> tuple[str, str, str, list[tuple[str, str]]]:
    try:
        text = data.decode("iso-8859-1")
    except UnicodeDecodeError as exc:
        raise HTTPParseError("The HTTP request header is not valid.") from exc
    lines = text.split("\r\n")
    if not lines or len(lines[0].split()) != 3:
        raise HTTPParseError("The HTTP request line is malformed.")
    method, target, version = lines[0].split()
    if not method.isascii() or not method or any(ch not in "!#$%&'*+-.^_`|~0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" for ch in method) or not version.startswith("HTTP/"):
        raise HTTPParseError("The HTTP request line is malformed.")
    headers: list[tuple[str, str]] = []
    for line in lines[1:]:
        if not line:
            break
        if line[:1] in {" ", "\t"} or ":" not in line:
            raise HTTPParseError("An HTTP request header is malformed.")
        name, value = line.split(":", 1)
        name = name.strip()
        value = value.strip()
        if not name or any(ch not in "!#$%&'*+-.^_`|~0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" for ch in name):
            raise HTTPParseError("An HTTP request header name is invalid.")
        if "\r" in value or "\n" in value:
            raise HTTPParseError("An HTTP request header value is invalid.")
        headers.append((name, value))
    return method.upper(), target, version, headers


def header_values(headers: list[tuple[str, str]], name: str) -> list[str]:
    target = name.lower()
    return [value for key, value in headers if key.lower() == target]


def copy_exact(source: socket.socket, destination: socket.socket, count: int, chunk_size: int = 65536) -> int:
    copied = 0
    while copied < count:
        block = source.recv(min(chunk_size, count - copied))
        if not block:
            raise HTTPParseError("The client closed before the declared request body was complete.")
        destination.sendall(block)
        copied += len(block)
    return copied


def copy_chunked(source: socket.socket, destination: socket.socket) -> int:
    """Forward a chunked request body, including extensions and trailers, without buffering it."""
    copied = 0
    while True:
        line = read_socket_line(source)
        destination.sendall(line)
        copied += len(line)
        size_text = line.strip().split(b";", 1)[0]
        if not size_text or any(byte not in b"0123456789abcdefABCDEF" for byte in size_text):
            raise HTTPParseError("The chunked request body contains an invalid chunk size.")
        try:
            size = int(size_text, 16)
        except ValueError as exc:
            raise HTTPParseError("The chunked request body contains an invalid chunk size.") from exc
        if size < 0:
            raise HTTPParseError("The chunked request body contains an invalid chunk size.")
        if size:
            copied += copy_exact(source, destination, size)
            ending = read_exact_socket(source, 2)
            if ending != b"\r\n":
                raise HTTPParseError("A chunk in the request body is missing its CRLF terminator.")
            destination.sendall(ending)
            copied += 2
        else:
            # A zero-sized chunk is followed by zero or more trailer lines and a blank line.
            while True:
                trailer = read_socket_line(source)
                destination.sendall(trailer)
                copied += len(trailer)
                if trailer == b"\r\n":
                    return copied


def read_exact_socket(sock: socket.socket, count: int) -> bytes:
    result = bytearray()
    while len(result) < count:
        block = sock.recv(count - len(result))
        if not block:
            raise HTTPParseError("The connection ended in the middle of an HTTP body.")
        result.extend(block)
    return bytes(result)


def send_http_error(sock: socket.socket, status: int, reason: str, detail: str = "") -> None:
    body = (detail or reason).encode("utf-8", "replace")[:1024]
    response = (
        f"HTTP/1.1 {int(status)} {reason}\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii") + body
    try:
        sock.sendall(response)
    except OSError:
        pass


def relay_bidirectional(
    client: socket.socket,
    remote: socket.socket,
    *,
    capture_status: bool = True,
    idle_timeout: float = 1800.0,
) -> tuple[int, int, int | None]:
    """Relay a TCP tunnel with half-close support; returns client bytes, remote bytes, HTTP status."""
    client.settimeout(None)
    remote.settimeout(None)
    active = {client, remote}
    client_to_remote = 0
    remote_to_client = 0
    status_line = bytearray()
    status_code: int | None = None
    response_line_done = False
    last_activity = time.monotonic()
    while active:
        remaining = idle_timeout - (time.monotonic() - last_activity)
        if remaining <= 0:
            break
        try:
            readable, _, exceptional = select.select(list(active), [], list(active), min(remaining, 30.0))
        except (OSError, ValueError):
            break
        if exceptional:
            break
        if not readable:
            continue
        for source in readable:
            destination = remote if source is client else client
            try:
                data = source.recv(65536)
            except OSError:
                data = b""
            if not data:
                active.discard(source)
                try:
                    destination.shutdown(socket.SHUT_WR)
                except OSError:
                    pass
                continue
            try:
                destination.sendall(data)
            except OSError:
                active.clear()
                break
            last_activity = time.monotonic()
            if source is client:
                client_to_remote += len(data)
            else:
                remote_to_client += len(data)
                if capture_status and not response_line_done:
                    needed = max(0, 512 - len(status_line))
                    status_line.extend(data[:needed])
                    newline = status_line.find(b"\r\n")
                    if newline >= 0:
                        response_line_done = True
                        parts = bytes(status_line[:newline]).decode("latin-1", "replace").split()
                        if len(parts) > 1 and parts[0].startswith("HTTP/") and parts[1].isdigit():
                            status_code = int(parts[1])
    return client_to_remote, remote_to_client, status_code
