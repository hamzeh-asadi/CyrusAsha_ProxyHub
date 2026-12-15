# Architecture / معماری

## 1. Design decision / تصمیم معماری

**English.** The Windows target is a double-click desktop app with no separately installed runtime, installer, or system-wide modifications. One native Tk window has **Proxy**, **Activity & logs**, and **Power** tabs. The Proxy tab shows HTTP and SOCKS5 listener rows side by side — both can be enabled and run at the same time — each with its own IPv4:port (this computer’s IPv4 is detected and prefilled on first run), one shared optional credential section, and Start/Stop controls; the logs tab shows live client IPs and recent program events. PyInstaller bundles Python/Tk, the optimized brand rendition, and the matching app icon. A local browser UI remains only as a fallback on Python builds without Tk; the Windows package opens a taskbar-visible native window and does not launch HTML in a browser.

<div dir="rtl">

**فارسی.** هدف ویندوز، برنامهٔ دسکتاپی است که با دوبار کلیک و بدون Runtime جداگانه، نصب‌کننده یا تغییر سراسری سیستم اجرا شود. یک پنجرهٔ بومی Tk دو زبانهٔ **Proxy** و **Activity & logs** دارد. در زبانهٔ پروکسی HTTP یا SOCKS5 را انتخاب می‌کنید، یک IPv4:port می‌گذارید، در صورت نیاز اطلاعات ورود می‌دهید و شنونده را شروع/متوقف می‌کنید؛ زبانهٔ گزارش‌ها IP کلاینت‌های فعلی و رویدادهای اخیر را نشان می‌دهد. PyInstaller، Python/Tk، نسخهٔ بهینه‌شدهٔ تصویر برند و آیکن هماهنگ برنامه را بسته‌بندی می‌کند. رابط مرورگری محلی فقط در نسخه‌های Python بدون Tk نقش جایگزین دارد؛ بستهٔ ویندوز پنجرهٔ بومیِ قابل‌مشاهده در Taskbar را باز می‌کند و HTML را در مرورگر نشان نمی‌دهد.

</div>

**English.** This is a deliberate alternative to the original Tauri-plus-child-binaries proposal. A Tauri shell can be compact, but on Windows its system webview prerequisite and separate Privoxy/3proxy executables complicate the stated zero-prerequisite promise. The current implementation instead owns the small proxy core and makes its implemented boundaries explicit; it does not silently claim to bundle the upstream engines.

<div dir="rtl">

**فارسی.** این انتخاب جایگزین آگاهانهٔ طرح اولیهٔ Tauri به‌همراه باینری‌های فرزند است. پوستهٔ Tauri می‌تواند کم‌حجم باشد، اما پیش‌نیاز وب‌ویوی ویندوز و فایل‌های اجرایی جداگانهٔ Privoxy/3proxy وعدهٔ «بدون پیش‌نیاز» را دشوار می‌کنند. نسخهٔ فعلی هستهٔ کوچک پروکسی را خودش پیاده می‌کند و مرز قابلیت‌ها را شفاف می‌گوید؛ ادغام موتورهای بالادست را بی‌صدا ادعا نمی‌کند.

</div>

## 2. Runtime diagram / نمودار زمان اجرا

```mermaid
flowchart LR
  Client[Local or trusted LAN client]
  subgraph Hub["CyrusAsha ProxyHub process"]
    HTTP["HTTP forward + CONNECT\nconfigured IPv4:port"]
    SOCKS["SOCKS4/4a/5 TCP CONNECT\nconfigured IPv4:port"]
    Route["Proxy routing\nOS route / configured upstream"]
    Logs["Bounded event buffer\noptional rotating JSONL"]
    UI["One-window Tk UI\nProxy + Activity & logs tabs"]
    Fallback["Loopback browser fallback\nonly when Tk is unavailable"]
    Config["ConfigStore\natomic JSON + DPAPI on Windows"]
  end
  OS["Windows socket API\nactive route / optional VPN"]
  Upstream["User-configured upstream\nHTTP or SOCKS5"]
  Internet["Destination service"]
  Client -->|"selected listener only"| HTTP
  Client -.->|"alternative, not simultaneous"| SOCKS
  HTTP --> Route
  SOCKS --> Route
  Route --> Logs
  Route --> OS
  Route --> Upstream
  OS --> Internet
  Upstream --> Internet
  UI <--> Config
  UI <--> Logs
  Fallback <--> Config
  Fallback <-->|"JSON API / SSE"| Logs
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

**English.** The desktop UI writes both listener definitions (enabled flag, address, port) and one shared credential set into `ConfigStore`; the manager stops any prior listeners and starts every enabled one — HTTP and SOCKS5 run at the same time when both are enabled. On first run the fresh configuration prefills this computer’s detected private IPv4 address in both `bindAddress` fields (falling back to `127.0.0.1` when no private address is detectable); a saved configuration is never rewritten by detection. Bind addresses are limited to loopback or a specific RFC1918 private IPv4. Wildcard, public IPv4, hostnames, and IPv6 are rejected; the operating system reports an error if the selected private IP is not assigned to this computer. The native UI talks directly to the manager and does not bind an application/dashboard port. The loopback `ThreadingHTTPServer` is retained only as a fallback for Python builds without Tk: it first tries the configured local UI port (9090 by default), then asks the OS for an available loopback port if that port is occupied. The fallback opens that URL and logs it; the selected port is saved when possible. Proxy listener ports remain user-controlled and report a bind error instead of changing silently.

<div dir="rtl">

**فارسی.** رابط دسکتاپ یک پروتکل انتخابی، نشانی، درگاه و اطلاعات ورود اختیاری را در `ConfigStore` می‌نویسد؛ مدیر شنوندهٔ قبلی را متوقف و فقط شنوندهٔ انتخاب‌شده را شروع می‌کند. اتصال فقط به Loopback یا IPv4 خصوصی RFC1918 مشخص مجاز است. Wildcard، IPv4 عمومی، نام میزبان و IPv6 رد می‌شوند؛ اگر IP خصوصی روی همین رایانه تنظیم نشده باشد، سیستم‌عامل خطا می‌دهد. رابط بومی مستقیماً با مدیر کار می‌کند و درگاه اجرای جداگانه‌ای برای داشبورد باز نمی‌کند. `ThreadingHTTPServer` فقط برای نسخه‌های Python بدون Tk به‌عنوان جایگزین نگه داشته شده است: ابتدا درگاه محلی تنظیم‌شده (پیش‌فرض ۹۰۹۰) را امتحان می‌کند و اگر اشغال باشد، از سیستم‌عامل یک درگاه آزاد Loopback می‌گیرد. fallback همان نشانی را باز و ثبت می‌کند؛ درگاه انتخاب‌شده نیز در صورت امکان ذخیره می‌شود. درگاه شنوندهٔ پروکسی همچنان دست کاربر است و در صورت اشغال، خطا می‌دهد و بی‌صدا جابه‌جا نمی‌شود.

</div>

**English.** Configuration writes use a temporary file, `fsync`, and atomic replacement. Windows credentials are protected with the current user's DPAPI; plaintext passwords are never written by non-Windows development builds. The event bus keeps a bounded in-memory deque; optional JSONL persistence rotates files at about 5 MiB and keeps three backups.

<div dir="rtl">

**فارسی.** تنظیمات ابتدا در فایل موقت نوشته و `fsync` و سپس به‌شکل اتمی جایگزین می‌شوند. اطلاعات ورود ویندوز با DPAPI کاربر فعلی محافظت می‌شود؛ نسخهٔ توسعه‌ای غیر ویندوز گذرواژهٔ آشکار نمی‌نویسد. گذرگاه رویداد یک صف حافظهٔ محدود نگه می‌دارد؛ ذخیرهٔ JSONL اختیاری، فایل را حدود ۵ مگابایت می‌چرخاند و سه نسخهٔ پشتیبان نگه می‌دارد.

</div>

## 5. Data minimization / کمینه‌سازی داده

**English.** Proxy events record the client address, protocol/method, destination host and port, result, duration, and byte counts. Listener handlers also emit connect/disconnect events; the native Activity & logs tab shows current client IPs and the newest 300 events. The code does not intentionally log URL paths, query strings, request or response bodies, HTTP authorization values, or saved proxy passwords. UI API config responses replace secret values with an empty field and a `passwordSet` boolean.

<div dir="rtl">

**فارسی.** رویدادهای پروکسی نشانی کلاینت، پروتکل/روش، میزبان و درگاه مقصد، نتیجه، مدت و شمار بایت را ثبت می‌کنند. Handlerهای شنونده رویدادهای اتصال/قطع را نیز می‌فرستند؛ زبانهٔ رخدادها و گزارش‌های دسکتاپ IP کلاینت‌های فعلی و ۳۰۰ رویداد تازه را نمایش می‌دهد. کد عمداً مسیر URL، رشتهٔ Query، بدنهٔ درخواست/پاسخ، مقدار Authorization یا گذرواژهٔ پروکسی را گزارش نمی‌کند. پاسخ تنظیمات API رابط، مقدار مخفی را با فیلد خالی و بولین `passwordSet` جایگزین می‌کند.

</div>

**English.** In-memory retention is configurable from 1,000 to 100,000 events. The native Activity & logs tab renders the newest 300 events; it currently has no filter or export controls. File persistence is optional and off by default; persisted logs remain local under the user's profile and are never uploaded.

<div dir="rtl">

**فارسی.** نگه‌داری حافظه از ۱٬۰۰۰ تا ۱۰۰٬۰۰۰ رویداد قابل تنظیم است. زبانهٔ رخدادها و گزارش‌ها در دسکتاپ ۳۰۰ رویداد تازه را نشان می‌دهد و فعلاً کنترل فیلتر یا خروجی‌گرفتن ندارد. ذخیرهٔ فایل اختیاری و به‌طور پیش‌فرض خاموش است؛ گزارش‌های پایدار محلی و زیر پروفایل کاربر می‌مانند و بارگذاری نمی‌شوند.

</div>

## 6. Packaging / بسته‌بندی

**English.** The target-OS PyInstaller build embeds the desktop runtime and an optimized 256×256 rendition of the full brand artwork. It includes only the runtime artwork needed on that platform: Windows uses a windowed executable with the CyrusAsha `.ico` compiled into the PE file and also available to Tk at runtime; macOS uses the matching `.icns`; Linux needs only the PNG shown in the window. The Windows smoke test checks the taskbar window, compares the executable's extracted icon with the branded `.ico`, and verifies that a bundled loopback listener accepts a connection.

<div dir="rtl">

**فارسی.** ساخت PyInstaller روی سیستم‌عامل هدف، محیط دسکتاپ و نسخهٔ بهینه‌شدهٔ ۲۵۶×۲۵۶ از اثر کامل برند را بسته‌بندی می‌کند. فقط دارایی‌های لازم برای همان سیستم‌عامل همراه فایل می‌آیند: ویندوز فایل اجرایی پنجره‌ای دارد که آیکن CyrusAsha با `.ico` در PE جاسازی و برای Tk نیز در زمان اجرا در دسترس است؛ macOS از `.icns` هماهنگ استفاده می‌کند؛ Linux فقط به PNG نمایش‌داده‌شده در پنجره نیاز دارد. آزمون ویندوز پنجرهٔ Taskbar، تطابق آیکن استخراج‌شده از فایل اجرایی با `.ico` برند و پذیرش اتصال توسط شنوندهٔ Loopback بسته‌بندی‌شده را بررسی می‌کند.

</div>

**English.** macOS and Linux builds are provided as development/release targets, but the product requirement and security documentation prioritize Windows. macOS code signing/notarization and broad Linux distribution compatibility are not claimed by the initial build pipeline.

<div dir="rtl">

**فارسی.** ساخت macOS و Linux به‌عنوان هدف توسعه/انتشار در نظر گرفته شده، اما نیاز اصلی محصول و مستند امنیتی بر ویندوز تمرکز دارند. گردش‌کار اولیه ادعای امضای/notarization مک یا سازگاری گسترده با همهٔ توزیع‌های Linux ندارد.

</div>

## 7. Implemented vs. future / پیاده‌سازی‌شده در برابر آینده

| Area / حوزه | Implemented in 1.1.0 / نسخهٔ ۱.۰.۰ | Not implemented / پیاده‌سازی‌نشده |
|---|---|---|
| HTTP / HTTPS | HTTP forwarding, CONNECT tunnel, local Basic auth / عبور HTTP، تونل CONNECT، احراز هویت Basic محلی | TLS decryption/MITM, content rewrite / رمزگشایی TLS/MITM، بازنویسی محتوا |
| SOCKS | SOCKS4/4a/5 TCP CONNECT, optional SOCKS5 auth / TCP CONNECT در SOCKS4/4a/5، احراز هویت SOCKS5 اختیاری | UDP ASSOCIATE, BIND, FTP, port maps / UDP ASSOCIATE، BIND، FTP، نگاشت پورت |
| Filtering / فیلتر | Exact hostname and subdomain block / مسدودسازی میزبان و زیر دامنه | Privoxy actions, regex filters, auto blocklists / قواعد Privoxy، Regex، فهرست خودکار |
| Listener binding / اتصال شنونده | Per-listener IPv4; loopback default; explicit RFC1918 LAN address / IPv4 مستقل برای شنونده؛ Loopback پیش‌فرض؛ IP خصوصی RFC1918 اختیاری برای LAN | Wildcard, public, or IPv6 listener addresses / نشانی Wildcard، عمومی یا IPv6 برای شنونده |
| Outbound route / مسیر خروجی | Direct, HTTP or SOCKS5 upstream, domain bypass / مستقیم، بالادست HTTP/SOCKS5، عبور دامنه‌ای | Arbitrary rule graph, forced outbound-interface binding / گراف قانون دلخواه، اجبار اتصال خروجی به رابط خاص |
| Desktop / دسکتاپ | Portable native window with Proxy, Activity & logs, and Power tabs, two independent listeners, live client IPs, matching taskbar icon / پنجرهٔ بومی با زبانه‌های پروکسی و گزارش، یک نقطهٔ اتصال، نمایش زندهٔ IP کلاینت‌ها و آیکن هماهنگ Taskbar | Windows service, tray, auto-start, global proxy mutation / سرویس ویندوز، Tray، اجرای خودکار، تغییر پروکسی سراسری |

## Power request / درخواست بیدار ماندن

The Windows Tk UI thread owns a transient ES_SYSTEM_REQUIRED request, retained while the monotonic timer is active. It releases the request on expiry, Stop, cancel and exit. The optional timer neither alters the power plan nor extends the behavior of the HTTP/SOCKS engines.

این گزینه فقط روی ویندوز فعال است و تنظیمات دائمی برق و رفتار پروتکل‌ها را تغییر نمی‌دهد.
