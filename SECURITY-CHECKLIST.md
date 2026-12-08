# Security Release Checklist / فهرست امنیت انتشار

| Check / بررسی | Required evidence / مدرک لازم |
|---|---|
| All listeners bind to `127.0.0.1` / همهٔ شنونده‌ها روی `127.0.0.1` هستند | Automated bind test and manual port inspection / آزمون اتصال خودکار و بررسی دستی درگاه |
| UI APIs require a fresh local token / API رابط توکن محلی تازه می‌خواهد | Unauthorized request test / آزمون درخواست بدون مجوز |
| Non-local `Host`/`Origin` is rejected / Host/Origin غیرمحلی رد می‌شود | Cross-origin request test / آزمون درخواست مبدأ دیگر |
| No CORS wildcard / بدون CORS عمومی | Static header review / بررسی ایستای سربرگ‌ها |
| Passwords absent from UI API and logs / گذرواژه از API و گزارش حذف است | Response, JSONL, CSV redaction tests / آزمون حذف راز از پاسخ، JSONL و CSV |
| Windows persisted passwords use DPAPI / گذرواژهٔ پایدار ویندوز با DPAPI است | Windows config round-trip test / آزمون رفت‌وبرگشت تنظیم در ویندوز |
| Config writes are atomic and validate ports/hosts / نوشتن اتمی و اعتبارسنجی درگاه/میزبان | Unit tests and interruption review / آزمون واحد و بازبینی قطع نوشتن |
| No global system changes / تغییر سراسری سیستم وجود ندارد | Clean-machine diff of proxy/registry/firewall/cert settings / مقایسهٔ پروکسی/Registry/فایروال/گواهی در سیستم تمیز |
| Packaged executable runs without language runtimes / فایل بسته‌بندی‌شده بدون Runtime زبان اجرا می‌شود | Clean Windows 10/11 VM with no Python/Node/Rust/Docker / ماشین مجازی تمیز بدون Python/Node/Rust/Docker |
| No upstream payload or query values enter logs / payload و Query وارد گزارش نمی‌شوند | Proxy integration tests / آزمون یکپارچهٔ پروکسی |
| Release artifact is checksummed and sourced from CI / خروجی انتشار چک‌سام و ساخت CI دارد | SHA-256 manifest and workflow run / مانیفست SHA-256 و اجرای workflow |
| Every bundled third-party component has a license notice / هر مؤلفهٔ ثالث مجوز دارد | Release notice audit / ممیزی اطلاعیهٔ انتشار |

**English.** A release is not security-reviewed until each applicable row has evidence. The existence of this checklist is not a certification.

<div dir="rtl">

**فارسی.** تا زمانی که برای هر ردیف قابل‌اعمال مدرک وجود نداشته باشد، انتشار از نظر امنیتی بازبینی‌شده محسوب نمی‌شود. وجود این فهرست به معنی گواهی امنیت نیست.

</div>
