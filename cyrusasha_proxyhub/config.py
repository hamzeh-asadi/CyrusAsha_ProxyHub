from __future__ import annotations

import copy
import ipaddress
import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any

from .network import detect_system_ipv4
from .paths import app_data_dir
from .secrets import SecretStorageError, can_persist_secrets, open_secret, seal_secret


class ConfigError(ValueError):
    pass


_PRIVATE_BIND_NETWORKS = tuple(
    ipaddress.ip_network(cidr)
    for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)


DEFAULT_CONFIG: dict[str, Any] = {
    "schemaVersion": 1,
    "ui": {"port": 9090, "language": "en", "theme": "dark", "openBrowser": True, "proxyProtocol": "http"},
    "proxies": {
        "http": {
            "enabled": True, "bindAddress": "127.0.0.1", "port": 8118,
            "authEnabled": False, "username": "", "password": "",
        },
        "socks5": {
            "enabled": True, "bindAddress": "127.0.0.1", "port": 1080,
            "authEnabled": False, "username": "", "password": "",
        },
    },
    "upstream": {
        "type": "direct", "host": "", "port": 8080, "username": "",
        "password": "", "timeoutSeconds": 12, "bypassDomains": [],
    },
    "filter": {"blockedDomains": []},
    "logging": {"maxEntries": 10000, "persistToFile": False},
}

_SECRET_FIELDS = (
    ("proxies", "http", "password"),
    ("proxies", "socks5", "password"),
    ("upstream", "password"),
)


def fresh_default_config() -> dict[str, Any]:
    """First-run defaults with this computer's own IPv4 address prefilled.

    Detection is only applied when no configuration file exists yet; a saved
    configuration is always honored as-is. Falls back to loopback when no
    private RFC1918 address can be detected.
    """
    address = detect_system_ipv4()
    patch: dict[str, Any] = {
        "proxies": {
            "http": {"bindAddress": address},
            "socks5": {"bindAddress": address},
        }
    }
    return _merge(DEFAULT_CONFIG, patch)


def _merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(base)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def _bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"{label} must be true or false.")
    return value


def _port(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise ConfigError(f"{label} must be a port from 1024 to 65535.")
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{label} must be a port from 1024 to 65535.") from exc
    if not 1024 <= result <= 65535:
        raise ConfigError(f"{label} must be between 1024 and 65535 (no administrator rights required).")
    return result


def _bind_address(value: Any, label: str) -> str:
    raw = str(value or "").strip()
    try:
        address = ipaddress.ip_address(raw)
    except ValueError as exc:
        raise ConfigError(f"{label} must be an IPv4 address assigned to this computer.") from exc
    if not isinstance(address, ipaddress.IPv4Address):
        raise ConfigError(f"{label} must be an IPv4 address; IPv6 listener addresses are not supported.")
    if address.is_unspecified or address.is_multicast or address == ipaddress.IPv4Address("255.255.255.255"):
        raise ConfigError(f"{label} must be a specific, unicast IPv4 address; 0.0.0.0 is not allowed.")
    if not address.is_loopback and not any(address in network for network in _PRIVATE_BIND_NETWORKS):
        raise ConfigError(f"{label} must be 127.0.0.1 or a private RFC1918 IPv4 address assigned to this computer.")
    return str(address)


def _validate_host(value: Any, label: str, *, allow_empty: bool = False) -> str:
    host = str(value or "").strip()
    if not host and allow_empty:
        return ""
    if not host or len(host) > 253 or any(ch.isspace() or ord(ch) < 33 for ch in host):
        raise ConfigError(f"{label} must be a valid host name or IP address.")
    host = host.strip("[]").rstrip(".")
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    try:
        ascii_host = host.encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise ConfigError(f"{label} is not a valid internationalized host name.") from exc
    if len(ascii_host) > 253 or any(
        not label_part or len(label_part) > 63 or label_part.startswith("-") or label_part.endswith("-")
        or any(not (char.isalnum() or char == "-") for char in label_part)
        for label_part in ascii_host.split(".")
    ):
        raise ConfigError(f"{label} must be a valid host name or IP address.")
    return ascii_host


def _domains(value: Any, label: str) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = value.replace("\r", "\n").split("\n")
    if not isinstance(value, list):
        raise ConfigError(f"{label} must be a list of domain names.")
    result: list[str] = []
    for item in value:
        raw = str(item).strip().lower().lstrip(".").rstrip(".")
        if not raw:
            continue
        if "/" in raw or "*" in raw or ":" in raw:
            raise ConfigError(f"{label} entries must be plain domain names, without paths or wildcards.")
        host = _validate_host(raw, label)
        if host not in result:
            result.append(host)
    if len(result) > 1000:
        raise ConfigError(f"{label} can contain at most 1000 entries.")
    return result


def validate_config(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ConfigError("The configuration must be a JSON object.")
    cfg = _merge(DEFAULT_CONFIG, raw)
    cfg["schemaVersion"] = 1
    for section in ("ui", "proxies", "upstream", "filter", "logging"):
        if not isinstance(cfg.get(section), dict):
            raise ConfigError(f"The {section} configuration must be a JSON object.")
    for listener in ("http", "socks5"):
        if not isinstance(cfg["proxies"].get(listener), dict):
            raise ConfigError(f"The {listener} proxy configuration must be a JSON object.")

    ui = cfg["ui"]
    ui["port"] = _port(ui.get("port"), "Dashboard port")
    ui["language"] = "fa" if ui.get("language") == "fa" else "en"
    ui["theme"] = "light" if ui.get("theme") == "light" else "dark"
    ui["openBrowser"] = _bool(ui.get("openBrowser", True), "Open browser")
    protocol = str(ui.get("proxyProtocol", "http")).lower()
    ui["proxyProtocol"] = protocol if protocol in {"http", "socks5"} else "http"

    proxies = cfg["proxies"]
    for key, title in (("http", "HTTP proxy"), ("socks5", "SOCKS proxy")):
        item = proxies[key]
        item["enabled"] = _bool(item.get("enabled", True), f"Enable {title}")
        item["bindAddress"] = _bind_address(item.get("bindAddress", "127.0.0.1"), f"{title} listen address")
        item["port"] = _port(item.get("port"), f"{title} port")
        item["authEnabled"] = _bool(item.get("authEnabled", False), f"{title} authentication")
        item["username"] = str(item.get("username", "")).strip()
        item["password"] = str(item.get("password", ""))
        if len(item["username"]) > 255 or len(item["password"]) > 255:
            raise ConfigError(f"{title} credentials must be 255 characters or fewer.")
        if item["authEnabled"] and (not item["username"] or not item["password"]):
            raise ConfigError(f"Enter both a username and password before enabling {title} authentication.")
        if item["authEnabled"] and key == "http" and ":" in item["username"]:
            raise ConfigError("HTTP Basic proxy usernames cannot contain a colon.")
        if item["authEnabled"] and key == "socks5" and any(
            len(value.encode("utf-8")) > 255 for value in (item["username"], item["password"])
        ):
            raise ConfigError("SOCKS5 username and password must each be at most 255 UTF-8 bytes.")

    occupied: set[int] = set()
    for key in ("http", "socks5"):
        item = proxies[key]
        if item["enabled"]:
            if item["port"] in occupied:
                raise ConfigError("HTTP and SOCKS listeners must use different ports when both are enabled.")
            occupied.add(item["port"])

    upstream = cfg["upstream"]
    upstream["type"] = str(upstream.get("type", "direct")).lower()
    if upstream["type"] not in {"direct", "http", "socks5"}:
        raise ConfigError("Upstream type must be direct, http, or socks5.")
    upstream["host"] = _validate_host(
        upstream.get("host"), "Upstream host", allow_empty=upstream["type"] == "direct"
    )
    upstream["port"] = _port(upstream.get("port"), "Upstream port")
    upstream["username"] = str(upstream.get("username", "")).strip()
    upstream["password"] = str(upstream.get("password", ""))
    if len(upstream["username"]) > 255 or len(upstream["password"]) > 255:
        raise ConfigError("Upstream credentials must be 255 characters or fewer.")
    if bool(upstream["username"]) != bool(upstream["password"]):
        raise ConfigError("Enter both upstream username and password, or leave both blank.")
    if upstream["type"] == "http" and ":" in upstream["username"]:
        raise ConfigError("HTTP upstream Basic usernames cannot contain a colon.")
    if upstream["type"] == "socks5" and any(
        len(value.encode("utf-8")) > 255 for value in (upstream["username"], upstream["password"])
    ):
        raise ConfigError("SOCKS5 upstream username and password must each be at most 255 UTF-8 bytes.")
    if upstream["type"] != "direct" and not upstream["host"]:
        raise ConfigError("Enter an upstream host, or select Direct connection.")
    try:
        upstream["timeoutSeconds"] = max(2, min(120, int(upstream.get("timeoutSeconds", 12))))
    except (TypeError, ValueError) as exc:
        raise ConfigError("Upstream timeout must be a number from 2 to 120 seconds.") from exc
    upstream["bypassDomains"] = _domains(upstream.get("bypassDomains", []), "Upstream bypass list")

    filter_cfg = cfg["filter"]
    filter_cfg["blockedDomains"] = _domains(filter_cfg.get("blockedDomains", []), "Blocked domain list")
    logging_cfg = cfg["logging"]
    try:
        logging_cfg["maxEntries"] = max(1000, min(100000, int(logging_cfg.get("maxEntries", 10000))))
    except (TypeError, ValueError) as exc:
        raise ConfigError("Maximum in-memory log entries must be between 1000 and 100000.") from exc
    logging_cfg["persistToFile"] = _bool(logging_cfg.get("persistToFile", False), "Persist logs")
    return cfg


def public_config(cfg: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(cfg)
    for path in _SECRET_FIELDS:
        item: Any = result
        for key in path[:-1]:
            item = item[key]
        value = item.get(path[-1], "")
        item[path[-1]] = ""
        item["passwordSet"] = bool(value)
    return result


class ConfigStore:
    """Thread-safe config with atomic writes and Windows DPAPI for saved passwords."""

    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path else app_data_dir() / "config.json"
        self._lock = threading.RLock()
        self._config = copy.deepcopy(DEFAULT_CONFIG)
        self.load()

    def load(self) -> dict[str, Any]:
        with self._lock:
            if not self.path.exists():
                self._config = validate_config(fresh_default_config())
                return copy.deepcopy(self._config)
            try:
                disk = json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(disk, dict):
                    raise TypeError("root is not a JSON object")
            except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
                raise ConfigError(f"Could not read configuration file {self.path}: {exc}") from exc
            for path in _SECRET_FIELDS:
                item: Any = disk
                for key in path[:-1]:
                    item = item.get(key, {}) if isinstance(item, dict) else {}
                if isinstance(item, dict):
                    item[path[-1]] = open_secret(str(item.get(path[-1], "")))
            self._config = validate_config(disk)
            return copy.deepcopy(self._config)

    def get(self) -> dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._config)

    def get_public(self) -> dict[str, Any]:
        with self._lock:
            return public_config(self._config)

    def update(self, patch: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(patch, dict):
            raise ConfigError("The configuration update must be a JSON object.")
        patch = copy.deepcopy(patch)
        with self._lock:
            for path in _SECRET_FIELDS:
                item: Any = patch
                for key in path[:-1]:
                    item = item.get(key, {}) if isinstance(item, dict) else {}
                if not isinstance(item, dict):
                    continue
                if item.pop("clearPassword", False):
                    item[path[-1]] = ""
                elif not item.get(path[-1]):
                    # A blank UI password means "keep the current one" unless Clear was selected.
                    existing: Any = self._config
                    for key in path[:-1]:
                        existing = existing[key]
                    item[path[-1]] = existing.get(path[-1], "")
                item.pop("passwordSet", None)

            candidate = validate_config(_merge(self._config, patch))
            self._write(candidate)
            self._config = candidate
            return copy.deepcopy(self._config)

    def set_ui_port(self, port: int) -> None:
        with self._lock:
            candidate = copy.deepcopy(self._config)
            candidate["ui"]["port"] = port
            self._config = validate_config(candidate)
            self._write(self._config)

    def _write(self, cfg: dict[str, Any]) -> None:
        disk = copy.deepcopy(cfg)
        for path in _SECRET_FIELDS:
            item: Any = disk
            for key in path[:-1]:
                item = item[key]
            secret = str(item.get(path[-1], ""))
            if secret and can_persist_secrets():
                try:
                    item[path[-1]] = seal_secret(secret)
                except SecretStorageError as exc:
                    raise ConfigError("Windows could not protect a saved credential with DPAPI.") from exc
            else:
                # On non-Windows builds credentials remain session-only rather than being
                # written in plaintext. Windows builds protect them with the current user's DPAPI.
                item[path[-1]] = ""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(prefix="config-", suffix=".tmp", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(disk, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.chmod(temporary_name, 0o600)
            except OSError:
                pass
            os.replace(temporary_name, self.path)
        finally:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
