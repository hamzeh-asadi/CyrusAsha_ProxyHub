from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from cyrusasha_proxyhub.config import (
    ConfigError,
    ConfigStore,
    fresh_default_config,
    validate_config,
)
from cyrusasha_proxyhub.events import EventBus


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.path = Path(self.tempdir.name) / "config.json"
        detect_patch = mock.patch("cyrusasha_proxyhub.config.detect_system_ipv4", return_value="192.168.10.25")
        detect_patch.start()
        self.addCleanup(detect_patch.stop)
        self.store = ConfigStore(self.path)

    def tearDown(self):
        self.tempdir.cleanup()

    def test_first_run_defaults_enable_both_listeners_on_this_computers_ipv4(self):
        config = self.store.get()
        self.assertTrue(config["proxies"]["http"]["enabled"])
        self.assertTrue(config["proxies"]["socks5"]["enabled"])
        # First run prefills the detected IPv4 of this computer, not loopback.
        self.assertEqual(config["proxies"]["http"]["bindAddress"], "192.168.10.25")
        self.assertEqual(config["proxies"]["socks5"]["bindAddress"], "192.168.10.25")
        self.assertEqual(config["proxies"]["http"]["port"], 8118)
        self.assertEqual(config["proxies"]["socks5"]["port"], 1080)
        self.assertEqual(config["ui"]["port"], 9090)
        self.assertEqual(config["ui"]["proxyProtocol"], "http")

    def test_first_run_defaults_fall_back_to_loopback_without_a_private_ipv4(self):
        with tempfile.TemporaryDirectory() as tempdir, mock.patch(
            "cyrusasha_proxyhub.config.detect_system_ipv4", return_value="127.0.0.1"
        ):
            store = ConfigStore(Path(tempdir) / "config.json")
        config = store.get()
        self.assertEqual(config["proxies"]["http"]["bindAddress"], "127.0.0.1")
        self.assertEqual(config["proxies"]["socks5"]["bindAddress"], "127.0.0.1")

    def test_static_validation_defaults_stay_loopback(self):
        legacy = validate_config({"proxies":{"http":{"port":8118},"socks5":{"port":1080}}})
        self.assertEqual(legacy["proxies"]["http"]["bindAddress"], "127.0.0.1")
        self.assertEqual(legacy["proxies"]["socks5"]["bindAddress"], "127.0.0.1")

    def test_existing_configuration_is_never_rewritten_with_detected_ipv4(self):
        self.path.write_text(json.dumps({
            "schemaVersion": 1,
            "proxies": {"http": {"bindAddress": "10.20.30.40"}},
        }), encoding="utf-8")
        with mock.patch("cyrusasha_proxyhub.config.detect_system_ipv4", return_value="192.168.10.25"):
            store = ConfigStore(self.path)
        self.assertEqual(store.get()["proxies"]["http"]["bindAddress"], "10.20.30.40")

    def test_fresh_default_config_prefills_detected_ipv4_for_both_listeners(self):
        with mock.patch("cyrusasha_proxyhub.config.detect_system_ipv4", return_value="172.16.2.136"):
            config = fresh_default_config()
        self.assertEqual(config["proxies"]["http"]["bindAddress"], "172.16.2.136")
        self.assertEqual(config["proxies"]["socks5"]["bindAddress"], "172.16.2.136")
        self.assertEqual(config["proxies"]["http"]["port"], 8118)
        self.assertEqual(config["proxies"]["socks5"]["port"], 1080)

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

    def test_connected_client_tracking_groups_ips_and_records_lifecycle(self):
        bus = EventBus()
        first = bus.client_connected("192.168.1.25", "HTTP")
        second = bus.client_connected("192.168.1.25", "HTTP")
        other = bus.client_connected("192.168.1.40", "SOCKS")

        self.assertEqual(bus.connected_clients(), [
            {"client": "192.168.1.25", "connections": 2, "protocols": ["HTTP"]},
            {"client": "192.168.1.40", "connections": 1, "protocols": ["SOCKS"]},
        ])
        bus.client_disconnected(first)
        self.assertEqual(bus.connected_clients()[0]["connections"], 1)
        bus.client_disconnected(second)
        bus.client_disconnected(other)
        self.assertEqual(bus.connected_clients(), [])

        events = bus.snapshot(limit=10)
        self.assertEqual([event["status"] for event in events], [
            "connected", "connected", "connected", "disconnected", "disconnected", "disconnected",
        ])
        self.assertEqual(events[0]["client"], "192.168.1.25")

    def test_event_retention_and_opt_in_jsonl_rotation(self):
        bus = EventBus(max_entries=1000)
        for index in range(1001):
            bus.publish(message=f"event {index}")
        retained = bus.snapshot(limit=0)
        self.assertEqual(len(retained), 1000)
        self.assertEqual((retained[0]["id"], retained[-1]["id"]), (2, 1001))

        with tempfile.TemporaryDirectory() as tempdir:
            log_path = Path(tempdir) / "logs" / "proxyhub.jsonl"
            bus.configure(1000, False, log_path)
            bus.publish(message="not persisted")
            self.assertFalse(log_path.exists())

            log_path.parent.mkdir(parents=True)
            log_path.write_bytes(b"x" * (5 * 1024 * 1024))
            for index in range(1, 4):
                log_path.with_suffix(f".jsonl.{index}").write_text(f"backup {index}", encoding="utf-8")
            bus.configure(1000, True, log_path)
            bus.publish(message="persisted")

            self.assertEqual(json.loads(log_path.read_text(encoding="utf-8").splitlines()[-1])["message"], "persisted")
            self.assertEqual(log_path.with_suffix(".jsonl.1").stat().st_size, 5 * 1024 * 1024)
            self.assertEqual(log_path.with_suffix(".jsonl.2").read_text(encoding="utf-8"), "backup 1")
            self.assertEqual(log_path.with_suffix(".jsonl.3").read_text(encoding="utf-8"), "backup 2")


if __name__ == "__main__":
    unittest.main()
