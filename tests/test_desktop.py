from __future__ import annotations

import struct
import unittest
from pathlib import Path

from cyrusasha_proxyhub.config import ConfigError
from cyrusasha_proxyhub.desktop import (
    DesktopApplication,
    build_listener_update,
    format_log_event,
    parse_proxy_endpoint,
)
from scripts.build import build_command


class _FakeLogTree:
    def __init__(self):
        self.rows: list[str] = []

    def exists(self, item: str) -> bool:
        return item in self.rows

    def insert(self, _parent, index: int, iid: str, *, values, tags) -> None:
        self.rows.insert(index, iid)

    def get_children(self) -> tuple[str, ...]:
        return tuple(self.rows)

    def delete(self, item: str) -> None:
        self.rows.remove(item)


class DesktopEndpointTests(unittest.TestCase):
    def test_parses_single_ipv4_endpoint(self):
        self.assertEqual(parse_proxy_endpoint(" 172.16.2.136:34567 "), ("172.16.2.136", 34567))

    def test_brand_assets_keep_a_small_display_image_and_multisize_icons(self):
        assets = Path(__file__).resolve().parents[1] / "assets"
        banner = (assets / "CyrusAsha-Banner-256.png").read_bytes()
        self.assertTrue(banner.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(struct.unpack(">II", banner[16:24]), (256, 256))
        self.assertLess(len(banner), 100_000)

        ico = (assets / "CyrusAsha-Icon.ico").read_bytes()
        self.assertEqual(struct.unpack_from("<HHH", ico), (0, 1, 4))
        sizes = {
            (width or 256, height or 256)
            for width, height in (struct.unpack_from("<BB", ico, 6 + index * 16) for index in range(4))
        }
        self.assertEqual(sizes, {(256, 256), (48, 48), (32, 32), (16, 16)})
        self.assertLess(len(ico), 40_000)
        icns = (assets / "CyrusAsha-Icon.icns").read_bytes()
        self.assertTrue(icns.startswith(b"icns"))
        self.assertLess(len(icns), 120_000)

    def test_window_tab_and_taskbar_icons_are_small_pngs(self):
        assets = Path(__file__).resolve().parents[1] / "assets"
        for size in (16, 32, 48, 128):
            data = (assets / f"CyrusAsha-Icon-{size}.png").read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"), size)
            self.assertEqual(struct.unpack(">II", data[16:24]), (size, size), size)
            self.assertLess(len(data), 30_000, size)

    def test_packaging_includes_only_required_platform_icon_assets(self):
        root = Path(__file__).resolve().parents[1]
        windows = build_command(tkinter_available=True, platform_name="win32", path_separator=";")
        windows_data = [windows[index + 1] for index, value in enumerate(windows[:-1]) if value == "--add-data"]
        self.assertTrue(any("CyrusAsha-Banner-256.png;assets" in value for value in windows_data))
        self.assertTrue(any("CyrusAsha-Icon.ico;assets" in value for value in windows_data))
        for size in (16, 32, 48, 128):
            self.assertTrue(any(f"CyrusAsha-Icon-{size}.png;assets" in value for value in windows_data))
        self.assertFalse(any("CyrusAsha-Icon.icns" in value for value in windows_data))
        self.assertIn("--windowed", windows)
        self.assertEqual(windows[windows.index("--icon") + 1], str(root / "assets" / "CyrusAsha-Icon.ico"))

        macos = build_command(tkinter_available=True, platform_name="darwin", path_separator=":")
        macos_data = [macos[index + 1] for index, value in enumerate(macos[:-1]) if value == "--add-data"]
        self.assertFalse(any("CyrusAsha-Icon.ico" in value or "CyrusAsha-Icon.icns" in value for value in macos_data))
        for size in (16, 32, 48, 128):
            self.assertTrue(any(f"CyrusAsha-Icon-{size}.png:assets" in value for value in macos_data))
        self.assertEqual(macos[macos.index("--icon") + 1], str(root / "assets" / "CyrusAsha-Icon.icns"))

        linux = build_command(tkinter_available=False, platform_name="linux", path_separator=":")
        linux_data = [linux[index + 1] for index, value in enumerate(linux[:-1]) if value == "--add-data"]
        self.assertFalse(any("CyrusAsha-Icon.ico" in value or "CyrusAsha-Icon.icns" in value for value in linux_data))
        for size in (16, 32, 48, 128):
            self.assertTrue(any(f"CyrusAsha-Icon-{size}.png:assets" in value for value in linux_data))
        self.assertIn("--strip", linux)

    def test_both_listeners_can_be_enabled_at_the_same_time(self):
        patch = build_listener_update(
            http_enabled=True,
            socks_enabled=True,
            http_endpoint="192.168.1.50:8118",
            socks_endpoint="192.168.1.50:1080",
            auth_enabled=False,
            username="",
            password="",
        )
        self.assertEqual(patch["proxies"]["http"]["enabled"], True)
        self.assertEqual(patch["proxies"]["socks5"]["enabled"], True)
        self.assertEqual(patch["proxies"]["http"]["bindAddress"], "192.168.1.50")
        self.assertEqual(patch["proxies"]["socks5"]["bindAddress"], "192.168.1.50")
        self.assertEqual(patch["proxies"]["http"]["port"], 8118)
        self.assertEqual(patch["proxies"]["socks5"]["port"], 1080)
        self.assertTrue(patch["proxies"]["http"]["clearPassword"])

    def test_disabled_listener_keeps_its_saved_settings_untouched(self):
        patch = build_listener_update(
            http_enabled=True,
            socks_enabled=False,
            http_endpoint="10.20.30.40:8118",
            socks_endpoint="not an endpoint",
            auth_enabled=True,
            username="alice",
            password="s3cret",
        )
        self.assertEqual(patch["proxies"]["socks5"], {"enabled": False})
        self.assertEqual(patch["proxies"]["http"]["authEnabled"], True)
        self.assertEqual(patch["proxies"]["http"]["username"], "alice")
        self.assertEqual(patch["proxies"]["http"]["password"], "s3cret")
        self.assertFalse(patch["proxies"]["http"]["clearPassword"])

    def test_enabled_listener_reports_a_labelled_endpoint_error(self):
        with self.assertRaises(ConfigError) as ctx:
            build_listener_update(
                http_enabled=True,
                socks_enabled=True,
                http_endpoint="192.168.1.50:8118",
                socks_endpoint="192.168.1.50",
                auth_enabled=False,
                username="",
                password="",
            )
        self.assertIn("SOCKS5", str(ctx.exception))

    def test_log_rows_show_client_ip_and_general_request_details(self):
        row = format_log_event({
            "timestamp": "2026-12-08T18:23:56.789Z",
            "level": "ERROR",
            "component": "CyrusAsha.Proxy",
            "protocol": "HTTP",
            "client": "192.168.1.20",
            "method": "CONNECT",
            "target": "example.com:443",
            "status": 502,
            "message": "Upstream connection failed.",
        })
        self.assertEqual(row[:3], ("18:23:56.789", "ERROR", "192.168.1.20"))
        self.assertIn("HTTP · CONNECT · example.com:443 · 502", row[3])
        self.assertIn("Upstream connection failed.", row[3])

    def test_desktop_log_history_is_capped_at_300_newest_first(self):
        application = DesktopApplication.__new__(DesktopApplication)
        application.log_tree = _FakeLogTree()
        application._max_log_rows = 300

        for event_id in range(1, 351):
            application._insert_log_event({"id": event_id, "message": f"event {event_id}"})

        self.assertEqual(len(application.log_tree.rows), 300)
        self.assertEqual(application.log_tree.rows[0], "350")
        self.assertEqual(application.log_tree.rows[-1], "51")

    def test_rejects_missing_port_hostnames_ipv6_and_invalid_ports(self):
        for endpoint in (
            "127.0.0.1",
            "localhost:8118",
            "::1:8118",
            "127.0.0.1:nope",
            "127.0.0.1:80",
            "127.0.0.1:65536",
        ):
            with self.subTest(endpoint=endpoint), self.assertRaises(ConfigError):
                parse_proxy_endpoint(endpoint)


if __name__ == "__main__":
    unittest.main()
