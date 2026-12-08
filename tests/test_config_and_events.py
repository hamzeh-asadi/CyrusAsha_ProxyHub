from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from cyrusasha_proxyhub.config import ConfigError, ConfigStore, validate_config
from cyrusasha_proxyhub.events import EventBus


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.path = Path(self.tempdir.name) / "config.json"
        self.store = ConfigStore(self.path)

    def tearDown(self):
        self.tempdir.cleanup()

    def test_defaults_are_loopback_ports_and_both_protocols_enabled(self):
        config = self.store.get()
        self.assertTrue(config["proxies"]["http"]["enabled"])
        self.assertTrue(config["proxies"]["socks5"]["enabled"])
        self.assertEqual(config["proxies"]["http"]["bindAddress"], "127.0.0.1")
        self.assertEqual(config["proxies"]["socks5"]["bindAddress"], "127.0.0.1")
        legacy = validate_config({"proxies":{"http":{"port":8118},"socks5":{"port":1080}}})
        self.assertEqual(legacy["proxies"]["http"]["bindAddress"], "127.0.0.1")
        self.assertEqual(legacy["proxies"]["socks5"]["bindAddress"], "127.0.0.1")
        self.assertEqual(config["proxies"]["http"]["port"], 8118)
        self.assertEqual(config["proxies"]["socks5"]["port"], 1080)
        self.assertEqual(config["ui"]["port"], 9090)
        self.assertEqual(config["ui"]["proxyProtocol"], "http")

    def test_desktop_protocol_is_limited_to_http_or_socks5(self):
        self.assertEqual(validate_config({"ui":{"proxyProtocol":"socks5"}})["ui"]["proxyProtocol"], "socks5")
        self.assertEqual(validate_config({"ui":{"proxyProtocol":"unknown"}})["ui"]["proxyProtocol"], "http")

    def test_bind_addresses_accept_literal_ipv4_and_normalize_whitespace(self):
        cfg = validate_config({"proxies": {
            "http": {"bindAddress": " 172.16.2.136 "},
            "socks5": {"bindAddress": "192.168.1.20"},
        }})
        self.assertEqual(cfg["proxies"]["http"]["bindAddress"], "172.16.2.136")
        self.assertEqual(cfg["proxies"]["socks5"]["bindAddress"], "192.168.1.20")

    def test_bind_addresses_reject_hostnames_ipv6_and_wildcard(self):
        for address in ("localhost", "::1", "0.0.0.0", "8.8.8.8", "224.0.0.1", "255.255.255.255", "999.0.0.1"):
            with self.subTest(address=address), self.assertRaises(ConfigError):
                validate_config({"proxies": {"http": {"bindAddress": address}}})

    def test_ports_below_1024_and_listener_collisions_are_rejected(self):
        with self.assertRaises(ConfigError):
            validate_config({"proxies":{"http":{"port":80}}})
        with self.assertRaises(ConfigError):
            validate_config({"proxies":{"http":{"port":34567},"socks5":{"port":34567}}})
        # The native desktop does not bind a dashboard port; on a fallback build,
        # the local dashboard automatically selects a nearby port if needed.
        self.assertEqual(validate_config({"ui":{"port":8118}})["ui"]["port"], 8118)

    def test_domains_are_normalized_and_parent_matches_subdomains(self):
        cfg = validate_config({"filter":{"blockedDomains":[".Example.COM.","example.com"]}})
        self.assertEqual(cfg["filter"]["blockedDomains"], ["example.com"])

    def test_auth_requires_complete_credentials(self):
        with self.assertRaises(ConfigError):
            validate_config({"proxies":{"socks5":{"authEnabled":True,"username":"only-user"}}})

    def test_update_is_atomic_and_preserves_password_if_ui_field_is_blank(self):
        self.store.update({"upstream":{"type":"http","host":"proxy.example","port":8080,"username":"alice","password":"secret"}})
        config = self.store.update({"ui":{"language":"fa"},"upstream":{"password":""}})
        self.assertEqual(config["upstream"]["password"], "secret")
        self.assertEqual(config["ui"]["language"], "fa")
        on_disk = json.loads(self.path.read_text(encoding="utf-8"))
        # Windows encrypts secrets with DPAPI. Other platforms intentionally do not persist them.
        if __import__("os").name != "nt":
            self.assertEqual(on_disk["upstream"]["password"], "")
        else:
            self.assertTrue(on_disk["upstream"]["password"].startswith("dpapi:v1:"))

    def test_disabling_password_auth_clears_the_saved_secret(self):
        self.store.update({"proxies":{"http":{"authEnabled":True,"username":"user","password":"secret"}}})
        updated = self.store.update({"proxies":{"http":{"authEnabled":False,"username":"","password":"","clearPassword":True}}})
        self.assertEqual(updated["proxies"]["http"]["password"], "")
        on_disk = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(on_disk["proxies"]["http"]["password"], "")

    def test_invalid_update_does_not_replace_existing_file(self):
        self.store.update({"ui":{"language":"fa"}})
        before = self.path.read_text(encoding="utf-8")
        with self.assertRaises(ConfigError):
            self.store.update({"proxies":{"http":{"port":1080}}})
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)


class EventBusTests(unittest.TestCase):
    def test_event_shape_snapshot_and_jsonl_csv_exports(self):
        bus = EventBus()
        queue = bus.subscribe()
        event = bus.publish(component="CyrusAsha.Proxy",protocol="HTTP",method="GET",target="example.com:80",status=200)
        self.assertEqual(queue.get_nowait()["id"], event["id"])
        self.assertEqual(bus.snapshot(limit=10)[0]["target"], "example.com:80")
        self.assertIn('"protocol":"HTTP"', bus.export_jsonl([event]))
        self.assertIn("example.com:80", bus.export_csv([event]))
        self.assertEqual(bus.stats()["totalRequests"], 1)
        bus.unsubscribe(queue)


if __name__ == "__main__":
    unittest.main()
