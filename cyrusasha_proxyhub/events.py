from __future__ import annotations

import csv
import io
import json
import threading
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from queue import Empty, Full, Queue
from typing import Any


class EventBus:
    """Bounded structured event history with optional JSONL persistence and SSE fan-out."""

    def __init__(self, max_entries: int = 10000):
        self._lock = threading.RLock()
        self._events: deque[dict[str, Any]] = deque(maxlen=max_entries)
        self._subscribers: set[Queue[dict[str, Any]]] = set()
        self._next_id = 1
        self._next_connection_id = 1
        self._active_connections: dict[int, tuple[str, str]] = {}
        self._log_path: Path | None = None
        self._file_enabled = False
        self._write_error_reported = False

    def client_connected(self, client: str, protocol: str) -> int:
        """Track and log an accepted listener connection; return its private handle."""
        with self._lock:
            connection_id = self._next_connection_id
            self._next_connection_id += 1
            client_address = str(client)
            client_protocol = str(protocol)
            self._active_connections[connection_id] = (client_address, client_protocol)
            self.publish(
                level="INFO", component="CyrusAsha.Core", protocol=client_protocol,
                client=client_address, status="connected", message="Client connected to listener.",
            )
            return connection_id

    def client_disconnected(self, connection_id: int) -> None:
        """Remove a listener connection and log its disconnection if it was tracked."""
        with self._lock:
            connection = self._active_connections.pop(connection_id, None)
            if connection is None:
                return
            client, protocol = connection
            self.publish(
                level="INFO", component="CyrusAsha.Core", protocol=protocol,
                client=client, status="disconnected", message="Client disconnected from listener.",
            )

    def connected_clients(self) -> list[dict[str, Any]]:
        """Return current client IPs grouped with active connection and protocol counts."""
        with self._lock:
            clients: dict[str, dict[str, Any]] = {}
            for client, protocol in self._active_connections.values():
                entry = clients.setdefault(client, {"client": client, "connections": 0, "protocols": set()})
                entry["connections"] += 1
                entry["protocols"].add(protocol)
            return [
                {"client": client, "connections": item["connections"], "protocols": sorted(item["protocols"])}
                for client, item in sorted(clients.items())
            ]

    def configure(self, max_entries: int, persist_to_file: bool, log_path: Path) -> None:
        max_entries = max(1000, min(100000, int(max_entries)))
        with self._lock:
            if self._events.maxlen != max_entries:
                self._events = deque(list(self._events)[-max_entries:], maxlen=max_entries)
            self._log_path = Path(log_path)
            self._file_enabled = bool(persist_to_file)
            self._write_error_reported = False

    def publish(
        self,
        *,
        level: str = "INFO",
        component: str = "Core",
        protocol: str = "",
        client: str = "",
        method: str = "",
        target: str = "",
        status: int | str = "",
        duration_ms: float | None = None,
        bytes_in: int = 0,
        bytes_out: int = 0,
        message: str = "",
    ) -> dict[str, Any]:
        with self._lock:
            event = {
                "id": self._next_id,
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
                "level": str(level).upper(),
                "component": str(component),
                "protocol": str(protocol),
                "client": str(client),
                "method": str(method),
                "target": str(target),
                "status": status,
                "durationMs": round(float(duration_ms), 1) if duration_ms is not None else None,
                "bytesIn": int(bytes_in or 0),
                "bytesOut": int(bytes_out or 0),
                "message": str(message),
            }
            self._next_id += 1
            self._events.append(event)
            if self._file_enabled:
                self._append_file(event)
            for subscriber in tuple(self._subscribers):
                try:
                    subscriber.put_nowait(event)
                except Full:
                    try:
                        subscriber.get_nowait()
                    except Empty:
                        pass
                    try:
                        subscriber.put_nowait(event)
                    except Full:
                        pass
            return dict(event)

    def _append_file(self, event: dict[str, Any]) -> None:
        if self._log_path is None:
            return
        try:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            max_bytes = 5 * 1024 * 1024
            backups = 3
            if self._log_path.exists() and self._log_path.stat().st_size >= max_bytes:
                oldest = self._log_path.with_suffix(self._log_path.suffix + f".{backups}")
                try:
                    oldest.unlink()
                except FileNotFoundError:
                    pass
                for index in range(backups - 1, 0, -1):
                    source = self._log_path.with_suffix(self._log_path.suffix + f".{index}")
                    if source.exists():
                        source.replace(self._log_path.with_suffix(self._log_path.suffix + f".{index + 1}"))
                self._log_path.replace(self._log_path.with_suffix(self._log_path.suffix + ".1"))
            with self._log_path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")
        except OSError:
            # A logging disk error must never interrupt traffic handling.
            self._file_enabled = False
            self._write_error_reported = True

    def snapshot(self, *, limit: int = 500, since_id: int = 0) -> list[dict[str, Any]]:
        with self._lock:
            events = [item for item in self._events if item["id"] > since_id]
            if limit > 0:
                events = events[-limit:]
            return [dict(item) for item in events]

    def subscribe(self) -> Queue[dict[str, Any]]:
        queue: Queue[dict[str, Any]] = Queue(maxsize=256)
        with self._lock:
            self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: Queue[dict[str, Any]]) -> None:
        with self._lock:
            self._subscribers.discard(queue)

    def clear(self) -> None:
        with self._lock:
            self._events.clear()

    def export_jsonl(self, events: list[dict[str, Any]]) -> str:
        return "".join(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n" for event in events)

    def export_csv(self, events: list[dict[str, Any]]) -> str:
        output = io.StringIO(newline="")
        columns = [
            "id", "timestamp", "level", "component", "protocol", "client", "method",
            "target", "status", "durationMs", "bytesIn", "bytesOut", "message",
        ]
        writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(events)
        return output.getvalue()

    def stats(self) -> dict[str, Any]:
        with self._lock:
            events = list(self._events)
            now = datetime.now(timezone.utc).timestamp()
            recent = []
            for event in events:
                try:
                    stamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()
                    if now - stamp <= 60 and event.get("component") == "CyrusAsha.Proxy":
                        recent.append(event)
                except (TypeError, ValueError):
                    continue
            total = sum(1 for event in events if event.get("component") == "CyrusAsha.Proxy")
            errors = sum(
                1 for event in events
                if event.get("component") == "CyrusAsha.Proxy" and str(event.get("level", "")).upper() in {"ERROR", "WARN"}
            )
            return {
                "totalRequests": total,
                "requestsLastMinute": len(recent),
                "errorsInBuffer": errors,
                "bufferedEvents": len(events),
            }
