<div align="center">
  <img src="assets/CyrusAsha-Banner.png" alt="CyrusAsha — Code. Intelligence. Order." width="300" />

# CyrusAsha_ProxyHub

**Your laptop. Your route. Your rules.**

A small portable desktop proxy app: choose HTTP or SOCKS5, enter one `IP:port`, and press Start.

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows)](#download--run--دانلود-و-اجرا)
[![Runtime](https://img.shields.io/badge/end--user%20runtime-bundled-success)](#zero-prerequisites--پیش%E2%80%8Cنیاز-صفر)
[![UI](https://img.shields.io/badge/UI-English%20%7C%20فارسی-7c3aed)](#ui--رابط-کاربری)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

> **English / فارسی:** Each section is presented in English and then Persian. / هر بخش ابتدا به انگلیسی و سپس به فارسی آمده است.

---

## What this project is / این پروژه چیست؟

**English.** CyrusAsha_ProxyHub is a small Windows-first desktop proxy. One simple window lets you choose HTTP or SOCKS5, enter one `IPv4:port`, optionally require a username and password, and start or stop the listener. The window is a normal taskbar app; closing a browser is unrelated, and minimizing the app leaves the proxy running. The portable `.exe` includes its runtime and app icon; no Python, Node.js, Docker, or installer is needed.

<div dir="rtl">

**فارسی.** `CyrusAsha_ProxyHub` یک پروکسی دسکتاپ ساده با اولویت ویندوز است. در یک پنجره، HTTP یا SOCKS5 را انتخاب می‌کنید، یک `IPv4:port` وارد می‌کنید، در صورت نیاز نام کاربری و گذرواژه می‌گذارید و شنونده را روشن یا خاموش می‌کنید. پنجره مثل برنامهٔ عادی در Taskbar دیده می‌شود؛ بستن مرورگر اثری ندارد و کوچک‌کردن پنجره پروکسی را روشن نگه می‌دارد. فایل قابل‌حمل `.exe` محیط اجرا و آیکن برنامه را همراه دارد و به Python، Node.js، Docker یا نصب‌کننده نیاز نیست.

</div>

**Scope.** The proxy core provides HTTP forwarding, HTTPS `CONNECT`, and SOCKS TCP connections. The everyday desktop window intentionally exposes only the essentials: one protocol, one `IPv4:port`, optional client credentials, and Start/Stop. It is not a complete Privoxy or 3proxy replacement.

<div dir="rtl">

**محدوده.** هستهٔ پروکسی، عبور HTTP، تونل HTTPS با `CONNECT` و اتصال TCP در SOCKS را فراهم می‌کند. پنجرهٔ معمولی عمداً فقط موارد ضروری را نشان می‌دهد: یک پروتکل، یک `IPv4:port`، اطلاعات ورود اختیاری و شروع/توقف. این برنامه جایگزین کامل Privoxy یا 3proxy نیست.

</div>

---

## Download & run / دانلود و اجرا

### English

1. Download `CyrusAsha_ProxyHub-Windows-x64.exe` from **Releases** when a release is published.
2. Double-click the `.exe`. The small desktop window opens directly and appears in the taskbar; no browser or administrator rights are needed.
3. Select **HTTP** or **SOCKS5**, enter one address such as `127.0.0.1:8118`, and click **Start proxy**. To use it, enter that same type, IP, and port in the app that should use the proxy. ProxyHub never changes Windows' system-wide proxy settings automatically.
4. Minimize the window to keep the proxy running. Click **Stop proxy** or exit the app to stop it.

The native desktop window does not need an application/dashboard port. On Python builds that must use the browser fallback, ProxyHub prefers the configured local UI port (9090 by default) and asks the operating system for a free loopback port if that port is occupied. The proxy endpoint is separate and remains user-configurable; if its port is busy, ProxyHub reports an error rather than silently changing the address clients need to use.

### Optional LAN sharing

The default address is `127.0.0.1:8118` for HTTP (or `127.0.0.1:1080` for SOCKS5), which allows connections from this computer only. To share it on a trusted LAN, enter the ProxyHub computer's private IPv4 address and chosen port, for example `172.16.2.136:34567`. That IP must already belong to this computer; do not use a router address or `0.0.0.0`.

LAN traffic is not encrypted. Turn on the optional username/password and use your operating-system firewall to allow only intended devices on a trusted private network. ProxyHub does not change firewall rules. Never expose a listener to a public or untrusted network. See the [LAN security notes](docs/USER-GUIDE.md#optional-lan-access).

If Windows SmartScreen warns about an unsigned/unfamiliar executable, that is a distribution-trust warning, not a request to install a prerequisite. Verify the release checksum and only run software you trust. A future signed release would reduce this warning; the current repository does not claim code signing.

<div dir="rtl">

### فارسی

۱. فایل `CyrusAsha_ProxyHub-Windows-x64.exe` را از بخش **Releases** مخزن بگیرید؛ زمانی که نسخه‌ای منتشر شده باشد. گردش‌کار انتشار، فایل اجرایی قابل‌حمل را می‌سازد؛ شاخهٔ فعلی وانمود نمی‌کند که باینریِ منتشرشده‌ای از قبل وجود دارد.

۲. روی فایل `.exe` دوبار کلیک کنید. پنجرهٔ سادهٔ برنامه مستقیم باز می‌شود و در Taskbar دیده می‌شود؛ مرورگر و دسترسی مدیر لازم نیست.

۳. **HTTP** یا **SOCKS5** را انتخاب کنید، یک نشانی مانند `127.0.0.1:8118` وارد و **Start proxy** را بزنید. برای استفاده، همان نوع پروکسی، IP و درگاه را در برنامهٔ موردنظرتان وارد کنید. ProxyHub تنظیم سراسری پروکسی ویندوز را خودکار تغییر نمی‌دهد.

۴. برای ادامهٔ کار، پنجره را کوچک کنید؛ پروکسی فعال می‌ماند. با **Stop proxy** یا خروج از برنامه، شنونده متوقف می‌شود.

پنجرهٔ دسکتاپ بومی به درگاه اجرای جداگانه نیاز ندارد. اگر نسخهٔ Python بدون Tk ناچار به استفاده از رابط مرورگری شود، ProxyHub ابتدا درگاه محلی تنظیم‌شده (پیش‌فرض ۹۰۹۰) را امتحان می‌کند و اگر اشغال باشد، سیستم‌عامل یک درگاه آزاد Loopback انتخاب می‌کند. درگاه خود پروکسی جدا و قابل‌تنظیم است؛ اگر اشغال باشد، برنامه خطا می‌دهد و بی‌صدا آن را عوض نمی‌کند، چون کلاینت باید به همان نشانی وصل شود.

### اشتراک‌گذاری اختیاری در LAN

نشانی پیش‌فرض برای HTTP برابر `127.0.0.1:8118` و برای SOCKS5 برابر `127.0.0.1:1080` است؛ این نشانی‌ها فقط از همین رایانه در دسترس‌اند. برای اتصال LAN، IP خصوصی همین رایانه و درگاه دلخواه را وارد کنید؛ برای نمونه `172.16.2.136:34567`. این IP باید از قبل روی رایانه تنظیم شده باشد؛ IP روتر یا `0.0.0.0` را وارد نکنید.

ترافیک LAN رمزگذاری نمی‌شود. نام کاربری/گذرواژهٔ اختیاری را روشن کنید و با فایروال سیستم فقط به دستگاه‌های موردنظر در شبکهٔ مورداعتماد اجازه دهید. ProxyHub قواعد فایروال را تغییر نمی‌دهد. شنونده را در شبکهٔ عمومی یا نامطمئن در دسترس نگذارید. [نکات امنیتی LAN](docs/USER-GUIDE.md#optional-lan-access) را ببینید.

اگر SmartScreen ویندوز دربارهٔ فایل ناشناس یا امضانشده هشدار داد، این هشدار اعتماد به ناشر است، نه درخواست نصب پیش‌نیاز. چک‌سام انتشار را بررسی کنید و فقط نرم‌افزاری را اجرا کنید که به آن اعتماد دارید. امضای نسخهٔ آینده می‌تواند هشدار را کمتر کند؛ مخزن فعلی ادعای امضای کد ندارد.

</div>

---

## Quick verification / آزمون سریع

### English

Windows 10/11 includes `curl.exe` on current installations. These commands are optional diagnostics; no command-line tool or browser is needed for the desktop app. Run one at a time: select the matching proxy type in the app and start it before each command. Stop it before switching to the other type.

```powershell
curl.exe --proxy http://127.0.0.1:8118 https://example.com/
curl.exe --proxy socks5h://127.0.0.1:1080 https://example.com/
```

The first uses HTTP `CONNECT` for HTTPS. `socks5h` asks the SOCKS proxy to handle the destination hostname; direct mode still uses the laptop's operating-system routing and DNS behavior. A failure can be caused by the destination, firewall, VPN policy, DNS, or an upstream proxy; it does not by itself mean that ProxyHub changed or bypassed those policies.

<div dir="rtl">

### فارسی

نسخه‌های امروزی ویندوز ۱۰/۱۱ معمولاً `curl.exe` دارند. این دستورها فقط برای عیب‌یابی اختیاری‌اند؛ برای برنامهٔ دسکتاپ نه خط فرمان لازم است و نه مرورگر. هر بار یکی از دستورها را اجرا کنید: نوع متناظر را در برنامه انتخاب و روشن کنید و پیش از تغییر نوع، شنوندهٔ قبلی را متوقف کنید.

```powershell
curl.exe --proxy http://127.0.0.1:8118 https://example.com/
curl.exe --proxy socks5h://127.0.0.1:1080 https://example.com/
```

دستور اول برای HTTPS از تونل `CONNECT` استفاده می‌کند. گزینهٔ `socks5h` نام میزبان مقصد را به پروکسی SOCKS می‌سپارد؛ در حالت مستقیم، مسیریابی و رفتار DNS سیستم‌عامل لپ‌تاپ همچنان اعمال می‌شود. خطا می‌تواند ناشی از مقصد، فایروال، سیاست VPN، DNS یا پروکسی بالادست باشد؛ به‌تنهایی به این معنی نیست که ProxyHub آن سیاست‌ها را تغییر داده یا دور زده است.

</div>

---

## Capabilities / امکانات

| English | فارسی |
|---|---|
| **HTTP forward proxy** with HTTP request forwarding and HTTPS `CONNECT` tunneling. | **پروکسی عبوری HTTP** برای درخواست‌های HTTP و تونل HTTPS با `CONNECT`. |
| **SOCKS4, SOCKS4a, and SOCKS5 TCP CONNECT.** SOCKS5 username/password authentication is supported. | **اتصال TCP در SOCKS4، SOCKS4a و SOCKS5.** احراز هویت نام‌کاربری/گذرواژه در SOCKS5 پشتیبانی می‌شود. |
| **Optional local HTTP Basic authentication** and SOCKS5 username/password authentication. | **احراز هویت اختیاری HTTP Basic محلی** و احراز هویت نام‌کاربری/گذرواژه در SOCKS5. |
| **One active listener at a time**: select HTTP or SOCKS5 and set one bind address and port. The safe default is `127.0.0.1`; private LAN IPv4 is opt-in. | **در هر لحظه یک شنونده**: HTTP یا SOCKS5 را انتخاب و یک IP و درگاه تعیین کنید. پیش‌فرض امن `127.0.0.1` است؛ IPv4 خصوصی LAN اختیاری است. |
| **A deliberately simple bilingual desktop window** with one endpoint field, optional client credentials, Start/Stop controls, and the CyrusAsha artwork as the window/taskbar icon. | **پنجرهٔ دسکتاپ دوزبانه و ساده** با یک فیلد IP:port، اطلاعات ورود اختیاری، کنترل شروع/توقف و آیکن CyrusAsha در پنجره و Taskbar. |
| **No external web fonts, CDN scripts, telemetry, cloud service, or automatic system proxy changes.** | **بدون فونت وب، اسکریپت CDN، تله‌متری، سرویس ابری یا تغییر خودکار تنظیمات پروکسی سیستم.** |

---

## Zero prerequisites / پیش‌نیاز صفر

### English

The intended Windows artifact is a one-file executable. PyInstaller bundles the Python and Tk desktop runtimes, the complete CyrusAsha artwork, and the matching application icon. Users do not install Python, Node.js, Rust, Tauri, Privoxy, 3proxy, or a package manager. The app opens a native taskbar window; it does not launch a browser. CI launches that window and runs a separate loopback-proxy smoke test with `PATH` restricted to Windows system folders and `PYTHONHOME`/`PYTHONPATH` removed.

Building from source is a developer operation, not an end-user requirement. It needs Python 3.10+ and, to make the one-file executable, the pinned build/lint tools in `requirements-dev.txt`. The application code itself has no third-party Python runtime dependencies. PyInstaller unpacks its bundled runtime into a temporary per-run folder; this is not an installation and does not change PATH, registry, firewall, or system settings. The GitHub Actions workflow produces platform-specific artifacts when a version tag is published.

<div dir="rtl">

### فارسی

خروجی موردنظر برای ویندوز یک فایل اجرایی است. PyInstaller محیط Python و Tk، اثر کامل CyrusAsha و آیکن هماهنگ برنامه را داخل بسته قرار می‌دهد. کاربر Python، Node.js، Rust، Tauri، Privoxy، 3proxy یا مدیر بسته نصب نمی‌کند. برنامه پنجرهٔ بومی دسکتاپ دارد و مرورگر باز نمی‌کند. CI پنجره را اجرا می‌کند و جداگانه، آزمون پروکسی Loopback را با `PATH` محدود به پوشه‌های سیستمی ویندوز و بدون `PYTHONHOME`/`PYTHONPATH` انجام می‌دهد.

ساخت از سورس، کار توسعه‌دهنده است نه پیش‌نیاز کاربر. برای آن Python 3.10 یا جدیدتر و برای ساخت فایل یک‌تکه، ابزارهای تثبیت‌شدهٔ ساخت/بررسی موجود در `requirements-dev.txt` لازم‌اند. خود برنامه هیچ وابستگی ثالث Python در زمان اجرا ندارد. PyInstaller محیط همراه برنامه را هنگام هر اجرا در پوشه‌ای موقت باز می‌کند؛ این نصب محسوب نمی‌شود و PATH، رجیستری، فایروال یا تنظیم سیستمی را تغییر نمی‌دهد. گردش‌کار GitHub Actions با انتشار تگ نسخه، خروجی‌های مخصوص هر سیستم‌عامل را تولید می‌کند.

</div>

---

## Networking and VPN behavior / شبکه و رفتار VPN

### English

The `IP:port` field controls where client devices connect to ProxyHub. It does **not** select or change the public IP used for outbound Internet traffic. Outbound connections follow the computer's normal operating-system route (including any VPN already selected by the OS). ProxyHub never changes system proxy settings, firewall rules, VPN settings, or network adapters. A LAN bind must be a private IPv4 address already assigned to this computer; it is not encrypted, so use authentication and firewall restrictions on trusted networks only.

<div dir="rtl">

### فارسی

فیلد `IP:port` مشخص می‌کند دستگاه‌های کلاینت از کجا به ProxyHub وصل شوند؛ این فیلد **IP خروجی اینترنت را انتخاب یا عوض نمی‌کند**. اتصال‌های خروجی از مسیر معمول سیستم‌عامل رایانه (از جمله VPNای که خود سیستم‌عامل انتخاب کرده) پیروی می‌کنند. ProxyHub تنظیم پروکسی سیستم، فایروال، VPN یا کارت شبکه را تغییر نمی‌دهد. برای اتصال LAN باید IPv4 خصوصیِ از قبل تنظیم‌شده روی همین رایانه را وارد کنید. این مسیر رمزگذاری‌شده نیست؛ بنابراین فقط در شبکهٔ مورداعتماد و همراه احراز هویت و محدودیت فایروال از آن استفاده کنید.

</div>

---

## HTTPS, filtering, and upstream projects / HTTPS، فیلترسازی و پروژه‌های بالادست

### English

HTTPS support here means **tunneling**: the client sends `CONNECT`, and encrypted TLS bytes pass through to the destination. ProxyHub does not decrypt TLS, install a certificate, perform HTTPS inspection, rewrite pages, or intercept credentials. This is intentional and safer by default.

The current domain list blocks hostnames only. It is not a Privoxy action/filter engine, ad-blocking ruleset, regex content filter, or DNS-over-HTTPS resolver. The SOCKS listener supports TCP `CONNECT`; it does not implement SOCKS UDP `ASSOCIATE`, SOCKS `BIND`, FTP proxying, or 3proxy port-mapping services. These are explicitly **not** included in 0.1.0.

The supplied starting prompt mixed up project branding and made some over-broad claims: the chosen project is **CyrusAsha_ProxyHub**, not “CyrusAsha Nexus”; Privoxy does not decrypt HTTPS by default; a Tauri app may rely on the installed WebView2 runtime; and OS routing, not a custom adapter detector, is the correct default for VPN-aware outbound sockets. See [the corrected master prompt](docs/MASTER-PROMPT.md) for a realistic staged target rather than treating unsupported features as already delivered.

<div dir="rtl">

### فارسی

پشتیبانی HTTPS در این نسخه یعنی **تونل‌کردن**: کلاینت درخواست `CONNECT` می‌فرستد و بایت‌های رمزگذاری‌شدهٔ TLS تا مقصد عبور می‌کنند. ProxyHub TLS را رمزگشایی نمی‌کند، گواهی نصب نمی‌کند، بازرسی HTTPS انجام نمی‌دهد، صفحه را بازنویسی نمی‌کند و اطلاعات ورود را رهگیری نمی‌کند. این رفتار پیش‌فرضی آگاهانه و امن‌تر است.

فهرست فعلی فقط نام میزبان را مسدود می‌کند. این فهرست موتور قواعد/فیلتر Privoxy، مجموعهٔ مسدودسازی تبلیغ، فیلتر محتوای Regex یا حل‌کنندهٔ DNS-over-HTTPS نیست. شنوندهٔ SOCKS اتصال TCP از نوع `CONNECT` دارد؛ `UDP ASSOCIATE`، `BIND`، پروکسی FTP یا سرویس‌های نگاشت پورت 3proxy پیاده‌سازی نشده‌اند. این موارد صریحاً در نسخهٔ 0.1.0 **وجود ندارند**.

پرامپت اولیه چند ادعای بیش‌ازحد و ناسازگار داشت: نام انتخاب‌شده **CyrusAsha_ProxyHub** است نه «CyrusAsha Nexus»؛ Privoxy به‌صورت پیش‌فرض HTTPS را رمزگشایی نمی‌کند؛ برنامهٔ Tauri ممکن است به Runtime نصب‌شدهٔ WebView2 وابسته باشد؛ و برای اتصال خروجی سازگار با VPN، مسیر سیستم‌عامل انتخاب پیش‌فرض درست است نه شناسایی و اجبار یک کارت شبکهٔ اختصاصی. برای هدفی مرحله‌ای و واقع‌بینانه، [پرامپت اصلیِ اصلاح‌شده](docs/MASTER-PROMPT.md) را ببینید؛ قابلیت‌های پشتیبانی‌نشده را تحویل‌شده فرض نمی‌کند.

</div>

---

## UI and logs / رابط کاربری و گزارش‌ها

### English

The Windows app uses a single native window with a language toggle, one `IPv4:port` field, optional username/password, and Start/Stop buttons. It is not a multi-page dashboard and does not open an HTML page or browser. The window can be minimized while the proxy keeps running; exiting the app stops its listeners.

The networking core still records bounded local events for diagnostics. It omits URL paths, query strings, HTTP bodies, and passwords; optional JSONL files are stored under the user's profile. These diagnostic features do not add extra screens to the simple desktop window.

<div dir="rtl">

### فارسی

نسخهٔ ویندوز پنجرهٔ بومی و ساده‌ای دارد: تغییر زبان، یک فیلد `IPv4:port`، نام کاربری/گذرواژهٔ اختیاری و دکمه‌های شروع/توقف. این برنامه داشبورد چندصفحه‌ای نیست و HTML یا مرورگر باز نمی‌کند. می‌توان پنجره را کوچک کرد و پروکسی را روشن نگه داشت؛ خروج از برنامه شنونده‌ها را متوقف می‌کند.

هستهٔ شبکه برای عیب‌یابی، رویدادهای محلی و محدود نگه می‌دارد. مسیر URL، رشتهٔ Query، بدنهٔ HTTP و گذرواژه‌ها ثبت نمی‌شوند؛ فایل JSONL اختیاری زیر پروفایل کاربر ذخیره می‌شود. این امکانات تشخیصی صفحه یا منوی دیگری به پنجرهٔ ساده اضافه نمی‌کنند.

</div>

---

## Configuration and data / پیکربندی و داده‌ها

### English

On Windows the configuration lives at `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json`; diagnostic logs (if enabled) live in the adjacent `logs` folder. The app does not write to the repository or install directory. When optional proxy authentication is enabled, Windows protects the saved password with the current user's DPAPI. On non-Windows development builds, credentials remain in memory for that run and are not written in plaintext.

The app never writes Windows proxy registry settings, starts a Windows service, alters firewall rules, adds certificates, edits hosts/DNS, or changes VPN/network adapter settings. The user chooses which application uses the local proxy endpoint.

<div dir="rtl">

### فارسی

در ویندوز، تنظیمات در `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json` ذخیره می‌شوند؛ گزارش‌های تشخیصی اختیاری در پوشهٔ `logs` کنار آن هستند. برنامه در مخزن یا پوشهٔ نصب چیزی نمی‌نویسد. اگر احراز هویت پروکسی را روشن کنید، ویندوز گذرواژهٔ ذخیره‌شده را با DPAPI کاربر فعلی محافظت می‌کند. در نسخه‌های توسعه‌ای غیر ویندوز، اطلاعات ورود فقط تا پایان همان اجرا در حافظه می‌مانند و متن آشکار نوشته نمی‌شوند.

برنامه تنظیمات Registry پروکسی ویندوز را نمی‌نویسد، سرویس Windows ایجاد نمی‌کند، قواعد فایروال را دست‌کاری نمی‌کند، گواهی اضافه نمی‌کند، فایل hosts/DNS را تغییر نمی‌دهد و به VPN یا کارت شبکه دست نمی‌زند. خود کاربر انتخاب می‌کند کدام برنامه از نقطهٔ اتصال محلی استفاده کند.

</div>

---

## Developer setup and tests / راه‌اندازی توسعه و آزمون‌ها

### English

```bash
python -m cyrusasha_proxyhub
python -m unittest discover -v
ruff check cyrusasha_proxyhub tests scripts launcher.py
node --check cyrusasha_proxyhub/web/app.js
```

To build the portable executable on the same OS that will run it, install the build-only package and run:

```bash
python -m pip install -r requirements-dev.txt
python scripts/build.py
```

The artifact is written to `dist/`. Windows builds produce a one-file, windowed `.exe`; source execution uses Python, but the end-user `.exe` does not. Release builds are produced by `.github/workflows/release.yml` when a `v*` tag is pushed. See [Development](docs/DEVELOPMENT.md) and [Architecture](docs/ARCHITECTURE.md).

<div dir="rtl">

### فارسی

```bash
python -m cyrusasha_proxyhub
python -m unittest discover -v
ruff check cyrusasha_proxyhub tests scripts launcher.py
node --check cyrusasha_proxyhub/web/app.js
```

برای ساخت فایل اجرایی قابل‌حمل، آن را روی همان سیستم‌عاملی بسازید که قرار است اجرا شود؛ بستهٔ زمان ساخت را نصب و دستور زیر را اجرا کنید:

```bash
python -m pip install -r requirements-dev.txt
python scripts/build.py
```

خروجی در `dist/` نوشته می‌شود. ساخت ویندوز یک `.exe` پنجره‌ای و تک‌فایلی تولید می‌کند؛ اجرای سورس به Python نیاز دارد ولی `.exe` نهایی کاربر نه. انتشار رسمی با Push تگ `v*` توسط `.github/workflows/release.yml` ساخته می‌شود. [راهنمای توسعه](docs/DEVELOPMENT.md) و [معماری](docs/ARCHITECTURE.md) را ببینید.

</div>

---

## Project links / پیوندهای پروژه

- **User guide / راهنمای کاربر:** [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- **Corrected master prompt / پرامپت اصلی اصلاح‌شده:** [docs/MASTER-PROMPT.md](docs/MASTER-PROMPT.md)
- **Architecture / معماری:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Development / توسعه:** [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- **Security notes / نکات امنیتی:** [SECURITY.md](SECURITY.md) · [THREAT-MODEL.md](THREAT-MODEL.md)
- **Shared CyrusAsha artwork / نشان CyrusAsha:** [assets/README.md](assets/README.md)

**License.** Project source is MIT-licensed. The shared CyrusAsha brand artwork and its attribution notice are documented separately in `assets/`.

<div dir="rtl">

**مجوز.** سورس پروژه با مجوز MIT منتشر می‌شود. نشان مشترک CyrusAsha و متن انتساب آن جداگانه در `assets/` مستند شده‌اند.

</div>
