from __future__ import annotations

import argparse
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
            proxy_state = self.manager.start_all()
            for name, state in proxy_state.items():
                if state.get("error"):
                    self.events.publish(
                        level="ERROR", component="CyrusAsha.Core", protocol=name.upper(),
                        target=state.get("endpoint", ""), message=state["error"],
                    )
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
        except KeyboardInterrupt:
            return 0
        except (ConfigError, OSError) as exc:
            self._write_startup_error(exc)
            _console_write(f"CyrusAsha ProxyHub could not start: {exc}", error=True)
            return 1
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
    parser = argparse.ArgumentParser(description="Portable, loopback-only CyrusAsha HTTP and SOCKS proxy dashboard.")
    parser.add_argument("--config", type=Path, help="Use a custom JSON configuration file.")
    parser.add_argument("--no-browser", action="store_true", help="Start the local services without opening a browser window.")
    parser.add_argument("--version", action="store_true", help="Print the app version and exit.")
    arguments = parser.parse_args(argv)
    if arguments.version:
        _console_write(f"CyrusAsha ProxyHub {__version__}")
        return 0
    try:
        return ProxyHubApplication(arguments.config, open_browser=not arguments.no_browser).run()
    except (ConfigError, OSError) as exc:
        ProxyHubApplication._write_startup_error(exc)
        _console_write(f"CyrusAsha ProxyHub could not start: {exc}", error=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
