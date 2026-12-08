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

- **Loopback binding:** HTTP, SOCKS, and UI listen on `127.0.0.1`, not `0.0.0.0`. / **اتصال Loopback:** HTTP، SOCKS و رابط روی `127.0.0.1` هستند، نه `0.0.0.0`.
- **Local UI access:** a per-run token, host/origin checks, no permissive CORS, and no API credentials in browser storage. / **دسترسی رابط محلی:** توکن برای هر اجرا، بررسی Host/Origin، نبود CORS باز و نبود اطلاعات ورود API در حافظهٔ مرورگر.
- **Secret handling:** API responses redact passwords. Windows persistence uses DPAPI for the current user; other builds keep passwords in memory only. / **مدیریت راز:** پاسخ API گذرواژه‌ها را حذف می‌کند. ذخیرهٔ ویندوز از DPAPI کاربر فعلی استفاده می‌کند؛ نسخه‌های دیگر گذرواژه را فقط در حافظه نگه می‌دارند.
- **Log minimization:** no URL path/query, payload, cookie, or authorization values. / **کمینه‌سازی گزارش:** مسیر/Query URL، payload، کوکی یا مقدار Authorization ذخیره نمی‌شود.
- **Configuration writes:** validation, temporary-file write, `fsync`, atomic replacement. / **نوشتن تنظیمات:** اعتبارسنجی، فایل موقت، `fsync` و جایگزینی اتمی.
- **Resource bounds:** finite request-header size, bounded event history, capped JSON API request body, and rotating optional logs. / **محدودیت منابع:** سقف اندازهٔ سربرگ، تاریخچهٔ رویداد محدود، سقف بدنهٔ JSON API و گزارش چرخشی اختیاری.

## Known limitations / محدودیت‌های شناخته‌شده

**English.** A local proxy is a powerful network capability: any process running as the same Windows user can usually connect to a loopback port. Optional client authentication can reduce accidental use by ordinary proxy clients, but it is not a security boundary against a hostile process under the same account. Plain HTTP proxy traffic remains visible on the local network path unless protected by TLS to the destination or an encrypted upstream. DNS behavior follows the selected direct/upstream route.

<div dir="rtl">

**فارسی.** پروکسی محلی توان شبکه‌ای قدرتمندی است: معمولاً هر فرایندی زیر همان حساب ویندوز می‌تواند به درگاه Loopback وصل شود. احراز هویت اختیاری استفادهٔ ناخواسته توسط کلاینت‌های عادی را کم می‌کند، اما مرز امنیتی در برابر فرایند مخرب تحت همان حساب نیست. ترافیک HTTP ساده در مسیر شبکه قابل مشاهده است، مگر آن‌که مقصد TLS یا بالادست رمزگذاری‌شده باشد. رفتار DNS تابع مسیر مستقیم/بالادست انتخاب‌شده است.

</div>

**English.** This alpha does not provide SOCKS UDP/BIND, a full Privoxy rules engine, full 3proxy feature parity, TLS inspection, DoH, a Windows service, or public/LAN mode. A signed Windows executable, code-signing verification, and clean Windows 10/11 release audit are not yet claimed.

<div dir="rtl">

**فارسی.** این نسخهٔ اولیه SOCKS UDP/BIND، موتور کامل قواعد Privoxy، برابری کامل قابلیت‌های 3proxy، بازرسی TLS، DoH، سرویس ویندوز یا حالت عمومی/LAN ندارد. فایل اجرایی امضاشدهٔ ویندوز، بررسی امضای کد و ممیزی انتشار روی Windows 10/11 تمیز نیز هنوز ادعا نمی‌شوند.

</div>
