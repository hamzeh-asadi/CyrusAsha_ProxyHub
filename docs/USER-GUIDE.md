# CyrusAsha ProxyHub — User Guide / راهنمای کاربر

## Start using it / شروع استفاده

**English**

1. Run `CyrusAsha_ProxyHub-Windows-x64.exe`. A small native window opens and appears in the taskbar; no browser is needed.
2. Choose **HTTP** or **SOCKS5**. ProxyHub runs one listener at a time.
3. Enter one address in `IPv4:port` form and click **Start proxy**. Defaults are `127.0.0.1:8118` for HTTP and `127.0.0.1:1080` for SOCKS5.
4. In the app that should use the proxy, open its proxy/network settings and enter the same type, IP, and port. ProxyHub does not change Windows' system-wide proxy settings for you.

Minimize the window to keep the proxy running. **Stop proxy** stops the listener; exiting ProxyHub stops all listeners. Closing a browser has no effect because the Windows app does not use a browser window.

<div dir="rtl">

**فارسی**

۱. فایل `CyrusAsha_ProxyHub-Windows-x64.exe` را اجرا کنید. پنجرهٔ سادهٔ برنامه باز می‌شود و در Taskbar دیده خواهد شد؛ مرورگر لازم نیست.
۲. **HTTP** یا **SOCKS5** را انتخاب کنید. در هر لحظه فقط یک شنونده فعال است.
۳. یک نشانی با قالب `IPv4:port` وارد کنید و **Start proxy** را بزنید. پیش‌فرض HTTP برابر `127.0.0.1:8118` و پیش‌فرض SOCKS5 برابر `127.0.0.1:1080` است.
۴. در برنامه‌ای که می‌خواهید از پروکسی استفاده کند، تنظیمات شبکه/پروکسی را باز کنید و همان نوع، IP و درگاه را وارد کنید. ProxyHub تنظیم سراسری پروکسی ویندوز را خودکار تغییر نمی‌دهد.

پنجره را کوچک کنید تا پروکسی روشن بماند. **Stop proxy** شنونده را متوقف می‌کند؛ خروج از ProxyHub همهٔ شنونده‌ها را می‌بندد. بستن مرورگر اثری ندارد، چون برنامهٔ ویندوزی از پنجرهٔ مرورگر استفاده نمی‌کند.

</div>

## Change the listening IP / تغییر IP شنونده

**English.** The address is where client devices connect to this computer. Keep `127.0.0.1` for this computer only. To allow a device on your trusted LAN, enter the private IPv4 address already assigned to the computer running ProxyHub, for example `192.168.1.25:8118`. The address must belong to this computer; an address belonging to the router will not work. Use a free port from `1024` to `65535`. `0.0.0.0`, public IPs, hostnames, and IPv6 are not accepted.

If the proxy port is busy, ProxyHub shows an error instead of silently switching ports: client apps need to use the exact endpoint shown by ProxyHub. Enter another free port and start again. Also check that the IP is assigned to this computer. Changing this address affects **incoming clients only**; it does not select an outbound network adapter or change the VPN route.

<div dir="rtl">

**فارسی.** این نشانی مشخص می‌کند کلاینت‌ها از کجا به همین رایانه وصل شوند. برای استفاده فقط روی این رایانه، `127.0.0.1` را نگه دارید. برای اتصال دستگاهی در LAN مورداعتماد، IPv4 خصوصی‌ای را وارد کنید که از قبل روی رایانهٔ ProxyHub تنظیم شده است؛ برای نمونه `192.168.1.25:8118`. IP باید متعلق به همین رایانه باشد؛ IP روتر کار نمی‌کند. درگاهی آزاد بین `1024` تا `65535` انتخاب کنید. `0.0.0.0`، IP عمومی، نام میزبان و IPv6 پذیرفته نمی‌شوند.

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
| Another device cannot connect / دستگاه دیگر وصل نمی‌شود | Use the ProxyHub computer's private IP, not `127.0.0.1` on the other device. Check the listener status, same/reachable network, and the OS firewall. / از IP خصوصی رایانهٔ ProxyHub استفاده کنید، نه `127.0.0.1` روی دستگاه دیگر. وضعیت شنونده، دسترسی شبکه و فایروال را بررسی کنید. |
| A website still shows the same public IP / IP عمومی تغییر نکرده | This field only changes where clients connect. ProxyHub follows the existing system/VPN route and is not a VPN. / این فیلد فقط محل اتصال کلاینت را تغییر می‌دهد. ProxyHub از مسیر سیستم/VPN فعلی استفاده می‌کند و VPN نیست. |
| SmartScreen warning / هشدار SmartScreen | Verify the download source and release checksum. Do not disable Windows security globally. / منبع دانلود و چک‌سام انتشار را بررسی کنید؛ امنیت ویندوز را به‌طور سراسری خاموش نکنید. |

## Supported traffic / ترافیک پشتیبانی‌شده

HTTP forwarding and HTTPS `CONNECT` tunneling are supported. The SOCKS listener accepts SOCKS4/4a and SOCKS5 TCP `CONNECT`; SOCKS UDP, `BIND`, TLS interception, and full Privoxy/3proxy feature parity are not included. The HTTPS tunnel passes encrypted bytes through and does not decrypt page contents.
