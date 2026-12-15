# Threat Model / مدل تهدید

## Assets / دارایی‌ها

**English.** The main assets are upstream proxy credentials, local listener availability, the configuration file, local request metadata, and the integrity of the packaged executable and embedded UI.

<div dir="rtl">

**فارسی.** دارایی‌های اصلی عبارت‌اند از اطلاعات ورود بالادست، در دسترس‌بودن شنوندهٔ محلی، فایل تنظیمات، فرادادهٔ درخواست محلی و یکپارچگی فایل اجرایی بسته‌بندی‌شده و رابط جاسازی‌شده.

</div>

## Trust boundaries / مرزهای اعتماد

**English.** The local client, the destination, a configured upstream proxy, the operating system's network stack, and user-editable configuration are separate trust boundaries. Client-provided HTTP headers, SOCKS handshakes, domains, and log strings are untrusted. The app never assumes a destination is safe because it came from a local client.

<div dir="rtl">

**فارسی.** کلاینت محلی، مقصد، پروکسی بالادست تنظیم‌شده، پشتهٔ شبکهٔ سیستم‌عامل و تنظیم قابل‌ویرایش کاربر مرزهای اعتماد جداگانه‌اند. سربرگ HTTP، مذاکرهٔ SOCKS، دامنه‌ها و رشته‌های گزارشِ ارسالی کلاینت قابل اعتماد نیستند. برنامه فقط به این دلیل که مقصد را کلاینت محلی فرستاده امن فرض نمی‌کند.

</div>

## Controls / کنترل‌ها

- **Safe listener binding:** HTTP and SOCKS default to `127.0.0.1`; an explicit per-listener RFC1918 IPv4 address is allowed for LAN use. `0.0.0.0`, public IPs, multicast/broadcast, and IPv6 are rejected. The dashboard always binds to `127.0.0.1`. / **اتصال امن شنونده:** HTTP و SOCKS به‌طور پیش‌فرض روی `127.0.0.1` هستند؛ برای LAN می‌توان IPv4 خصوصی RFC1918 مشخصی را جداگانه برای هر شنونده انتخاب کرد. `0.0.0.0`، IP عمومی، multicast/broadcast و IPv6 رد می‌شوند. داشبورد همیشه به `127.0.0.1` متصل است.
- **Local UI access:** a per-run token, host/origin checks, no permissive CORS, and no API credentials in browser storage. / **دسترسی رابط محلی:** توکن برای هر اجرا، بررسی Host/Origin، نبود CORS باز و نبود اطلاعات ورود API در حافظهٔ مرورگر.
- **Secret handling:** API responses redact passwords. Windows persistence uses DPAPI for the current user; other builds keep passwords in memory only. / **مدیریت راز:** پاسخ API گذرواژه‌ها را حذف می‌کند. ذخیرهٔ ویندوز از DPAPI کاربر فعلی استفاده می‌کند؛ نسخه‌های دیگر گذرواژه را فقط در حافظه نگه می‌دارند.
- **Log minimization:** recent events are visible in the desktop window and may optionally be persisted as local JSONL; records omit URL path/query, payload, cookie, authorization, and saved-password values, but include client IP and destination host/port. / **کمینه‌سازی گزارش:** رخدادهای اخیر در پنجرهٔ دسکتاپ دیده می‌شوند و در صورت انتخاب می‌توانند به JSONL محلی ذخیره شوند؛ مسیر/Query URL، payload، کوکی، Authorization و گذرواژهٔ ذخیره‌شده ثبت نمی‌شوند، اما IP کلاینت و میزبان/درگاه مقصد ثبت می‌شوند.
- **Configuration writes:** validation, temporary-file write, `fsync`, atomic replacement. / **نوشتن تنظیمات:** اعتبارسنجی، فایل موقت، `fsync` و جایگزینی اتمی.
- **Resource bounds:** finite request-header size, bounded event history, capped JSON API request body, and rotating optional logs. / **محدودیت منابع:** سقف اندازهٔ سربرگ، تاریخچهٔ رویداد محدود، سقف بدنهٔ JSON API و گزارش چرخشی اختیاری.

## Known limitations / محدودیت‌های شناخته‌شده

**English.** A proxy is a powerful network capability. With the default loopback bind, processes on the same computer can usually connect; with an explicit private-LAN bind, other reachable devices can connect subject to routing and firewall policy. Client authentication can reduce casual/unauthorized use, but is not a security boundary against a hostile process under the same account, and HTTP Basic/SOCKS5 credentials plus client-to-proxy traffic are not encrypted on the LAN. Use only trusted networks, enable authentication, and restrict inbound access in the OS firewall. DNS behavior follows the selected direct/upstream route.

<div dir="rtl">

**فارسی.** پروکسی توان شبکه‌ای قدرتمندی است. با پیش‌فرض Loopback، معمولاً فرایندهای همین رایانه می‌توانند وصل شوند؛ با IP خصوصی LAN که کاربر انتخاب کرده باشد، دستگاه‌های دیگر نیز در صورت دسترسی مسیریابی و عبور از فایروال متصل می‌شوند. احراز هویت استفادهٔ اتفاقی/غیرمجاز را کم می‌کند، اما در برابر فرایند مخرب زیر همان حساب مرز امنیتی نیست؛ اطلاعات ورود HTTP Basic/SOCKS5 و ترافیک کلاینت تا پروکسی در LAN رمزگذاری نمی‌شوند. فقط در شبکهٔ مورداعتماد استفاده کنید، احراز هویت را فعال کنید و دسترسی ورودی را در فایروال سیستم‌عامل محدود کنید. رفتار DNS تابع مسیر مستقیم/بالادست انتخاب‌شده است.

</div>

**English.** This release does not provide SOCKS UDP/BIND, a full Privoxy rules engine, full 3proxy feature parity, TLS inspection, DoH, a Windows service, wildcard/public-IP listeners, IPv6 listeners, or a public-Internet access mode. Trusted-LAN access is available only by explicitly selecting a specific RFC1918 IPv4 address; authentication is off by default and the user must configure firewall restrictions. A signed Windows executable, code-signing verification, and clean Windows 10/11 release audit are not yet claimed.

<div dir="rtl">

**فارسی.** این نسخهٔ اولیه SOCKS UDP/BIND، موتور کامل قواعد Privoxy، برابری کامل قابلیت‌های 3proxy، بازرسی TLS، DoH، سرویس ویندوز، شنوندهٔ Wildcard/IP عمومی، شنوندهٔ IPv6 یا دسترسی عمومی از اینترنت را ندارد. دسترسی LAN مورداعتماد فقط با انتخاب صریح IPv4 خصوصی RFC1918 مشخص ممکن است؛ احراز هویت به‌طور پیش‌فرض خاموش است و کاربر باید محدودیت فایروال را تنظیم کند. فایل اجرایی امضاشدهٔ ویندوز، بررسی امضای کد و ممیزی انتشار روی Windows 10/11 تمیز نیز هنوز ادعا نمی‌شوند.

</div>

## Temporary power request

The opt-in local desktop timer requests only Windows idle-sleep prevention. It never grants a connection, changes system-wide policy or overrides manual Sleep. Allow the timer to expire or cancel it when the laptop is no longer in use.

Windows desktop no-auth LAN is explicitly confirmed per Start and admits only the attached hardware interface's verified private subnet before protocol processing. Unknown/virtual interfaces or broadly scoped (prefix shorter than /16) networks fail closed. The browser fallback does not authorize this mode. It does not imply TLS or trusted device identities; use authentication on shared networks.
