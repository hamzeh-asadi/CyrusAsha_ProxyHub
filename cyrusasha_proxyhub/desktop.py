from __future__ import annotations

import ipaddress
import sys
from queue import Empty
from typing import Any

from .config import ConfigError, ConfigStore
from .events import EventBus
from .manager import ProxyManager
from .paths import resource_root


class DesktopUnavailable(RuntimeError):
    """Raised when this Python build cannot create a native desktop window."""


def parse_proxy_endpoint(value: str) -> tuple[str, int]:
    """Parse the one user-facing IPv4:port field."""
    raw = str(value or "").strip()
    if raw.count(":") != 1:
        raise ConfigError("Enter an IPv4 address and port, for example 127.0.0.1:8118.")
    host, port_text = (part.strip() for part in raw.rsplit(":", 1))
    try:
        address = ipaddress.ip_address(host)
    except ValueError as exc:
        raise ConfigError("Enter a numeric IPv4 address assigned to this computer.") from exc
    if not isinstance(address, ipaddress.IPv4Address):
        raise ConfigError("Only IPv4 addresses are supported.")
    if not port_text.isdecimal():
        raise ConfigError("Enter a port number from 1024 to 65535.")
    port = int(port_text)
    if not 1024 <= port <= 65535:
        raise ConfigError("The port must be between 1024 and 65535.")
    return str(address), port


def format_log_event(event: dict[str, Any]) -> tuple[str, str, str, str]:
    """Format a structured event for the native desktop log table."""
    timestamp = str(event.get("timestamp", ""))
    clock = timestamp.split("T", 1)[-1].removesuffix("Z")[:12] or "—"
    level = str(event.get("level", "INFO")).upper()
    client = str(event.get("client", "") or "—")
    details = [
        str(event.get(key, "")).strip()
        for key in ("protocol", "method", "target")
        if str(event.get(key, "")).strip()
    ]
    status = event.get("status")
    if status not in (None, ""):
        details.append(str(status))
    message = str(event.get("message", "")).strip()
    if message:
        details.append(message)
    if not details:
        component = str(event.get("component", "Core")).replace("CyrusAsha.", "")
        details.append(component)
    return clock, level, client, " · ".join(details)


_TEXT: dict[str, dict[str, str]] = {
    "en": {
        "title": "CyrusAsha ProxyHub",
        "tab_proxy": "Proxy",
        "tab_logs": "Activity & logs",
        "logs_title": "Activity & connected clients",
        "logs_hint": "Live events · newest 300 rows first, including client IPs and general program messages.",
        "clients_none": "Connected clients: none",
        "clients_title": "Connected clients",
        "time_utc": "Time (UTC)",
        "level": "Level",
        "client_ip": "Client IP",
        "event": "Event",
        "subtitle": "A simple proxy for this computer or your trusted home network.",
        "status_stopped": "Not running",
        "status_running": "Proxy is running",
        "status_error": "Could not start",
        "protocol": "Proxy type",
        "http": "HTTP",
        "socks": "SOCKS5",
        "endpoint": "Address (IP:port)",
        "endpoint_help": "Use 127.0.0.1 for this computer only. To allow another device, enter this computer’s private IPv4 address.",
        "password": "Require a username and password",
        "username": "Username",
        "secret": "Password",
        "lan_warning": "LAN access is not encrypted. Use a password and restrict this port with your computer’s firewall. ProxyHub will not change firewall or system proxy settings.",
        "howto": "Enter the address in the app that should use the proxy. This IP only controls incoming clients; it does not change your public IP. System proxy settings are never changed automatically.",
        "start": "Start proxy",
        "stop": "Stop proxy",
        "copy": "Copy address",
        "copied": "Address copied.",
        "quit": "Exit",
        "quit_confirm": "The proxy will stop when you exit. Exit ProxyHub?",
        "auth_required": "Enter both a username and password, or turn off password protection.",
        "password_saved": "A password is already saved. Enter a new one to replace it.",
        "address_not_running": "Stopped · address saved",
        "listener_error": "The address could not be opened. Check that this IP belongs to this computer and that the port is free.",
    },
    "fa": {
        "title": "CyrusAsha ProxyHub",
        "tab_proxy": "پروکسی",
        "tab_logs": "رخدادها و گزارش‌ها",
        "logs_title": "رخدادها و کلاینت‌های متصل",
        "logs_hint": "۳۰۰ رخداد زندهٔ تازه · همراه IP کلاینت‌ها و پیام‌های کلی برنامه؛ تازه‌ترین رویداد بالا است.",
        "clients_none": "کلاینت متصل: هیچ‌کدام",
        "clients_title": "کلاینت‌های متصل",
        "time_utc": "زمان (UTC)",
        "level": "سطح",
        "client_ip": "IP کلاینت",
        "event": "رخداد",
        "subtitle": "پروکسی ساده برای همین رایانه یا شبکهٔ خانگی مورداعتماد شما.",
        "status_stopped": "در حال اجرا نیست",
        "status_running": "پروکسی فعال است",
        "status_error": "شروع نشد",
        "protocol": "نوع پروکسی",
        "http": "HTTP",
        "socks": "SOCKS5",
        "endpoint": "نشانی (IP:port)",
        "endpoint_help": "برای استفاده فقط روی همین رایانه، 127.0.0.1 را نگه دارید. برای اتصال دستگاه دیگر، IPv4 خصوصی همین رایانه را وارد کنید.",
        "password": "الزام نام کاربری و گذرواژه",
        "username": "نام کاربری",
        "secret": "گذرواژه",
        "lan_warning": "ترافیک LAN رمزگذاری نمی‌شود. گذرواژه بگذارید و دسترسی این درگاه را با فایروال رایانه محدود کنید. ProxyHub فایروال یا تنظیم پروکسی سیستم را تغییر نمی‌دهد.",
        "howto": "نشانی بالا را در برنامه‌ای که باید از پروکسی استفاده کند وارد کنید. این IP فقط اتصال کلاینت ورودی را تنظیم می‌کند و IP عمومی را عوض نمی‌کند. تنظیم پروکسی سیستم خودکار تغییر نمی‌کند.",
        "start": "شروع پروکسی",
        "stop": "توقف پروکسی",
        "copy": "کپی نشانی",
        "copied": "نشانی کپی شد.",
        "quit": "خروج",
        "quit_confirm": "با خروج، پروکسی متوقف می‌شود. از ProxyHub خارج شوید؟",
        "auth_required": "نام کاربری و گذرواژه را وارد کنید یا محافظت با گذرواژه را خاموش کنید.",
        "password_saved": "گذرواژه ذخیره شده است؛ برای جایگزینی گذرواژهٔ تازه وارد کنید.",
        "address_not_running": "متوقف · نشانی ذخیره شد",
        "listener_error": "بازکردن این نشانی ممکن نشد. بررسی کنید IP متعلق به همین رایانه و درگاه آزاد باشد.",
    },
}


class DesktopApplication:
    """A one-window, taskbar-visible front end for the proxy listener."""

    def __init__(self, config: ConfigStore, events: EventBus, manager: ProxyManager):
        self.config = config
        self.events = events
        self.manager = manager
        cfg = config.get()
        self.language = cfg["ui"].get("language", "en")
        self.protocol = cfg["ui"].get("proxyProtocol", "http")
        self.running = False
        self.root: Any = None
        self.tk: Any = None
        self.ttk: Any = None
        self.messagebox: Any = None
        self.logo: Any = None
        self.widgets: dict[str, Any] = {}
        self.notebook: Any = None
        self.proxy_tab: Any = None
        self.logs_tab: Any = None
        self.log_tree: Any = None
        self.connected_clients_var: Any = None
        self._event_queue: Any = None
        self._max_log_rows = 300

    def tr(self, key: str) -> str:
        return _TEXT.get(self.language, _TEXT["en"]).get(key, _TEXT["en"].get(key, key))

    def run(self) -> int:
        try:
            import tkinter as tk
            from tkinter import messagebox, ttk
        except ImportError as exc:
            raise DesktopUnavailable("Tk is not installed in this Python runtime.") from exc

        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            raise DesktopUnavailable("A desktop display is not available.") from exc

        self.tk = tk
        self.ttk = ttk
        self.messagebox = messagebox
        try:
            self._build_window()
        except tk.TclError as exc:
            self._unsubscribe_events()
            try:
                self.root.destroy()
            except tk.TclError:
                pass
            raise DesktopUnavailable("The desktop window could not be initialized.") from exc
        try:
            self.root.mainloop()
        finally:
            self._unsubscribe_events()
            self.manager.shutdown()
        return 0

    def _build_window(self) -> None:
        tk = self.tk
        ttk = self.ttk
        self.root.title(self.tr("title"))
        self.root.geometry("700x760")
        self.root.minsize(560, 660)
        self.root.configure(background="#0b111b")
        self.root.protocol("WM_DELETE_WINDOW", self._quit)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("App.TFrame", background="#0b111b")
        style.configure("Card.TFrame", background="#131e2d", bordercolor="#26374b", relief="solid", borderwidth=1)
        style.configure("TLabel", background="#0b111b", foreground="#e9eef9", font=("Segoe UI", 10))
        style.configure("App.TLabel", background="#0b111b", foreground="#e9eef9")
        style.configure("Title.TLabel", background="#0b111b", foreground="#f5f7fb", font=("Segoe UI", 20, "bold"))
        style.configure("Muted.TLabel", background="#0b111b", foreground="#93a4bb", font=("Segoe UI", 9))
        style.configure("Card.TLabel", background="#131e2d", foreground="#e9eef9", font=("Segoe UI", 10))
        style.configure("CardMuted.TLabel", background="#131e2d", foreground="#9aabc0", font=("Segoe UI", 9))
        style.configure("Field.TLabel", background="#131e2d", foreground="#c9d5e4", font=("Segoe UI", 10, "bold"))
        style.configure("TEntry", fieldbackground="#0c1420", foreground="#eef5ff", insertcolor="#eef5ff", bordercolor="#3a4d65", padding=9)
        style.configure("TRadiobutton", background="#131e2d", foreground="#e9eef9", font=("Segoe UI", 10))
        style.map("TRadiobutton", background=[("active", "#131e2d")], foreground=[("disabled", "#73849a")])
        style.configure("TCheckbutton", background="#131e2d", foreground="#e9eef9", font=("Segoe UI", 9))
        style.map("TCheckbutton", background=[("active", "#131e2d")], foreground=[("disabled", "#73849a")])
        style.configure("Primary.TButton", background="#56c9ec", foreground="#07131d", font=("Segoe UI", 10, "bold"), padding=(14, 9), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#8de2fb"), ("disabled", "#314354")], foreground=[("disabled", "#8795a6")])
        style.configure("Quiet.TButton", background="#1c2a3a", foreground="#d3deec", padding=(12, 8), font=("Segoe UI", 9))
        style.map("Quiet.TButton", background=[("active", "#293d53"), ("disabled", "#151f2b")], foreground=[("disabled", "#748194")])
        style.configure("TNotebook", background="#0b111b", borderwidth=0)
        style.configure("TNotebook.Tab", background="#131e2d", foreground="#9aabc0", padding=(14, 8), font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#1c2a3a"), ("active", "#172536")], foreground=[("selected", "#56c9ec")])
        style.configure("Logs.Treeview", background="#0c1420", fieldbackground="#0c1420", foreground="#dce7f3", rowheight=25, font=("Consolas", 9), borderwidth=0)
        style.configure("Logs.Treeview.Heading", background="#172536", foreground="#c9d5e4", font=("Segoe UI", 9, "bold"), padding=(6, 6))
        style.map("Logs.Treeview", background=[("selected", "#24425c")], foreground=[("selected", "#ffffff")])

        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky="nsew")
        self.proxy_tab = ttk.Frame(self.notebook, style="App.TFrame")
        self.logs_tab = ttk.Frame(self.notebook, style="App.TFrame")
        self.notebook.add(self.proxy_tab, text=self.tr("tab_proxy"))
        self.notebook.add(self.logs_tab, text=self.tr("tab_logs"))
        self.proxy_tab.columnconfigure(0, weight=1)
        self.proxy_tab.rowconfigure(0, weight=1)
        self.logs_tab.columnconfigure(0, weight=1)
        self.logs_tab.rowconfigure(0, weight=1)

        main = ttk.Frame(self.proxy_tab, style="App.TFrame", padding=(24, 20))
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)

        header = ttk.Frame(main, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        header.columnconfigure(1, weight=1)
        self._load_brand_icon()
        if self.logo is not None:
            logo_display = self.logo.subsample(max(1, self.logo.width() // 84), max(1, self.logo.height() // 84))
            ttk.Label(header, image=logo_display, style="App.TLabel").grid(row=0, column=0, rowspan=2, padx=(0, 14), sticky="w")
            self._logo_display = logo_display
        title = ttk.Label(header, text=self.tr("title"), style="Title.TLabel")
        title.grid(row=0, column=1, sticky="sw")
        self.widgets["title"] = title
        subtitle = ttk.Label(header, text=self.tr("subtitle"), style="Muted.TLabel", wraplength=380, justify="left")
        subtitle.grid(row=1, column=1, sticky="nw", pady=(3, 0))
        self.widgets["subtitle"] = subtitle
        self.language_button = ttk.Button(header, text="فارسی" if self.language == "en" else "English", style="Quiet.TButton", command=self._toggle_language)
        self.language_button.grid(row=0, column=2, rowspan=2, padx=(10, 0), sticky="ne")

        card = ttk.Frame(main, style="Card.TFrame", padding=(18, 17))
        card.grid(row=1, column=0, sticky="ew")
        card.columnconfigure(0, weight=1)

        status_line = ttk.Frame(card, style="Card.TFrame")
        status_line.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        status_line.columnconfigure(1, weight=1)
        self.status_dot = ttk.Label(status_line, text="●", foreground="#f1b76b", style="Card.TLabel", font=("Segoe UI", 13))
        self.status_dot.grid(row=0, column=0, padx=(0, 8))
        self.status_var = tk.StringVar(value=self.tr("status_stopped"))
        self.status_label = ttk.Label(status_line, textvariable=self.status_var, style="Card.TLabel", font=("Segoe UI", 11, "bold"))
        self.status_label.grid(row=0, column=1, sticky="w")
        self.endpoint_status_var = tk.StringVar(value="")
        ttk.Label(status_line, textvariable=self.endpoint_status_var, style="CardMuted.TLabel", font=("Consolas", 9)).grid(row=0, column=2, sticky="e")

        protocol_label = ttk.Label(card, text=self.tr("protocol"), style="Field.TLabel")
        protocol_label.grid(row=1, column=0, sticky="w")
        self.widgets["protocol"] = protocol_label
        self.protocol_var = tk.StringVar(value=self.protocol)
        choices = ttk.Frame(card, style="Card.TFrame")
        choices.grid(row=2, column=0, sticky="w", pady=(5, 14))
        self.http_radio = ttk.Radiobutton(choices, text="HTTP", variable=self.protocol_var, value="http", command=self._protocol_changed)
        self.http_radio.grid(row=0, column=0, padx=(0, 18))
        self.socks_radio = ttk.Radiobutton(choices, text="SOCKS5", variable=self.protocol_var, value="socks5", command=self._protocol_changed)
        self.socks_radio.grid(row=0, column=1)

        endpoint_label = ttk.Label(card, text=self.tr("endpoint"), style="Field.TLabel")
        endpoint_label.grid(row=3, column=0, sticky="w")
        self.widgets["endpoint"] = endpoint_label
        endpoint_row = ttk.Frame(card, style="Card.TFrame")
        endpoint_row.grid(row=4, column=0, sticky="ew", pady=(6, 3))
        endpoint_row.columnconfigure(0, weight=1)
        selected = self.config.get()["proxies"][self.protocol]
        self.endpoint_var = tk.StringVar(value=f"{selected['bindAddress']}:{selected['port']}")
        self.endpoint_entry = ttk.Entry(endpoint_row, textvariable=self.endpoint_var, font=("Consolas", 12))
        self.endpoint_entry.grid(row=0, column=0, sticky="ew")
        self.copy_button = ttk.Button(endpoint_row, text=self.tr("copy"), style="Quiet.TButton", command=self._copy_endpoint)
        self.copy_button.grid(row=0, column=1, padx=(8, 0))
        endpoint_help = ttk.Label(card, text=self.tr("endpoint_help"), style="CardMuted.TLabel", wraplength=490, justify="left")
        endpoint_help.grid(row=5, column=0, sticky="ew", pady=(2, 14))
        self.widgets["endpoint_help"] = endpoint_help

        self.auth_var = tk.BooleanVar(value=bool(selected["authEnabled"]))
        self.auth_check = ttk.Checkbutton(card, text=self.tr("password"), variable=self.auth_var, command=self._sync_auth_fields)
        self.auth_check.grid(row=6, column=0, sticky="w", pady=(0, 7))
        self.widgets["password"] = self.auth_check
        self.credentials = ttk.Frame(card, style="Card.TFrame")
        self.credentials.grid(row=7, column=0, sticky="ew")
        self.credentials.columnconfigure(0, weight=1)
        self.credentials.columnconfigure(1, weight=1)
        self.username_var = tk.StringVar(value=selected["username"])
        self.password_var = tk.StringVar(value="")
        user_col = ttk.Frame(self.credentials, style="Card.TFrame")
        user_col.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        user_col.columnconfigure(0, weight=1)
        username_label = ttk.Label(user_col, text=self.tr("username"), style="CardMuted.TLabel")
        username_label.grid(row=0, column=0, sticky="w", pady=(0, 4))
        self.widgets["username"] = username_label
        self.username_entry = ttk.Entry(user_col, textvariable=self.username_var)
        self.username_entry.grid(row=1, column=0, sticky="ew")
        pass_col = ttk.Frame(self.credentials, style="Card.TFrame")
        pass_col.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        pass_col.columnconfigure(0, weight=1)
        password_label = ttk.Label(pass_col, text=self.tr("secret"), style="CardMuted.TLabel")
        password_label.grid(row=0, column=0, sticky="w", pady=(0, 4))
        self.widgets["secret"] = password_label
        self.password_entry = ttk.Entry(pass_col, textvariable=self.password_var, show="•")
        self.password_entry.grid(row=1, column=0, sticky="ew")
        self.password_saved = bool(selected.get("password"))
        self.password_note_var = tk.StringVar(value=self.tr("password_saved") if self.password_saved else "")
        self.password_note = ttk.Label(self.credentials, textvariable=self.password_note_var, style="CardMuted.TLabel", wraplength=480, justify="left")
        self.password_note.grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))
        self._sync_auth_fields()

        warning = ttk.Label(main, text=self.tr("lan_warning"), style="Muted.TLabel", wraplength=520, justify="left")
        warning.grid(row=2, column=0, sticky="ew", pady=(13, 0))
        self.widgets["lan_warning"] = warning
        howto = ttk.Label(main, text=self.tr("howto"), style="Muted.TLabel", wraplength=520, justify="left")
        howto.grid(row=3, column=0, sticky="ew", pady=(9, 12))
        self.widgets["howto"] = howto

        buttons = ttk.Frame(main, style="App.TFrame")
        buttons.grid(row=4, column=0, sticky="ew", pady=(2, 0))
        buttons.columnconfigure(0, weight=1)
        self.start_button = ttk.Button(buttons, text=self.tr("start"), style="Primary.TButton", command=self._start)
        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.stop_button = ttk.Button(buttons, text=self.tr("stop"), style="Quiet.TButton", command=self._stop, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=(0, 8))
        self.quit_button = ttk.Button(buttons, text=self.tr("quit"), style="Quiet.TButton", command=self._quit)
        self.quit_button.grid(row=0, column=2)
        self.widgets["start"] = self.start_button
        self.widgets["stop"] = self.stop_button
        self.widgets["quit"] = self.quit_button

        self.message_var = tk.StringVar(value="")
        message = ttk.Label(main, textvariable=self.message_var, style="Muted.TLabel", wraplength=520, justify="left")
        message.grid(row=5, column=0, sticky="ew", pady=(10, 0))
        self._build_logs_view()
        self.endpoint_entry.bind("<Return>", lambda _event: self._start() if not self.running else None)

    def _build_logs_view(self) -> None:
        ttk = self.ttk
        logs = ttk.Frame(self.logs_tab, style="App.TFrame", padding=(20, 18))
        logs.grid(row=0, column=0, sticky="nsew")
        logs.columnconfigure(0, weight=1)
        logs.rowconfigure(3, weight=1)

        self.logs_title = ttk.Label(logs, text=self.tr("logs_title"), style="Title.TLabel", font=("Segoe UI", 16, "bold"))
        self.logs_title.grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.connected_clients_var = self.tk.StringVar(value=self.tr("clients_none"))
        self.connected_clients_label = ttk.Label(
            logs, textvariable=self.connected_clients_var, style="Card.TLabel", wraplength=620, justify="left"
        )
        self.connected_clients_label.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        self.logs_hint = ttk.Label(logs, text=self.tr("logs_hint"), style="Muted.TLabel", wraplength=620, justify="left")
        self.logs_hint.grid(row=2, column=0, sticky="ew", pady=(0, 10))

        self.log_tree = ttk.Treeview(
            logs, columns=("time", "level", "client", "event"), show="headings", height=20, style="Logs.Treeview"
        )
        for column, title, width in (
            ("time", "time_utc", 108), ("level", "level", 64), ("client", "client_ip", 112), ("event", "event", 380),
        ):
            self.log_tree.heading(column, text=self.tr(title))
            self.log_tree.column(column, width=width, minwidth=54 if column != "event" else 180, anchor="w", stretch=column == "event")
        self.log_tree.tag_configure("ERROR", foreground="#ff8294")
        self.log_tree.tag_configure("WARN", foreground="#f0c37d")
        self.log_tree.grid(row=3, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(logs, orient="vertical", command=self.log_tree.yview)
        vertical.grid(row=3, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(logs, orient="horizontal", command=self.log_tree.xview)
        horizontal.grid(row=4, column=0, sticky="ew")
        self.log_tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

        self._event_queue = self.events.subscribe()
        self.events.publish(
            level="INFO", component="CyrusAsha.Core", protocol="UI", message="Desktop window is ready."
        )
        for event in self.events.snapshot(limit=self._max_log_rows):
            self._insert_log_event(event)
        self._refresh_connected_clients()
        self.root.after(100, self._poll_events)

    def _insert_log_event(self, event: dict[str, Any]) -> None:
        event_id = str(event.get("id", ""))
        if not event_id or self.log_tree.exists(event_id):
            return
        values = format_log_event(event)
        level = values[1]
        self.log_tree.insert("", 0, iid=event_id, values=values, tags=(level,))
        rows = self.log_tree.get_children()
        if len(rows) > self._max_log_rows:
            self.log_tree.delete(rows[-1])

    def _poll_events(self) -> None:
        if self._event_queue is None:
            return
        while True:
            try:
                event = self._event_queue.get_nowait()
            except Empty:
                break
            self._insert_log_event(event)
        self._refresh_connected_clients()
        self.root.after(100, self._poll_events)

    def _refresh_connected_clients(self) -> None:
        clients = self.events.connected_clients()
        if not clients:
            self.connected_clients_var.set(self.tr("clients_none"))
            return
        entries = []
        for client in clients[:8]:
            connections = int(client["connections"])
            protocols = "/".join(client["protocols"])
            suffix = f" ×{connections}" if connections > 1 else ""
            entries.append(f"{client['client']}{suffix} ({protocols})")
        if len(clients) > 8:
            entries.append(f"+{len(clients) - 8}")
        self.connected_clients_var.set(f"{self.tr('clients_title')}: " + " · ".join(entries))

    def _unsubscribe_events(self) -> None:
        if self._event_queue is not None:
            self.events.unsubscribe(self._event_queue)
            self._event_queue = None

    def _load_brand_icon(self) -> None:
        tk = self.tk
        root = resource_root()
        logo_path = root / "assets" / "CyrusAsha-Banner-256.png"
        icon_path = root / "assets" / "CyrusAsha-Icon.ico"
        try:
            self.logo = tk.PhotoImage(file=str(logo_path))
            self.root.iconphoto(True, self.logo)
        except (tk.TclError, OSError):
            self.logo = None
        if sys.platform == "win32":
            try:
                if icon_path.exists():
                    self.root.iconbitmap(default=str(icon_path))
            except (tk.TclError, OSError):
                pass

    def _toggle_language(self) -> None:
        self.language = "fa" if self.language == "en" else "en"
        self.config.update({"ui": {"language": self.language}})
        self.root.title(self.tr("title"))
        self.notebook.tab(self.proxy_tab, text=self.tr("tab_proxy"))
        self.notebook.tab(self.logs_tab, text=self.tr("tab_logs"))
        self.logs_title.configure(text=self.tr("logs_title"))
        self.logs_hint.configure(text=self.tr("logs_hint"))
        for column, title in (("time", "time_utc"), ("level", "level"), ("client", "client_ip"), ("event", "event")):
            self.log_tree.heading(column, text=self.tr(title))
        for key, widget in self.widgets.items():
            if key in {"title", "subtitle", "protocol", "endpoint", "endpoint_help", "password", "username", "secret", "lan_warning", "howto", "start", "stop", "quit"}:
                widget.configure(text=self.tr(key))
        self.password_note_var.set(self.tr("password_saved") if self.password_saved else "")
        self.language_button.configure(text="فارسی" if self.language == "en" else "English")
        self.status_var.set(self.tr("status_running" if self.running else "status_stopped"))
        self.copy_button.configure(text=self.tr("copy"))
        self._refresh_connected_clients()

    def _protocol_changed(self) -> None:
        if self.running:
            return
        self.protocol = self.protocol_var.get()
        selected = self.config.get()["proxies"][self.protocol]
        self.endpoint_var.set(f"{selected['bindAddress']}:{selected['port']}")
        self.auth_var.set(bool(selected["authEnabled"]))
        self.username_var.set(selected["username"])
        self.password_var.set("")
        self.password_saved = bool(selected.get("password"))
        self.password_note_var.set(self.tr("password_saved") if self.password_saved else "")
        self._sync_auth_fields()

    def _sync_auth_fields(self) -> None:
        if not hasattr(self, "credentials"):
            return
        if self.auth_var.get():
            self.credentials.grid()
        else:
            self.credentials.grid_remove()
        credential_state = "disabled" if self.running or not self.auth_var.get() else "normal"
        self.username_entry.configure(state=credential_state)
        self.password_entry.configure(state=credential_state)

    def _set_form_state(self, state: str) -> None:
        for widget in (self.http_radio, self.socks_radio, self.endpoint_entry, self.copy_button, self.auth_check):
            widget.configure(state=state)
        credential_state = state if self.auth_var.get() else "disabled"
        self.username_entry.configure(state=credential_state)
        self.password_entry.configure(state=credential_state)

    def _start(self) -> None:
        if self.running:
            return
        protocol = self.protocol_var.get()
        try:
            address, port = parse_proxy_endpoint(self.endpoint_var.get())
            auth_enabled = bool(self.auth_var.get())
            username = self.username_var.get().strip()
            password = self.password_var.get()
            if auth_enabled and (not username or (not password and not self.password_saved)):
                raise ConfigError(self.tr("auth_required"))
            patch: dict[str, Any] = {
                "ui": {"proxyProtocol": protocol},
                "proxies": {
                    "http": {"enabled": protocol == "http"},
                    "socks5": {"enabled": protocol == "socks5"},
                    protocol: {
                        "enabled": True,
                        "bindAddress": address,
                        "port": port,
                        "authEnabled": auth_enabled,
                        "username": username if auth_enabled else "",
                        "password": password if auth_enabled else "",
                        "clearPassword": not auth_enabled,
                    },
                },
            }
            self.config.update(patch)
            state = self.manager.apply_config()
            current = state[protocol]
            if not current["running"]:
                self.message_var.set(current.get("error") or self.tr("listener_error"))
                self.status_var.set(self.tr("status_error"))
                self.status_dot.configure(foreground="#ff7085")
                return
            self.protocol = protocol
            self.running = True
            self.password_var.set("")
            self.password_saved = bool(self.config.get()["proxies"][protocol].get("password"))
            self.password_note_var.set(self.tr("password_saved") if self.password_saved else "")
            self.endpoint_status_var.set(current["endpoint"])
            self.status_var.set(self.tr("status_running"))
            self.status_dot.configure(foreground="#43d6a2")
            self.message_var.set("")
            self._set_form_state("disabled")
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
        except (ConfigError, OSError, ValueError) as exc:
            self.message_var.set(str(exc))
            self.status_var.set(self.tr("status_error"))
            self.status_dot.configure(foreground="#ff7085")

    def _stop(self) -> None:
        if not self.running:
            return
        self.manager.stop(self.protocol)
        self.running = False
        self.endpoint_status_var.set("")
        self.status_var.set(self.tr("status_stopped"))
        self.status_dot.configure(foreground="#f1b76b")
        self.message_var.set("")
        self._set_form_state("normal")
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def _copy_endpoint(self) -> None:
        value = self.endpoint_status_var.get() or self.endpoint_var.get().strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(value)
        self.message_var.set(self.tr("copied"))

    def _quit(self) -> None:
        if self.running and not self.messagebox.askyesno(self.tr("title"), self.tr("quit_confirm"), parent=self.root):
            return
        self.manager.shutdown()
        self.running = False
        self.root.destroy()
