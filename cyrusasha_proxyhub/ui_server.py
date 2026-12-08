from __future__ import annotations

import ipaddress
import json
import mimetypes
import queue
import secrets
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from . import __version__
from .config import ConfigError, ConfigStore, public_config
from .events import EventBus
from .manager import ProxyManager
from .paths import app_data_dir, resource_root
from .upstream import ProxyConnectError, test_upstream


class _LocalHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False
    allow_reuse_address = True


class LocalUIServer:
    def __init__(
        self,
        config: ConfigStore,
        events: EventBus,
        manager: ProxyManager,
        shutdown_callback: Callable[[], None],
    ):
        self.config = config
        self.events = events
        self.manager = manager
        self.shutdown_callback = shutdown_callback
        self.token = secrets.token_urlsafe(32)
        self.shutdown_event = threading.Event()
        root = resource_root()
        self.static_root = root / "cyrusasha_proxyhub" / "web"
        self.brand_path = root / "assets" / "CyrusAsha-Banner-256.png"
        self.license_paths = {
            "/licenses/LICENSE": root / "licenses" / "LICENSE" if (root / "licenses" / "LICENSE").exists() else root / "LICENSE",
            "/licenses/CYRUSASHA-ARTWORK-LICENSE.txt": (
                root / "licenses" / "CYRUSASHA-ARTWORK-LICENSE.txt"
                if (root / "licenses" / "CYRUSASHA-ARTWORK-LICENSE.txt").exists()
                else root / "assets" / "CYRUSASHA-ARTWORK-LICENSE.txt"
            ),
        }
        self.server: _LocalHTTPServer | None = None
        self._bind()

    def _bind(self) -> None:
        requested = int(self.config.get()["ui"]["port"])
        try:
            server = _LocalHTTPServer(("127.0.0.1", requested), _UIRequestHandler)
        except OSError as preferred_error:
            try:
                # Port 0 asks the operating system to atomically assign an available port.
                server = _LocalHTTPServer(("127.0.0.1", 0), _UIRequestHandler)
            except OSError as fallback_error:
                raise OSError(
                    f"Could not bind the local dashboard on preferred port {requested} "
                    "or an automatically selected loopback port."
                ) from fallback_error

            port = int(server.server_port)
            if not 1024 <= port <= 65535:
                server.server_close()
                raise OSError("The operating system selected an invalid local dashboard port.") from preferred_error
            try:
                self.config.set_ui_port(port)
            except (ConfigError, OSError) as exc:
                self.events.publish(
                    level="WARN", component="CyrusAsha.Core", protocol="UI",
                    target=f"127.0.0.1:{port}",
                    message=f"Using the available dashboard port {port}, but could not save it for the next run ({exc.__class__.__name__}).",
                )
            self.events.publish(
                level="WARN", component="CyrusAsha.Core", protocol="UI",
                target=f"127.0.0.1:{port}",
                message=f"Dashboard port {requested} was unavailable; automatically using free loopback port {port}.",
            )

        server.app = self  # type: ignore[attr-defined]
        self.server = server

    @property
    def url(self) -> str:
        if self.server is None:
            return ""
        return f"http://127.0.0.1:{self.server.server_port}/"

    def serve_forever(self) -> None:
        assert self.server is not None
        self.server.serve_forever(poll_interval=0.25)

    def shutdown(self) -> None:
        self.shutdown_event.set()
        if self.server is not None:
            try:
                self.server.shutdown()
            except (OSError, RuntimeError):
                pass
            try:
                self.server.server_close()
            except OSError:
                pass


class _UIRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "CyrusAsha-ProxyHub"
    sys_version = ""

    @property
    def app(self) -> LocalUIServer:
        return self.server.app  # type: ignore[attr-defined]

    def log_message(self, _format: str, *args: Any) -> None:
        # Avoid leaking request URLs (which can contain private query values) to stdout.
        return

    def _send(self, status: int, body: bytes, content_type: str = "application/json; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        if content_type.startswith("text/html"):
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                "connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            )
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, status: int, value: Any) -> None:
        self._send(status, json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))

    def _check_local_request(self) -> bool:
        try:
            if not ipaddress.ip_address(self.client_address[0]).is_loopback:
                return False
        except ValueError:
            return False
        host_header = self.headers.get("Host", "").strip().lower()
        if host_header:
            host = host_header
            if host.startswith("["):
                end = host.find("]")
                hostname = host[:end + 1] if end >= 0 else host
                suffix = host[end + 1:] if end >= 0 else ""
            elif host.count(":") == 1:
                hostname, suffix_port = host.rsplit(":", 1)
                suffix = ":" + suffix_port
            else:
                hostname, suffix = host, ""
            if hostname not in {"127.0.0.1", "localhost", "[::1]"}:
                return False
            if suffix and suffix != f":{self.server.server_port}":
                return False
        origin = self.headers.get("Origin")
        if origin:
            allowed = {
                f"http://127.0.0.1:{self.server.server_port}",
                f"http://localhost:{self.server.server_port}",
            }
            if origin.rstrip("/") not in allowed:
                return False
        return True

    def _authorized(self, *, allow_query_token: bool = False) -> bool:
        token = self.headers.get("X-CyrusAsha-Token", "")
        if allow_query_token:
            query_token = parse_qs(urlsplit(self.path).query).get("token", [""])[0]
            token = token or query_token
        return secrets.compare_digest(token, self.app.token)

    def _read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Invalid Content-Length.") from exc
        if length < 0 or length > 1024 * 1024:
            raise ValueError("Request body must be no larger than 1 MiB.")
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Request body must be valid UTF-8 JSON.") from exc
        if not isinstance(data, dict):
            raise TypeError("Request body must be a JSON object.")
        return data

    def do_GET(self) -> None:
        if not self._check_local_request():
            self._json(403, {"error": "Local access only."})
            return
        path = urlsplit(self.path).path
        if path == "/":
            self._serve_index()
            return
        if path in {"/app.js", "/styles.css"}:
            self._serve_static(self.app.static_root / path.lstrip("/"))
            return
        if path == "/assets/CyrusAsha-Banner.png":
            self._serve_static(self.app.brand_path)
            return
        if path in self.app.license_paths:
            self._serve_static(self.app.license_paths[path])
            return
        if not path.startswith("/api/"):
            self._json(404, {"error": "Not found."})
            return
        if not self._authorized(allow_query_token=(path == "/api/events")):
            self._json(401, {"error": "This local dashboard session is no longer valid. Refresh the page."})
            return
        if path == "/api/state":
            cfg = self.app.config.get()
            self._json(200, {
                "version": __version__,
                "url": self.app.url,
                "config": public_config(cfg),
                "proxies": self.app.manager.state(),
                "stats": self.app.events.stats(),
                "logFile": str(app_data_dir() / "logs" / "proxyhub.jsonl") if cfg["logging"]["persistToFile"] else "",
            })
            return
        if path == "/api/logs":
            query = parse_qs(urlsplit(self.path).query)
            try:
                limit = max(1, min(1000, int(query.get("limit", ["300"])[0])))
                since_id = max(0, int(query.get("since", ["0"])[0]))
            except ValueError:
                self._json(400, {"error": "Log paging values must be integers."})
                return
            self._json(200, {"events": self.app.events.snapshot(limit=limit, since_id=since_id)})
            return
        if path == "/api/events":
            self._stream_events()
            return
        self._json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        if not self._check_local_request():
            self._json(403, {"error": "Local access only."})
            return
        path = urlsplit(self.path).path
        if not path.startswith("/api/"):
            self._json(404, {"error": "Not found."})
            return
        if not self._authorized():
            self._json(401, {"error": "This local dashboard session is no longer valid. Refresh the page."})
            return
        try:
            body = self._read_json()
        except (TypeError, ValueError) as exc:
            self._json(400, {"error": str(exc)})
            return
        if path == "/api/config":
            try:
                old_port = int(self.app.config.get()["ui"]["port"])
                updated = self.app.config.update(body)
                self.app.events.configure(
                    updated["logging"]["maxEntries"],
                    updated["logging"]["persistToFile"],
                    app_data_dir() / "logs" / "proxyhub.jsonl",
                )
                proxy_state = self.app.manager.apply_config()
                self.app.events.publish(level="INFO", component="CyrusAsha.Core", message="Settings saved and proxy listeners reloaded.")
                self._json(200, {
                    "ok": True,
                    "config": public_config(updated),
                    "proxies": proxy_state,
                    "restartDashboardRequired": updated["ui"]["port"] != old_port,
                })
            except (ConfigError, OSError, ValueError) as exc:
                self._json(400, {"error": str(exc)})
            return
        if path == "/api/control":
            action = str(body.get("action", ""))
            proxy = str(body.get("proxy", ""))
            if action == "start_all":
                result = self.app.manager.start_all()
            elif action == "stop_all":
                self.app.manager.stop_all()
                result = self.app.manager.state()
            elif action == "restart_all":
                result = self.app.manager.apply_config()
            elif action == "start" and proxy in {"http", "socks5"}:
                result = {proxy: self.app.manager.start(proxy)}
            elif action == "stop" and proxy in {"http", "socks5"}:
                result = {proxy: self.app.manager.stop(proxy)}
            elif action == "quit":
                self._json(200, {"ok": True})
                threading.Timer(0.4, self.app.shutdown_callback).start()
                return
            else:
                self._json(400, {"error": "Unsupported control action."})
                return
            self._json(200, {"ok": True, "proxies": result})
            return
        if path == "/api/test-upstream":
            try:
                cfg = self.app.config.get()
                incoming = body.get("upstream", {})
                if not isinstance(incoming, dict):
                    raise ConfigError("Upstream settings must be an object.")
                candidate = dict(cfg["upstream"])
                candidate.update({key: value for key, value in incoming.items() if key in candidate})
                # Empty password fields preserve the in-memory credential during a test.
                if not incoming.get("password"):
                    candidate["password"] = cfg["upstream"].get("password", "")
                result = test_upstream(candidate)
                self._json(200, result)
            except (ProxyConnectError, OSError, TimeoutError, ConfigError, ValueError) as exc:
                self._json(200, {"ok": False, "message": str(exc)})
            return
        if path == "/api/logs/clear":
            self.app.events.clear()
            self._json(200, {"ok": True})
            return
        self._json(404, {"error": "Not found."})

    def _serve_index(self) -> None:
        path = self.app.static_root / "index.html"
        try:
            html = path.read_text(encoding="utf-8").replace("__SESSION_TOKEN__", self.app.token)
        except OSError:
            self._json(500, {"error": "The embedded dashboard files are missing."})
            return
        self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")

    def _serve_static(self, path: Path) -> None:
        if path == self.app.brand_path or path in self.app.license_paths.values():
            try:
                body = path.read_bytes()
            except OSError:
                self._json(404, {"error": "Brand artwork is missing."})
                return
        else:
            root = self.app.static_root.resolve()
            try:
                resolved = path.resolve(strict=True)
                if root not in resolved.parents or not resolved.is_file():
                    self._json(404, {"error": "Not found."})
                    return
                body = resolved.read_bytes()
            except (OSError, RuntimeError):
                self._json(404, {"error": "Not found."})
                return
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self._send(200, body, content_type)

    def _stream_events(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-store")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        subscriber = self.app.events.subscribe()
        try:
            self.wfile.write(b": CyrusAsha ProxyHub event stream ready\n\n")
            self.wfile.flush()
            while not self.app.shutdown_event.is_set():
                try:
                    event = subscriber.get(timeout=15)
                    data = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
                    self.wfile.write(f"id: {event['id']}\ndata: {data}\n\n".encode())
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            self.app.events.unsubscribe(subscriber)
