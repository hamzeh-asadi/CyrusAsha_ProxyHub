from __future__ import annotations

import ipaddress
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from cyrusasha_proxyhub.config import ConfigStore
from cyrusasha_proxyhub.events import EventBus
from cyrusasha_proxyhub.http_proxy import HTTPProxyHandler
from cyrusasha_proxyhub.manager import ProxyManager


class ProxyManagerTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.store = ConfigStore(Path(self.tempdir.name) / "config.json")
        self.events = EventBus()
        self.manager = ProxyManager(self.store, self.events)

    def tearDown(self):
        self.manager.shutdown()
        self.tempdir.cleanup()

    @staticmethod
    def _free_port(address: str) -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind((address, 0))
            return int(probe.getsockname()[1])

    def test_listeners_bind_to_configured_loopback_and_report_effective_endpoints(self):
        address = "127.0.0.1"
        ports: set[int] = set()
        while len(ports) < 2:
            ports.add(self._free_port(address))
        http_port, socks_port = sorted(ports)
        self.store.update({"proxies": {
            "http": {"bindAddress": address, "port": http_port},
            "socks5": {"bindAddress": address, "port": socks_port},
        }})

        state = self.manager.apply_config()
        for name, port in (("http", http_port), ("socks5", socks_port)):
            with self.subTest(listener=name):
                listener = state[name]
                self.assertTrue(listener["running"])
                self.assertEqual(listener["bindAddress"], address)
                self.assertEqual(listener["host"], address)
                self.assertEqual(listener["port"], port)
                self.assertEqual(listener["endpoint"], f"{address}:{port}")
                with socket.create_connection((address, port), timeout=2):
                    pass

        self.manager.stop_all()
        stopped = self.manager.state()
        for name, port in (("http", http_port), ("socks5", socks_port)):
            with self.subTest(stopped_listener=name):
                self.assertFalse(stopped[name]["running"])
                self.assertEqual(stopped[name]["endpoint"], f"{address}:{port}")

    def test_lan_without_credentials_is_refused_before_bind(self):
        self.store.update({"proxies": {"http": {"bindAddress": "192.168.25.44", "authEnabled": False}}})
        state = self.manager.start("http")
        self.assertFalse(state["running"])
        self.assertIn("require a username", state["error"])

    def test_confirmed_lan_filters_clients_before_protocol(self):
        class RecordingServer:
            def __init__(self, address, *_args, **_kwargs):
                self.server_address = address
            def verify_request(self, _request, _client):
                return True
            def serve_forever(self, **_kwargs):
                pass
            def shutdown(self):
                pass
            def server_close(self):
                pass

        self.store.update({"proxies": {"http": {"bindAddress": "192.168.25.44", "authEnabled": False}}})
        self.manager._DEFINITIONS = {"http": (RecordingServer, HTTPProxyHandler)}
        with patch("cyrusasha_proxyhub.manager.trusted_lan_subnet", return_value=None):
            self.assertFalse(self.manager.start("http", confirm_trusted_lan=True)["running"])
        with patch("cyrusasha_proxyhub.manager.trusted_lan_subnet", return_value=ipaddress.IPv4Network("192.168.25.0/24")):
            self.assertTrue(self.manager.start("http", confirm_trusted_lan=True)["running"])
        server = self.manager._instances["http"]["server"]
        self.assertTrue(server.verify_request(None, ("192.168.25.31", 12345)))
        self.assertFalse(server.verify_request(None, ("192.168.24.31", 12345)))
        self.assertFalse(server.verify_request(None, ("203.0.113.31", 12345)))
        self.assertFalse(server.verify_request(None, ("127.0.0.1", 12345)))

    def test_manager_passes_private_ipv4_to_server_and_reports_effective_endpoint(self):
        class RecordingServer:
            def __init__(self, address: tuple[str, int], _handler: Any, **_kwargs: Any):
                self.server_address = address
                self._stopped = threading.Event()

            def serve_forever(self, **_kwargs: Any) -> None:
                self._stopped.wait()

            def shutdown(self) -> None:
                self._stopped.set()

            def server_close(self) -> None:
                pass

        self.store.update({"proxies": {
            "http": {"bindAddress": "172.16.2.136", "port": 34567, "authEnabled": True, "username": "test", "password": "synthetic"},
            "socks5": {"enabled": False},
        }})
        self.manager._DEFINITIONS = {"http": (RecordingServer, HTTPProxyHandler)}

        listener = self.manager.start("http")
        self.assertTrue(listener["running"])
        self.assertEqual(listener["bindAddress"], "172.16.2.136")
        self.assertEqual(listener["host"], "172.16.2.136")
        self.assertEqual(listener["endpoint"], "172.16.2.136:34567")
        stopped = self.manager.stop("http")
        self.assertFalse(stopped["running"])
        self.assertEqual(stopped["endpoint"], "172.16.2.136:34567")

    def test_bind_failure_keeps_configured_endpoint_and_reports_os_error(self):
        class UnavailableAddressServer:
            def __init__(self, *_args: Any, **_kwargs: Any):
                raise OSError("Cannot assign requested address")

        self.store.update({"proxies": {
            "http": {"bindAddress": "172.16.2.136", "port": 34567, "authEnabled": True, "username": "test", "password": "synthetic"},
            "socks5": {"enabled": False},
        }})
        self.manager._DEFINITIONS = {"http": (UnavailableAddressServer, HTTPProxyHandler)}

        listener = self.manager.start("http")
        self.assertFalse(listener["running"])
        self.assertEqual(listener["bindAddress"], "172.16.2.136")
        self.assertEqual(listener["host"], "172.16.2.136")
        self.assertEqual(listener["endpoint"], "172.16.2.136:34567")
        self.assertIn("Could not listen on 172.16.2.136:34567", listener["error"])
        self.assertIn("Cannot assign requested address", listener["error"])

        events = self.events.snapshot(limit=10)
        self.assertTrue(any(
            event["level"] == "ERROR"
            and event["target"] == "172.16.2.136:34567"
            and "Cannot assign requested address" in event["message"]
            for event in events
        ))


if __name__ == "__main__":
    unittest.main()
