# Security Release Checklist / فهرست امنیت انتشار

| Check / بررسی | Required evidence / مدرک لازم |
|---|---|
| Proxy listeners default to `127.0.0.1`; optional LAN binding is a specific RFC1918 IPv4; dashboard always stays loopback / شنونده‌های پروکسی به‌طور پیش‌فرض روی `127.0.0.1` هستند؛ اتصال اختیاری LAN فقط به IPv4 خصوصی RFC1918 مشخص است و داشبورد همیشه Loopback می‌ماند | Automated default/selected-address bind tests, wildcard/public-IP rejection, and manual port inspection / آزمون اتصال پیش‌فرض و IP انتخابی، رد Wildcard/IP عمومی و بررسی دستی درگاه |
| LAN access warns about authentication, unencrypted client-to-proxy traffic, and firewall scope / هشدار LAN دربارهٔ احراز هویت، رمزگذاری‌نشدن مسیر کلاینت تا پروکسی و محدودیت فایروال | UI and bilingual guide review / بازبینی رابط و راهنمای دوزبانه |
| UI APIs require a fresh local token / API رابط توکن محلی تازه می‌خواهد | Unauthorized request test / آزمون درخواست بدون مجوز |
| Non-local `Host`/`Origin` is rejected / Host/Origin غیرمحلی رد می‌شود | Cross-origin request test / آزمون درخواست مبدأ دیگر |
| No CORS wildcard / بدون CORS عمومی | Static header review / بررسی ایستای سربرگ‌ها |
| Passwords absent from UI API and logs / گذرواژه از API و گزارش حذف است | Response, JSONL, CSV redaction tests / آزمون حذف راز از پاسخ، JSONL و CSV |
| Windows persisted passwords use DPAPI / گذرواژهٔ پایدار ویندوز با DPAPI است | Windows config round-trip test / آزمون رفت‌وبرگشت تنظیم در ویندوز |
| Config writes are atomic and validate ports/hosts / نوشتن اتمی و اعتبارسنجی درگاه/میزبان | Unit tests and interruption review / آزمون واحد و بازبینی قطع نوشتن |
| No global system changes / تغییر سراسری سیستم وجود ندارد | Clean-machine diff of proxy/registry/firewall/cert settings / مقایسهٔ پروکسی/Registry/فایروال/گواهی در سیستم تمیز |
| Packaged executable runs without language runtimes / فایل بسته‌بندی‌شده بدون Runtime زبان اجرا می‌شود | Clean Windows 10/11 VM with no Python/Node/Rust/Docker / ماشین مجازی تمیز بدون Python/Node/Rust/Docker |
| No URL paths, query values, payloads, cookies, authorization values, or saved passwords enter desktop events/logs / مسیر URL، Query، payload، کوکی، Authorization یا گذرواژهٔ ذخیره‌شده وارد رخدادها/گزارش دسکتاپ نمی‌شود | Proxy integration tests, native event formatting, JSONL export redaction / آزمون یکپارچهٔ پروکسی، قالب‌بندی رخداد بومی و حذف راز از JSONL |
| Desktop event history is bounded and local persistence is opt-in / تاریخچهٔ رخداد دسکتاپ محدود و ذخیرهٔ محلی اختیاری است | 300-row UI limit, bounded bus, rotation tests / سقف ۳۰۰ ردیف رابط، Bus محدود و آزمون چرخش فایل |
| Release artifact is checksummed and sourced from CI / خروجی انتشار چک‌سام و ساخت CI دارد | SHA-256 manifest and workflow run / مانیفست SHA-256 و اجرای workflow |
| Every bundled third-party component has a license notice / هر مؤلفهٔ ثالث مجوز دارد | Release notice audit / ممیزی اطلاعیهٔ انتشار |

**English.** A release is not security-reviewed until each applicable row has evidence. The existence of this checklist is not a certification.

<div dir="rtl">

**فارسی.** تا زمانی که برای هر ردیف قابل‌اعمال مدرک وجود نداشته باشد، انتشار از نظر امنیتی بازبینی‌شده محسوب نمی‌شود. وجود این فهرست به معنی گواهی امنیت نیست.

</div>

- Confirm Windows desktop no-auth LAN starts only after explicit trusted-network approval, then reject clients outside the verified private physical subnet before HTTP/SOCKS parsing. Browser UI and unknown interfaces must fail closed.
