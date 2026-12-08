# CyrusAsha_ProxyHub User Guide / راهنمای کاربر CyrusAsha_ProxyHub

> **Version / نسخه:** 0.1.0 · **Windows-first / اولویت ویندوز** · **Loopback by default / پیش‌فرض Loopback**

## 1. Before you start / پیش از شروع

**English.** Use the portable executable from a trusted GitHub Release. The repository's release workflow builds the artifact when a `v*` tag is published; until then, the source code is not itself a downloadable Windows `.exe`. No administrator privileges, installer, Python, Node.js, or system service are required to run a packaged Windows executable.

<div dir="rtl">

**فارسی.** فایل اجرایی قابل‌حمل را از انتشار معتبر GitHub دریافت کنید. گردش‌کار انتشار، پس از Push تگ `v*` خروجی می‌سازد؛ تا آن زمان خود سورس، فایل `.exe` آمادهٔ دانلود نیست. برای اجرای فایل بسته‌بندی‌شدهٔ ویندوز دسترسی مدیر، نصب‌کننده، Python، Node.js یا سرویس سیستمی لازم نیست.

</div>

**English.** ProxyHub uses a browser already available on the computer to display its local dashboard. The dashboard is never hosted on the Internet. Proxy listeners are loopback-only by default; LAN access requires an explicit private IPv4 bind for a specific listener. The app does not bind to all interfaces or change firewall rules. If a security prompt appears, verify the executable and release checksum before deciding what to do.

<div dir="rtl">

**فارسی.** ProxyHub برای نمایش داشبورد محلی از مرورگری استفاده می‌کند که از قبل روی رایانه هست. داشبورد هیچ‌وقت روی اینترنت میزبانی نمی‌شود. شنونده‌های پروکسی به‌طور پیش‌فرض فقط Loopback هستند؛ دسترسی LAN به انتخاب صریح IPv4 خصوصی برای شنونده‌ای مشخص نیاز دارد. برنامه به همهٔ رابط‌ها Bind نمی‌شود و قواعد فایروال را تغییر نمی‌دهد. اگر هشدار امنیتی دیدید، پیش از تصمیم‌گیری فایل اجرایی و چک‌سام انتشار را بررسی کنید.

</div>

## 2. First launch / اجرای نخست

**English.** Double-click `CyrusAsha_ProxyHub-Windows-x64.exe`. It starts two proxy listeners with loopback-only defaults and opens `http://127.0.0.1:9090/` in the default browser. The dashboard always remains on loopback, even when a proxy listener is configured for LAN access. If dashboard port 9090 is already occupied, ProxyHub tries the next available local port and records that choice in its configuration. If a proxy cannot bind to its configured IP/port, that listener reports the operating-system error in the dashboard; verify the IP belongs to this computer and that the port is free.

<div dir="rtl">

**فارسی.** روی `CyrusAsha_ProxyHub-Windows-x64.exe` دوبار کلیک کنید. دو شنوندهٔ پروکسی با پیش‌فرض Loopback شروع می‌شوند و `http://127.0.0.1:9090/` در مرورگر پیش‌فرض باز می‌شود. داشبورد حتی وقتی شنوندهٔ پروکسی برای LAN تنظیم شده باشد، همیشه فقط روی Loopback می‌ماند. اگر درگاه داشبورد ۹۰۹۰ اشغال باشد، ProxyHub درگاه محلی آزاد بعدی را امتحان و انتخاب را در تنظیمات ثبت می‌کند. اگر شنونده نتواند به IP/درگاه تنظیم‌شده متصل شود، خطای سیستم‌عامل در داشبورد نمایش داده می‌شود؛ مطمئن شوید IP روی همین رایانه تنظیم است و درگاه آزاد است.

</div>

**English.** Default endpoints are `HTTP 127.0.0.1:8118` and `SOCKS 127.0.0.1:1080`. They are reachable only from this computer unless you explicitly set a private bind IP under **Proxy listeners**. No Windows proxy setting is changed automatically, so unrelated applications keep their existing network behavior.

<div dir="rtl">

**فارسی.** نقاط اتصال پیش‌فرض `HTTP 127.0.0.1:8118` و `SOCKS 127.0.0.1:1080` هستند و فقط روی همین رایانه دسترس‌پذیرند، مگر آن‌که در **Proxy listeners** یک IP خصوصی برای شنونده انتخاب کنید. تنظیم پروکسی ویندوز خودکار تغییر نمی‌کند؛ بنابراین برنامه‌های دیگر رفتار شبکهٔ قبلی خود را حفظ می‌کنند.

</div>

<a id="optional-lan-access"></a>

### Optional LAN access / دسترسی LAN (اختیاری)

**English.** To let another device use one of the proxies:

1. Find the **private IPv4 address assigned to the computer running ProxyHub** in Windows network settings. It must be one of that computer's own addresses, in the private `10.0.0.0/8`, `172.16.0.0/12`, or `192.168.0.0/16` ranges. A value such as `192.168.1.1` is valid only if it belongs to this computer; it is often the router's address.
2. In **Proxy listeners**, enter that IP in the listener's **Listen IP address** field, set a port, and save. For example, if the ProxyHub computer owns `172.16.2.136`, an HTTP listener can use IP `172.16.2.136` and port `34567`. Use `127.0.0.1` to restore local-only access. `0.0.0.0`, hostnames, public IPs, and IPv6 addresses are not accepted.
3. On the **other device**, configure its HTTP or SOCKS proxy host as the ProxyHub computer's address and use the port shown in the dashboard. In the example, enter host `172.16.2.136` and port `34567`. Do not enter `127.0.0.1` on the other device; there it refers to that other device itself.

HTTP and SOCKS listeners can use different addresses and ports. If the chosen IP is not assigned to the ProxyHub computer, the operating system rejects the bind; the listener stays stopped and its error appears in the dashboard. The dashboard itself always binds to `127.0.0.1` and cannot be opened from LAN devices. Changing a listener address affects inbound clients only; it does not select an outbound adapter or change VPN routing.

**Security.** Use LAN mode only on a trusted private network. Enable HTTP client authentication and SOCKS5 authentication, then configure the operating-system firewall to allow only the required listener ports and intended devices on a private network profile. ProxyHub never creates firewall rules; changing them may require administrator approval. Authentication helps prevent casual use but **does not encrypt** the client-to-proxy connection or its credentials. Do not expose a listener to guest/public Wi-Fi, the public Internet, or an untrusted network, and do not set up router port forwarding for it.

<div dir="rtl">

**فارسی.** برای استفادهٔ دستگاهی دیگر از یکی از پروکسی‌ها:

۱. **نشانی IPv4 خصوصیِ تنظیم‌شده روی رایانه‌ای که ProxyHub را اجرا می‌کند** پیدا کنید. این نشانی باید یکی از IPهای خود همان رایانه و در یکی از محدوده‌های خصوصی `10.0.0.0/8`، `172.16.0.0/12` یا `192.168.0.0/16` باشد. نشانی‌ای مثل `192.168.1.1` فقط وقتی معتبر است که متعلق به همین رایانه باشد؛ این نشانی اغلب IP روتر است.
۲. در **Proxy listeners**، آن IP را در فیلد **Listen IP address** شنونده وارد کنید، درگاه را تعیین و ذخیره کنید. برای نمونه، اگر IP رایانهٔ ProxyHub برابر `172.16.2.136` است، شنوندهٔ HTTP می‌تواند از IP `172.16.2.136` و درگاه `34567` استفاده کند. برای بازگشت به دسترسی فقط محلی، `127.0.0.1` را وارد کنید. `0.0.0.0`، نام میزبان، IP عمومی و IPv6 پذیرفته نمی‌شوند.
۳. در **دستگاه دیگر**، میزبان پروکسی HTTP یا SOCKS را برابر IP رایانهٔ ProxyHub و درگاه را برابر مقداری بگذارید که داشبورد نشان می‌دهد. در نمونه، میزبان `172.16.2.136` و درگاه `34567` است. در دستگاه دیگر `127.0.0.1` را وارد نکنید؛ آن نشانی به خود همان دستگاه اشاره می‌کند.

شنونده‌های HTTP و SOCKS می‌توانند IP و درگاه جداگانه داشته باشند. اگر IP انتخاب‌شده روی رایانهٔ ProxyHub تنظیم نشده باشد، سیستم‌عامل اتصال را رد می‌کند؛ شنونده متوقف می‌ماند و خطا در داشبورد نمایش داده می‌شود. خود داشبورد همیشه روی `127.0.0.1` است و از دستگاه LAN باز نمی‌شود. تغییر نشانی شنونده فقط روی کلاینت‌های ورودی اثر دارد و رابط خروجی یا مسیر VPN را انتخاب نمی‌کند.

**امنیت.** حالت LAN را فقط در شبکهٔ خصوصی و مورداعتماد به‌کار ببرید. احراز هویت کلاینت HTTP و SOCKS5 را فعال و سپس فایروال سیستم‌عامل را طوری تنظیم کنید که فقط درگاه‌های لازم و دستگاه‌های موردنظر در نمایهٔ شبکهٔ خصوصی مجاز باشند. ProxyHub قاعدهٔ فایروال ایجاد نمی‌کند؛ تغییر آن ممکن است تأیید مدیر سیستم بخواهد. احراز هویت استفادهٔ اتفاقی را کم می‌کند، اما اتصال کلاینت تا پروکسی و اطلاعات ورود را **رمزگذاری نمی‌کند**. شنونده را در Wi‑Fi مهمان/عمومی، اینترنت عمومی یا شبکهٔ نامطمئن در دسترس نگذارید و برای آن Port Forwarding روتر نسازید.

</div>

## 3. Use the HTTP proxy / استفاده از پروکسی HTTP

**English.** In the client app's proxy settings, choose an HTTP proxy and enter host `127.0.0.1`, port `8118` when the client runs on the same computer. A client on another device must use the ProxyHub computer's configured LAN address and port instead. HTTP requests are forwarded, and HTTPS uses the standard `CONNECT` tunnel. The tunnel passes encrypted bytes through; it does not decrypt TLS or inspect page contents.

<div dir="rtl">

**فارسی.** در تنظیم پروکسی برنامهٔ کلاینت، HTTP proxy را انتخاب کنید؛ اگر کلاینت روی همین رایانه است، میزبان `127.0.0.1` و درگاه `8118` را وارد کنید. کلاینتی که روی دستگاه دیگری است باید از IP شبکه و درگاهی استفاده کند که برای رایانهٔ ProxyHub تنظیم شده است. درخواست‌های HTTP عبور داده می‌شوند و HTTPS از تونل استاندارد `CONNECT` استفاده می‌کند. تونل فقط بایت‌های رمزگذاری‌شده را عبور می‌دهد و TLS یا محتوای صفحه را رمزگشایی/بازرسی نمی‌کند.

</div>

**English.** To require a local client username and password, open **Proxy listeners → HTTP → Require client authentication**, fill in both values, and save. Clients must send HTTP Basic proxy authentication. Credentials are not included in request logs and are protected with Windows DPAPI when saved on Windows.

<div dir="rtl">

**فارسی.** برای الزام نام کاربری و گذرواژهٔ کلاینت، به **Proxy listeners → HTTP → Require client authentication** بروید، هر دو مقدار را وارد و ذخیره کنید. کلاینت باید احراز هویت پروکسی HTTP Basic بفرستد. اطلاعات ورود در گزارش درخواست ثبت نمی‌شوند و هنگام ذخیره در ویندوز با DPAPI محافظت می‌شوند.

</div>

## 4. Use SOCKS / استفاده از SOCKS

**English.** In a browser or application on the ProxyHub computer that supports SOCKS, enter host `127.0.0.1` and port `1080`. A LAN client uses the ProxyHub computer's configured private IP and SOCKS port. The listener accepts SOCKS4, SOCKS4a, and SOCKS5 **TCP CONNECT**. SOCKS5 is recommended for new clients; SOCKS4 does not have the same username/password mechanism.

<div dir="rtl">

**فارسی.** در مرورگر یا برنامه‌ای روی رایانهٔ ProxyHub که SOCKS را پشتیبانی می‌کند، میزبان `127.0.0.1` و درگاه `1080` را وارد کنید. کلاینت LAN از IP خصوصی تنظیم‌شده برای رایانهٔ ProxyHub و درگاه SOCKS استفاده می‌کند. شنونده SOCKS4، SOCKS4a و **TCP CONNECT** در SOCKS5 را می‌پذیرد. برای کلاینت‌های جدید SOCKS5 پیشنهاد می‌شود؛ SOCKS4 سازوکار نام‌کاربری/گذرواژهٔ مشابهی ندارد.

</div>

**English.** To require SOCKS5 credentials, enable authentication under **Proxy listeners → SOCKS**, enter a username and password, then save. `UDP ASSOCIATE` and `BIND` are not supported by this alpha; use TCP CONNECT only.

<div dir="rtl">

**فارسی.** برای الزام اطلاعات ورود در SOCKS5، احراز هویت را در **Proxy listeners → SOCKS** روشن کنید، نام کاربری و گذرواژه را وارد و ذخیره کنید. این نسخهٔ اولیه `UDP ASSOCIATE` و `BIND` را پشتیبانی نمی‌کند؛ فقط TCP CONNECT قابل استفاده است.

</div>

## 5. Direct route, VPN, and upstream / مسیر مستقیم، VPN و بالادست

**English.** **Direct** is the default. ProxyHub creates regular operating-system network sockets; Windows selects the route, interface, and resolver. Therefore, when the operating system routes ordinary application traffic through a connected VPN, ProxyHub follows that route too. There is no VPN detector, adapter override, or promise to bypass a VPN's policy.

<div dir="rtl">

**فارسی.** حالت پیش‌فرض **Direct** است. ProxyHub سوکت شبکهٔ عادی سیستم‌عامل را می‌سازد و انتخاب مسیر، رابط و حل‌کننده با ویندوز است. بنابراین اگر سیستم‌عامل ترافیک عادی برنامه‌ها را از VPN متصل عبور دهد، ProxyHub هم همان مسیر را دنبال می‌کند. تشخیص‌گر VPN، اجبار کارت شبکه یا تضمینی برای عبور از سیاست VPN وجود ندارد.

</div>

**English.** To use an upstream service, open **Upstream route**, select **HTTP forward proxy** or **SOCKS5 upstream**, enter its host and port, and optionally enter credentials. Use **Test upstream** to check reachability/authentication. The test for an HTTP upstream attempts a CONNECT check to `example.com:443`; the SOCKS5 test checks proxy reachability and its authentication negotiation.

<div dir="rtl">

**فارسی.** برای استفاده از سرویس بالادست، بخش **Upstream route** را باز کنید، **HTTP forward proxy** یا **SOCKS5 upstream** را انتخاب و میزبان و درگاه را وارد کنید؛ اطلاعات ورود اختیاری است. با **Test upstream** دسترسی/احراز هویت را بسنجید. آزمون بالادست HTTP یک درخواست CONNECT به `example.com:443` می‌فرستد؛ آزمون SOCKS5 دسترسی و مذاکرهٔ احراز هویت را بررسی می‌کند.

</div>

**English.** The bypass list is one hostname per line. A rule for `example.com` matches both `example.com` and its subdomains; matching hosts connect directly rather than through the configured upstream. It is a hostname route exception, not a general per-URL routing language.

<div dir="rtl">

**فارسی.** در فهرست عبور مستقیم، هر خط یک نام میزبان است. قاعدهٔ `example.com` هم خود دامنه و هم زیر دامنه‌هایش را می‌گیرد؛ میزبان‌های منطبق مستقیماً وصل می‌شوند، نه از بالادست تعریف‌شده. این فقط استثنای مسیریابی میزبان است، نه زبان عمومی مسیریابی بر اساس URL.

</div>

## 6. Domain blocking / مسدودسازی دامنه

**English.** Enter one hostname per line in **Domain rules**. A rule blocks the exact hostname and its subdomains on HTTP, HTTPS CONNECT, and SOCKS destinations. The rule does not inspect URL paths or encrypted HTTPS content, and it does not download or update a third-party blocklist.

<div dir="rtl">

**فارسی.** در **Domain rules** در هر خط یک نام میزبان بنویسید. قاعده، همان میزبان و زیر دامنه‌هایش را در مقصدهای HTTP، HTTPS CONNECT و SOCKS می‌بندد. قاعده مسیر URL یا محتوای رمزگذاری‌شدهٔ HTTPS را نمی‌خواند و فهرست شخص ثالثی را دانلود یا به‌روزرسانی نمی‌کند.

</div>

**English.** A blocked HTTP request receives `403 Forbidden`; a SOCKS request is refused. Both outcomes appear in the live logs. Remove the domain from the list and save to allow it again.

<div dir="rtl">

**فارسی.** درخواست HTTP مسدودشده پاسخ `403 Forbidden` می‌گیرد و درخواست SOCKS رد می‌شود. هر دو نتیجه در گزارش زنده دیده می‌شوند. برای مجازکردن دوباره، دامنه را از فهرست حذف و ذخیره کنید.

</div>

## 7. Live logs / گزارش زنده

**English.** The **Live logs** view receives records from both proxy listeners. Filter by level or protocol, search method/host/status, and export the visible filtered records as JSONL or CSV. Use **Clear** to erase the in-memory event buffer; this does not delete the optional rotating log files.

<div dir="rtl">

**فارسی.** نمای **Live logs** رویدادهای هر دو شنونده را دریافت می‌کند. بر اساس سطح یا پروتکل فیلتر کنید، روش/میزبان/وضعیت را جست‌وجو کنید و رکوردهای فیلترشدهٔ قابل مشاهده را JSONL یا CSV بگیرید. با **Clear** بافر رویداد حافظه پاک می‌شود؛ فایل‌های چرخشی اختیاری حذف نمی‌شوند.

</div>

**English.** The logger records host and port, not the full URL. It omits query strings, request/response bodies, proxy passwords, and upstream authorization headers. Optional JSONL retention is configured in **Settings & about** and stored under `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\`.

<div dir="rtl">

**فارسی.** گزارش‌گر میزبان و درگاه را ثبت می‌کند، نه URL کامل را. رشته‌های Query، بدنهٔ درخواست/پاسخ، گذرواژهٔ پروکسی و سربرگ Authorization بالادست حذف می‌شوند. نگه‌داری اختیاری JSONL در **Settings & about** تنظیم می‌شود و زیر `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\` قرار می‌گیرد.

</div>

## 8. Configuration, secrets, and shutdown / تنظیمات، اطلاعات ورود و خروج

**English.** The Windows configuration file is `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json`. It is human-readable except that saved passwords are DPAPI-protected blobs. The dashboard masks passwords; leave a password field blank to keep the saved value, or tick **Clear the saved password** to remove it. If the app cannot decrypt a credential (for example, after moving the config to a different Windows user), disable authentication or enter the credential again.

<div dir="rtl">

**فارسی.** فایل تنظیمات ویندوز `%LOCALAPPDATA%\CyrusAsha\ProxyHub\config.json` است. فایل خواناست، به‌جز گذرواژه‌های ذخیره‌شده که به شکل دادهٔ محافظت‌شدهٔ DPAPI هستند. داشبورد گذرواژه را پنهان می‌کند؛ برای حفظ مقدار قبلی، فیلد را خالی بگذارید و برای حذف آن گزینهٔ **Clear the saved password** را بزنید. اگر برنامه نتواند اطلاعات ورود را رمزگشایی کند (مثلاً فایل به کاربر ویندوز دیگری منتقل شده باشد)، احراز هویت را خاموش کنید یا گذرواژه را دوباره وارد کنید.

</div>

**English.** Use **Quit ProxyHub** to stop the dashboard and listeners cleanly. Closing only the browser tab does not stop the local process; launch the dashboard again in the browser if needed, or use the Quit button before closing the app.

<div dir="rtl">

**فارسی.** برای توقف تمیز داشبورد و شنونده‌ها از **Quit ProxyHub** استفاده کنید. بستن زبانهٔ مرورگر به‌تنهایی فرایند محلی را متوقف نمی‌کند؛ در صورت نیاز داشبورد را دوباره در مرورگر باز کنید یا پیش از پایان کار دکمهٔ خروج را بزنید.

</div>

## 9. Troubleshooting / عیب‌یابی

| Symptom / نشانه | English | فارسی |
|---|---|---|
| Dashboard does not open / داشبورد باز نمی‌شود | Try `http://127.0.0.1:9090/`; check `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\startup.log`. If 9090 is busy, the app may select a nearby port. | `http://127.0.0.1:9090/` را امتحان کنید و `%LOCALAPPDATA%\CyrusAsha\ProxyHub\logs\startup.log` را ببینید. اگر ۹۰۹۰ اشغال باشد برنامه ممکن است درگاه محلی نزدیک دیگری انتخاب کند. |
| Listener is offline / شنونده آفلاین است | Check the error tooltip. Confirm the bind IP is assigned to this computer and choose a free port above 1023. Save to retry. | راهنمای خطا را ببینید. مطمئن شوید IP شنونده روی همین رایانه تنظیم است و درگاهی آزاد بالاتر از ۱۰۲۳ انتخاب کنید؛ سپس دوباره ذخیره کنید. |
| Another LAN device cannot connect / دستگاه LAN متصل نمی‌شود | Use the ProxyHub computer's private IP and configured port (not `127.0.0.1` on the client); verify both devices can reach the same private network, the listener is running, and the OS firewall allows only the intended clients on the private profile. | از IP خصوصی رایانهٔ ProxyHub و درگاه تنظیم‌شده استفاده کنید (نه `127.0.0.1` روی کلاینت)؛ دسترسی هر دو دستگاه به همان شبکهٔ خصوصی، فعال‌بودن شنونده و مجازبودن کلاینت موردنظر در فایروال/نمایهٔ خصوصی را بررسی کنید. |
| Cannot reach a website / سایت در دسترس نیست | Verify the client proxy host/port, DNS, VPN route/policy, destination availability, and optional upstream credentials. | میزبان/درگاه کلاینت، DNS، مسیر/سیاست VPN، دسترسی مقصد و اطلاعات بالادست اختیاری را بررسی کنید. |
| SOCKS client refuses to connect / کلاینت SOCKS اتصال را رد می‌کند | Select SOCKS5 (or SOCKS4/4a) on port 1080. UDP and BIND are not supported. If authentication is enabled, supply the SOCKS5 credentials. | SOCKS5 (یا SOCKS4/4a) را روی درگاه ۱۰۸۰ انتخاب کنید. UDP و BIND پشتیبانی نمی‌شوند. اگر احراز هویت روشن است اطلاعات SOCKS5 را وارد کنید. |
| SmartScreen warning / هشدار SmartScreen | Verify the source and checksum. Do not disable Windows security globally just to run an unfamiliar binary. | منبع و چک‌سام را بررسی کنید. فقط برای اجرای فایل ناشناس، امنیت ویندوز را به‌طور سراسری خاموش نکنید. |

## 10. Feature boundary / مرز قابلیت‌ها

**English.** This alpha is not Privoxy or 3proxy, does not ship their binaries, and is not a drop-in replacement. It lacks Privoxy actions/regex/content rewriting/ad-block presets, 3proxy FTP/UDP/BIND/port mapping, SOCKS UDP, TLS interception, DoH, global system-proxy automation, and Windows service/tray integration. These are future design targets only when implemented, independently tested, and clearly enabled by the user.

<div dir="rtl">

**فارسی.** این نسخهٔ اولیه خودِ Privoxy یا 3proxy نیست، باینری آن‌ها را همراه ندارد و جایگزین مستقیمشان محسوب نمی‌شود. قواعد/Regex/بازنویسی محتوا/فهرست تبلیغ Privoxy، FTP/UDP/BIND/نگاشت پورت 3proxy، SOCKS UDP، رهگیری TLS، DoH، خودکارسازی پروکسی سراسری سیستم و یکپارچگی سرویس/Tray ویندوز را ندارد. این موارد فقط هدف طراحی آینده‌اند و باید پیش از ادعا، پیاده‌سازی، مستقل آزموده و با انتخاب روشن کاربر فعال شوند.

</div>
