from __future__ import annotations

import argparse
import socket
import sys
import threading
import webbrowser
from pathlib import Path

from . import __version__
from .config import ConfigError, ConfigStore
from .events import EventBus
from .manager import ProxyManager
from .paths import app_data_dir
from .ui_server import LocalUIServer


def _console_write(message: str, *, error: bool = False) -> None:
    stream = sys.stderr if error else sys.stdout
    if stream is None:
        return
    try:
        stream.write(message + "\n")
        stream.flush()
    except OSError:
        pass


def _free_loopback_port(excluded: set[int]) -> int:
    for _ in range(20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = int(probe.getsockname()[1])
        if port not in excluded:
            return port
    raise OSError("Could not find a free loopback port for the bundle smoke test.")


def _self_test(config_path: Path | None) -> int:
    """Exercise a bundled listener without opening a browser or desktop window."""
    import hmac
    if not hmac.compare_digest("probe", "probe") or hmac.compare_digest("probe", "wrong"):
        return 1
    config = ConfigStore(config_path)
    events = EventBus()
    manager = ProxyManager(config, events)
    import base64

    excluded = {config.get()["ui"]["port"]}
    http_port = _free_loopback_port(excluded)
    socks_port = _free_loopback_port(excluded | {http_port})
    credentials = {"authEnabled": True, "username": "probe", "password": "synthetic"}
    try:
        config.update({"proxies": {
            "http": {**credentials, "enabled": True, "bindAddress": "127.0.0.1", "port": http_port},
            "socks5": {**credentials, "enabled": True, "bindAddress": "127.0.0.1", "port": socks_port},
        }})
        state = manager.apply_config()
        if not all(state[name]["running"] for name in ("http", "socks5")):
            raise OSError("The bundled listeners did not start.")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as echo:
            echo.bind(("127.0.0.1", 0))
            echo.listen(1)
            echo.settimeout(3)
            address = f"127.0.0.1:{echo.getsockname()[1]}"
            for password, expected in (("wrong", b"407"), ("synthetic", b"200")):
                auth = base64.b64encode(f"probe:{password}".encode()).decode()
                with socket.create_connection(("127.0.0.1", http_port), timeout=3) as client:
                    client.sendall(f"CONNECT {address} HTTP/1.1\r\nHost: {address}\r\nProxy-Authorization: Basic {auth}\r\n\r\n".encode())
                    with client.makefile("rb") as reply:
                        if expected not in reply.readline().split()[:2]:
                            raise OSError("Unexpected bundled CONNECT authentication response.")
                        if expected == b"200":
                            while reply.readline() not in (b"\r\n", b""):
                                pass
                            peer, _ = echo.accept()
                            with peer:
                                peer.settimeout(3)
                                client.sendall(b"PH")
                                with peer.makefile("rb") as upstream:
                                    received = upstream.read(2)
                                if received != b"PH":
                                    raise OSError("The bundled CONNECT tunnel did not relay bytes.")
                                peer.sendall(b"OK")
                                if reply.read(2) != b"OK":
                                    raise OSError("The bundled CONNECT tunnel did not relay the response.")
        for password, expected in ((b"wrong", b"\x01\x01"), (b"synthetic", b"\x01\x00")):
            with socket.create_connection(("127.0.0.1", socks_port), timeout=3) as client, client.makefile("rb") as reply:
                client.sendall(b"\x05\x01\x02")
                if reply.read(2) != b"\x05\x02":
                    raise OSError("The bundled SOCKS5 did not select authentication.")
                client.sendall(b"\x01\x05probe" + bytes((len(password),)) + password)
                if reply.read(2) != expected:
                    raise OSError("Unexpected bundled SOCKS5 authentication response.")
        _console_write("CyrusAsha ProxyHub self-test passed.")
        return 0
    finally:
        manager.shutdown()


class ProxyHubApplication:
    def __init__(self, config_path: Path | None = None, *, open_browser: bool = True):
        self.config = ConfigStore(config_path)
        self.events = EventBus(self.config.get()["logging"]["maxEntries"])
        current = self.config.get()
        self.events.configure(
            current["logging"]["maxEntries"],
            current["logging"]["persistToFile"],
            app_data_dir() / "logs" / "proxyhub.jsonl",
        )
        self.manager = ProxyManager(self.config, self.events)
        self.open_browser = open_browser and bool(current["ui"].get("openBrowser", True))
        self.stop_requested = threading.Event()
        self.ui: LocalUIServer | None = None
        self._ui_thread: threading.Thread | None = None

    def request_shutdown(self) -> None:
        self.stop_requested.set()

    def run(self) -> int:
        try:
            from .desktop import DesktopApplication, DesktopUnavailable

            try:
                return DesktopApplication(self.config, self.events, self.manager).run()
            except DesktopUnavailable:
                # Keep a browser fallback for environments that ship Python without Tk.
                return self._run_browser_fallback()
        except (ConfigError, OSError) as exc:
            self._write_startup_error(exc)
            _console_write(f"CyrusAsha ProxyHub could not start: {exc}", error=True)
            return 1

    def _run_browser_fallback(self) -> int:
        try:
            self.ui = LocalUIServer(self.config, self.events, self.manager, self.request_shutdown)
            self._ui_thread = threading.Thread(
                target=self.ui.serve_forever,
                name="CyrusAsha-ProxyHub-Dashboard",
                daemon=True,
            )
            self._ui_thread.start()
            self.events.publish(level="INFO", component="CyrusAsha.Core", protocol="UI", target=self.ui.url, message="Local dashboard is ready.")
            if self.open_browser:
                threading.Timer(0.35, self._open_dashboard).start()
            _console_write(f"CyrusAsha ProxyHub {__version__} is running at {self.ui.url}")
            while not self.stop_requested.wait(0.25):
                if self._ui_thread is not None and not self._ui_thread.is_alive():
                    break
            return 0
        finally:
            self.stop_requested.set()
            self.manager.shutdown()
            if self.ui is not None:
                self.ui.shutdown()
            if self._ui_thread is not None and self._ui_thread.is_alive():
                self._ui_thread.join(timeout=2)

    def _open_dashboard(self) -> None:
        if self.ui is None or self.stop_requested.is_set():
            return
        try:
            webbrowser.open(self.ui.url, new=1, autoraise=True)
        except (webbrowser.Error, OSError) as exc:
            self.events.publish(level="WARN", component="CyrusAsha.Core", protocol="UI", message=f"Could not open the default browser ({exc.__class__.__name__}).")

    @staticmethod
    def _write_startup_error(error: Exception) -> None:
        try:
            folder = app_data_dir() / "logs"
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / "startup.log").open("a", encoding="utf-8") as handle:
                handle.write(f"CyrusAsha ProxyHub startup failure: {error.__class__.__name__}: {error}\n")
        except OSError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CyrusAsha ProxyHub desktop proxy.")
    parser.add_argument("--config", type=Path, help="Use a custom JSON configuration file.")
    parser.add_argument("--no-browser", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--version", action="store_true", help="Print the app version and exit.")
    parser.add_argument("--self-test", action="store_true", help=argparse.SUPPRESS)
    arguments = parser.parse_args(argv)
    if arguments.version:
        _console_write(f"CyrusAsha ProxyHub {__version__}")
        return 0
    try:
        if arguments.self_test:
            return _self_test(arguments.config)
        return ProxyHubApplication(arguments.config, open_browser=not arguments.no_browser).run()
    except (ConfigError, OSError) as exc:
        ProxyHubApplication._write_startup_error(exc)
        _console_write(f"CyrusAsha ProxyHub could not start: {exc}", error=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
