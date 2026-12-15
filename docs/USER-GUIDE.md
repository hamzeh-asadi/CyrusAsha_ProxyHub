# CyrusAsha ProxyHub — User Guide / راهنمای کاربر

## Start using it / شروع استفاده

**English**

1. Download `CyrusAsha_ProxyHub-Windows-x64.exe` from the [v1.1.0 release](https://github.com/hamzeh-asadi/CyrusAsha_ProxyHub/releases/latest), then run it. This is the stable release. The native window appears in the taskbar; no browser is needed.
2. Tick **HTTP**, **SOCKS5**, or both. Both listeners can run at the same time.
3. Keep **HTTP**, **SOCKS5**, or both ticked, review each `IPv4:port` (this computer’s IPv4 is detected and prefilled on first run), and click **Start listeners**. Default ports are `8118` for HTTP and `1080` for SOCKS5.
4. In the app that should use the proxy, open its proxy/network settings and enter the same type, IP, and port. ProxyHub does not change Windows' system-wide proxy settings for you.

Minimize the window to keep the listeners running. **Stop listeners** stops them; exiting ProxyHub stops all listeners. Open **Activity & logs** to see currently connected client IPs and the latest live program events; the log list is newest-first and keeps the latest 300 rows in the window. Closing a browser has no effect because the Windows app does not use a browser window.

<div dir="rtl">

**فارسی**

۱. فایل `CyrusAsha_ProxyHub-Windows-x64.exe` را از [ریلیز `v1.1.0`](https://github.com/hamzeh-asadi/CyrusAsha_ProxyHub/releases/latest) بگیرید و اجرا کنید. این نسخهٔ پایدار ۱٫۰ است. پنجرهٔ بومی برنامه در Taskbar دیده می‌شود؛ مرورگر لازم نیست.
۲. **HTTP**، **SOCKS5** یا هر دو را فعال کنید. هر دو شنونده می‌توانند هم‌زمان فعال باشند.
۳. **HTTP**، **SOCKS5** یا هر دو را فعال نگه دارید و نشانی هر شنونده (`IPv4:port`) را بررسی کنید (IPv4 همین رایانه در اولین اجرا به‌طور خودکار قرار می‌گیرد) و **شروع شنونده‌ها** را بزنید. درگاه پیش‌فرض HTTP برابر `8118` و SOCKS5 برابر `1080` است.
۴. در برنامه‌ای که می‌خواهید از پروکسی استفاده کند، تنظیمات شبکه/پروکسی را باز کنید و همان نوع، IP و درگاه را وارد کنید. ProxyHub تنظیم سراسری پروکسی ویندوز را خودکار تغییر نمی‌دهد.

پنجره را کوچک کنید تا پروکسی روشن بماند. **توقف شنونده‌ها** شنونده‌ها را متوقف می‌کند؛ خروج از ProxyHub همهٔ شنونده‌ها را می‌بندد. زبانهٔ **رخدادها و گزارش‌ها** IP کلاینت‌های متصل و تازه‌ترین رویدادهای زندهٔ برنامه را نشان می‌دهد؛ فهرست تازه‌ترین رویدادها در بالا است و ۳۰۰ ردیف اخیر را نگه می‌دارد. بستن مرورگر اثری ندارد، چون برنامهٔ ویندوزی از پنجرهٔ مرورگر استفاده نمی‌کند.

</div>

## Activity & logs / رخدادها و گزارش‌ها

**English.** Open **Activity & logs** to view two things:

- **Connected clients** lists sockets currently open to the selected proxy listener, grouped by the source IP and protocol observed by ProxyHub. The count increases when one IP has multiple connections and updates live; a client disappears from this list when its connection closes. These are IP addresses, not device names—multiple devices behind the same router/NAT may share one source IP.
- The event table keeps the **newest 300 rows**, newest first. It includes the UTC time, severity, client IP (or `—` for general program events), protocol/method, destination host and port, result, and a short message. Listener start/stop, connection lifecycle, request results, and errors appear here. The tab currently has no filter or export controls.

For diagnostics, ProxyHub records client IPs and destination host/port, result, duration, and byte counts. It does not intentionally record full URL paths, query strings, request/response bodies, or credentials. Events are held in memory and disappear on exit by default. Optional JSONL persistence is disabled by default; when `logging.persistToFile` is enabled in the configuration, Windows writes `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\proxyhub.jsonl`, rotating at about 5 MiB and keeping three backups. Treat the file as sensitive because it contains client IPs and destination hosts.

<div dir="rtl">

**فارسی.** زبانهٔ **Activity & logs** دو بخش دارد:

- **Connected clients** اتصال‌هایی را فهرست می‌کند که همین حالا به شنوندهٔ پروکسی انتخاب‌شده باز هستند؛ فهرست بر اساس IP مبدأ و پروتکلی که ProxyHub می‌بیند گروه‌بندی می‌شود. اگر یک IP چند اتصال داشته باشد، تعداد نمایش داده می‌شود و فهرست زنده به‌روز می‌شود؛ با بسته‌شدن اتصال، کلاینت از این بخش حذف خواهد شد. این‌ها IP هستند، نه نام دستگاه؛ چند دستگاه پشت یک روتر/NAT ممکن است IP مبدأ مشترک داشته باشند.
- جدول رخدادها **۳۰۰ ردیف تازه** را با جدیدترین در بالا نگه می‌دارد. زمان UTC، شدت، IP کلاینت (یا `—` برای رخداد کلی برنامه)، پروتکل/روش، میزبان و درگاه مقصد، نتیجه و پیام کوتاه دیده می‌شود. شروع/توقف شنونده، چرخهٔ اتصال کلاینت، نتیجهٔ درخواست و خطاها در این جدول می‌آیند. در این نسخه فیلتر یا خروجی‌گرفتن از زبانه وجود ندارد.

برای عیب‌یابی، ProxyHub IP کلاینت و میزبان/درگاه مقصد، نتیجه، مدت و شمار بایت‌ها را ثبت می‌کند. مسیر کامل URL، رشتهٔ Query، بدنهٔ درخواست/پاسخ و اطلاعات ورود عمداً ثبت نمی‌شوند. رخدادها به‌طور پیش‌فرض فقط در حافظه‌اند و با خروج از برنامه پاک می‌شوند. ذخیرهٔ JSONL اختیاری و پیش‌فرض خاموش است؛ اگر `logging.persistToFile` در تنظیمات فعال شود، ویندوز فایل `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\proxyhub.jsonl` را می‌نویسد، حدود هر ۵ مگابایت آن را می‌چرخاند و سه نسخهٔ پشتیبان نگه می‌دارد. چون فایل شامل IP کلاینت‌ها و میزبان‌های مقصد است، آن را دادهٔ حساس بدانید.

</div>

## Change the listening IP / تغییر IP شنونده

**English.** The address is where client devices connect to this computer. On first run ProxyHub detects this computer’s private IPv4 address and prefills it. Keep the detected address to allow devices on your trusted LAN, or enter `127.0.0.1` for this computer only. To allow a device on your trusted LAN, enter the private IPv4 address already assigned to the computer running ProxyHub, for example `192.168.1.25:8118`. The address must belong to this computer; an address belonging to the router will not work. Use a free port from `1024` to `65535`. `0.0.0.0`, public IPs, hostnames, and IPv6 are not accepted.

If the proxy port is busy, ProxyHub shows an error instead of silently switching ports: client apps need to use the exact endpoint shown by ProxyHub. Enter another free port and start again. Also check that the IP is assigned to this computer. Changing this address affects **incoming clients only**; it does not select an outbound network adapter or change the VPN route.

<div dir="rtl">

**فارسی.** این نشانی مشخص می‌کند کلاینت‌ها از کجا به همین رایانه وصل شوند. در اولین اجرا، IPv4 خصوصی همین رایانه به‌طور خودکار شناسایی و در فیلدها قرار می‌گیرد؛ اگر همان را نگه دارید دستگاه‌های LAN مورداعتماد می‌توانند وصل شوند و اگر `127.0.0.1` را وارد کنید فقط همین رایانه می‌تواند. برای اتصال دستگاهی در LAN مورداعتماد، IPv4 خصوصی‌ای را وارد کنید که از قبل روی رایانهٔ ProxyHub تنظیم شده است؛ برای نمونه `192.168.1.25:8118`. IP باید متعلق به همین رایانه باشد؛ IP روتر کار نمی‌کند. درگاهی آزاد بین `1024` تا `65535` انتخاب کنید. `0.0.0.0`، IP عمومی، نام میزبان و IPv6 پذیرفته نمی‌شوند.

اگر درگاه پروکسی اشغال باشد، ProxyHub خطا می‌دهد و بی‌صدا درگاه را عوض نمی‌کند؛ برنامه‌های کلاینت باید به همان نقطهٔ اتصال ProxyHub وصل شوند. یک درگاه آزاد دیگر وارد و دوباره شروع کنید. همچنین بررسی کنید IP روی همین رایانه تنظیم شده باشد. تغییر این نشانی فقط بر **کلاینت‌های ورودی** اثر دارد؛ کارت شبکهٔ خروجی یا مسیر VPN را انتخاب نمی‌کند.

</div>

<a id="optional-lan-access"></a>

## LAN safety / ایمنی اتصال LAN

**English.** LAN connections are optional and are **not encrypted** between the client and ProxyHub. If sharing on a trusted private network, enable the optional username/password and use the operating-system firewall to allow only the intended devices and port. ProxyHub never changes firewall rules. Do not expose the proxy to guest/public Wi-Fi or the public Internet, and do not create router port forwarding for it.

**فارسی.** اتصال LAN اختیاری است و مسیر میان کلاینت و ProxyHub **رمزگذاری نمی‌شود**. اگر در شبکهٔ خصوصی و مورداعتماد به اشتراک می‌گذارید، نام کاربری/گذرواژهٔ اختیاری را فعال کنید و در فایروال سیستم فقط دستگاه‌های موردنظر و همان درگاه را مجاز کنید. ProxyHub قواعد فایروال را تغییر نمی‌دهد. پروکسی را در Wi‑Fi عمومی/مهمان یا اینترنت عمومی در دسترس نگذارید و برای آن Port Forwarding روتر نسازید.

## What the IP field does not do / کارهایی که فیلد IP انجام نمی‌دهد

**English.** The `IPv4:port` field is a **listening address**, not an exit-IP changer. Outbound traffic follows the computer's normal operating-system route, including a VPN route already selected by the OS. ProxyHub does not provide VPN servers or change the public IP on its own.

<div dir="rtl">

**فارسی.** فیلد `IPv4:port` **نشانی شنونده** است، نه ابزاری برای تغییر IP خروجی. ترافیک خروجی از مسیر عادی سیستم‌عامل رایانه، از جمله VPN انتخاب‌شده توسط سیستم، عبور می‌کند. ProxyHub خودش سرور VPN فراهم نمی‌کند و IP عمومی را تغییر نمی‌دهد.

</div>

## Passwords / گذرواژه

**English.** Password protection is optional. If enabled, enter both a username and a password. HTTP uses Basic proxy authentication; SOCKS5 uses its username/password method. A blank password keeps an existing saved password. Windows protects saved credentials with the current user's DPAPI; credentials are session-only on development builds on other operating systems.

<div dir="rtl">

**فارسی.** گذاشتن گذرواژه اختیاری است. اگر فعالش کردید، هم نام کاربری و هم گذرواژه را وارد کنید. HTTP از احراز هویت Basic پروکسی و SOCKS5 از روش نام‌کاربری/گذرواژهٔ خودش استفاده می‌کند. خالی‌گذاشتن گذرواژه، مقدار ذخیره‌شدهٔ قبلی را نگه می‌دارد. ویندوز اطلاعات ذخیره‌شده را با DPAPI کاربر فعلی محافظت می‌کند؛ در نسخه‌های توسعه‌ای سیستم‌عامل‌های دیگر، اطلاعات فقط در همان اجرا نگه‌داری می‌شود.

</div>

## Troubleshooting / عیب‌یابی

| Problem / مشکل | What to check / راهکار |
|---|---|
| Proxy will not start / پروکسی شروع نمی‌شود | Use a numeric IPv4 assigned to this computer, a port from 1024–65535, and close other programs using that port. / IPv4 عددیِ متعلق به همین رایانه و درگاه ۱۰۲۴ تا ۶۵۵۳۵ وارد کنید؛ برنامهٔ دیگری نباید درگاه را اشغال کرده باشد. |
| Another device cannot connect / دستگاه دیگر وصل نمی‌شود | Use the ProxyHub computer's private (detected) IP, not `127.0.0.1` on the other device. Check the listener status, same/reachable network, and the OS firewall. / از IP خصوصی رایانهٔ ProxyHub استفاده کنید، نه `127.0.0.1` روی دستگاه دیگر. وضعیت شنونده، دسترسی شبکه و فایروال را بررسی کنید. |
| A website still shows the same public IP / IP عمومی تغییر نکرده | This field only changes where clients connect. ProxyHub follows the existing system/VPN route and is not a VPN. / این فیلد فقط محل اتصال کلاینت را تغییر می‌دهد. ProxyHub از مسیر سیستم/VPN فعلی استفاده می‌کند و VPN نیست. |
| SmartScreen warning / هشدار SmartScreen | Verify the download source and release checksum. Do not disable Windows security globally. / منبع دانلود و چک‌سام انتشار را بررسی کنید؛ امنیت ویندوز را به‌طور سراسری خاموش نکنید. |

## Supported traffic / ترافیک پشتیبانی‌شده

HTTP forwarding and HTTPS `CONNECT` tunneling are supported. The SOCKS listener accepts SOCKS4/4a and SOCKS5 TCP `CONNECT`; SOCKS UDP, `BIND`, TLS interception, and full Privoxy/3proxy feature parity are not included. The HTTPS tunnel passes encrypted bytes through and does not decrypt page contents.

## Power / برق (Windows)

The optional Power timer prevents automatic idle sleep for 1–720 minutes without forcing the display on. It turns off on expiry, Cancel, Stop or exit. See [portable guide](WINDOWS-PORTABLE.md).

در پایین زبانهٔ پراکسی، جلوگیری از خواب خودکار را برای ۱ تا ۷۲۰ دقیقه فعال کنید. با پایان زمان، لغو، توقف یا خروج غیرفعال می‌شود.

On Windows, the first-run address comes from an active physical adapter with a private IPv4. No valid address means loopback. Saved choices are retained; after a network change, use **Use current LAN address** in the Proxy tab. Passwords are optional. Windows desktop can start without a password only after confirming the trusted network; clients are limited to the detected private hardware subnet. If the subnet cannot be verified, use credentials or loopback.

در ویندوز، آدرس اولیه از کارت شبکهٔ فیزیکی فعال تشخیص داده می‌شود. اگر IPv4 خصوصی پیدا نشود، آدرس محلی 127.0.0.1 استفاده می‌شود. آدرس ذخیره‌شده خودکار تغییر نمی‌کند؛ بعد از تغییر شبکه، «استفاده از IP فعلی شبکه» را بزنید. گذرواژه اختیاری است. بدون رمز، فقط پس از تأیید در ویندوز و از زیرشبکهٔ خصوصی همین کارت شبکه می‌توان وصل شد.
