<div align="center">
  <img src="assets/CyrusAsha-Banner.png" alt="CyrusAsha — Code. Intelligence. Order." width="300" />

# CyrusAsha_ProxyHub

**Your laptop. Your route. Your rules.**

A portable, local-first HTTP and SOCKS proxy control center with a bilingual web UI and live logs.

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows)](#download--run--دانلود-و-اجرا)
[![Runtime](https://img.shields.io/badge/end--user%20runtime-bundled-success)](#zero-prerequisites--پیش%E2%80%8Cنیاز-صفر)
[![UI](https://img.shields.io/badge/UI-English%20%7C%20فارسی-7c3aed)](#ui--رابط-کاربری)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

> **English / فارسی:** Each section is presented in English and then Persian. / هر بخش ابتدا به انگلیسی و سپس به فارسی آمده است.

---

## What this project is / این پروژه چیست؟

**English.** CyrusAsha_ProxyHub is a small, self-contained Windows-first desktop utility. It starts local HTTP and SOCKS listeners, follows the operating system's normal network route, and lets the user control settings and inspect request metadata through a browser-based dashboard. The desktop package is designed to be a single portable `.exe`; it does not need Python, Node.js, Docker, or an installer on the user's computer.

<div dir="rtl">

**فارسی.** `CyrusAsha_ProxyHub` یک ابزار سبک و قابل‌حمل، با اولویت ویندوز است. شنونده‌های محلی HTTP و SOCKS را اجرا می‌کند، از مسیر شبکهٔ معمول سیستم‌عامل پیروی می‌کند و امکان تنظیم برنامه و مشاهدهٔ فرادادهٔ درخواست‌ها را از طریق داشبورد مرورگری می‌دهد. بستهٔ دسکتاپ به شکل یک فایل اجرایی قابل‌حمل `.exe` طراحی شده است؛ کاربر برای اجرای آن به Python، Node.js، Docker یا نصب‌کننده نیاز ندارد.

</div>

**Important scope note.** This first implementation is a CyrusAsha-owned, standard-library proxy core; it is **not yet a binary/source merge of Privoxy and 3proxy**. It implements a useful, tested local subset (HTTP forward proxy, HTTPS `CONNECT`, SOCKS4/4a/5 TCP `CONNECT`, local authentication, simple hostname blocking, optional HTTP/SOCKS5 upstreams, and live logs). It does not claim to provide every Privoxy filter or every 3proxy service. The exact boundaries and a corrected master specification are in [the guide](docs/USER-GUIDE.md) and [the master prompt](docs/MASTER-PROMPT.md).

<div dir="rtl">

**محدودهٔ نسخهٔ فعلی.** این پیاده‌سازی نخست، هستهٔ پروکسی اختصاصی CyrusAsha و مبتنی بر کتابخانهٔ استاندارد است؛ **هنوز ادغام باینری/سورس Privoxy و 3proxy نیست**. زیرمجموعه‌ای کاربردی و آزموده‌شده را پیاده می‌کند: پروکسی عبوری HTTP، تونل HTTPS با `CONNECT`، اتصال TCP در SOCKS4/4a/5، احراز هویت محلی، مسدودسازی سادهٔ نام میزبان، بالادست اختیاری HTTP/SOCKS5 و گزارش زنده. این نسخه ادعا نمی‌کند تمام فیلترهای Privoxy یا تمام سرویس‌های 3proxy را دارد. مرزهای دقیق و مشخصات اصلاح‌شده در [راهنما](docs/USER-GUIDE.md) و [پرامپت اصلی](docs/MASTER-PROMPT.md) آمده‌اند.

</div>

---

## Download & run / دانلود و اجرا

### English

1. Download `CyrusAsha_ProxyHub-Windows-x64.exe` from the repository's **Releases** page when a release is published. The release workflow builds the portable executable; the current source branch does not pretend that a binary has already been published.
2. Double-click the `.exe`. It needs no installation and no administrator rights. The dashboard opens in the default browser at `http://127.0.0.1:9090/`.
3. By default the HTTP proxy listens at `127.0.0.1:8118`, and SOCKS listens at `127.0.0.1:1080`. Point only the client app you want to use at one of those addresses; ProxyHub never changes Windows' system-wide proxy settings for you.
4. Close the dashboard with **Settings & about → Quit ProxyHub**. Stopping a listener does not uninstall anything or change the network configuration.

### Optional LAN sharing

Each proxy listener defaults to `127.0.0.1` (this computer only). To share one with a trusted LAN, open **Proxy listeners**, enter a private IPv4 address assigned to this computer, set the port, and save. For example, if the ProxyHub computer owns `172.16.2.136`, an HTTP listener at `172.16.2.136:34567` can be used by another device configured with proxy host `172.16.2.136` and port `34567`. The IP must belong to the computer running ProxyHub; an address such as `192.168.1.1` works only if it is actually assigned to that computer (it is often a router address). Never use `0.0.0.0`.

LAN access is opt-in and is not encrypted between the client and ProxyHub. Enable HTTP or SOCKS5 client authentication, and use the operating-system firewall to allow only intended devices on a trusted private network. ProxyHub does not change firewall rules. Do not expose a listener to a public or untrusted network. The dashboard always stays on `127.0.0.1` and is not shared with LAN clients. See the [LAN instructions and security notes](docs/USER-GUIDE.md#optional-lan-access).

If Windows SmartScreen warns about an unsigned/unfamiliar executable, that is a distribution-trust warning, not a request to install a prerequisite. Verify the release checksum and only run software you trust. A future signed release would reduce this warning; the current repository does not claim code signing.

<div dir="rtl">

### فارسی

۱. فایل `CyrusAsha_ProxyHub-Windows-x64.exe` را از بخش **Releases** مخزن بگیرید؛ زمانی که نسخه‌ای منتشر شده باشد. گردش‌کار انتشار، فایل اجرایی قابل‌حمل را می‌سازد؛ شاخهٔ فعلی وانمود نمی‌کند که باینریِ منتشرشده‌ای از قبل وجود دارد.

۲. روی فایل `.exe` دوبار کلیک کنید. نصب و دسترسی مدیر لازم نیست. داشبورد در مرورگر پیش‌فرض، در نشانی `http://127.0.0.1:9090/` باز می‌شود.

۳. به‌طور پیش‌فرض پروکسی HTTP روی `127.0.0.1:8118` و SOCKS روی `127.0.0.1:1080` فعال‌اند. فقط برنامهٔ موردنظرتان را به یکی از این نشانی‌ها وصل کنید؛ ProxyHub هیچ‌وقت تنظیم سراسری پروکسی ویندوز را خودکار تغییر نمی‌دهد.

۴. از مسیر **Settings & about → Quit ProxyHub** برنامه را ببندید. توقف شنونده چیزی را نصب یا حذف نمی‌کند و تنظیمات شبکه را تغییر نمی‌دهد.

### اشتراک‌گذاری اختیاری در LAN

هر شنوندهٔ پروکسی به‌طور پیش‌فرض روی `127.0.0.1` (فقط همین رایانه) است. برای اشتراک‌گذاری در یک LAN مورد اعتماد، بخش **Proxy listeners** را باز کنید، یک نشانی IPv4 خصوصی را که روی همین رایانه تنظیم شده وارد کنید، درگاه را انتخاب و ذخیره کنید. برای نمونه، اگر رایانهٔ ProxyHub دارای `172.16.2.136` است، شنوندهٔ HTTP در `172.16.2.136:34567` را می‌توان در دستگاه دیگر با میزبان `172.16.2.136` و درگاه `34567` تنظیم کرد. این IP باید متعلق به رایانهٔ ProxyHub باشد؛ نشانی‌ای مثل `192.168.1.1` فقط وقتی کار می‌کند که واقعاً روی همین رایانه تنظیم شده باشد (این نشانی اغلب متعلق به روتر است). از `0.0.0.0` استفاده نکنید.

دسترسی LAN اختیاری است و مسیر میان کلاینت و ProxyHub رمزگذاری‌شده نیست. احراز هویت کلاینت HTTP یا SOCKS5 را فعال کنید و در فایروال سیستم فقط دستگاه‌های موردنظر را در شبکهٔ خصوصی و مورداعتماد مجاز کنید. ProxyHub قواعد فایروال را تغییر نمی‌دهد. شنونده را در شبکهٔ عمومی یا نامطمئن در دسترس نگذارید. داشبورد همیشه روی `127.0.0.1` می‌ماند و با کلاینت‌های LAN به اشتراک گذاشته نمی‌شود. [راهنمای دسترسی LAN و نکات امنیتی](docs/USER-GUIDE.md#optional-lan-access) را ببینید.

اگر SmartScreen ویندوز دربارهٔ فایل ناشناس یا امضانشده هشدار داد، این هشدار اعتماد به ناشر است، نه درخواست نصب پیش‌نیاز. چک‌سام انتشار را بررسی کنید و فقط نرم‌افزاری را اجرا کنید که به آن اعتماد دارید. امضای نسخهٔ آینده می‌تواند هشدار را کمتر کند؛ مخزن فعلی ادعای امضای کد ندارد.

</div>

---

## Quick verification / آزمون سریع

### English

Windows 10/11 includes `curl.exe` on current installations. These commands are optional diagnostics; no command-line tool is needed for the dashboard itself:

```powershell
curl.exe --proxy http://127.0.0.1:8118 https://example.com/
curl.exe --proxy socks5h://127.0.0.1:1080 https://example.com/
```

The first uses HTTP `CONNECT` for HTTPS. `socks5h` asks the SOCKS proxy to handle the destination hostname; direct mode still uses the laptop's operating-system routing and DNS behavior. A failure can be caused by the destination, firewall, VPN policy, DNS, or an upstream proxy; it does not by itself mean that ProxyHub changed or bypassed those policies.

<div dir="rtl">

### فارسی

نسخه‌های امروزی ویندوز ۱۰/۱۱ معمولاً `curl.exe` دارند. این دستورها فقط برای عیب‌یابی اختیاری‌اند؛ برای خود داشبورد به خط فرمان نیاز نیست:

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
| **Per-listener IPv4 bind address**, loopback-only by default, with an explicit option to accept clients on a specific private IPv4 address assigned to this computer. | **نشانی IPv4 مستقل برای هر شنونده** با پیش‌فرض Loopback و امکان انتخاب IP خصوصی مشخص همین رایانه برای پذیرش کلاینت‌های LAN. |
| **Direct route or upstream HTTP/SOCKS5 proxy**, with a configurable domain bypass list. | **مسیر مستقیم یا بالادست HTTP/SOCKS5** همراه با فهرست قابل‌تنظیم دامنه‌های عبور مستقیم. |
| **Local hostname block rules** applied to HTTP, CONNECT, and SOCKS destinations. | **قواعد محلی مسدودسازی میزبان** برای مقصدهای HTTP، CONNECT و SOCKS. |
| **Bilingual dark/light dashboard**, live structured logs, filters, search, JSONL/CSV export, and optional rotating JSONL files. | **داشبورد دوزبانه با تم روشن/تیره**، گزارش ساختاریافتهٔ زنده، فیلتر و جست‌وجو، خروجی JSONL/CSV و فایل‌های چرخشی اختیاری. |
| **No external web fonts, CDN scripts, telemetry, cloud service, or automatic system proxy changes.** | **بدون فونت وب، اسکریپت CDN، تله‌متری، سرویس ابری یا تغییر خودکار تنظیمات پروکسی سیستم.** |

---

## Zero prerequisites / پیش‌نیاز صفر

### English

The intended end-user artifact is a one-file executable. PyInstaller bundles the Python runtime and the static UI into that file. Users do not install Python, Node.js, Rust, Tauri, Privoxy, 3proxy, or a package manager. The UI is plain HTML/CSS/JavaScript served on loopback and opened in the browser already available on the computer; no WebView2 runtime is required by this design. CI smoke-tests the Windows executable with `PATH` restricted to Windows system folders and `PYTHONHOME`/`PYTHONPATH` removed, then verifies the dashboard and both local proxy listeners.

Building from source is a developer operation, not an end-user requirement. It needs Python 3.10+ and, to make the one-file executable, the pinned build/lint tools in `requirements-dev.txt`. The application code itself has no third-party Python runtime dependencies. PyInstaller unpacks its bundled runtime into a temporary per-run folder; this is not an installation and does not change PATH, registry, firewall, or system settings. The GitHub Actions workflow produces platform-specific artifacts when a version tag is published.

<div dir="rtl">

### فارسی

خروجی موردنظر برای کاربر نهایی یک فایل اجرایی است. PyInstaller محیط اجرای Python و رابط ثابت را داخل همان فایل قرار می‌دهد. کاربر Python، Node.js، Rust، Tauri، Privoxy، 3proxy یا مدیر بسته نصب نمی‌کند. رابط با HTML/CSS/JavaScript خالص روی Loopback ارائه می‌شود و در مرورگری باز می‌شود که از قبل روی رایانه موجود است؛ در این طراحی به Runtime وب‌ویو ۲ نیاز نیست. CI فایل اجرایی ویندوز را با `PATH` محدود به پوشه‌های سیستمی ویندوز و بدون `PYTHONHOME`/`PYTHONPATH` اجرا می‌کند و داشبورد و هر دو شنوندهٔ محلی را می‌سنجد.

ساخت از سورس، کار توسعه‌دهنده است نه پیش‌نیاز کاربر. برای آن Python 3.10 یا جدیدتر و برای ساخت فایل یک‌تکه، ابزارهای تثبیت‌شدهٔ ساخت/بررسی موجود در `requirements-dev.txt` لازم‌اند. خود برنامه هیچ وابستگی ثالث Python در زمان اجرا ندارد. PyInstaller محیط همراه برنامه را هنگام هر اجرا در پوشه‌ای موقت باز می‌کند؛ این نصب محسوب نمی‌شود و PATH، رجیستری، فایروال یا تنظیم سیستمی را تغییر نمی‌دهد. گردش‌کار GitHub Actions با انتشار تگ نسخه، خروجی‌های مخصوص هر سیستم‌عامل را تولید می‌کند.

</div>

---

## Networking and VPN behavior / شبکه و رفتار VPN

### English

In **Direct** mode, the proxy opens normal sockets and lets Windows choose the route, interface, DNS resolver, and VPN path. If Windows routes the process through an already-connected VPN, these connections use that route. ProxyHub does not enumerate or force a network adapter, create a VPN tunnel, defeat a VPN's split-tunnel rules, defeat censorship, or promise that an ISP cannot observe traffic.

An optional HTTP or SOCKS5 upstream can be configured in the UI. That upstream is a separate proxy service the user already has access to; ProxyHub does not provide or discover one. The bypass list selects direct routing for matching hostnames. Each proxy listener defaults to IPv4 loopback (`127.0.0.1`) and can optionally bind to a specific private IPv4 address assigned to this computer. A selected LAN address allows other devices on that reachable network to connect; it does not change the dashboard, which always remains on loopback, or force an outbound network adapter. LAN use requires deliberate firewall and authentication choices; client-to-proxy traffic is not encrypted. Do not expose a listener to a public or untrusted network.

<div dir="rtl">

### فارسی

در حالت **Direct**، پروکسی سوکت معمولی باز می‌کند و انتخاب مسیر، رابط، حل‌کنندهٔ DNS و مسیر VPN را به ویندوز می‌سپارد. اگر ویندوز ترافیک این فرایند را از VPN متصل عبور دهد، همین اتصال‌ها نیز از آن مسیر می‌روند. ProxyHub کارت شبکه را اجبار یا انتخاب نمی‌کند، تونل VPN نمی‌سازد، قواعد Split-tunnel VPN را دور نمی‌زند، سانسور را خنثی نمی‌کند و تضمین نمی‌دهد که ISP نتواند ترافیک را ببیند.

می‌توان در رابط کاربری یک بالادست HTTP یا SOCKS5 تعریف کرد. این بالادست سرویس پروکسی جداگانه‌ای است که کاربر از قبل به آن دسترسی دارد؛ ProxyHub آن را فراهم یا کشف نمی‌کند. فهرست عبور مستقیم، برای میزبان‌های منطبق مسیر مستقیم را انتخاب می‌کند. هر شنوندهٔ پروکسی به‌طور پیش‌فرض به IPv4 Loopback (`127.0.0.1`) متصل است و می‌توان آن را به نشانی IPv4 خصوصی و مشخصی که روی همین رایانه تنظیم شده تغییر داد. انتخاب IP شبکه، اتصال دستگاه‌های دیگر در همان شبکهٔ قابل‌دسترسی را ممکن می‌کند؛ داشبورد همچنان فقط روی Loopback می‌ماند و این قابلیت رابط خروجی شبکه را اجبار نمی‌کند. استفادهٔ LAN به تصمیم آگاهانه دربارهٔ فایروال و احراز هویت نیاز دارد؛ ترافیک کلاینت تا پروکسی رمزگذاری نمی‌شود. شنونده را در اینترنت عمومی یا شبکهٔ نامطمئن در دسترس نگذارید.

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

The dashboard is served only at loopback (`127.0.0.1`, default port `9090`) and protected by a fresh per-run session token, local-origin checks, and no permissive CORS. It offers English and Persian (RTL), listener controls, upstream settings, domain block rules, and a live log table. The UI has no CDN or remote JavaScript dependency.

Log entries include timestamp, level, listener/protocol, client IP, method, host/port, status, duration, and byte counts. URL paths, query strings, HTTP bodies, and passwords are deliberately omitted. The default event buffer keeps up to 10,000 records; the UI allows 1,000–100,000. Optional JSONL files rotate at about 5 MiB with three backups under the user's profile.

<div dir="rtl">

### فارسی

داشبورد فقط روی Loopback (`127.0.0.1`، درگاه پیش‌فرض `9090`) ارائه می‌شود و با توکن نشست تازه برای هر اجرا، بررسی مبدأ محلی و نبود CORS باز محافظت می‌شود. رابط فارسی و انگلیسی (RTL)، کنترل شنونده‌ها، تنظیم بالادست، قواعد مسدودسازی دامنه و جدول گزارش زنده دارد. رابط به CDN یا JavaScript راه دور وابسته نیست.

هر رویداد گزارش زمان، سطح، شنونده/پروتکل، IP کلاینت، روش، میزبان/درگاه، وضعیت، مدت و شمار بایت را دارد. مسیر URL، Query، بدنهٔ HTTP و گذرواژه‌ها عمداً ثبت نمی‌شوند. بافر پیش‌فرض حداکثر ۱۰٬۰۰۰ رویداد نگه می‌دارد؛ رابط این مقدار را از ۱٬۰۰۰ تا ۱۰۰٬۰۰۰ تنظیم می‌کند. فایل‌های JSONL اختیاری در پروفایل کاربر با حجم حدود ۵ مگابایت چرخش می‌کنند و سه نسخهٔ پشتیبان دارند.

</div>

---

## Configuration and data / پیکربندی و داده‌ها

### English

On Windows the configuration lives at `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json`; logs (if enabled) live in the adjacent `logs` folder. The app does not write to the repository or install directory. Windows upstream, HTTP-client, and SOCKS5-client passwords are encrypted with the current user's DPAPI before being persisted. On non-Windows development builds, credentials remain in memory for that run and are not written in plaintext.

The dashboard never writes Windows proxy registry settings, starts a Windows service, alters firewall rules, adds certificates, edits hosts/DNS, or changes VPN/network adapter settings. The user chooses which browser/application uses the local proxy endpoint.

<div dir="rtl">

### فارسی

در ویندوز، تنظیمات در `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json` ذخیره می‌شوند؛ گزارش‌های اختیاری در پوشهٔ `logs` کنار آن هستند. برنامه در مخزن یا پوشهٔ نصب چیزی نمی‌نویسد. گذرواژهٔ بالادست و گذرواژه‌های کلاینت HTTP/SOCKS5 در ویندوز پیش از ذخیره با DPAPI کاربر فعلی رمزگذاری می‌شوند. در نسخه‌های توسعه‌ای غیر ویندوز، اطلاعات ورود فقط تا پایان همان اجرا در حافظه می‌مانند و متن آشکار نوشته نمی‌شوند.

داشبورد تنظیمات Registry پروکسی ویندوز را نمی‌نویسد، سرویس Windows ایجاد نمی‌کند، قواعد فایروال را دست‌کاری نمی‌کند، گواهی اضافه نمی‌کند، فایل hosts/DNS را تغییر نمی‌دهد و به VPN یا کارت شبکه دست نمی‌زند. خود کاربر انتخاب می‌کند کدام مرورگر یا برنامه از نقطهٔ اتصال محلی استفاده کند.

</div>

---

## Developer setup and tests / راه‌اندازی توسعه و آزمون‌ها

### English

```bash
python -m cyrusasha_proxyhub --no-browser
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
python -m cyrusasha_proxyhub --no-browser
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
