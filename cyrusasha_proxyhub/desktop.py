from __future__ import annotations

import ipaddress
import sys
from pathlib import Path
from queue import Empty
from typing import Any, ClassVar

from .config import ConfigError, ConfigStore
from .events import EventBus
from .keep_awake import KeepAwake
from .manager import ProxyManager
from .network import detect_system_ipv4
from .paths import resource_root


class DesktopUnavailable(RuntimeError):
    """Raised when this Python build cannot create a native desktop window."""


def _validated_endpoint(value: str, label: str) -> tuple[str, int]:
    try:
        return parse_proxy_endpoint(value)
    except ConfigError as exc:
        raise ConfigError(f"{label}: {exc}") from exc


def build_listener_update(
    *,
    http_enabled: bool,
    socks_enabled: bool,
    http_endpoint: str,
    socks_endpoint: str,
    auth_enabled: bool,
    username: str,
    password: str,
) -> dict[str, Any]:
    """Build the config patch for starting any combination of listeners.

    Both listeners may be enabled at the same time. Listeners that stay disabled
    keep their saved address, port, and credentials untouched.
    """
    patch: dict[str, Any] = {"proxies": {}}
    endpoints = {"http": http_endpoint, "socks5": socks_endpoint}
    for name, enabled in (("http", http_enabled), ("socks5", socks_enabled)):
        item: dict[str, Any] = {"enabled": bool(enabled)}
        if enabled:
            label = "HTTP" if name == "http" else "SOCKS5"
            address, port = _validated_endpoint(endpoints[name], label)
            item.update({
                "bindAddress": address,
                "port": port,
                "authEnabled": bool(auth_enabled),
                "username": username if auth_enabled else "",
                "password": password if auth_enabled else "",
                "clearPassword": not auth_enabled,
            })
        patch["proxies"][name] = item
    return patch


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
        "listeners": "Listeners",
        "http": "HTTP",
        "socks": "SOCKS5",
        "st_running": "Running on {endpoint}",
        "st_off": "Not running",
        "st_error": "Could not start",
        "pick_one": "Turn on at least one listener (HTTP, SOCKS5, or both at the same time).",
        "endpoint": "Listener addresses (IP:port)",
        "endpoint_help": "This computer’s IPv4 address was detected automatically. Keep it for LAN clients, or enter 127.0.0.1 to allow only this computer.",
        "password": "Require a username and password (applies to both listeners)",
        "username": "Username",
        "secret": "Password",
        "lan_warning": "LAN access is not encrypted. Use a password and restrict these ports with your computer’s firewall. ProxyHub will not change firewall or system proxy settings.",
        "howto": "Both listeners can run at the same time. Enter each address in the apps that should use the proxy. This IP only controls incoming clients; it does not change your public IP. System proxy settings are never changed automatically.",
        "start": "Start listeners",
        "stop": "Stop listeners",
        "copy": "Copy address",
        "copied": "Address copied.",
        "quit": "Exit",
        "quit_confirm": "The proxy will stop when you exit. Exit ProxyHub?",
        "lan_auth_required": "Network access needs a username and password. For local-only access use 127.0.0.1.",
        "auth_required": "Enter both a username and password. Turning protection off is only available for local-only connections.",
        "password_saved": "A password is already saved. Enter a new one to replace it.",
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
        "listeners": "شنونده‌ها",
        "http": "HTTP",
        "socks": "SOCKS5",
        "st_running": "فعال روی {endpoint}",
        "st_off": "در حال اجرا نیست",
        "st_error": "شروع نشد",
        "pick_one": "حداقل یک شنونده را فعال کنید (HTTP، SOCKS5 یا هر دو با هم).",
        "endpoint": "نشانی‌های شنونده (IP:port)",
        "endpoint_help": "IPv4 خصوصی همین رایانه به‌طور خودکار شناسایی شد. برای کلاینت‌های LAN آن را نگه دارید یا برای دسترسی فقط همین رایانه، 127.0.0.1 را وارد کنید.",
        "password": "الزام نام کاربری و گذرواژه (برای هر دو شنونده)",
        "username": "نام کاربری",
        "secret": "گذرواژه",
        "lan_warning": "ترافیک LAN رمزگذاری نمی‌شود. گذرواژه بگذارید و دسترسی این درگاه‌ها را با فایروال رایانه محدود کنید. ProxyHub فایروال یا تنظیم پروکسی سیستم را تغییر نمی‌دهد.",
        "howto": "هر دو شنونده می‌توانند هم‌زمان فعال باشند. هر نشانی را در برنامه‌ای که باید از پروکسی استفاده کند وارد کنید. این IP فقط اتصال کلاینت ورودی را تنظیم می‌کند و IP عمومی را عوض نمی‌کند. تنظیم پروکسی سیستم خودکار تغییر نمی‌کند.",
        "start": "شروع شنونده‌ها",
        "stop": "توقف شنونده‌ها",
        "copy": "کپی نشانی",
        "copied": "نشانی کپی شد.",
        "quit": "خروج",
        "quit_confirm": "با خروج، پروکسی متوقف می‌شود. از ProxyHub خارج شوید؟",
        "lan_auth_required": "برای اتصال از شبکه، نام کاربری و گذرواژه لازم است. برای استفاده فقط در این سیستم 127.0.0.1 را وارد کنید.",
        "auth_required": "نام کاربری و گذرواژه را وارد کنید یا محافظت با گذرواژه را خاموش کنید.",
        "password_saved": "گذرواژه ذخیره شده است؛ برای جایگزینی گذرواژهٔ تازه وارد کنید.",
        "listener_error": "بازکردن این نشانی ممکن نشد. بررسی کنید IP متعلق به همین رایانه و درگاه آزاد باشد.",
    },
}


def _blend_hex(color: str, other: str, ratio: float) -> str:
    """Blend two #rrggbb colors into a solid Tk color.

    Tk color names do not support an 8-digit alpha channel, so translucent
    overlays must be resolved to a solid shade before they reach the widget.
    """

    def channels(value: str) -> tuple[int, int, int]:
        value = value.lstrip("#")
        return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)

    mixed = tuple(round(a + (b - a) * ratio) for a, b in zip(channels(color), channels(other)))
    return "#{:02x}{:02x}{:02x}".format(*mixed)


class DesktopApplication:
    """A one-window, taskbar-visible front end for the proxy listener."""

    def __init__(self, config: ConfigStore, events: EventBus, manager: ProxyManager):
        self.config = config
        self.events = events
        self.manager = manager
        cfg = config.get()
        self.language = cfg["ui"].get("language", "en")
        self.awake = KeepAwake()
        self._awake_job = None
        self.running = False
        self.running_listeners: set[str] = set()
        self._listener_status_kind: dict[str, str] = {"http": "off", "socks5": "off"}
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
            self.awake.stop()
            self._unsubscribe_events()
            self.manager.shutdown()
        return 0

    def _build_window(self) -> None:
        tk = self.tk
        ttk = self.ttk
        self.root.title(self.tr("title"))
        self.root.geometry("696x720")
        self.root.minsize(490, 400)
        self.root.configure(background="#080F1C")
        self.root.protocol("WM_DELETE_WINDOW", self._quit)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        # Color palette - deep dark theme with cyan accent
        BG_DARK = "#080F1C"
        BG_CARD = "#122035"
        BG_CARD_HOVER = "#182940"
        BG_ELEVATED = "#20324B"
        BORDER = "#354968"
        FG_PRIMARY = "#f1f5f9"
        FG_SECONDARY = "#94a3b8"
        FG_MUTED = "#A4B4CB"
        ACCENT = "#6FE1F5"
        ACCENT_HOVER = "#A6EFFA"
        ACCENT_DIM = "#213F55"
        DANGER = "#ef4444"
        WARNING = "#f59e0b"
        SUCCESS = "#22c55e"
        INPUT_BG = "#0b1220"
        INPUT_BORDER = "#354968"
        INPUT_FOCUS = "#6FE1F5"

        style.configure("App.TFrame", background=BG_DARK)
        style.configure(
            "Card.TFrame",
            background=BG_CARD,
            bordercolor=BORDER,
            relief="solid",
            borderwidth=1,
        )
        style.configure("CardHover.TFrame", background=BG_CARD_HOVER, bordercolor=BORDER, relief="solid", borderwidth=1)
        style.configure("Elevated.TFrame", background=BG_ELEVATED, bordercolor=BORDER, relief="solid", borderwidth=1)
        style.configure("TLabel", background=BG_DARK, foreground=FG_PRIMARY, font=("Segoe UI", 10))
        style.configure("App.TLabel", background=BG_DARK, foreground=FG_PRIMARY)
        style.configure("Title.TLabel", background=BG_DARK, foreground=FG_PRIMARY, font=("Segoe UI", 22, "bold"))
        style.configure("CardTitle.TLabel", background=BG_CARD, foreground=FG_PRIMARY, font=("Segoe UI", 12, "bold"))
        style.configure("Muted.TLabel", background=BG_DARK, foreground=FG_MUTED, font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=BG_CARD, foreground=FG_PRIMARY, font=("Segoe UI", 10))
        style.configure("CardMuted.TLabel", background=BG_CARD, foreground=FG_SECONDARY, font=("Segoe UI", 9))
        style.configure("CardHint.TLabel", background=BG_CARD, foreground=FG_MUTED, font=("Segoe UI", 8))
        style.configure("Field.TLabel", background=BG_CARD, foreground=FG_SECONDARY, font=("Segoe UI", 9, "bold"))
        style.configure("StatusRunning.TLabel", background=BG_CARD, foreground=SUCCESS, font=("Segoe UI", 11, "bold"))
        style.configure("StatusStopped.TLabel", background=BG_CARD, foreground=WARNING, font=("Segoe UI", 11, "bold"))
        style.configure("StatusError.TLabel", background=BG_CARD, foreground=DANGER, font=("Segoe UI", 11, "bold"))
        style.configure(
            "TEntry",
            fieldbackground=INPUT_BG,
            foreground=FG_PRIMARY,
            insertcolor=ACCENT,
            bordercolor=INPUT_BORDER,
            lightcolor=INPUT_BORDER,
            darkcolor=INPUT_BORDER,
            borderwidth=1,
            padding=10,
        )
        style.map("TEntry", bordercolor=[("focus", INPUT_FOCUS)], lightcolor=[("focus", INPUT_FOCUS)], darkcolor=[("focus", INPUT_FOCUS)])
        style.configure("TRadiobutton", background=BG_CARD, foreground=FG_PRIMARY, font=("Segoe UI", 10))
        style.map("TRadiobutton", background=[("active", BG_CARD_HOVER)], foreground=[("disabled", FG_MUTED)])
        style.configure("TCheckbutton", background=BG_CARD, foreground=FG_PRIMARY, font=("Segoe UI", 10))
        style.map("TCheckbutton", background=[("active", BG_CARD_HOVER)], foreground=[("disabled", FG_MUTED)])
        style.configure(
            "Primary.TButton",
            background=ACCENT,
            foreground="#081825",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 10),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", ACCENT_HOVER), ("disabled", "#1e3a2f")], foreground=[("disabled", FG_MUTED)])
        style.configure(
            "Quiet.TButton",
            background=BG_ELEVATED,
            foreground=FG_SECONDARY,
            padding=(12, 8),
            font=("Segoe UI", 9),
            borderwidth=1,
        )
        style.map("Quiet.TButton", background=[("active", BG_CARD_HOVER), ("disabled", BG_CARD)], foreground=[("active", ACCENT), ("disabled", FG_MUTED)], bordercolor=[("active", ACCENT)])
        style.configure("Ghost.TButton", background=BG_CARD, foreground=FG_MUTED, padding=(8, 4), font=("Segoe UI", 9), borderwidth=0)
        style.map("Ghost.TButton", background=[("active", ACCENT_DIM)], foreground=[("active", ACCENT)])
        style.configure("IconButton.TButton", background=BG_CARD, foreground=FG_MUTED, padding=(6, 4), font=("Segoe UI", 9), borderwidth=0)
        style.map("IconButton.TButton", background=[("active", ACCENT_DIM)], foreground=[("active", ACCENT)])
        style.configure("TNotebook", background=BG_DARK, borderwidth=0, tabmargins=(0, 0, 0, 0))
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=FG_SECONDARY, padding=(16, 10), font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", BG_ELEVATED), ("active", BG_CARD_HOVER)], foreground=[("selected", ACCENT), ("active", FG_PRIMARY)], expand=[("selected", (0, 0, 0, 0))])
        style.configure("Logs.Treeview", background=INPUT_BG, fieldbackground=INPUT_BG, foreground=FG_PRIMARY, rowheight=28, font=("Consolas", 9), borderwidth=0)
        style.configure("Logs.Treeview.Heading", background=BG_ELEVATED, foreground=FG_SECONDARY, font=("Segoe UI", 9, "bold"), padding=(8, 8), borderwidth=0)
        style.map("Logs.Treeview", background=[("selected", ACCENT_DIM)], foreground=[("selected", ACCENT)])
        style.configure("Vertical.TScrollbar", background=BG_CARD, troughcolor=BG_DARK, bordercolor=BG_DARK, arrowcolor=FG_MUTED, darkcolor=BG_CARD, lightcolor=BG_CARD, gripcount=0)
        style.map("Vertical.TScrollbar", background=[("active", BG_ELEVATED)], arrowcolor=[("active", ACCENT)])
        style.configure("Horizontal.TScrollbar", background=BG_CARD, troughcolor=BG_DARK, bordercolor=BG_DARK, arrowcolor=FG_MUTED, darkcolor=BG_CARD, lightcolor=BG_CARD, gripcount=0)
        style.map("Horizontal.TScrollbar", background=[("active", BG_ELEVATED)], arrowcolor=[("active", ACCENT)])
        style.configure("TProgressbar", background=ACCENT, troughcolor=BG_ELEVATED, borderwidth=0, thickness=4)

        # Load the caption/tab icons before the widgets that need them are created.
        self._load_brand_icon()
        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky="nsew")
        self.proxy_tab = ttk.Frame(self.notebook, style="App.TFrame")
        self.logs_tab = ttk.Frame(self.notebook, style="App.TFrame")
        tab_options: dict[str, Any] = {"compound": "left", "padding": (12, 7)}
        if self.tab_icon is not None:
            tab_options["image"] = self.tab_icon
        self.notebook.add(self.proxy_tab, text=self.tr("tab_proxy"), **tab_options)
        self.notebook.add(self.logs_tab, text=self.tr("tab_logs"), **tab_options)
        self.notebook.enable_traversal()
        self.proxy_tab.columnconfigure(0, weight=1)
        self.proxy_tab.rowconfigure(0, weight=1)
        self.logs_tab.columnconfigure(0, weight=1)
        self.logs_tab.rowconfigure(0, weight=1)

        # ---- Proxy tab with scrolling ----
        proxy_canvas = tk.Canvas(self.proxy_tab, background=BG_DARK, highlightthickness=0)
        proxy_scrollbar = ttk.Scrollbar(self.proxy_tab, orient="vertical", command=proxy_canvas.yview, style="Vertical.TScrollbar")
        proxy_canvas.configure(yscrollcommand=proxy_scrollbar.set)
        proxy_canvas.grid(row=0, column=0, sticky="nsew")
        proxy_scrollbar.grid(row=0, column=1, sticky="ns")
        self.proxy_tab.columnconfigure(0, weight=1)
        self.proxy_tab.rowconfigure(0, weight=1)

        main = ttk.Frame(proxy_canvas, style="App.TFrame", padding=(22, 18))
        proxy_canvas.create_window((0, 0), window=main, anchor="nw", tags="main_frame")
        main.columnconfigure(0, weight=1)

        def _on_canvas_configure(event):
            proxy_canvas.itemconfig("main_frame", width=event.width)
            proxy_canvas.configure(scrollregion=proxy_canvas.bbox("all"))

        def _on_frame_configure(event):
            proxy_canvas.configure(scrollregion=proxy_canvas.bbox("all"))

        proxy_canvas.bind("<Configure>", _on_canvas_configure)
        main.bind("<Configure>", _on_frame_configure)

        # Mousewheel scrolling
        def _on_mousewheel(event):
            if self.notebook.select() == str(self.proxy_tab) and not isinstance(event.widget, ttk.Treeview):
                proxy_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _on_mousewheel_linux(event):
            if self.notebook.select() == str(self.proxy_tab) and not isinstance(event.widget, ttk.Treeview):
                proxy_canvas.yview_scroll(-1 if event.num == 4 else 1, "units")

        proxy_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        proxy_canvas.bind_all("<Button-4>", _on_mousewheel_linux)
        proxy_canvas.bind_all("<Button-5>", _on_mousewheel_linux)

        header = ttk.Frame(main, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.columnconfigure(1, weight=1)
        if self.logo is not None:
            logo_display = self.logo.subsample(max(1, self.logo.width() // 84), max(1, self.logo.height() // 84))
            logo_label = ttk.Label(header, image=logo_display, style="App.TLabel")
            logo_label.grid(row=0, column=0, rowspan=2, padx=(0, 16), sticky="w")
            self._logo_display = logo_display
        title = ttk.Label(header, text=self.tr("title"), style="Title.TLabel")
        title.grid(row=0, column=1, sticky="sw")
        self.widgets["title"] = title
        subtitle = ttk.Label(header, text=self.tr("subtitle"), style="Muted.TLabel", wraplength=400, justify="left")
        subtitle.grid(row=1, column=1, sticky="nw", pady=(4, 0))
        self.widgets["subtitle"] = subtitle
        self.language_button = ttk.Button(header, text="فارسی" if self.language == "en" else "English", style="Ghost.TButton", command=self._toggle_language)
        self.language_button.grid(row=0, column=2, rowspan=2, padx=(10, 0), sticky="ne")

        # Status card: overall state, plus an at-a-glance strip that always
        # shows BOTH listeners together, whether they are running or not.
        status_card = ttk.Frame(main, style="Card.TFrame", padding=(18, 14))
        status_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        status_card.columnconfigure(1, weight=1)
        self.status_dot = tk.Canvas(status_card, width=12, height=12, background=BG_CARD, highlightthickness=0)
        self.status_dot.grid(row=0, column=0, padx=(0, 10), pady=2, sticky="w")
        self._draw_status_dot("stopped")
        self.status_var = tk.StringVar(value=self.tr("status_stopped"))
        self.status_label = ttk.Label(status_card, textvariable=self.status_var, style="StatusStopped.TLabel")
        self.status_label.grid(row=0, column=1, sticky="w")
        self.endpoint_status_var = tk.StringVar(value="")
        ttk.Label(status_card, textvariable=self.endpoint_status_var, style="CardMuted.TLabel", font=("Consolas", 9)).grid(row=0, column=2, sticky="e")

        status_strip = ttk.Frame(status_card, style="Card.TFrame")
        status_strip.grid(row=1, column=0, columnspan=3, sticky="w", pady=(10, 0))
        self.http_status_var = tk.StringVar(value=self.tr("st_off"))
        self.http_status_label = ttk.Label(status_strip, textvariable=self.http_status_var, style="CardHint.TLabel", font=("Segoe UI", 9))
        self.http_status_label.grid(row=0, column=0, sticky="w")
        ttk.Label(status_strip, text="·", style="CardHint.TLabel").grid(row=0, column=1, padx=10)
        self.socks_status_var = tk.StringVar(value=self.tr("st_off"))
        self.socks_status_label = ttk.Label(status_strip, textvariable=self.socks_status_var, style="CardHint.TLabel", font=("Segoe UI", 9))
        self.socks_status_label.grid(row=0, column=2, sticky="w")

        self.client_count_var = tk.StringVar()
        ttk.Label(status_card, textvariable=self.client_count_var, style="CardMuted.TLabel").grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(8, 0),
        )

        # Listeners card
        listeners_card = ttk.Frame(main, style="Card.TFrame", padding=(18, 14))
        listeners_card.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        listeners_card.columnconfigure(0, weight=1)

        listeners_header = ttk.Frame(listeners_card, style="Card.TFrame")
        listeners_header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        listeners_header.columnconfigure(0, weight=1)
        ttk.Label(listeners_header, text=self.tr("listeners"), style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(listeners_header, text=self.tr("endpoint"), style="CardMuted.TLabel", font=("Segoe UI", 8)).grid(row=0, column=1, sticky="e")

        proxies = self.config.get()["proxies"]

        def listener_row(row: int, name: str, key: str) -> None:
            item = proxies[name]
            enabled_var = tk.BooleanVar(value=bool(item["enabled"]))
            endpoint_var = tk.StringVar(value=f"{item['bindAddress']}:{item['port']}")
            set_vars = {"http": "http", "socks5": "socks"}[name]
            row_frame = ttk.Frame(listeners_card, style="Card.TFrame")
            row_frame.grid(row=row, column=0, sticky="ew", pady=(10 if row > 1 else 2, 0))
            row_frame.columnconfigure(1, weight=1)
            check = ttk.Checkbutton(row_frame, text=self.tr(key), variable=enabled_var, command=self._listener_toggled)
            check.grid(row=0, column=0, sticky="w", padx=(0, 12), ipadx=8)
            entry = ttk.Entry(row_frame, textvariable=endpoint_var, font=("Consolas", 11))
            entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
            copy_button = ttk.Button(row_frame, text=self.tr("copy"), style="IconButton.TButton", command=lambda n=name: self._copy_endpoint(n))
            copy_button.grid(row=0, column=2, padx=(4, 0))
            setattr(self, f"{set_vars}_enabled_var", enabled_var)
            setattr(self, f"{set_vars}_endpoint_var", endpoint_var)
            setattr(self, f"{set_vars}_endpoint_entry", entry)
            setattr(self, f"{set_vars}_check", check)
            setattr(self, f"{set_vars}_copy_button", copy_button)
            self.widgets[key] = check
            self.widgets[f"copy_{key}"] = copy_button

        listener_row(1, "http", "http")
        listener_row(2, "socks5", "socks")

        endpoint_help = ttk.Label(listeners_card, text=self.tr("endpoint_help"), style="CardMuted.TLabel", wraplength=520, justify="left")
        endpoint_help.grid(row=3, column=0, sticky="ew", pady=(14, 4))
        self.widgets["endpoint_help"] = endpoint_help

        # Auth card
        auth_card = ttk.Frame(main, style="Card.TFrame", padding=(18, 14))
        auth_card.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        auth_card.columnconfigure(0, weight=1)

        auth_sources = [proxies["http"], proxies["socks5"]]
        self.auth_var = tk.BooleanVar(value=any(bool(item["authEnabled"]) for item in auth_sources))
        self.auth_check = ttk.Checkbutton(auth_card, text=self.tr("password"), variable=self.auth_var, command=self._sync_auth_fields)
        self.auth_check.grid(row=0, column=0, sticky="w", pady=(0, 12))
        self.widgets["password"] = self.auth_check
        self.credentials = ttk.Frame(auth_card, style="Card.TFrame")
        self.credentials.grid(row=1, column=0, sticky="ew")
        self.credentials.columnconfigure(0, weight=1)
        self.credentials.columnconfigure(1, weight=1)
        self.username_var = tk.StringVar(value=next((item["username"] for item in auth_sources if item["username"]), ""))
        self.password_var = tk.StringVar(value="")
        user_col = ttk.Frame(self.credentials, style="Card.TFrame")
        user_col.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        user_col.columnconfigure(0, weight=1)
        username_label = ttk.Label(user_col, text=self.tr("username"), style="Field.TLabel")
        username_label.grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.widgets["username"] = username_label
        self.username_entry = ttk.Entry(user_col, textvariable=self.username_var)
        self.username_entry.grid(row=1, column=0, sticky="ew")
        pass_col = ttk.Frame(self.credentials, style="Card.TFrame")
        pass_col.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        pass_col.columnconfigure(0, weight=1)
        password_label = ttk.Label(pass_col, text=self.tr("secret"), style="Field.TLabel")
        password_label.grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.widgets["secret"] = password_label
        self.password_entry = ttk.Entry(pass_col, textvariable=self.password_var, show="•")
        self.password_entry.grid(row=1, column=0, sticky="ew")
        self.password_saved = any(bool(item.get("password")) for item in auth_sources)
        self.password_note_var = tk.StringVar(value=self.tr("password_saved") if self.password_saved else "")
        self.password_note = ttk.Label(self.credentials, textvariable=self.password_note_var, style="CardMuted.TLabel", wraplength=500, justify="left")
        self.password_note.grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self._sync_auth_fields()

        # Warning & howto
        warning = ttk.Label(main, text=self.tr("lan_warning"), style="Muted.TLabel", wraplength=410, justify="left")
        warning.grid(row=4, column=0, sticky="ew", pady=(8, 4))
        self.widgets["lan_warning"] = warning
        howto = ttk.Label(main, text=self.tr("howto"), style="Muted.TLabel", wraplength=410, justify="left")
        howto.grid(row=5, column=0, sticky="ew", pady=(4, 16))
        self.widgets["howto"] = howto

        # Buttons
        buttons = ttk.Frame(self.proxy_tab, style="App.TFrame", padding=(16, 10))
        buttons.grid(row=1, column=0, columnspan=2, sticky="ew")
        buttons.columnconfigure(0, weight=1)
        self.start_button = ttk.Button(buttons, text=self.tr("start"), style="Primary.TButton", command=self._start)
        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 8), ipady=2)
        self.stop_button = ttk.Button(buttons, text=self.tr("stop"), style="Quiet.TButton", command=self._stop, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=(0, 8), ipady=2)
        self.quit_button = ttk.Button(buttons, text=self.tr("quit"), style="Quiet.TButton", command=self._quit)
        self.quit_button.grid(row=0, column=2, ipady=2)
        self.widgets["start"] = self.start_button
        self.widgets["stop"] = self.stop_button
        self.widgets["quit"] = self.quit_button

        # Message area
        self.message_var = tk.StringVar(value="")
        message = ttk.Label(main, textvariable=self.message_var, style="Muted.TLabel", wraplength=410, justify="left")
        message.grid(row=7, column=0, sticky="ew", pady=(16, 0))

        self.lan_button = ttk.Button(main, text=self._lan_button_text(), style="Quiet.TButton", command=self._use_detected_lan)
        self.lan_button.grid(row=6, column=0, sticky="w")
        self._build_awake_panel(self.proxy_tab)
        self._build_logs_view()
        for entry in (self.http_endpoint_entry, self.socks_endpoint_entry):
            entry.bind("<Return>", lambda _event: self._start() if not self.running else None)
        self._listener_toggled()
        self._render_listener_statuses()

    _AWAKE_TEXT: ClassVar[dict[str, tuple[str, ...]]] = {
        "en": ("Power", "Keep the laptop awake", "Prevents automatic idle sleep for the selected time. The display can still turn off. Manual Sleep and closing the lid are not blocked.", "Duration in minutes (1–720)", "Start timer", "Cancel timer", "Windows only", "Timer is off", "Time remaining", "Could not change the sleep request."),
        "fa": ("برق", "جلوگیری از خواب لپ‌تاپ", "تا پایان زمان انتخاب‌شده، سیستم در حالت بیکاری به خواب نمی‌رود. مانیتور می‌تواند خاموش شود. خواب دستی و بستن در لپ‌تاپ مسدود نمی‌شود.", "مدت به دقیقه (۱ تا ۷۲۰)", "شروع زمان‌سنج", "لغو زمان‌سنج", "فقط ویندوز", "زمان‌سنج خاموش است", "زمان باقی‌مانده", "تغییر درخواست خواب ممکن نبود."),
    }

    def _build_awake_panel(self, parent) -> None:
        ttk = self.ttk
        card = ttk.Frame(parent, style="Card.TFrame", padding=8)
        card.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 8))
        card.columnconfigure(0, weight=1)
        self.awake_controls = ttk.Frame(card, style="Card.TFrame")
        self.awake_title = ttk.Button(card, style="Quiet.TButton", command=self._toggle_awake_panel)
        self.awake_title.grid(row=0, column=0, sticky="w")
        self.awake_status = ttk.Label(card, style="Card.TLabel")
        self.awake_status.grid(row=0, column=1, sticky="e")
        self.awake_controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        self.awake_duration_label = ttk.Label(self.awake_controls, style="Field.TLabel")
        self.awake_duration_label.pack(side="left", padx=(0, 4))
        self.awake_duration = self.tk.StringVar(value="60")
        ttk.Entry(self.awake_controls, textvariable=self.awake_duration, width=5).pack(side="left", padx=(0, 8))
        self.awake_start = ttk.Button(self.awake_controls, style="Quiet.TButton", command=self._start_awake)
        self.awake_start.pack(side="left", padx=(0, 4))
        self.awake_cancel = ttk.Button(self.awake_controls, style="Quiet.TButton", command=self._cancel_awake)
        self.awake_cancel.pack(side="left")
        self._awake_expanded = True
        self._refresh_awake_labels()

    def _toggle_awake_panel(self) -> None:
        self._awake_expanded = not self._awake_expanded
        if self._awake_expanded:
            self.awake_controls.grid()
        else:
            self.awake_controls.grid_remove()
        self._refresh_awake_labels()

    def _refresh_awake_labels(self) -> None:
        t = self._AWAKE_TEXT[self.language if self.language in self._AWAKE_TEXT else "en"]
        self.awake_title.configure(text=("▾ " if self._awake_expanded else "▸ ") + t[1])
        self.awake_duration_label.configure(text="Minutes" if self.language == "en" else "دقیقه")
        self.awake_start.configure(text=t[4])
        self.awake_cancel.configure(text=t[5])
        self.awake_start.configure(state="normal" if self.awake.supported else "disabled")
        self.awake_cancel.configure(state="normal" if self.awake.active else "disabled")
        seconds = self.awake.remaining()
        text = f"{t[8]}: {seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}" if self.awake.active else t[7 if self.awake.supported else 6]
        self.awake_status.configure(text=text, anchor="e" if self.language == "fa" else "w")

    def _start_awake(self) -> None:
        if self._awake_job is not None:
            self.root.after_cancel(self._awake_job)
            self._awake_job = None
        try:
            self.awake.start(int(self.awake_duration.get()))
        except (OSError, ValueError):
            self._tick_awake()
            self.awake_status.configure(text=self._AWAKE_TEXT.get(self.language, self._AWAKE_TEXT["en"])[9])
            return
        self._tick_awake()

    def _tick_awake(self) -> None:
        self._awake_job = None
        self.awake.expire()
        self._refresh_awake_labels()
        if self.awake.active:
            self._awake_job = self.root.after(250, self._tick_awake)

    def _cancel_awake(self) -> None:
        if self._awake_job is not None:
            self.root.after_cancel(self._awake_job)
            self._awake_job = None
        self.awake.stop()
        if hasattr(self, "awake_status"):
            self._refresh_awake_labels()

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
        self.root.after(50, self._poll_events)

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
        # Limit work per tick so a burst of connection logs cannot freeze the UI.
        for _ in range(24):
            try:
                event = self._event_queue.get_nowait()
            except Empty:
                break
            self._insert_log_event(event)
        self._refresh_connected_clients()
        self.root.after(50, self._poll_events)

    def _refresh_connected_clients(self) -> None:
        clients = self.events.connected_clients()
        if hasattr(self, "client_count_var"):
            status = f"{self.tr('clients_title')}: {len(clients)}"
            if self.client_count_var.get() != status:
                self.client_count_var.set(status)
        entries = []
        for client in clients[:8]:
            connections = int(client["connections"])
            protocols = "/".join(client["protocols"])
            suffix = f" x{connections}" if connections > 1 else ""
            entries.append(f"{client['client']}{suffix} ({protocols})")
        if len(clients) > 8:
            entries.append(f"+{len(clients) - 8}")
        label = f"{self.tr('clients_title')}: " + " · ".join(entries) if entries else self.tr("clients_none")
        if self.connected_clients_var.get() != label:
            self.connected_clients_var.set(label)

    def _unsubscribe_events(self) -> None:
        if self._event_queue is not None:
            self.events.unsubscribe(self._event_queue)
            self._event_queue = None

    def _load_brand_icon(self) -> None:
        tk = self.tk
        root = resource_root()
        banner_path = root / "assets" / "CyrusAsha-Banner-256.png"
        ico_path = root / "assets" / "CyrusAsha-Icon.ico"
        small_paths = [root / "assets" / f"CyrusAsha-Icon-{size}.png" for size in (16, 32, 48, 128)]
        tab_icon_path = root / "assets" / "CyrusAsha-Icon-16.png"

        def _photo(path: Path) -> Any:
            try:
                return tk.PhotoImage(file=str(path))
            except (tk.TclError, OSError):
                return None

        self.brand_banner = _photo(banner_path)
        self.tab_icon = _photo(tab_icon_path)
        self.title_icons = [icon for icon in (_photo(path) for path in small_paths) if icon is not None]
        if self.brand_banner is not None and not self.title_icons:
            # Fall back to the banner so the caption at least shows brand artwork.
            self.title_icons = [self.brand_banner]
        icon_applied = False
        if self.title_icons:
            try:
                self.root.iconphoto(True, *self.title_icons)
                self.logo = self.brand_banner if self.brand_banner is not None else self.title_icons[0]
                icon_applied = True
            except (tk.TclError, OSError):
                self.logo = self.brand_banner
        else:
            self.logo = None
        if sys.platform == "win32":
            try:
                if ico_path.exists():
                    # Use wm_iconbitmap for the title bar icon; iconphoto covers taskbar/alt-tab.
                    self.root.wm_iconbitmap(str(ico_path))
                    icon_applied = True
            except (tk.TclError, OSError) as exc:
                self.events.publish(
                    level="WARN", component="CyrusAsha.UI", protocol="UI",
                    message=f"Could not set window title-bar icon ({exc}).",
                )
        if not icon_applied:
            self.events.publish(
                level="WARN", component="CyrusAsha.UI", protocol="UI",
                message="The window icon could not be loaded; the window uses the default system icon.",
            )

    def _toggle_language(self) -> None:
        self.language = "fa" if self.language == "en" else "en"
        self.config.update({"ui": {"language": self.language}})
        self.root.title(self.tr("title"))
        self.notebook.tab(self.proxy_tab, text=self.tr("tab_proxy"), compound="left")
        self.notebook.tab(self.logs_tab, text=self.tr("tab_logs"), compound="left")
        if hasattr(self, "awake_status"):
            self._refresh_awake_labels()
        self.lan_button.configure(text=self._lan_button_text())
        self.logs_title.configure(text=self.tr("logs_title"))
        self.logs_hint.configure(text=self.tr("logs_hint"))
        for column, title in (("time", "time_utc"), ("level", "level"), ("client", "client_ip"), ("event", "event")):
            self.log_tree.heading(column, text=self.tr(title))
        for key, widget in self.widgets.items():
            if key in {"title", "subtitle", "listeners", "endpoint", "endpoint_help", "password", "username", "secret", "lan_warning", "howto", "start", "stop", "quit", "http", "socks"}:
                widget.configure(text=self.tr(key))
        self.http_copy_button.configure(text=self.tr("copy"))
        self.socks_copy_button.configure(text=self.tr("copy"))
        self.password_note_var.set(self.tr("password_saved") if self.password_saved else "")
        self.language_button.configure(text="فارسی" if self.language == "en" else "English")
        self.status_var.set(self.tr("status_running" if self.running else "status_stopped"))
        self._render_listener_statuses()
        self._refresh_connected_clients()

    def _lan_button_text(self) -> str:
        return "Use current LAN address" if self.language == "en" else "استفاده از IP فعلی شبکه"

    def _use_detected_lan(self) -> None:
        if self.running:
            return
        address = detect_system_ipv4()
        for field, default_port in ((self.http_endpoint_var, 8118), (self.socks_endpoint_var, 1080)):
            try:
                _, port = parse_proxy_endpoint(field.get())
            except (ConfigError, ValueError):
                port = default_port
            field.set(f"{address}:{port}")

    def _listener_toggled(self) -> None:
        if self.running:
            return
        for prefix in ("http", "socks"):
            enabled = bool(getattr(self, f"{prefix}_enabled_var").get())
            widget_state = "normal" if enabled else "disabled"
            getattr(self, f"{prefix}_endpoint_entry").configure(state=widget_state)
            getattr(self, f"{prefix}_copy_button").configure(state=widget_state)

    def _draw_status_dot(self, state: str) -> None:
        """Draw a colored status dot on the canvas."""
        self.status_dot.delete("all")
        colors = {
            "running": "#22c55e",
            "stopped": "#f59e0b",
            "error": "#ef4444",
            "starting": "#6FE1F5",
        }
        color = colors.get(state, "#A4B4CB")
        highlight = _blend_hex(color, "#ffffff", 0.35)
        # Draw a filled circle with a subtle glow effect
        self.status_dot.create_oval(1, 1, 11, 11, fill=color, outline=color)
        # Inner highlight for depth (solid shade; Tk has no alpha colors)
        self.status_dot.create_oval(3, 3, 7, 7, fill=highlight, outline="")

    def _render_listener_statuses(self) -> None:
        cfg = self.config.get()
        for name, prefix in (("http", "http"), ("socks5", "socks")):
            kind = self._listener_status_kind.get(name, "off")
            status_var = getattr(self, f"{prefix}_status_var", None)
            status_label = getattr(self, f"{prefix}_status_label", None)
            if status_var is None or status_label is None:
                continue
            label = self.tr("http" if name == "http" else "socks")
            if kind == "running":
                endpoint = f"{cfg['proxies'][name]['bindAddress']}:{cfg['proxies'][name]['port']}"
                status_var.set(f"{label} · {self.tr('st_running').format(endpoint=endpoint)}")
                status_label.configure(foreground="#43d6a2")
            elif kind == "error":
                status_var.set(f"{label} · {self.tr('st_error')}")
                status_label.configure(foreground="#ff8294")
            else:
                status_var.set(f"{label} · {self.tr('st_off')}")
                status_label.configure(foreground="#9aabc0")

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
        for widget in (self.http_check, self.socks_check, self.auth_check):
            widget.configure(state=state)
        if state == "disabled":
            for widget in (self.http_endpoint_entry, self.socks_endpoint_entry, self.http_copy_button, self.socks_copy_button):
                widget.configure(state="disabled")
        else:
            self._listener_toggled()
        credential_state = state if self.auth_var.get() else "disabled"
        self.username_entry.configure(state=credential_state)
        self.password_entry.configure(state=credential_state)

    def _start(self) -> None:
        if self.running:
            return
        http_on = bool(self.http_enabled_var.get())
        socks_on = bool(self.socks_enabled_var.get())
        try:
            if not (http_on or socks_on):
                raise ConfigError(self.tr("pick_one"))
            auth_enabled = bool(self.auth_var.get())
            username = self.username_var.get().strip()
            password = self.password_var.get()
            if auth_enabled and (not username or (not password and not self.password_saved)):
                raise ConfigError(self.tr("auth_required"))
            patch = build_listener_update(
                http_enabled=http_on,
                socks_enabled=socks_on,
                http_endpoint=self.http_endpoint_var.get(),
                socks_endpoint=self.socks_endpoint_var.get(),
                auth_enabled=auth_enabled,
                username=username,
                password=password,
            )
            trusted_lan = not auth_enabled and any(
                cfg["enabled"] and not ipaddress.IPv4Address(cfg["bindAddress"]).is_loopback
                for cfg in patch["proxies"].values()
                if "bindAddress" in cfg
            )
            if trusted_lan:
                prompt = (
                    "Only devices on this Windows adapter's private subnet may connect without a password. "
                    "Continue only on a trusted network. Windows may separately ask for firewall permission; ProxyHub never grants this itself."
                    if self.language == "en" else
                    "فقط دستگاه‌های زیرشبکهٔ خصوصی همین کارت شبکه می‌توانند بدون رمز وصل شوند. "
                    "فقط در شبکهٔ مورداعتماد ادامه دهید. اگر ویندوز برای فایروال سؤال کند، برنامه خودش مجوز نمی‌دهد."
                )
                if not self.messagebox.askyesno(self.tr("title"), prompt, parent=self.root, default="no"):
                    return
            self.config.update(patch)
            state = self.manager.apply_config(confirm_trusted_lan=True) if trusted_lan else self.manager.apply_config()
            enabled = {"http": http_on, "socks5": socks_on}
            running_endpoints: list[str] = []
            errors: list[str] = []
            for name in ("http", "socks5"):
                if not enabled[name]:
                    self._listener_status_kind[name] = "off"
                    continue
                current = state[name]
                label = "HTTP" if name == "http" else "SOCKS5"
                if current["running"]:
                    self._listener_status_kind[name] = "running"
                    running_endpoints.append(f"{label} {current['endpoint']}")
                else:
                    self._listener_status_kind[name] = "error"
                    errors.append(f"{label}: {current.get('error') or self.tr('listener_error')}")
            self._render_listener_statuses()
            self.running_listeners = {name for name in ("http", "socks5") if self._listener_status_kind[name] == "running"}
            if not self.running_listeners:
                self.running = False
                self.status_var.set(self.tr("status_error"))
                self._draw_status_dot("error")
                self.message_var.set(" · ".join(errors) or self.tr("listener_error"))
                return
            self.running = True
            self.password_var.set("")
            self.password_saved = any(
                bool(item.get("password")) for item in (self.config.get()["proxies"][name] for name in ("http", "socks5"))
            )
            self.password_note_var.set(self.tr("password_saved") if self.password_saved else "")
            self.endpoint_status_var.set(" · ".join(running_endpoints))
            self.status_var.set(self.tr("status_running"))
            self._draw_status_dot("running")
            # Surface partial failures without hiding listeners that did start.
            self.message_var.set(" · ".join(errors))
            self._set_form_state("disabled")
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
        except (ConfigError, OSError, ValueError) as exc:
            self.message_var.set(str(exc))
            self.status_var.set(self.tr("status_error"))
            self._draw_status_dot("error")

    def _stop(self) -> None:
        self._cancel_awake()
        if not self.running:
            return
        for name in tuple(self.running_listeners) or ("http", "socks5"):
            self.manager.stop(name)
        self.running_listeners.clear()
        self.running = False
        for name in ("http", "socks5"):
            self._listener_status_kind[name] = "off"
        self._render_listener_statuses()
        self.endpoint_status_var.set("")
        self.status_var.set(self.tr("status_stopped"))
        self._draw_status_dot("stopped")
        self.message_var.set("")
        self._set_form_state("normal")
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def _copy_endpoint(self, name: str | None = None) -> None:
        if name is None:
            name = next(iter(self.running_listeners), "http") if self.running_listeners else "http"
        prefix = "http" if name == "http" else "socks"
        value = getattr(self, f"{prefix}_endpoint_var").get().strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(value)
        self.message_var.set(self.tr("copied"))

    def _quit(self) -> None:
        if self.running and not self.messagebox.askyesno(self.tr("title"), self.tr("quit_confirm"), parent=self.root):
            return
        self._cancel_awake()
        self.root.withdraw()
        self.root.update_idletasks()
        self.manager.shutdown()
        self.running = False
        self.root.destroy()
