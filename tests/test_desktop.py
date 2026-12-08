from __future__ import annotations

import unittest
from pathlib import Path

from cyrusasha_proxyhub.config import ConfigError
from cyrusasha_proxyhub.desktop import parse_proxy_endpoint


class DesktopEndpointTests(unittest.TestCase):
    def test_parses_single_ipv4_endpoint(self):
        self.assertEqual(parse_proxy_endpoint(" 172.16.2.136:34567 "), ("172.16.2.136", 34567))

    def test_brand_icons_use_the_expected_platform_formats(self):
        assets = Path(__file__).resolve().parents[1] / "assets"
        self.assertTrue((assets / "CyrusAsha-Banner.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertTrue((assets / "CyrusAsha-Icon.ico").read_bytes().startswith(b"\x00\x00\x01\x00"))
        self.assertTrue((assets / "CyrusAsha-Icon.icns").read_bytes().startswith(b"icns"))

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
