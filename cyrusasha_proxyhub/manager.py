from __future__ import annotations

import ipaddress
import threading
from typing import Any, ClassVar

from .config import ConfigStore
from .events import EventBus
from .http_proxy import HTTPProxyHandler, HTTPProxyServer
from .network import client_in_subnet, trusted_lan_subnet
from .socks_proxy import SOCKSProxyHandler, SOCKSProxyServer


class ProxyManager:
    """Owns the configurable IPv4 proxy listeners and applies config changes live."""

    _DEFINITIONS: ClassVar[dict[str, tuple[type[Any], type[Any]]]] = {
        "http": (HTTPProxyServer, HTTPProxyHandler),
        "socks5": (SOCKSProxyServer, SOCKSProxyHandler),
    }

    def __init__(self, config: ConfigStore, events: EventBus):
        self.config = config
        self.events = events
        self._lock = threading.RLock()
        self._instances: dict[str, dict[str, Any]] = {
            name: {"server": None, "thread": None, "running": False, "error": ""}
            for name in self._DEFINITIONS
        }

    def apply_config(self, *, confirm_trusted_lan: bool = False) -> dict[str, Any]:
        self.stop_all()
        cfg = self.config.get()
        for name in self._DEFINITIONS:
            if cfg["proxies"][name]["enabled"]:
                self.start(name, confirm_trusted_lan=confirm_trusted_lan)
        return self.state()

    def start_all(self) -> dict[str, Any]:
        cfg = self.config.get()
        for name in self._DEFINITIONS:
            if cfg["proxies"][name]["enabled"]:
                self.start(name)
        return self.state()

    def start(self, name: str, *, confirm_trusted_lan: bool = False) -> dict[str, Any]:
        if name not in self._DEFINITIONS:
            raise ValueError("Unknown proxy listener.")
        with self._lock:
            instance = self._instances[name]
            if instance["running"]:
                return self._public_listener(name, instance)
            cfg = self.config.get()
            proxy_config = cfg["proxies"][name]
            if not proxy_config["enabled"]:
                instance["error"] = "This listener is disabled in configuration."
                return self._public_listener(name, instance)
            server_type, handler_type = self._DEFINITIONS[name]
            bind_address = str(proxy_config["bindAddress"])
            subnet = None
            if not ipaddress.IPv4Address(bind_address).is_loopback and not proxy_config["authEnabled"]:
                if confirm_trusted_lan:
                    subnet = trusted_lan_subnet(bind_address)
                if subnet is None:
                    instance["error"] = "LAN listeners require a username and password unless confirmed on a supported private hardware subnet."
                    return self._public_listener(name, instance)
            port = int(proxy_config["port"])
            endpoint = f"{bind_address}:{port}"
            try:
                server = server_type(
                    (bind_address, port),
                    handler_type,
                    config_provider=self.config.get,
                    events=self.events,
                )
            except OSError as exc:
                instance["running"] = False
                instance["error"] = f"Could not listen on {endpoint}: {exc}"
                self.events.publish(
                    level="ERROR", component="CyrusAsha.Core", protocol=name.upper(),
                    target=endpoint, message=instance["error"],
                )
                return self._public_listener(name, instance)
            if subnet is not None:
                prior_verify = server.verify_request

                def verify_same_subnet(request, client_address):
                    return client_in_subnet(client_address[0], subnet) and prior_verify(request, client_address)

                server.verify_request = verify_same_subnet
            thread = threading.Thread(
                target=server.serve_forever,
                kwargs={"poll_interval": 0.05},
                name=f"CyrusAsha-ProxyHub-{name}",
                daemon=True,
            )
            instance.update(server=server, thread=thread, running=True, error="")
            thread.start()
            address = server.server_address
            self.events.publish(
                level="INFO", component="CyrusAsha.Core", protocol=name.upper(),
                target=f"{address[0]}:{address[1]}", message=f"{name.upper()} listener started on {address[0]}.",
            )
            return self._public_listener(name, instance)

    def stop(self, name: str) -> dict[str, Any]:
        if name not in self._DEFINITIONS:
            raise ValueError("Unknown proxy listener.")
        with self._lock:
            instance = self._instances[name]
            server = instance["server"]
            thread = instance["thread"]
            if server is None and thread is None:
                return self._public_listener(name, instance)
            if server is not None:
                try:
                    server.shutdown()
                except (OSError, RuntimeError):
                    pass
                try:
                    server.server_close()
                except OSError:
                    pass
            if thread is not None and thread.is_alive():
                thread.join(timeout=2.0)
            instance.update(server=None, thread=None, running=False, error="")
            self.events.publish(level="INFO", component="CyrusAsha.Core", protocol=name.upper(), message=f"{name.upper()} listener stopped.")
            return self._public_listener(name, instance)

    def stop_all(self) -> None:
        for name in self._DEFINITIONS:
            self.stop(name)

    def shutdown(self) -> None:
        self.stop_all()

    def state(self) -> dict[str, Any]:
        cfg = self.config.get()
        with self._lock:
            return {
                name: self._public_listener(name, self._instances[name], cfg)
                for name in self._DEFINITIONS
            }

    def _public_listener(
        self, name: str, instance: dict[str, Any], cfg: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        cfg = cfg or self.config.get()
        proxy_cfg = cfg["proxies"][name]
        bind_address = str(proxy_cfg["bindAddress"])
        host = bind_address
        port = int(proxy_cfg["port"])
        if instance.get("server") is not None:
            address = instance["server"].server_address
            host, port = address[0], address[1]
        return {
            "enabled": bool(proxy_cfg["enabled"]),
            "running": bool(instance.get("running")),
            "bindAddress": bind_address,
            "host": host,
            "port": port,
            "endpoint": f"{host}:{port}",
            "error": str(instance.get("error", "")),
        }
