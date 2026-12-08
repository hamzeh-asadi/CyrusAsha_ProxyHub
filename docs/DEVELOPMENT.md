# Development Guide / راهنمای توسعه

## 1. Source requirements / نیازمندی‌های سورس

**English.** Runtime application code uses Python 3.10+ standard-library modules only. For local tests, Python 3.10+ is enough. Node.js is optional and is used only for `node --check` on the plain JavaScript file; it is not needed by the packaged app or its build.

<div dir="rtl">

**فارسی.** کد برنامه در زمان اجرا فقط از کتابخانهٔ استاندارد Python نسخهٔ 3.10 یا بالاتر استفاده می‌کند. برای آزمون محلی Python 3.10+ کافی است. Node.js اختیاری است و فقط برای `node --check` فایل JavaScript خالص به‌کار می‌رود؛ برنامهٔ بسته‌بندی‌شده یا ساخت آن به Node نیاز ندارد.

</div>

**English.** Build a standalone artifact with the pinned build-only PyInstaller dependency:

```bash
python -m pip install -r requirements-dev.txt
python scripts/build.py
```

<div dir="rtl">

**فارسی.** برای ساخت خروجی مستقل، وابستگی زمان ساخت PyInstaller که نسخه‌اش تثبیت شده را نصب کنید:

```bash
python -m pip install -r requirements-dev.txt
python scripts/build.py
```

</div>

**English.** PyInstaller is a build-time dependency, not a runtime dependency. Build on the target operating system: PyInstaller does not cross-compile Windows executables from Linux. Windows output is a windowed one-file executable in `dist/`; the build folder and generated artifacts are ignored by Git.

<div dir="rtl">

**فارسی.** PyInstaller وابستگی زمان ساخت است، نه زمان اجرای کاربر. روی سیستم‌عامل هدف بسازید؛ PyInstaller فایل اجرایی ویندوز را از Linux به‌صورت Cross-compile تولید نمی‌کند. خروجی ویندوز، فایل پنجره‌ای و یک‌تکه در `dist/` است؛ پوشهٔ ساخت و فایل‌های تولیدی در Git نادیده گرفته می‌شوند.

</div>

## 2. Test / آزمون

```bash
python -m unittest discover -v
ruff check cyrusasha_proxyhub tests scripts launcher.py
node --check cyrusasha_proxyhub/web/app.js
```

**English.** Ruff is included in `requirements-dev.txt`; the JavaScript syntax check is optional and only needs Node.js on the developer machine. The tests use local loopback fake HTTP origins and echo servers; they do not need public Internet access. They cover config validation (including listener bind addresses), selected-address binding and bind errors, log exports, HTTP forward/CONNECT, SOCKS5 and SOCKS4a, auth, host blocking, dashboard token/origin checks, and redacted configuration responses.

<div dir="rtl">

**فارسی.** Ruff در `requirements-dev.txt` قرار دارد؛ بررسی نحو JavaScript اختیاری است و فقط روی دستگاه توسعه به Node.js نیاز دارد. آزمون‌ها از سرورهای ساختگی HTTP و Echo روی Loopback استفاده می‌کنند و به اینترنت عمومی نیاز ندارند. اعتبارسنجی تنظیمات (از جمله IP شنونده)، اتصال به نشانی انتخاب‌شده و خطای Bind، خروجی گزارش، HTTP عبوری/CONNECT، SOCKS5 و SOCKS4a، احراز هویت، مسدودسازی میزبان، کنترل توکن/مبدأ داشبورد و پاسخ تنظیمات بدون افشای راز را می‌سنجند.

</div>

**English.** The CI and release workflows smoke-test the Windows executable with `PATH` restricted to Windows system folders and `PYTHONHOME`/`PYTHONPATH` removed. The test launches the packaged app, checks the local dashboard, and confirms both proxy listeners are running; it therefore catches accidental dependence on a separately installed Python runtime. Before a public stable release, also test on a clean Windows 10/11 user account and verify manual client configuration, DPAPI persistence, quit behavior, and that system proxy settings remain unchanged. A source test on Linux is not a substitute for clean-machine acceptance.

<div dir="rtl">

**فارسی.** گردش‌کارهای CI و انتشار، فایل اجرایی ویندوز را با `PATH` محدود به پوشه‌های سیستمی ویندوز و بدون `PYTHONHOME`/`PYTHONPATH` اجرا می‌کنند. آزمون، برنامهٔ بسته‌بندی‌شده را راه می‌اندازد، داشبورد محلی را می‌سنجد و فعال‌بودن هر دو شنوندهٔ پروکسی را تأیید می‌کند؛ بنابراین وابستگی ناخواسته به Python نصب‌شدهٔ جداگانه آشکار می‌شود. پیش از انتشار پایدار عمومی، آن را در حساب Windows 10/11 تمیز هم اجرا کنید و پیکربندی دستی کلاینت، ماندگاری DPAPI، رفتار خروج و ثابت‌ماندن تنظیم پروکسی سیستم را بسنجید. آزمون سورس روی Linux جای پذیرش نهایی روی سیستم تمیز را نمی‌گیرد.

</div>

## 3. Run from source / اجرای سورس

```bash
python -m cyrusasha_proxyhub --no-browser
```

**English.** The command starts the local listeners and dashboard without opening a browser automatically. The application uses the standard per-user config path unless `--config PATH` is supplied. `Ctrl+C` shuts down the process; the UI also has **Settings & about → Quit ProxyHub**.

<div dir="rtl">

**فارسی.** این دستور شنونده‌های محلی و داشبورد را بدون بازکردن خودکار مرورگر اجرا می‌کند. برنامه از مسیر تنظیمات کاربر استفاده می‌کند، مگر این‌که `--config PATH` بدهید. `Ctrl+C` فرایند را متوقف می‌کند؛ در رابط نیز **Settings & about → Quit ProxyHub** وجود دارد.

</div>

## 4. Project layout / ساختار پروژه

```text
cyrusasha_proxyhub/   Python-standard-library application and web UI
  app.py              Process lifecycle and CLI
  config.py           Validation, atomic persistence, DPAPI hooks
  events.py           Bounded event bus and JSONL/CSV exports
  manager.py          Configurable IPv4 proxy-listener lifecycle
  http_proxy.py       HTTP forward + CONNECT
  socks_proxy.py      SOCKS4/4a/5 TCP CONNECT
  upstream.py         Direct, HTTP and SOCKS5 upstream transport
  ui_server.py        Local dashboard API, static assets and SSE
  web/                Plain bilingual HTML/CSS/JavaScript
assets/               Shared CyrusAsha brand image and notice
docs/                 User guide, architecture and corrected master prompt
tests/                Loopback protocol, config and UI tests
scripts/build.py      Native optimized one-file PyInstaller build
scripts/smoke_windows.ps1  Verify bundled runtime, dashboard, and proxy listeners
```

**English.** Keep the user-facing feature claims aligned with tests and the current support matrix. A UI form does not count as an implemented feature unless validation, runtime behavior, logs, and tests cover it.

<div dir="rtl">

**فارسی.** ادعاهای قابلیت را با آزمون‌ها و ماتریس پشتیبانی فعلی هماهنگ نگه دارید. وجود یک فرم در رابط، به‌تنهایی قابلیت پیاده‌سازی‌شده محسوب نمی‌شود؛ اعتبارسنجی، رفتار اجرا، گزارش و آزمون هم باید وجود داشته باشند.

</div>

## 5. Local safety checklist / فهرست ایمنی محلی

- Default proxy listeners to `127.0.0.1`; an explicit LAN bind must be a specific RFC1918 private IPv4 assigned to the computer. Keep the dashboard loopback-only and test wildcard/public/IPv6 rejection and bind errors. / شنونده‌های پروکسی را به‌طور پیش‌فرض روی `127.0.0.1` بگذارید؛ اتصال اختیاری LAN باید IPv4 خصوصی RFC1918 مشخص و تنظیم‌شده روی همین رایانه باشد. داشبورد را Loopback نگه دارید و رد Wildcard/IP عمومی/IPv6 و خطاهای Bind را بیازمایید.
- Do not add CORS headers. Require the fresh UI token for API mutation and SSE. / سربرگ CORS اضافه نکنید؛ برای تغییر API و SSE توکن تازهٔ رابط را بخواهید.
- Never log proxy credentials, query strings, cookies, authorization headers, or bodies. / گذرواژه، Query، کوکی، سربرگ Authorization یا بدنه را گزارش نکنید.
- Test secret redaction on disk and in API responses. / حذف راز را روی دیسک و در پاسخ API بیازمایید.
- Keep application state in the user's application-data folder; do not write registry, firewall, hosts, VPN, or system proxy settings. / داده را در پوشهٔ کاربر نگه دارید؛ Registry، فایروال، hosts، VPN یا پروکسی سیستم را تغییر ندهید.
- Recheck all upstream engine license and supply-chain notices before bundling any third-party binary. / پیش از افزودن هر باینری ثالث، مجوز و زنجیرهٔ تأمین موتور بالادست را دوباره بررسی کنید.

## 6. Release process / روند انتشار

**English.** The CI workflow runs unit tests on Windows, Linux, and macOS. The tag workflow builds a native executable on each platform and attaches artifacts plus SHA-256 checksums to a GitHub Release. Only the Windows x64 `.exe` is the primary end-user promise in 0.1.x; macOS signing/notarization and universal packaging are not claimed.

<div dir="rtl">

**فارسی.** گردش‌کار CI آزمون‌های واحد را در Windows، Linux و macOS اجرا می‌کند. گردش‌کار تگ روی هر سیستم‌عامل فایل اجرایی بومی می‌سازد و خروجی‌ها و چک‌سام SHA-256 را به GitHub Release می‌افزاید. در نسخه‌های 0.1.x فقط `.exe` ویندوز x64 وعدهٔ اصلی کاربر نهایی است؛ امضا/notarization مک یا بسته‌بندی Universal ادعا نمی‌شود.

</div>

**English.** Release jobs must remain reproducible: use the pinned Python and PyInstaller versions in workflow files, preserve third-party notices, include a changelog, and run a clean-machine smoke test on the final file—not only on the source tree.

<div dir="rtl">

**فارسی.** کار انتشار باید بازتولیدپذیر بماند: نسخه‌های تثبیت‌شدهٔ Python و PyInstaller را در گردش‌کار به‌کار ببرید، اطلاعیه‌های مجوز ثالث را حفظ کنید، گزارش تغییرات بنویسید و فایل نهایی را روی سیستم تمیز Smoke-test کنید؛ نه فقط درخت سورس را.

</div>
