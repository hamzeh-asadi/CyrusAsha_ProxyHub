# Contributing / مشارکت

## English

1. Read `docs/ARCHITECTURE.md`, `docs/USER-GUIDE.md`, `SECURITY.md`, and the supported-feature boundary before proposing behavior.
2. Keep the application standard-library-only at runtime. New UI libraries, CDNs, remote assets, and user-visible runtime prerequisites need an explicit architecture review.
3. Add a test for every protocol, config, privacy, or security behavior. Use loopback test servers; do not make tests depend on public proxy services or real user credentials.
4. Keep new UI labels, help text, validation messages, and warnings translated in English and Persian. Preserve the Persian RTL layout.
5. Do not change Windows global proxy settings, the firewall, DNS, certificates, VPNs, adapters, or system services implicitly.
6. Update the README and user guide when a feature boundary changes. Do not claim Privoxy/3proxy compatibility unless the relevant packaged behavior is tested.

Run locally:

```bash
python -m unittest discover -v
ruff check cyrusasha_proxyhub tests scripts launcher.py
node --check cyrusasha_proxyhub/web/app.js
```

## فارسی

۱. پیش از پیشنهاد رفتار جدید، `docs/ARCHITECTURE.md`، `docs/USER-GUIDE.md`، `SECURITY.md` و مرز قابلیت‌های پشتیبانی‌شده را بخوانید.

۲. برنامه را در زمان اجرا بدون وابستگی ثالث نگه دارید. کتابخانهٔ رابط، CDN، دارایی راه دور یا پیش‌نیاز جدید برای کاربر به بازبینی صریح معماری نیاز دارد.

۳. برای هر رفتار پروتکل، تنظیمات، حریم خصوصی یا امنیت آزمون اضافه کنید. از سرورهای Loopback آزمون استفاده کنید؛ آزمون‌ها را به سرویس پروکسی عمومی یا اطلاعات واقعی کاربر وابسته نکنید.

۴. برچسب، راهنما، خطای اعتبارسنجی و هشدار تازهٔ رابط را به انگلیسی و فارسی ترجمه کنید و چیدمان RTL فارسی را حفظ کنید.

۵. تنظیم سراسری پروکسی ویندوز، فایروال، DNS، گواهی، VPN، کارت شبکه یا سرویس سیستم را بی‌اجازه تغییر ندهید.

۶. با تغییر مرز قابلیت، README و راهنمای کاربر را هم اصلاح کنید. سازگاری Privoxy/3proxy را ادعا نکنید مگر رفتار بسته‌بندی‌شدهٔ مربوط آزموده شده باشد.

آزمون محلی:

```bash
python -m unittest discover -v
ruff check cyrusasha_proxyhub tests scripts launcher.py
node --check cyrusasha_proxyhub/web/app.js
```
