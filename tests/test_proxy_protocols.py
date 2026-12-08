from __future__ import annotations

import base64
import copy
import socket
import tempfile
import threading
import unittest
from pathlib import Path

from cyrusasha_proxyhub.config import DEFAULT_CONFIG, ConfigStore
from cyrusasha_proxyhub.events import EventBus
from cyrusasha_proxyhub.http_proxy import HTTPProxyHandler, HTTPProxyServer
from cyrusasha_proxyhub.socks_proxy import SOCKSProxyHandler, SOCKSProxyServer
from tests.helpers import (
    EchoHandler,
    EchoServer,
    OriginHandler,
    QuietHTTPServer,
    close_server,
    recv_until,
    start_server,
)


class ProxyProtocolTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.config_store = ConfigStore(Path(self.tempdir.name) / "config.json")
        self.config = self.config_store.get()
        self.events = EventBus()
        self.echo = EchoServer(("127.0.0.1", 0), EchoHandler)
        self.echo_thread = start_server(self.echo)
        self.origin = QuietHTTPServer(("127.0.0.1", 0), OriginHandler)
        self.origin_thread = start_server(self.origin)
        self.http = HTTPProxyServer(("127.0.0.1", 0), HTTPProxyHandler, self.config_store.get, self.events)
        self.socks = SOCKSProxyServer(("127.0.0.1", 0), SOCKSProxyHandler, self.config_store.get, self.events)
        self.http_thread = start_server(self.http)
        self.socks_thread = start_server(self.socks)

    def tearDown(self):
        for server, thread in [
            (self.http, self.http_thread), (self.socks, self.socks_thread),
            (self.origin, self.origin_thread), (self.echo, self.echo_thread),
        ]:
            close_server(server, thread)
        self.tempdir.cleanup()

    def http_client(self, request: bytes) -> bytes:
        client = socket.create_connection(self.http.server_address, timeout=3)
        client.settimeout(3)
        client.sendall(request)
        chunks = []
        try:
            while True:
                data = client.recv(4096)
                if not data:
                    break
                chunks.append(data)
        except TimeoutError:
            self.fail("HTTP proxy did not close the response connection.")
        finally:
            client.close()
        return b"".join(chunks)

    def socks5_connect(self, host: str, port: int, *, auth: tuple[str, str] | None = None):
        client = socket.create_connection(self.socks.server_address, timeout=3)
        client.settimeout(3)
        if auth:
            client.sendall(b"\x05\x01\x02")
            self.assertEqual(client.recv(2), b"\x05\x02")
            username, password = (value.encode() for value in auth)
            client.sendall(b"\x01" + bytes([len(username)]) + username + bytes([len(password)]) + password)
            self.assertEqual(client.recv(2), b"\x01\x00")
        else:
            client.sendall(b"\x05\x01\x00")
            self.assertEqual(client.recv(2), b"\x05\x00")
        if host == "127.0.0.1":
            addr = b"\x01\x7f\x00\x00\x01"
        else:
            encoded = host.encode("ascii")
            addr = b"\x03" + bytes([len(encoded)]) + encoded
        client.sendall(b"\x05\x01\x00" + addr + port.to_bytes(2, "big"))
        return client, client.recv(10)

    def test_http_absolute_form_forwards_and_logs_host_without_query(self):
        port = self.origin.server_address[1]
        url = f"http://127.0.0.1:{port}/hello?token=do-not-log"
        request = (
            f"GET {url} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\n"
            "Cookie: session=do-not-log-cookie\r\n"
            "Proxy-Authorization: Basic dXNlcjpuZXZlci1sb2ctdGhpcw==\r\n"
            "Connection: close\r\n\r\n"
        ).encode()
        response = self.http_client(request)
        self.assertIn(b"200 OK", response)
        self.assertIn(b"origin:/hello?token=do-not-log", response)
        # Wait briefly for the daemon request handler to publish its final record.
        for _ in range(30):
            logs = self.events.snapshot(limit=20)
            if any(event["component"] == "CyrusAsha.Proxy" for event in logs):
                break
            threading.Event().wait(0.01)
        proxy_logs = [event for event in logs if event["component"] == "CyrusAsha.Proxy"]
        self.assertTrue(proxy_logs)
        self.assertEqual(proxy_logs[-1]["target"], f"127.0.0.1:{port}")
        self.assertNotIn("token=do-not-log", proxy_logs[-1]["target"])
        serialized = self.events.export_jsonl(proxy_logs) + self.events.export_csv(proxy_logs)
        for secret in ("token=do-not-log", "do-not-log-cookie", "dXNlcjpuZXZlci1sb2ctdGhpcw=="):
            self.assertNotIn(secret, serialized)
        for _ in range(30):
            logs = self.events.snapshot(limit=30)
            if any(event["message"] == "Client disconnected from listener." for event in logs):
                break
            threading.Event().wait(0.01)
        lifecycle = [event for event in logs if event["message"].startswith("Client ")]
        self.assertEqual([event["status"] for event in lifecycle], ["connected", "disconnected"])
        self.assertEqual([event["client"] for event in lifecycle], ["127.0.0.1", "127.0.0.1"])
        self.assertEqual(self.events.connected_clients(), [])

    def test_http_content_length_body_is_streamed_to_origin(self):
        port = self.origin.server_address[1]
        response = self.http_client(
            f"POST http://127.0.0.1:{port}/submit HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\nContent-Length: 4\r\nConnection: close\r\n\r\ndata".encode()
        )
        self.assertIn(b"200 OK", response)
        self.assertTrue(response.endswith(b"post:data"))

    def test_http_connect_creates_a_tcp_tunnel(self):
        port = self.echo.server_address[1]
        client = socket.create_connection(self.http.server_address, timeout=3)
        client.settimeout(3)
        client.sendall(f"CONNECT 127.0.0.1:{port} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\r\n".encode())
        header = recv_until(client, b"\r\n\r\n")
        self.assertIn(b"200 Connection Established", header)
        client.sendall(b"http-tunnel")
        self.assertEqual(client.recv(11), b"http-tunnel")
        client.close()

    def test_http_authentication_is_enforced(self):
        self.config_store.update({"proxies":{"http":{"authEnabled":True,"username":"alice","password":"s3cret"}}})
        url = f"http://127.0.0.1:{self.origin.server_address[1]}/"
        denied = self.http_client(f"GET {url} HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n".encode())
        self.assertIn(b"407 Proxy Authentication Required", denied)
        basic = base64.b64encode(b"alice:s3cret").decode()
        allowed = self.http_client(
            f"GET {url} HTTP/1.1\r\nHost: 127.0.0.1:{self.origin.server_address[1]}\r\n"
            f"Proxy-Authorization: Basic {basic}\r\nConnection: close\r\n\r\n".encode()
        )
        self.assertIn(b"200 OK", allowed)

    def test_http_domain_filter_blocks_before_dialing(self):
        self.config_store.update({"filter":{"blockedDomains":["example.com"]}})
        response = self.http_client(b"GET http://ads.example.com/banner HTTP/1.1\r\nHost: ads.example.com\r\n\r\n")
        self.assertIn(b"403 Forbidden", response)
        event = next(
            item for item in reversed(self.events.snapshot(limit=10))
            if item["component"] == "CyrusAsha.Proxy"
        )
        self.assertEqual(event["status"], 403)

    def test_socks5_connect_relays_tcp(self):
        client, reply = self.socks5_connect("127.0.0.1", self.echo.server_address[1])
        self.assertEqual(reply[:2], b"\x05\x00")
        client.sendall(b"socks-data")
        self.assertEqual(client.recv(10), b"socks-data")
        client.close()

    def test_socks5_user_password_authentication(self):
        self.config_store.update({"proxies":{"socks5":{"authEnabled":True,"username":"proxy-user","password":"pass-123"}}})
        client, reply = self.socks5_connect(
            "127.0.0.1", self.echo.server_address[1], auth=("proxy-user", "pass-123")
        )
        self.assertEqual(reply[:2], b"\x05\x00")
        client.sendall(b"auth-ok")
        self.assertEqual(client.recv(7), b"auth-ok")
        client.close()

    def test_socks4a_connect_relays_tcp(self):
        client = socket.create_connection(self.socks.server_address, timeout=3)
        client.settimeout(3)
        port = self.echo.server_address[1]
        request = b"\x04\x01" + port.to_bytes(2, "big") + b"\x00\x00\x00\x01" + b"local-user\x00" + b"127.0.0.1\x00"
        client.sendall(request)
        response = client.recv(8)
        self.assertEqual(response[1], 90)
        client.sendall(b"v4a")
        self.assertEqual(client.recv(3), b"v4a")
        client.close()

    def test_socks5_domain_filter_rejects_destination(self):
        self.config_store.update({"filter":{"blockedDomains":["example.org"]}})
        client, reply = self.socks5_connect("sub.example.org", 443)
        self.assertEqual(reply[1], 2)
        client.close()

    def test_http_upstream_forwards_absolute_form_and_authenticates(self):
        upstream_config = copy.deepcopy(DEFAULT_CONFIG)
        upstream_config["proxies"]["http"].update(authEnabled=True, username="relay", password="relay-pass")
        upstream_config["upstream"].update(type="direct", host="", username="", password="")
        upstream = HTTPProxyServer(
            ("127.0.0.1", 0), HTTPProxyHandler, lambda: upstream_config, self.events
        )
        thread = start_server(upstream)
        try:
            self.config_store.update({"upstream":{
                "type":"http", "host":"127.0.0.1", "port":upstream.server_address[1],
                "username":"relay", "password":"relay-pass",
            }})
            port = self.origin.server_address[1]
            response = self.http_client(
                f"GET http://127.0.0.1:{port}/via-upstream HTTP/1.1\r\n"
                f"Host: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n".encode()
            )
            self.assertIn(b"200 OK", response)
            self.assertIn(b"origin:/via-upstream", response)
        finally:
            close_server(upstream, thread)

    def test_socks5_upstream_relays_a_tcp_destination(self):
        upstream_config = copy.deepcopy(DEFAULT_CONFIG)
        upstream_config["upstream"].update(type="direct", host="", username="", password="")
        upstream = SOCKSProxyServer(
            ("127.0.0.1", 0), SOCKSProxyHandler, lambda: upstream_config, self.events
        )
        thread = start_server(upstream)
        try:
            self.config_store.update({"upstream":{
                "type":"socks5", "host":"127.0.0.1", "port":upstream.server_address[1],
            }})
            client, reply = self.socks5_connect("127.0.0.1", self.echo.server_address[1])
            self.assertEqual(reply[:2], b"\x05\x00")
            client.sendall(b"upstream-ok")
            self.assertEqual(client.recv(11), b"upstream-ok")
            client.close()
        finally:
            close_server(upstream, thread)


if __name__ == "__main__":
    unittest.main()
