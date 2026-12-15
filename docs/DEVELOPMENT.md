# Development Guide / راهنمای توسعه

## 1. Source requirements / نیازمندی‌های سورس

**English.** Runtime code uses Python 3.10+ standard-library modules and Tkinter for the native desktop window. The Windows build must use a Python distribution that includes Tk; PyInstaller bundles its Tcl/Tk runtime. Python builds without Tk retain the loopback browser fallback. Node.js is optional and used only to syntax-check the browser fallback UI.

<div dir="rtl">

**فارسی.** کد اجرا از کتابخانهٔ استاندارد Python 3.10+ و Tkinter برای پنجرهٔ بومی دسکتاپ استفاده می‌کند. ساخت ویندوز باید با توزیع Python دارای Tk انجام شود؛ PyInstaller محیط Tcl/Tk را بسته‌بندی می‌کند. نسخه‌های Python بدون Tk رابط مرورگری Loopback را به‌عنوان جایگزین دارند. Node.js اختیاری است و فقط برای بررسی نحو رابط جایگزین قدیمی به‌کار می‌رود.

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

**English.** Ruff is included in `requirements-dev.txt`; the JavaScript syntax check is optional and only needs Node.js on the developer machine. The tests use local loopback fake HTTP origins and echo servers; they do not need public Internet access. They cover config validation (including listener bind addresses), selected-address binding and bind errors, bounded event retention and JSONL rotation, active-client tracking, the 300-row desktop-log limit and event formatting, HTTP forward/CONNECT and log redaction, SOCKS5 and SOCKS4a, auth, host blocking, dashboard token/origin checks, and redacted configuration responses. Packaging tests also verify the reduced brand assets and platform-specific icon inclusion.

<div dir="rtl">

**فارسی.** Ruff در `requirements-dev.txt` قرار دارد؛ بررسی نحو JavaScript اختیاری است و فقط روی دستگاه توسعه به Node.js نیاز دارد. آزمون‌ها از سرورهای ساختگی HTTP و Echo روی Loopback استفاده می‌کنند و به اینترنت عمومی نیاز ندارند. اعتبارسنجی تنظیمات و IP شنونده، اتصال به نشانی انتخاب‌شده و خطای Bind، محدودبودن تاریخچهٔ رخداد و چرخش JSONL، رهگیری کلاینت‌های فعال، سقف ۳۰۰ ردیف و قالب‌بندی گزارش دسکتاپ، عبور HTTP/CONNECT و حذف راز از گزارش، SOCKS5 و SOCKS4a، احراز هویت، مسدودسازی میزبان، کنترل توکن/مبدأ داشبورد و پاسخ تنظیمات بدون افشای راز آزموده می‌شوند. آزمون‌های بسته‌بندی نیز دارایی‌های کم‌حجم و افزودن آیکن متناسب هر سیستم‌عامل را بررسی می‌کنند.

</div>

**English.** The Windows smoke workflow restricts `PATH` to Windows system folders and removes `PYTHONHOME`/`PYTHONPATH`. It runs a bundled loopback-listener self-test, then launches the native window and verifies its taskbar-visible window title. This catches missing Python/Tk runtimes and broken app startup. Before a stable release, also verify manual client setup, optional password behavior, clean exit, and unchanged system proxy settings on a clean Windows 10/11 account.

<div dir="rtl">

**فارسی.** آزمون ویندوز `PATH` را به پوشه‌های سیستمی محدود و `PYTHONHOME`/`PYTHONPATH` را حذف می‌کند. ابتدا خودآزمایی شنوندهٔ Loopback بسته‌بندی‌شده را اجرا می‌کند، سپس پنجرهٔ بومی را باز و عنوان پنجرهٔ قابل‌مشاهده در Taskbar را بررسی می‌کند. این کار Runtime ناقص Python/Tk یا شروع‌نشدن برنامه را آشکار می‌کند. پیش از انتشار پایدار، تنظیم دستی کلاینت، گذرواژهٔ اختیاری، خروج تمیز و ثابت‌ماندن تنظیم پروکسی سیستم را در حساب Windows 10/11 تمیز هم بررسی کنید.

</div>

## 3. Run from source / اجرای سورس

```bash
python -m cyrusasha_proxyhub
```

**English.** The command opens the native one-window app when Tk is available; otherwise it uses the loopback browser fallback. Listeners start only after the user clicks **Start listeners**. The app uses the per-user config path unless `--config PATH` is supplied. `Ctrl+C` stops a source-launched process.

<div dir="rtl">

**فارسی.** اگر Tk در دسترس باشد، این دستور پنجرهٔ بومی و ساده را باز می‌کند؛ در غیر این صورت از رابط مرورگری Loopback استفاده می‌شود. شنونده‌ها فقط پس از زدن **شروع شنونده‌ها** روشن می‌شوند. برنامه از مسیر تنظیمات کاربر استفاده می‌کند، مگر این‌که `--config PATH` بدهید. `Ctrl+C` اجرای سورس را متوقف می‌کند.

</div>

## 4. Project layout / ساختار پروژه

```text
cyrusasha_proxyhub/   Python-standard-library proxy core and desktop UI
  app.py              Process lifecycle, desktop launch, and CLI
  desktop.py          One-window Tk app with two listener rows (HTTP + SOCKS5, usable together)
  config.py           Validation, atomic persistence, DPAPI hooks
  events.py           Bounded event bus and JSONL/CSV exports
  manager.py          Configurable IPv4 proxy-listener lifecycle
  http_proxy.py       HTTP forward + CONNECT
  socks_proxy.py      SOCKS4/4a/5 TCP CONNECT
  ui_server.py        Loopback browser fallback API, assets and SSE
  web/                Legacy bilingual HTML/CSS/JavaScript fallback
assets/               Shared artwork, generated taskbar icons, and notices
docs/                 User guide, architecture and corrected master prompt
tests/                Loopback protocol, config and UI tests
scripts/build.py      Native optimized one-file PyInstaller build
scripts/smoke_windows.ps1  Verify bundled runtime, taskbar window, and listener
```

**English.** Keep the user-facing feature claims aligned with tests and the current support matrix. A UI form does not count as an implemented feature unless validation, runtime behavior, logs, and tests cover it.

<div dir="rtl">

**فارسی.** ادعاهای قابلیت را با آزمون‌ها و ماتریس پشتیبانی فعلی هماهنگ نگه دارید. وجود یک فرم در رابط، به‌تنهایی قابلیت پیاده‌سازی‌شده محسوب نمی‌شود؛ اعتبارسنجی، رفتار اجرا، گزارش و آزمون هم باید وجود داشته باشند.

</div>

## 5. Local safety checklist / فهرست ایمنی محلی

- First run prefills this computer’s detected private RFC1918 IPv4 in both listener fields (falling back to `127.0.0.1`); bind addresses remain limited to loopback or a specific RFC1918 private IPv4 assigned to the computer — wildcard, public, IPv6, and hostnames are rejected. Keep the dashboard loopback-only and test wildcard/public/IPv6 rejection and bind errors. / در اولین اجرا IPv4 خصوصی RFC1918 همین رایانه در هر دو فیلد شنونده قرار می‌گیرد (در غیر این صورت `127.0.0.1`)؛ اتصال اختیاری LAN باید IPv4 خصوصی RFC1918 مشخص و تنظیم‌شده روی همین رایانه باشد. داشبورد را Loopback نگه دارید و رد Wildcard/IP عمومی/IPv6 و خطاهای Bind را بیازمایید.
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

## Release verification

GitHub Actions builds natively on Windows, Linux and macOS and publishes only after passing all target jobs. The packed loopback self-test checks correct/incorrect credentials and HTTP CONNECT byte relay; Windows also verifies the native window and brand icon. Check all artifacts against SHA256SUMS.txt before distributing.
