# Architecture / معماری

## 1. Design decision / تصمیم معماری

**English.** The hard product constraint is a Windows double-click launch with no installed language runtime, no installer, and no system-wide modifications. The implementation therefore uses Python's standard library at source level and a PyInstaller one-file executable at release time; PyInstaller carries the interpreter and static assets inside the user-facing executable. The dashboard is plain HTML/CSS/JavaScript, served locally and opened in the existing browser. No Tauri/WebView2 runtime or Node.js build chain is required by the end-user package.

<div dir="rtl">

**فارسی.** محدودیت اصلی محصول، اجرای ویندوز با دوبار کلیک، بدون Runtime زبانی نصب‌شده، نصب‌کننده یا تغییر سراسری سیستم است. بنابراین سورس با کتابخانهٔ استاندارد Python نوشته شده و در زمان انتشار به فایل یک‌تکهٔ PyInstaller بسته‌بندی می‌شود؛ مفسر و فایل‌های رابط داخل فایل اجرایی کاربر قرار می‌گیرند. داشبورد HTML/CSS/JavaScript خالص است، محلی ارائه و در مرورگر موجود باز می‌شود. بستهٔ نهایی به Runtime تائوری/WebView2 یا زنجیرهٔ ساخت Node.js نیاز ندارد.

</div>

**English.** This is a deliberate alternative to the original Tauri-plus-child-binaries proposal. A Tauri shell can be compact, but on Windows its system webview prerequisite and separate Privoxy/3proxy executables complicate the stated zero-prerequisite promise. The current alpha instead owns the small proxy core and makes its implemented boundaries explicit; it does not silently claim to bundle the upstream engines.

<div dir="rtl">

**فارسی.** این انتخاب جایگزین آگاهانهٔ طرح اولیهٔ Tauri به‌همراه باینری‌های فرزند است. پوستهٔ Tauri می‌تواند کم‌حجم باشد، اما پیش‌نیاز وب‌ویوی ویندوز و فایل‌های اجرایی جداگانهٔ Privoxy/3proxy وعدهٔ «بدون پیش‌نیاز» را دشوار می‌کنند. نسخهٔ فعلی هستهٔ کوچک پروکسی را خودش پیاده می‌کند و مرز قابلیت‌ها را شفاف می‌گوید؛ ادغام موتورهای بالادست را بی‌صدا ادعا نمی‌کند.

</div>

## 2. Runtime diagram / نمودار زمان اجرا

```mermaid
flowchart LR
  Client[Local or trusted LAN client]
  subgraph Hub["CyrusAsha ProxyHub process"]
    HTTP["HTTP forward + CONNECT\nconfigured IPv4:port (127.0.0.1:8118 default)"]
    SOCKS["SOCKS4/4a/5 TCP CONNECT\nconfigured IPv4:port (127.0.0.1:1080 default)"]
    Route["Domain block + bypass\nDirect / HTTP upstream / SOCKS5 upstream"]
    Logs["Bounded event buffer\noptional rotating JSONL"]
    UI["Local dashboard + API + SSE\n127.0.0.1:9090"]
    Config["ConfigStore\natomic JSON + DPAPI on Windows"]
  end
  OS["Windows socket API\nactive route / optional VPN"]
  Upstream["User-configured upstream\nHTTP or SOCKS5"]
  Internet["Destination service"]
  Client --> HTTP
  Client --> SOCKS
  HTTP --> Route
  SOCKS --> Route
  Route --> Logs
  Route --> OS
  Route --> Upstream
  OS --> Internet
  Upstream --> Internet
  UI <--> Config
  UI <-->|"JSON API / SSE"| Logs
```

## 3. Request path / مسیر درخواست

**English.** The HTTP listener accepts an HTTP proxy request, validates its authority and headers, enforces optional local Basic authentication and hostname rules, then connects directly or through the selected upstream. For `CONNECT`, it returns `200 Connection Established` and relays bytes without TLS termination. For ordinary HTTP, it forwards origin-form to a direct/SOCKS route or absolute-form to an HTTP upstream.

<div dir="rtl">

**فارسی.** شنوندهٔ HTTP درخواست پروکسی را می‌پذیرد، مقصد و سربرگ‌ها را اعتبارسنجی می‌کند، احراز هویت Basic محلی و قواعد میزبان را اعمال می‌کند و سپس مستقیم یا از بالادست انتخاب‌شده وصل می‌شود. برای `CONNECT` پاسخ `200 Connection Established` می‌دهد و بایت‌ها را بدون پایان‌دادن TLS عبور می‌دهد. برای HTTP معمولی، به مسیر مستقیم/SOCKS قالب origin-form یا به بالادست HTTP قالب absolute-form می‌فرستد.

</div>

**English.** The SOCKS listener negotiates SOCKS5 methods (including optional RFC 1929 username/password) or accepts SOCKS4/4a CONNECT. It resolves direct destination hostnames through the system resolver; with a SOCKS5 upstream, the hostname is carried in the upstream SOCKS request. Host rules are checked before dialing, and the socket relay supports TCP half-close.

<div dir="rtl">

**فارسی.** شنوندهٔ SOCKS روش‌های SOCKS5 (از جمله نام‌کاربری/گذرواژهٔ اختیاری RFC 1929) را مذاکره می‌کند یا CONNECT در SOCKS4/4a را می‌پذیرد. نام میزبان مقصد مستقیم با حل‌کنندهٔ سیستم حل می‌شود؛ در بالادست SOCKS5، نام میزبان داخل درخواست SOCKS بالادست فرستاده می‌شود. قواعد میزبان پیش از اتصال بررسی می‌شوند و رلهٔ سوکت از نیمه‌بستن TCP پشتیبانی می‌کند.

</div>

## 4. Threads and state / نخ‌ها و وضعیت

**English.** Each proxy listener is a `ThreadingTCPServer` bound to its configured IPv4 address: loopback (`127.0.0.1`) by default, or an explicit RFC1918 private address for a trusted LAN. The configuration rejects wildcard, public, and IPv6 addresses; the operating system rejects a private IP that is not assigned to this computer. A central manager starts, stops, recreates, and reports the effective endpoint or bind error when the user saves configuration. The dashboard uses a separate `ThreadingHTTPServer` bound only to `127.0.0.1`; its REST-like JSON endpoints control the manager, and an SSE endpoint streams bounded event records to the page.

<div dir="rtl">

**فارسی.** هر شنوندهٔ پروکسی یک `ThreadingTCPServer` است که به IPv4 تنظیم‌شده متصل می‌شود: پیش‌فرض آن Loopback (`127.0.0.1`) است و برای LAN مورداعتماد می‌توان IPv4 خصوصی RFC1918 مشخصی را انتخاب کرد. تنظیمات، IP عمومی، Wildcard و IPv6 را رد می‌کند؛ سیستم‌عامل نیز IP خصوصی‌ای را که روی این رایانه تنظیم نشده باشد رد می‌کند. مدیر مرکزی هنگام ذخیره، شنونده‌ها را شروع، متوقف و دوباره ایجاد می‌کند و نقطهٔ اتصال مؤثر یا خطای Bind را گزارش می‌دهد. داشبورد `ThreadingHTTPServer` جداگانه‌ای است که فقط به `127.0.0.1` متصل می‌شود؛ مسیرهای JSON شبیه REST مدیر را کنترل می‌کنند و مسیر SSE رویدادهای محدودشده را زنده به صفحه می‌فرستد.

</div>

**English.** Configuration writes use a temporary file, `fsync`, and atomic replacement. Windows credentials are protected with the current user's DPAPI; plaintext passwords are never written by non-Windows development builds. The event bus keeps a bounded in-memory deque; optional JSONL persistence rotates files at about 5 MiB and keeps three backups.

<div dir="rtl">

**فارسی.** تنظیمات ابتدا در فایل موقت نوشته و `fsync` و سپس به‌شکل اتمی جایگزین می‌شوند. اطلاعات ورود ویندوز با DPAPI کاربر فعلی محافظت می‌شود؛ نسخهٔ توسعه‌ای غیر ویندوز گذرواژهٔ آشکار نمی‌نویسد. گذرگاه رویداد یک صف حافظهٔ محدود نگه می‌دارد؛ ذخیرهٔ JSONL اختیاری، فایل را حدود ۵ مگابایت می‌چرخاند و سه نسخهٔ پشتیبان نگه می‌دارد.

</div>

## 5. Data minimization / کمینه‌سازی داده

**English.** Proxy events record the client address, protocol/method, destination host and port, result, duration, and byte counts. The code does not intentionally log URL paths, query strings, request or response bodies, HTTP authorization values, or saved proxy passwords. UI API config responses replace secret values with an empty field and a `passwordSet` boolean.

<div dir="rtl">

**فارسی.** رویداد پروکسی نشانی کلاینت، پروتکل/روش، میزبان و درگاه مقصد، نتیجه، مدت و شمار بایت را ثبت می‌کند. کد عمداً مسیر URL، رشتهٔ Query، بدنهٔ درخواست/پاسخ، مقدار Authorization یا گذرواژهٔ پروکسی را گزارش نمی‌کند. پاسخ تنظیمات API رابط، مقدار مخفی را با فیلد خالی و بولین `passwordSet` جایگزین می‌کند.

</div>

**English.** In-memory retention is configurable from 1,000 to 100,000 events. Log export only exports the records currently retained and matching the UI filter. Persisted logs are local files under the user's profile; they are not uploaded.

<div dir="rtl">

**فارسی.** نگه‌داری حافظه از ۱٬۰۰۰ تا ۱۰۰٬۰۰۰ رویداد قابل تنظیم است. خروجی گزارش فقط رکوردهای موجود و منطبق با فیلتر رابط را می‌گیرد. گزارش‌های پایدار فایل‌های محلی پروفایل کاربرند و بارگذاری نمی‌شوند.

</div>

## 6. Packaging / بسته‌بندی

**English.** The PyInstaller build runs on the target OS and produces a native one-file executable. It embeds the static dashboard and the shared brand image. Windows is built with the windowed/no-console option. GitHub Actions builds release artifacts on Windows, macOS, and Linux when a version tag is pushed; the Windows deliverable is a standalone `.exe`.

<div dir="rtl">

**فارسی.** ساخت PyInstaller روی سیستم‌عامل هدف اجرا و فایل اجرایی بومیِ یک‌تکه تولید می‌کند. داشبورد ثابت و تصویر مشترک برند داخل فایل قرار می‌گیرند. ساخت ویندوز با گزینهٔ پنجره‌ای/بدون کنسول انجام می‌شود. GitHub Actions هنگام Push تگ نسخه برای ویندوز، macOS و Linux خروجی می‌سازد؛ خروجی ویندوز یک `.exe` مستقل است.

</div>

**English.** macOS and Linux builds are provided as development/release targets, but the product requirement and security documentation prioritize Windows. macOS code signing/notarization and broad Linux distribution compatibility are not claimed by the initial build pipeline.

<div dir="rtl">

**فارسی.** ساخت macOS و Linux به‌عنوان هدف توسعه/انتشار در نظر گرفته شده، اما نیاز اصلی محصول و مستند امنیتی بر ویندوز تمرکز دارند. گردش‌کار اولیه ادعای امضای/notarization مک یا سازگاری گسترده با همهٔ توزیع‌های Linux ندارد.

</div>

## 7. Implemented vs. future / پیاده‌سازی‌شده در برابر آینده

| Area / حوزه | Implemented in 0.1.0 / نسخهٔ ۰.۱.۰ | Not implemented / پیاده‌سازی‌نشده |
|---|---|---|
| HTTP / HTTPS | HTTP forwarding, CONNECT tunnel, local Basic auth / عبور HTTP، تونل CONNECT، احراز هویت Basic محلی | TLS decryption/MITM, content rewrite / رمزگشایی TLS/MITM، بازنویسی محتوا |
| SOCKS | SOCKS4/4a/5 TCP CONNECT, optional SOCKS5 auth / TCP CONNECT در SOCKS4/4a/5، احراز هویت SOCKS5 اختیاری | UDP ASSOCIATE, BIND, FTP, port maps / UDP ASSOCIATE، BIND، FTP، نگاشت پورت |
| Filtering / فیلتر | Exact hostname and subdomain block / مسدودسازی میزبان و زیر دامنه | Privoxy actions, regex filters, auto blocklists / قواعد Privoxy، Regex، فهرست خودکار |
| Listener binding / اتصال شنونده | Per-listener IPv4; loopback default; explicit RFC1918 LAN address / IPv4 مستقل برای شنونده؛ Loopback پیش‌فرض؛ IP خصوصی RFC1918 اختیاری برای LAN | Wildcard, public, or IPv6 listener addresses / نشانی Wildcard، عمومی یا IPv6 برای شنونده |
| Outbound route / مسیر خروجی | Direct, HTTP or SOCKS5 upstream, domain bypass / مستقیم، بالادست HTTP/SOCKS5، عبور دامنه‌ای | Arbitrary rule graph, forced outbound-interface binding / گراف قانون دلخواه، اجبار اتصال خروجی به رابط خاص |
| Desktop / دسکتاپ | Portable executable, local browser UI / فایل اجرایی قابل‌حمل، رابط مرورگری محلی | Windows service, tray, auto-start, global proxy mutation / سرویس ویندوز، Tray، اجرای خودکار، تغییر پروکسی سراسری |
