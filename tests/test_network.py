from __future__ import annotations

import unittest
from unittest import mock

from cyrusasha_proxyhub.network import _is_private_ipv4, detect_system_ipv4


class NetworkDetectionTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch("cyrusasha_proxyhub.network.sys.platform", "linux")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_windows_hardware_excludes_vpn_and_falls_back(self):
        from cyrusasha_proxyhub.network import _pick_windows_ipv4

        self.assertEqual(_pick_windows_ipv4(["192.168.12.24"], "10.23.1.2"), "192.168.12.24")
        self.assertEqual(_pick_windows_ipv4(["10.91.36.25"], "10.91.36.25"), "10.91.36.25")
        self.assertEqual(_pick_windows_ipv4(["203.0.113.7"], "10.23.1.2"), "127.0.0.1")

    def test_windows_does_not_probe_routes_or_dns(self):
        with (
            mock.patch("cyrusasha_proxyhub.network.sys.platform", "win32"),
            mock.patch("cyrusasha_proxyhub.network._windows_physical_ipv4", return_value=["192.168.42.12"]),
            mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4") as route,
            mock.patch("cyrusasha_proxyhub.network._hostname_ipv4_addresses") as dns,
        ):
            self.assertEqual(detect_system_ipv4(), "192.168.42.12")
            route.assert_not_called()
            dns.assert_not_called()

    def test_private_ipv4_detection(self):
        self.assertTrue(_is_private_ipv4("192.168.1.25"))
        self.assertTrue(_is_private_ipv4("10.0.0.10"))
        self.assertTrue(_is_private_ipv4("172.16.2.136"))
        self.assertTrue(_is_private_ipv4("172.31.255.1"))
        self.assertFalse(_is_private_ipv4("172.32.0.1"))
        self.assertFalse(_is_private_ipv4("8.8.8.8"))
        self.assertFalse(_is_private_ipv4("127.0.0.1"))
        self.assertFalse(_is_private_ipv4("169.254.0.21"))
        self.assertFalse(_is_private_ipv4("not-an-ip"))

    def test_prefers_the_routed_private_ipv4(self):
        with mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4", return_value="192.168.1.50"):
            self.assertEqual(detect_system_ipv4(), "192.168.1.50")

    def test_public_routed_address_is_replaced_by_a_private_hostname_address(self):
        with mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4", return_value="203.0.113.7"), mock.patch(
            "cyrusasha_proxyhub.network._hostname_ipv4_addresses", return_value=["203.0.113.7", "10.20.30.40"]
        ):
            self.assertEqual(detect_system_ipv4(), "10.20.30.40")

    def test_falls_back_to_hostname_private_ipv4_when_routing_is_unavailable(self):
        with mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4", return_value=None), mock.patch(
            "cyrusasha_proxyhub.network._hostname_ipv4_addresses", return_value=["172.16.2.136"]
        ):
            self.assertEqual(detect_system_ipv4(), "172.16.2.136")

    def test_loopback_is_the_last_resort(self):
        with mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4", return_value=None), mock.patch(
            "cyrusasha_proxyhub.network._hostname_ipv4_addresses", return_value=["203.0.113.7", "8.8.8.8"]
        ):
            self.assertEqual(detect_system_ipv4(), "127.0.0.1")

    def test_detection_never_raises_when_the_network_stack_fails(self):
        with mock.patch("cyrusasha_proxyhub.network._routed_local_ipv4", return_value=None), mock.patch(
            "cyrusasha_proxyhub.network._hostname_ipv4_addresses", return_value=[]
        ):
            self.assertEqual(detect_system_ipv4(), "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
