from __future__ import annotations

import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from cyrusasha_proxyhub.config import ConfigStore
from cyrusasha_proxyhub.events import EventBus
from cyrusasha_proxyhub.manager import ProxyManager
from cyrusasha_proxyhub.ui_server import LocalUIServer


class UIServerTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.store = ConfigStore(Path(self.tempdir.name) / "config.json")
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        self.store.update({"ui":{"port":port},"proxies":{"http":{"enabled":False},"socks5":{"enabled":False}}})
        self.events = EventBus()
        self.manager = ProxyManager(self.store, self.events)
        self.stop = threading.Event()
        self.ui = LocalUIServer(self.store, self.events, self.manager, self.stop.set)
        self.thread = threading.Thread(target=self.ui.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.ui.shutdown()
        self.thread.join(timeout=2)
        self.manager.shutdown()
        self.tempdir.cleanup()

    def request(self, path: str, *, method: str = "GET", body: dict | None = None, token: bool = True):
        headers = {}
        if token:
            headers["X-CyrusAsha-Token"] = self.ui.token
        payload = None
        if body is not None:
            payload = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        req = Request(self.ui.url.rstrip("/") + path, data=payload, headers=headers, method=method)
        return urlopen(req, timeout=3)

    def test_index_embeds_a_session_token_and_brand_asset_is_served(self):
        html = self.request("/").read().decode()
        self.assertIn(self.ui.token, html)
        self.assertIn("CyrusAsha ProxyHub", html)
        self.assertIn("DASHBOARD LOOPBACK ONLY · LISTENER IP CONFIGURABLE", html)
        self.assertIn("Closing this page will not stop ProxyHub", html)
        css = self.request("/styles.css").read().decode()
        self.assertIn("object-fit:contain", css)
        image = self.request("/assets/CyrusAsha-Banner.png").read()
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertLess(len(image), 100_000)
        self.assertIn(b"MIT License", self.request("/licenses/LICENSE").read())
        self.assertIn(b"Copyright", self.request("/licenses/CYRUSASHA-ARTWORK-LICENSE.txt").read())

    def test_dashboard_automatically_uses_a_free_loopback_port_when_preferred_port_is_busy(self):
        occupied = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        occupied.bind(("127.0.0.1", 0))
        occupied.listen(1)
        requested_port = occupied.getsockname()[1]
        self.store.set_ui_port(requested_port)
        fallback = LocalUIServer(self.store, self.events, self.manager, self.stop.set)
        try:
            selected_port = fallback.server.server_port
            self.assertNotEqual(selected_port, requested_port)
            self.assertEqual(fallback.server.server_address[0], "127.0.0.1")
            self.assertEqual(self.store.get()["ui"]["port"], selected_port)
            self.assertTrue(any(
                event["protocol"] == "UI"
                and event["target"] == f"127.0.0.1:{selected_port}"
                and "automatically using free loopback port" in event["message"]
                for event in self.events.snapshot(limit=20)
            ))
        finally:
            fallback.server.server_close()
            occupied.close()

    def test_api_requires_token_and_returns_redacted_config(self):
        with self.assertRaises(HTTPError) as error:
            self.request("/api/state", token=False)
        self.assertEqual(error.exception.code, 401)
        state = json.loads(self.request("/api/state").read())
        self.assertEqual(state["config"]["proxies"]["http"]["password"], "")
        self.assertFalse(state["proxies"]["http"]["running"])

    def test_config_post_saves_language_and_restarts_enabled_listeners(self):
        result = json.loads(self.request("/api/config", method="POST", body={"ui":{"language":"fa"}}).read())
        self.assertTrue(result["ok"])
        self.assertEqual(result["config"]["ui"]["language"], "fa")
        self.assertFalse(result["proxies"]["http"]["running"])

    def test_fallback_config_starts_only_the_selected_listener_and_can_stop_it(self):
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()

        started = json.loads(self.request(
            "/api/config",
            method="POST",
            body={
                "ui": {"proxyProtocol": "http"},
                "proxies": {
                    "http": {"enabled": True, "bindAddress": "127.0.0.1", "port": port},
                    "socks5": {"enabled": False},
                },
            },
        ).read())
        self.assertTrue(started["proxies"]["http"]["running"])
        self.assertFalse(started["proxies"]["socks5"]["running"])
        self.assertEqual(started["proxies"]["http"]["endpoint"], f"127.0.0.1:{port}")

        stopped = json.loads(self.request(
            "/api/config",
            method="POST",
            body={"proxies": {"http": {"enabled": False}, "socks5": {"enabled": False}}},
        ).read())
        self.assertFalse(stopped["proxies"]["http"]["running"])
        self.assertFalse(stopped["proxies"]["socks5"]["running"])

    def test_config_api_round_trips_a_proxy_bind_address(self):
        result = json.loads(self.request(
            "/api/config",
            method="POST",
            body={"proxies":{"http":{"enabled":False,"bindAddress":"127.0.0.2","port":34567}}},
        ).read())
        self.assertEqual(result["config"]["proxies"]["http"]["bindAddress"], "127.0.0.2")
        self.assertEqual(result["proxies"]["http"]["bindAddress"], "127.0.0.2")
        self.assertEqual(result["proxies"]["http"]["endpoint"], "127.0.0.2:34567")
        self.assertFalse(result["proxies"]["http"]["running"])
        self.assertEqual(self.ui.server.server_address[0], "127.0.0.1")

    def test_browser_origin_from_a_different_site_is_rejected(self):
        req = Request(self.ui.url + "api/state", headers={"X-CyrusAsha-Token":self.ui.token,"Origin":"https://attacker.example"})
        with self.assertRaises(HTTPError) as error:
            urlopen(req, timeout=3)
        self.assertEqual(error.exception.code, 403)


if __name__ == "__main__":
    unittest.main()
