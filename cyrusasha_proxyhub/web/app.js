(() => {
  'use strict';

  const token = document.querySelector('meta[name="cyrusasha-session"]')?.content || '';
  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => Array.from(document.querySelectorAll(selector));
  const messages = {
    en: {
      'nav.workspace':'WORKSPACE','nav.dashboard':'Dashboard','nav.proxies':'Proxy listeners','nav.upstream':'Upstream route','nav.filtering':'Domain rules','nav.logs':'Live logs','nav.manage':'MANAGE','nav.settings':'Settings & about',
      'sidebar.onlyyou':'Dashboard is local only','sidebar.running':'Dashboard is running','sidebar.stopped':'Proxy listeners stopped','sidebar.partial':'One listener needs attention','sidebar.offline':'Dashboard offline',
      'top.localonly':'LOCAL DASHBOARD','action.save':'Save changes','action.configure':'Configure','action.viewall':'View all','action.route':'Route settings','action.testupstream':'Test upstream','action.clear':'Clear','action.cancel':'Cancel','action.start':'Start','action.stop':'Stop','action.saveok':'Settings saved. Listeners reloaded.','action.copied':'Endpoint copied.','action.copiedFallback':'Select and copy the endpoint manually.','action.cleared':'Log buffer cleared.','action.testing':'Checking upstream…','action.testok':'Upstream connection check passed.','action.testfail':'Upstream check failed.','action.quit':'Stopping ProxyHub…','action.error':'Something went wrong. Check the local log viewer.',
      'dash.eyebrow':'PRIVATE BY DEFAULT · POWERED BY YOUR ROUTE','dash.title':'Your laptop. Your route.<br><em>Your rules.</em>','dash.subtitle':'A local control room for HTTP and SOCKS traffic. Nothing is sent to a CyrusAsha cloud.','dash.metric.requests':'Requests observed','dash.metric.buffer':'In the current log buffer','dash.metric.minute':'Requests · last minute','dash.metric.live':'Live activity','dash.metric.errors':'Warnings & errors','dash.listeners.kicker':'PROXY ENDPOINTS','dash.listeners.title':'Proxy listeners','dash.requests':'requests','dash.activity.kicker':'TRAFFIC MONITOR','dash.activity.title':'Recent activity','dash.route.kicker':'OUTBOUND ROUTE','dash.route.direct':'Direct mode follows Windows\' active network route. If a VPN is connected and selected by Windows, its route is used automatically.',
      'status.starting':'Starting','status.online':'Running','status.offline':'Offline','status.stopped':'Stopped','status.error':'Needs attention','status.enabled':'Enabled','status.disabled':'Disabled',
      'proxy.forward':'Forward proxy','proxy.httpdesc':'Web requests and HTTPS CONNECT tunnels','proxy.socks4':'SOCKS4 / 4a / 5','proxy.socksdesc':'TCP CONNECT · optional username/password','proxy.endpoint':'PROXY ENDPOINT','proxy.captitle':'Implementation scope','proxy.caps':'This portable alpha provides native local HTTP/CONNECT and SOCKS4/4a/5 TCP CONNECT listeners. It does not ship Privoxy\'s action/filter engine or all 3proxy modules; see the guide for the supported subset.',
      'proxies.kicker':'LISTENERS · DEFAULT LOOPBACK','proxies.title':'Proxy listeners','proxies.subtitle':'Choose a bind IP and port for each listener. 127.0.0.1 is this device only; a computer\'s LAN IP lets other devices on that network connect. Changes restart the listeners immediately.',
      'field.bindaddress':'Listen IP address','field.listenport':'Listen port','field.proxytype':'Protocol','field.auth':'Require client authentication','field.username':'Username','field.password':'Password','field.clearpassword':'Clear the saved password','field.upstreamtype':'Upstream type','field.host':'Host / IP','field.port':'Port','field.usernameoptional':'Username (optional)','field.passwordoptional':'Password (optional)','field.timeout':'Connect timeout · seconds','field.bypass':'Bypass upstream for these domains',
      'hint.bindaddress':'Use a private IPv4 address assigned to this computer; 127.0.0.1 stays local.','hint.port':'Ports 1024+ · change the address to enable LAN access','hint.connect':'CONNECT tunnels TLS; it does not decrypt HTTPS.','hint.socks':'TCP CONNECT only; UDP ASSOCIATE and BIND are not included.','hint.authhttp':'Basic authentication for HTTP proxy clients','hint.authsocks':'Username/password is available to SOCKS5 clients',
      'security.noexposure':'LAN access depends on this bind IP','security.localtitle':'Proxy listeners are private by default','security.localcopy':'Listeners bind to 127.0.0.1 by default. Choose a private IPv4 address assigned to this computer to permit LAN clients; the dashboard stays loopback-only. Enable authentication and restrict the listener port with your firewall. ProxyHub never changes firewall rules.','security.lanTitle':'LAN access: authenticate and restrict the port','security.lanCopy':'Use only on a trusted LAN. Enable HTTP client authentication and SOCKS5 authentication, and use your OS firewall to allow only intended clients. ProxyHub never changes firewall rules. Client-to-proxy traffic and credentials are not encrypted; do not expose a listener to public or untrusted networks. The dashboard remains loopback-only.',
      'upstream.kicker':'OUTBOUND · SYSTEM ROUTING','upstream.title':'Where traffic goes','upstream.subtitle':'By default, ProxyHub opens ordinary operating-system sockets. Windows chooses the active interface and route.','upstream.mode':'ROUTE MODE','upstream.select':'Select an outbound route','upstream.direct':'Direct · use Windows route','upstream.localonly':'Proxy credentials stay in this user\'s profile','upstream.systemtitle':'System route = VPN-aware','upstream.systemcopy':'If Windows routes traffic through an active VPN, ProxyHub uses that route without changing VPN or adapter settings.','upstream.credentialsTitle':'Credential protection','upstream.credentialsCopy':'On Windows, saved passwords are protected with the current user\'s DPAPI. On other builds, credentials are session-only.','upstream.notvpnTitle':'Not a VPN','upstream.notvpnCopy':'ProxyHub does not create a tunnel by itself, bypass restrictions, or guarantee a specific route. It follows Windows networking and the upstream you configure.',
      'filter.kicker':'LOCAL POLICY · HOST MATCH','filter.title':'Domain rules','filter.subtitle':'Block a host and its subdomains on both local proxy listeners. Rules are local and editable here.','filter.blocklist':'BLOCK LIST','filter.editor':'Blocked domains','filter.entries':'One domain per line','filter.matchhint':'A rule for example.com also matches sub.example.com. No wildcards or URL paths.','filter.applies':'Applied to HTTP requests, CONNECT targets, and SOCKS destinations','filter.how':'HOW MATCHING WORKS','filter.simple':'Small rules.<br>Clear behavior.','filter.step1':'Enter a hostname such as <code>ads.example.com</code>.','filter.step2':'The exact host and all its subdomains are denied.','filter.step3':'A blocked request is recorded as HTTP 403 or a SOCKS refusal.','filter.scopeTitle':'Not a full Privoxy filter engine','filter.scopeCopy':'This alpha implements host-level blocking only. It does not inspect encrypted HTTPS contents or rewrite page content.','filter.rules':'rules',
      'logs.kicker':'OBSERVABILITY · REAL TIME','logs.title':'Live logs','logs.subtitle':'Structured local request events from both listeners. Query strings and credentials are not recorded.','logs.streaming':'STREAMING','logs.level':'Level','logs.alllevels':'All levels','logs.protocol':'Protocol','logs.allprotocols':'All protocols','logs.search':'Search','logs.time':'TIME','logs.method':'METHOD','logs.target':'TARGET','logs.status':'STATUS','logs.duration':'DURATION','logs.bytes':'BYTES','logs.empty':'No requests yet. Point a client at one of the local endpoints.','logs.retention':'Recent events stay in memory; optional JSONL rotation is available in Settings.','logs.privacy':'Log target fields contain host and port only. Request paths, query values, and proxy passwords are deliberately omitted.','logs.events':'events','logs.ms':'ms',
      'settings.kicker':'PREFERENCES · LOCAL DATA','settings.title':'Settings & about','settings.subtitle':'Tune the dashboard, event retention, and local diagnostics. Nothing is sent outside this device.','settings.interface':'INTERFACE','settings.display':'Display preferences','settings.language':'Language','settings.theme':'Theme','settings.dark':'Midnight · dark','settings.light':'Daylight · light','settings.openbrowser':'Open dashboard in default browser','settings.openbrowserhint':'Uses the browser already available on your device.','settings.logs':'LOGS & RETENTION','settings.storage':'Local event storage','settings.maxentries':'Maximum in-memory events','settings.inmemoryhint':'Oldest events are discarded when this limit is reached.','settings.persist':'Write rotating JSONL log files','settings.persistHint':'Stores request metadata in this user\'s profile; no payloads or query strings.',
      'about.summary':'A no-runtime-prerequisite Windows package target built with Python\'s standard library and a bundled executable. ProxyHub does not install services, change system proxy settings, or require administrator privileges.','about.guide':'Open quick guide','about.quit':'Quit ProxyHub','about.quitConfirm':'Quit CyrusAsha ProxyHub?','about.quitCopy':'The local dashboard and both proxy listeners will stop.','about.license':'Project code: MIT · Shared CyrusAsha artwork is credited in assets.','about.projectlicense':'Project MIT license','about.artworklicense':'CyrusAsha artwork notice','footer.local':'LOCAL SOFTWARE · NO TELEMETRY',
      'title.dashboard':'Dashboard','title.proxies':'Proxy listeners','title.upstream':'Upstream route','title.filtering':'Domain rules','title.logs':'Live logs','title.settings':'Settings & about',
      'toast.saved':'Settings saved. Proxy listeners have reloaded.','toast.error':'Could not save settings: ','toast.offline':'Local dashboard is not responding. Restart ProxyHub to continue.'
    },
    fa: {
      'nav.workspace':'فضای کاری','nav.dashboard':'داشبورد','nav.proxies':'شنونده‌های پروکسی','nav.upstream':'مسیر بالادست','nav.filtering':'قواعد دامنه','nav.logs':'گزارش زنده','nav.manage':'مدیریت','nav.settings':'تنظیمات و درباره','sidebar.onlyyou':'داشبورد فقط محلی است','sidebar.running':'داشبورد فعال است','sidebar.stopped':'شنونده‌های پروکسی متوقف‌اند','sidebar.partial':'یکی از شنونده‌ها نیاز به بررسی دارد','sidebar.offline':'داشبورد آفلاین است',
      'top.localonly':'داشبورد محلی','action.save':'ذخیرهٔ تغییرات','action.configure':'تنظیم','action.viewall':'مشاهدهٔ همه','action.route':'تنظیم مسیر','action.testupstream':'آزمون بالادست','action.clear':'پاک‌کردن','action.cancel':'انصراف','action.start':'شروع','action.stop':'توقف','action.saveok':'تنظیمات ذخیره و شنونده‌ها دوباره بارگذاری شدند.','action.copied':'نشانی کپی شد.','action.copiedFallback':'نشانی را انتخاب و دستی کپی کنید.','action.cleared':'بافر گزارش پاک شد.','action.testing':'در حال بررسی بالادست…','action.testok':'آزمون اتصال بالادست موفق بود.','action.testfail':'آزمون بالادست ناموفق بود.','action.quit':'در حال توقف ProxyHub…','action.error':'خطایی رخ داد. گزارش محلی را بررسی کنید.',
      'dash.eyebrow':'حریم خصوصی پیش‌فرض · استفاده از مسیر شبکهٔ شما','dash.title':'لپ‌تاپ شما. مسیر شما.<br><em>قواعد شما.</em>','dash.subtitle':'مرکز کنترل محلی برای ترافیک HTTP و SOCKS؛ هیچ داده‌ای به فضای ابری CyrusAsha فرستاده نمی‌شود.','dash.metric.requests':'درخواست‌های ثبت‌شده','dash.metric.buffer':'در بافر گزارش فعلی','dash.metric.minute':'درخواست در دقیقهٔ اخیر','dash.metric.live':'فعالیت زنده','dash.metric.errors':'هشدار و خطا','dash.listeners.kicker':'نقاط اتصال پروکسی','dash.listeners.title':'شنونده‌های پروکسی','dash.requests':'درخواست','dash.activity.kicker':'پایش ترافیک','dash.activity.title':'فعالیت اخیر','dash.route.kicker':'مسیر خروجی','dash.route.direct':'در حالت مستقیم، مسیر شبکهٔ فعال ویندوز استفاده می‌شود. اگر VPN متصل باشد و ویندوز آن را برای مسیر خروجی انتخاب کند، ترافیک نیز از همان مسیر می‌رود.',
      'status.starting':'در حال شروع','status.online':'فعال','status.offline':'آفلاین','status.stopped':'متوقف','status.error':'نیازمند بررسی','status.enabled':'روشن','status.disabled':'خاموش',
      'proxy.forward':'پروکسی عبوری','proxy.httpdesc':'درخواست‌های وب و تونل‌های HTTPS CONNECT','proxy.socks4':'SOCKS4 / 4a / 5','proxy.socksdesc':'اتصال TCP · نام‌کاربری/گذرواژه اختیاری','proxy.endpoint':'نقطهٔ اتصال پروکسی','proxy.captitle':'محدودهٔ پیاده‌سازی','proxy.caps':'این نسخهٔ قابل‌حمل، شنونده‌های HTTP/CONNECT و SOCKS4/4a/5 برای اتصال TCP را فراهم می‌کند. موتور قواعد Privoxy یا همهٔ ماژول‌های 3proxy را شامل نمی‌شود؛ محدودهٔ پشتیبانی را در راهنما ببینید.',
      'proxies.kicker':'شنونده‌ها · Loopback پیش‌فرض','proxies.title':'شنونده‌های پروکسی','proxies.subtitle':'برای هر شنونده IP و درگاه را انتخاب کنید. 127.0.0.1 فقط همین دستگاه را در دسترس می‌گذارد؛ IP خصوصی شبکهٔ همین رایانه امکان اتصال دستگاه‌های دیگر را فراهم می‌کند. تغییرات شنونده‌ها را دوباره راه‌اندازی می‌کند.',
      'field.bindaddress':'نشانی IP شنونده','field.listenport':'درگاه شنونده','field.proxytype':'پروتکل','field.auth':'الزام احراز هویت کلاینت','field.username':'نام کاربری','field.password':'گذرواژه','field.clearpassword':'پاک‌کردن گذرواژهٔ ذخیره‌شده','field.upstreamtype':'نوع بالادست','field.host':'میزبان / IP','field.port':'درگاه','field.usernameoptional':'نام کاربری (اختیاری)','field.passwordoptional':'گذرواژه (اختیاری)','field.timeout':'مهلت اتصال · ثانیه','field.bypass':'عبور مستقیم برای این دامنه‌ها',
      'hint.bindaddress':'یک IPv4 خصوصی تنظیم‌شده روی همین رایانه وارد کنید؛ 127.0.0.1 فقط محلی است.','hint.port':'درگاه‌های ۱۰۲۴ به بالا · تغییر IP دسترسی LAN را فعال می‌کند','hint.connect':'CONNECT فقط TLS را تونل می‌کند؛ HTTPS را رمزگشایی نمی‌کند.','hint.socks':'فقط TCP CONNECT؛ UDP ASSOCIATE و BIND پشتیبانی نمی‌شوند.','hint.authhttp':'احراز هویت Basic برای کلاینت‌های HTTP','hint.authsocks':'نام‌کاربری/گذرواژه برای SOCKS5 در دسترس است',
      'security.noexposure':'دسترسی LAN به IP شنونده بستگی دارد','security.localtitle':'شنونده‌ها به‌صورت پیش‌فرض خصوصی هستند','security.localcopy':'شنونده‌ها به‌طور پیش‌فرض روی 127.0.0.1 هستند. برای دسترسی LAN یک نشانی IPv4 خصوصی تنظیم‌شده روی همین رایانه انتخاب کنید؛ داشبورد همچنان فقط روی Loopback است. احراز هویت را فعال و درگاه شنونده را با فایروال محدود کنید. ProxyHub قواعد فایروال را تغییر نمی‌دهد.','security.lanTitle':'دسترسی LAN: احراز هویت و محدودکردن درگاه','security.lanCopy':'فقط در شبکهٔ مورد اعتماد استفاده کنید. احراز هویت HTTP و SOCKS5 را فعال کنید و با فایروال سیستم، دسترسی را به کلاینت‌های موردنظر محدود کنید. ProxyHub فایروال را تغییر نمی‌دهد. ترافیک و اطلاعات ورود میان کلاینت و پروکسی در LAN رمزگذاری نمی‌شوند؛ شنونده را در شبکهٔ عمومی یا نامطمئن در دسترس نگذارید. داشبورد فقط روی Loopback است.',
      'upstream.kicker':'خروجی · مسیریابی سیستم','upstream.title':'ترافیک به کجا می‌رود؟','upstream.subtitle':'در حالت پیش‌فرض، ProxyHub از سوکت‌های معمول سیستم‌عامل استفاده می‌کند. انتخاب رابط و مسیر شبکه با ویندوز است.','upstream.mode':'حالت مسیر','upstream.select':'مسیر خروجی را انتخاب کنید','upstream.direct':'مستقیم · مسیر ویندوز','upstream.localonly':'اطلاعات پروکسی فقط در پروفایل همین کاربر می‌ماند','upstream.systemtitle':'مسیر سیستم با VPN سازگار است','upstream.systemcopy':'اگر ویندوز ترافیک را از VPN فعال عبور دهد، ProxyHub نیز همان مسیر را استفاده می‌کند؛ تنظیمات VPN یا کارت شبکه تغییر نمی‌کند.','upstream.credentialsTitle':'محافظت از اطلاعات ورود','upstream.credentialsCopy':'در ویندوز، گذرواژه‌های ذخیره‌شده با DPAPI کاربر فعلی محافظت می‌شوند. در نسخه‌های دیگر فقط در حافظهٔ همان اجرا می‌مانند.','upstream.notvpnTitle':'این برنامه VPN نیست','upstream.notvpnCopy':'ProxyHub به‌تنهایی تونل ایجاد نمی‌کند، محدودیت‌ها را دور نمی‌زند و مسیر مشخصی را تضمین نمی‌کند؛ از مسیر ویندوز و بالادستی که تنظیم کرده‌اید پیروی می‌کند.',
      'filter.kicker':'سیاست محلی · تطبیق میزبان','filter.title':'قواعد دامنه','filter.subtitle':'یک میزبان و زیر دامنه‌هایش را در هر دو شنونده مسدود کنید. قواعد فقط محلی هستند و همین‌جا ویرایش می‌شوند.','filter.blocklist':'فهرست مسدود','filter.editor':'دامنه‌های مسدود','filter.entries':'در هر خط یک دامنه','filter.matchhint':'قاعدهٔ example.com زیر دامنهٔ sub.example.com را هم می‌گیرد. از ستاره و مسیر URL استفاده نکنید.','filter.applies':'روی HTTP، مقصدهای CONNECT و مقصدهای SOCKS اعمال می‌شود','filter.how':'روش تطبیق','filter.simple':'قاعده‌های ساده.<br>رفتار روشن.','filter.step1':'نام میزبان را وارد کنید؛ برای نمونه <code>ads.example.com</code>.','filter.step2':'خود میزبان و تمام زیر دامنه‌هایش رد می‌شوند.','filter.step3':'درخواست مسدودشده با HTTP 403 یا رد SOCKS ثبت می‌شود.','filter.scopeTitle':'جایگزین کامل موتور Privoxy نیست','filter.scopeCopy':'این نسخه فقط مسدودسازی بر اساس میزبان را دارد؛ محتوای HTTPS رمزگذاری‌شده را نمی‌خواند و محتوای صفحه را بازنویسی نمی‌کند.','filter.rules':'قاعده',
      'logs.kicker':'پایش · بلادرنگ','logs.title':'گزارش زنده','logs.subtitle':'رویدادهای ساختاریافتهٔ محلی از هر دو شنونده؛ رشتهٔ Query و اطلاعات ورود ثبت نمی‌شوند.','logs.streaming':'در حال دریافت','logs.level':'سطح','logs.alllevels':'همهٔ سطوح','logs.protocol':'پروتکل','logs.allprotocols':'همهٔ پروتکل‌ها','logs.search':'جست‌وجو','logs.time':'زمان','logs.method':'روش','logs.target':'مقصد','logs.status':'وضعیت','logs.duration':'مدت','logs.bytes':'بایت','logs.empty':'هنوز درخواستی نیست. یک کلاینت را به یکی از نقاط اتصال محلی وصل کنید.','logs.retention':'رویدادهای اخیر در حافظه می‌مانند؛ چرخش فایل JSONL در تنظیمات اختیاری است.','logs.privacy':'مقصد فقط میزبان و درگاه را نشان می‌دهد؛ مسیر، Query و گذرواژهٔ پروکسی عمداً حذف می‌شوند.','logs.events':'رویداد','logs.ms':'میلی‌ثانیه',
      'settings.kicker':'ترجیحات · دادهٔ محلی','settings.title':'تنظیمات و درباره','settings.subtitle':'رابط، نگه‌داری رویداد و گزارش محلی را تنظیم کنید. چیزی از این دستگاه بیرون نمی‌رود.','settings.interface':'رابط کاربری','settings.display':'ترجیحات نمایش','settings.language':'زبان','settings.theme':'تم','settings.dark':'نیمه‌شب · تیره','settings.light':'روشنایی روز · روشن','settings.openbrowser':'بازکردن داشبورد در مرورگر پیش‌فرض','settings.openbrowserhint':'از مرورگری استفاده می‌کند که از قبل روی دستگاه موجود است.','settings.logs':'گزارش و نگه‌داری','settings.storage':'ذخیره‌سازی رویداد محلی','settings.maxentries':'بیشینهٔ رویدادهای حافظه','settings.inmemoryhint':'با رسیدن به سقف، رویدادهای قدیمی حذف می‌شوند.','settings.persist':'نوشتن فایل‌های چرخشی JSONL','settings.persistHint':'فرادادهٔ درخواست را در پروفایل کاربر ذخیره می‌کند؛ بدون بدنه یا Query.',
      'about.summary':'بستهٔ ویندوزیِ بدون نیاز به Runtime از کتابخانهٔ استاندارد Python و یک فایل اجرایی بسته‌بندی‌شده استفاده می‌کند. ProxyHub سرویس نصب نمی‌کند، تنظیم پروکسی سیستم را تغییر نمی‌دهد و به دسترسی مدیر نیاز ندارد.','about.guide':'بازکردن راهنمای سریع','about.quit':'خروج از ProxyHub','about.quitConfirm':'از CyrusAsha ProxyHub خارج شوید؟','about.quitCopy':'داشبورد محلی و هر دو شنوندهٔ پروکسی متوقف می‌شوند.','about.license':'کد پروژه: MIT · نشان مشترک CyrusAsha در پوشهٔ assets ذکر شده است.','about.projectlicense':'مجوز MIT پروژه','about.artworklicense':'اطلاعیهٔ مجوز نشان CyrusAsha','footer.local':'نرم‌افزار محلی · بدون تله‌متری',
      'title.dashboard':'داشبورد','title.proxies':'شنونده‌های پروکسی','title.upstream':'مسیر بالادست','title.filtering':'قواعد دامنه','title.logs':'گزارش زنده','title.settings':'تنظیمات و درباره','toast.saved':'تنظیمات ذخیره شد و شنونده‌ها دوباره راه‌اندازی شدند.','toast.error':'ذخیرهٔ تنظیمات ممکن نشد: ','toast.offline':'داشبورد محلی پاسخ نمی‌دهد. برای ادامه ProxyHub را دوباره اجرا کنید.'
    }
  };

  let language = 'en';
  let state = null;
  let eventSource = null;
  let events = new Map();
  let renderTimer = null;
  const titleKeys = {dashboard:'title.dashboard',proxies:'title.proxies',upstream:'title.upstream',filtering:'title.filtering',logs:'title.logs',settings:'title.settings'};

  function t(key) { return messages[language]?.[key] ?? messages.en[key] ?? key; }
  function setLanguage(value) {
    language = value === 'fa' ? 'fa' : 'en';
    document.documentElement.lang = language;
    document.documentElement.dir = language === 'fa' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-i18n]').forEach((element) => {
      const key = element.getAttribute('data-i18n');
      if (messages[language][key] !== undefined) element.textContent = messages[language][key];
    });
    document.querySelectorAll('[data-i18n-html]').forEach((element) => {
      const key = element.getAttribute('data-i18n-html');
      if (messages[language][key] !== undefined) element.innerHTML = messages[language][key];
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach((element) => {
      const key = element.getAttribute('data-i18n-placeholder');
      if (messages[language][key] !== undefined) element.setAttribute('placeholder', messages[language][key]);
    });
    $('#language-toggle').textContent = language === 'en' ? 'فا' : 'EN';
    document.title = `CyrusAsha ProxyHub · ${t(titleKeys[activePage()] || 'title.dashboard')}`;
    updateRuleCount();
    renderStatus();
    renderLogs();
    renderRecent();
  }

  function activePage() { return $('.page.active')?.id.replace('page-', '') || 'dashboard'; }
  function showPage(page) {
    if (!titleKeys[page]) return;
    $$('.page').forEach((node) => node.classList.toggle('active', node.id === `page-${page}`));
    $$('.nav-item').forEach((node) => node.classList.toggle('active', node.dataset.page === page));
    $('#page-title').textContent = t(titleKeys[page]);
    document.title = `CyrusAsha ProxyHub · ${t(titleKeys[page])}`;
    if (page === 'logs') renderLogs();
    window.scrollTo({top:0,behavior:'smooth'});
  }

  async function api(path, options = {}) {
    const headers = new Headers(options.headers || {});
    headers.set('X-CyrusAsha-Token', token);
    if (options.body && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json');
    const response = await fetch(path, {...options, headers, cache:'no-store', credentials:'omit'});
    let data = {};
    try { data = await response.json(); } catch { /* empty response */ }
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    return data;
  }

  function showToast(text, kind = '') {
    const item = document.createElement('div');
    item.className = `toast ${kind}`;
    item.textContent = text;
    $('#toast-stack').append(item);
    window.setTimeout(() => item.remove(), 3900);
  }

  function setPageFromNavigation(event) {
    const nav = event.target.closest('[data-page]');
    if (nav) showPage(nav.dataset.page);
    const go = event.target.closest('[data-go]');
    if (go) showPage(go.dataset.go);
  }

  function fillForm(config) {
    $('#ui-language').value = config.ui.language || 'en';
    $('#ui-theme').value = config.ui.theme || 'dark';
    $('#ui-open-browser').checked = !!config.ui.openBrowser;
    $('#http-enabled').checked = !!config.proxies.http.enabled;
    $('#http-bind-address').value = config.proxies.http.bindAddress || '127.0.0.1';
    $('#http-port').value = config.proxies.http.port;
    $('#http-auth').checked = !!config.proxies.http.authEnabled;
    $('#http-username').value = config.proxies.http.username || '';
    $('#http-password').value = '';
    $('#http-password-state').textContent = config.proxies.http.passwordSet ? (language === 'fa' ? 'گذرواژه در این اجرا/پروفایل ذخیره است؛ برای تغییر وارد کنید.' : 'A password is stored; enter a new one to replace it.') : '';
    $('#http-clear-password').checked = false;
    $('#http-clear-password').closest('.clear-secret').classList.toggle('visible', !!config.proxies.http.passwordSet);
    $('#socks-enabled').checked = !!config.proxies.socks5.enabled;
    $('#socks-bind-address').value = config.proxies.socks5.bindAddress || '127.0.0.1';
    $('#socks-port').value = config.proxies.socks5.port;
    $('#socks-auth').checked = !!config.proxies.socks5.authEnabled;
    $('#socks-username').value = config.proxies.socks5.username || '';
    $('#socks-password').value = '';
    $('#socks-password-state').textContent = config.proxies.socks5.passwordSet ? (language === 'fa' ? 'گذرواژه در این اجرا/پروفایل ذخیره است؛ برای تغییر وارد کنید.' : 'A password is stored; enter a new one to replace it.') : '';
    $('#socks-clear-password').checked = false;
    $('#socks-clear-password').closest('.clear-secret').classList.toggle('visible', !!config.proxies.socks5.passwordSet);
    $('#upstream-type').value = config.upstream.type || 'direct';
    $('#upstream-host').value = config.upstream.host || '';
    $('#upstream-port').value = config.upstream.port || 8080;
    $('#upstream-username').value = config.upstream.username || '';
    $('#upstream-password').value = '';
    $('#upstream-password-state').textContent = config.upstream.passwordSet ? (language === 'fa' ? 'گذرواژه ذخیره است؛ برای تغییر، مقدار تازه وارد کنید.' : 'A password is stored; enter a new one to replace it.') : '';
    $('#upstream-clear-password').checked = false;
    $('#upstream-clear-password').closest('.clear-secret').classList.toggle('visible', !!config.upstream.passwordSet);
    $('#upstream-timeout').value = config.upstream.timeoutSeconds || 12;
    $('#bypass-domains').value = (config.upstream.bypassDomains || []).join('\n');
    $('#blocked-domains').value = (config.filter.blockedDomains || []).join('\n');
    $('#log-max-entries').value = String(config.logging.maxEntries || 10000);
    $('#log-persist').checked = !!config.logging.persistToFile;
    syncSections();
    applyTheme(config.ui.theme || 'dark');
    updateRuleCount();
  }

  function syncSections() {
    $('#http-credentials').classList.toggle('hidden', !$('#http-auth').checked);
    $('#socks-credentials').classList.toggle('hidden', !$('#socks-auth').checked);
    $('#upstream-fields').classList.toggle('hidden', $('#upstream-type').value === 'direct');
  }

  function makeConfig() {
    return {
      ui:{port:state?.config?.ui?.port || 9090,language:$('#ui-language').value,theme:$('#ui-theme').value,openBrowser:$('#ui-open-browser').checked},
      proxies:{
        http:{enabled:$('#http-enabled').checked,bindAddress:$('#http-bind-address').value.trim(),port:Number($('#http-port').value),authEnabled:$('#http-auth').checked,username:$('#http-username').value.trim(),password:$('#http-password').value,clearPassword:$('#http-clear-password').checked},
        socks5:{enabled:$('#socks-enabled').checked,bindAddress:$('#socks-bind-address').value.trim(),port:Number($('#socks-port').value),authEnabled:$('#socks-auth').checked,username:$('#socks-username').value.trim(),password:$('#socks-password').value,clearPassword:$('#socks-clear-password').checked}
      },
      upstream:{type:$('#upstream-type').value,host:$('#upstream-host').value.trim(),port:Number($('#upstream-port').value),username:$('#upstream-username').value.trim(),password:$('#upstream-password').value,clearPassword:$('#upstream-clear-password').checked,timeoutSeconds:Number($('#upstream-timeout').value),bypassDomains:$('#bypass-domains').value.split(/\r?\n/).map((value)=>value.trim()).filter(Boolean)},
      filter:{blockedDomains:$('#blocked-domains').value.split(/\r?\n/).map((value)=>value.trim()).filter(Boolean)},
      logging:{maxEntries:Number($('#log-max-entries').value),persistToFile:$('#log-persist').checked}
    };
  }

  async function saveConfig() {
    const button = $('#save-button');
    button.disabled = true;
    try {
      const result = await api('/api/config',{method:'POST',body:JSON.stringify(makeConfig())});
      state.config = result.config;
      state.proxies = result.proxies;
      fillForm(result.config);
      setLanguage(result.config.ui.language || 'en');
      updateStateView();
      showToast(t('toast.saved'),'success');
    } catch (error) {
      showToast(t('toast.error') + error.message,'error');
    } finally { button.disabled = false; }
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme === 'light' ? 'light' : 'dark';
  }

  function updateStateView() {
    if (!state) return;
    renderStatus();
    renderMetrics();
    updateRoute();
    $('#sidebar-version').textContent = `v${state.version}`;
    $('#about-version').textContent = `Portable local proxy suite · v${state.version}`;
    $('#footer-route').textContent = state.url?.replace('http://','').replace(/\/$/,'') || '127.0.0.1';
    const enabled = [state.proxies?.http,state.proxies?.socks5].filter((item)=>item?.enabled).length;
    $('#listener-count').textContent = String(enabled);
    $('#log-path').textContent = state.logFile || (language === 'fa' ? 'فعال نیست' : 'Not enabled');
  }

  function renderStatus() {
    if (!state?.proxies) return;
    let running = 0;
    let enabled = 0;
    for (const key of ['http','socks5']) {
      const proxy = state.proxies[key];
      if (!proxy) continue;
      if (proxy.enabled) enabled++;
      if (proxy.running) running++;
      const element = $(`#${key}-status`);
      if (element) {
        element.classList.toggle('online', proxy.running);
        const label = element.querySelector('span');
        label.textContent = proxy.running ? t('status.online') : (proxy.error ? t('status.error') : t(proxy.enabled ? 'status.offline':'status.disabled'));
        element.title = proxy.error || '';
      }
      const endpoint = $(`#${key}-endpoint`);
      if (endpoint) endpoint.textContent = proxy.endpoint || `127.0.0.1:${proxy.port}`;
      const configEndpoint = $(`#${key}-config-endpoint`);
      if (configEndpoint) configEndpoint.textContent = proxy.endpoint || `127.0.0.1:${proxy.port}`;
      const toggle = $(`.listener-toggle[data-listener="${key}"]`);
      if (toggle) {
        toggle.textContent = proxy.running ? t('action.stop') : t('action.start');
        toggle.dataset.action = proxy.running ? 'stop' : 'start';
        toggle.classList.toggle('button-primary', !proxy.running);
      }
    }
    $('#sidebar-pulse').classList.toggle('online', running > 0);
    $('#sidebar-status-text').textContent = running === 2 ? t('sidebar.running') : (running === 0 ? t('sidebar.stopped') : t('sidebar.partial'));
    $('#sidebar-status-text').title = Object.values(state.proxies).map((item)=>item.error).filter(Boolean).join('\n');
  }

  function renderMetrics() {
    if (!state) return;
    const stats = state.stats || {};
    $('#metric-requests').textContent = Number(stats.totalRequests || 0).toLocaleString(language === 'fa' ? 'fa-IR':'en-US');
    $('#metric-minute').textContent = Number(stats.requestsLastMinute || 0).toLocaleString(language === 'fa' ? 'fa-IR':'en-US');
    $('#metric-errors').textContent = Number(stats.errorsInBuffer || 0).toLocaleString(language === 'fa' ? 'fa-IR':'en-US');
    $('#http-requests').textContent = String(Array.from(events.values()).filter((item)=>item.component === 'CyrusAsha.Proxy' && ['HTTP','CONNECT'].includes(item.protocol)).length);
    $('#socks5-requests').textContent = String(Array.from(events.values()).filter((item)=>item.component === 'CyrusAsha.Proxy' && String(item.protocol).startsWith('SOCKS')).length);
    const buckets = Array(17).fill(0);
    const now = Date.now();
    for (const event of events.values()) {
      if (event.component !== 'CyrusAsha.Proxy') continue;
      const age = now - Date.parse(event.timestamp);
      if (age >= 0 && age < 60000) buckets[16 - Math.min(16, Math.floor(age / (60000 / 17)))]++;
    }
    const maxBucket = Math.max(...buckets,1);
    $$('.metric-spark i').forEach((bar,index)=>{bar.style.height=`${3 + Math.round((buckets[index] / maxBucket) * 19)}px`;});
  }

  function updateRoute() {
    if (!state?.config?.upstream) return;
    const upstream = state.config.upstream;
    const direct = upstream.type === 'direct';
    $('#route-chip').textContent = direct ? 'DIRECT' : upstream.type.toUpperCase();
    $('#route-title').textContent = direct ? (language === 'fa' ? 'مسیر شبکهٔ سیستم' : 'Operating system route') : `${upstream.type.toUpperCase()} · ${upstream.host}:${upstream.port}`;
    const routeText = direct
      ? t('dash.route.direct')
      : (language === 'fa' ? 'هر دو شنونده از بالادست تنظیم‌شده استفاده می‌کنند، به‌جز دامنه‌هایی که در فهرست عبور مستقیم هستند.' : 'Both local listeners use the configured upstream, except domains in the bypass list.');
    $('#route-copy').textContent = routeText;
  }

  function updateRuleCount() {
    const count = $('#blocked-domains')?.value.split(/\r?\n/).map((value)=>value.trim()).filter(Boolean).length || 0;
    $('#rule-count').textContent = `${count} ${t('filter.rules')}`;
  }

  function ingestEvent(item) {
    if (!item || typeof item.id !== 'number') return;
    events.set(item.id,item);
    while (events.size > 1000) events.delete(events.keys().next().value);
    if (renderTimer) return;
    renderTimer = window.setTimeout(() => {
      renderTimer = null;
      renderLogs();
      renderRecent();
      renderMetrics();
    },80);
  }

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g,(char)=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  }

  function shortTime(value) {
    try { return new Date(value).toLocaleTimeString(language === 'fa' ? 'fa-IR':'en-US',{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}); }
    catch { return String(value || '').slice(11,19); }
  }

  function formatBytes(value) {
    const bytes = Number(value || 0);
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024*1024) return `${(bytes/1024).toFixed(1)} KB`;
    return `${(bytes/(1024*1024)).toFixed(1)} MB`;
  }

  function filteredEvents() {
    const level = $('#log-level').value;
    const protocol = $('#log-protocol').value;
    const query = $('#log-search').value.trim().toLowerCase();
    return Array.from(events.values()).sort((a,b)=>b.id-a.id).filter((item)=>{
      if (level !== 'all' && item.level !== level) return false;
      if (protocol !== 'all' && item.protocol !== protocol) return false;
      if (query && ![item.target,item.method,item.protocol,item.client,item.status,item.message,item.component].join(' ').toLowerCase().includes(query)) return false;
      return true;
    });
  }

  function renderLogs() {
    const target = $('#log-rows');
    if (!target) return;
    const items = filteredEvents().slice(0,500);
    target.replaceChildren();
    for (const item of items) {
      const row = document.createElement('tr');
      const levelClass = String(item.level || '').toLowerCase();
      const status = item.status === '' || item.status == null ? '—' : String(item.status);
      const cells = [
        shortTime(item.timestamp),
        `<span class="log-level ${escapeHtml(levelClass)}">${escapeHtml(item.level || 'INFO')}</span>`,
        escapeHtml(item.protocol || item.component || 'Core'),
        escapeHtml(item.method || '—'),
        escapeHtml(item.target || item.message || '—'),
        `<span class="status-code ${Number(item.status)>=500?'error':Number(item.status)>=400?'bad':''}">${escapeHtml(status)}</span>`,
        item.durationMs == null ? '—' : `${Number(item.durationMs).toFixed(1)} ${escapeHtml(t('logs.ms'))}`,
        `${formatBytes(item.bytesIn)} / ${formatBytes(item.bytesOut)}`
      ];
      cells.forEach((value,index)=>{const cell=document.createElement('td');if(index===1||index===5)cell.innerHTML=value;else cell.textContent=value;row.append(cell);});
      if (item.message) row.title = item.message;
      target.append(row);
    }
    $('#logs-empty').classList.toggle('hidden',items.length>0);
    $('#log-row-count').textContent = `${items.length} ${t('logs.events')}`;
  }

  function renderRecent() {
    const target = $('#recent-list');
    if (!target) return;
    const items = Array.from(events.values()).filter((item)=>item.component === 'CyrusAsha.Proxy').sort((a,b)=>b.id-a.id).slice(0,4);
    if (!items.length) {
      target.innerHTML = `<div class="empty-state"><span class="empty-glyph">⌁</span><span>${escapeHtml(t('logs.empty'))}</span></div>`;
      return;
    }
    target.replaceChildren();
    for (const item of items) {
      const row = document.createElement('div');
      row.className = 'recent-item';
      const statusClass = Number(item.status)>=400 ? 'bad' : '';
      row.innerHTML = `<span class="recent-time">${escapeHtml(shortTime(item.timestamp))}</span><span class="recent-protocol">${escapeHtml(item.protocol || 'Proxy')}</span><span class="recent-target" title="${escapeHtml(item.target)}">${escapeHtml(item.method || '')} ${escapeHtml(item.target || item.message || '')}</span><span class="recent-status ${statusClass}">${escapeHtml(item.status || '—')}</span>`;
      target.append(row);
    }
  }

  function startEventStream() {
    if (eventSource) eventSource.close();
    eventSource = new EventSource(`/api/events?token=${encodeURIComponent(token)}`);
    eventSource.onmessage = (message) => { try { ingestEvent(JSON.parse(message.data)); } catch { /* ignore malformed stream item */ } };
    eventSource.onerror = () => { $('#sidebar-pulse').classList.remove('online'); };
  }

  async function loadState(initial = false) {
    try {
      const next = await api('/api/state');
      state = {...state,...next};
      if (initial) {
        fillForm(state.config);
        setLanguage(state.config.ui.language || 'en');
        applyTheme(state.config.ui.theme || 'dark');
        const logs = await api('/api/logs?limit=500');
        logs.events.forEach(ingestEvent);
        startEventStream();
      }
      updateStateView();
    } catch (error) {
      if (initial) showToast(t('toast.offline'),'error');
    }
  }

  async function control(action, proxy = '') {
    try {
      const result = await api('/api/control',{method:'POST',body:JSON.stringify({action,proxy})});
      if (result.proxies) {
        if (action === 'start_all' || action === 'stop_all' || action === 'restart_all') state.proxies = result.proxies;
        else Object.assign(state.proxies,result.proxies);
        updateStateView();
      }
    } catch (error) { showToast(error.message,'error'); }
  }

  async function testUpstream() {
    const resultLabel = $('#upstream-test-result');
    resultLabel.className = 'test-result';
    resultLabel.textContent = t('action.testing');
    try {
      const upstream = makeConfig().upstream;
      const result = await api('/api/test-upstream',{method:'POST',body:JSON.stringify({upstream})});
      resultLabel.textContent = result.message || (result.ok ? t('action.testok'):t('action.testfail'));
      resultLabel.classList.add(result.ok?'success':'error');
    } catch (error) {
      resultLabel.textContent = error.message;
      resultLabel.classList.add('error');
    }
  }

  function exportLogs(format) {
    const items = filteredEvents().reverse();
    let content;
    let mime;
    let filename;
    if (format === 'jsonl') {
      content = items.map((item)=>JSON.stringify(item)).join('\n') + (items.length?'\n':'');
      mime = 'application/x-ndjson';
      filename = 'CyrusAsha-ProxyHub-logs.jsonl';
    } else {
      const columns = ['id','timestamp','level','component','protocol','client','method','target','status','durationMs','bytesIn','bytesOut','message'];
      const quote = (value)=>`"${String(value??'').replaceAll('"','""')}"`;
      content = [columns.map(quote).join(','),...items.map((item)=>columns.map((column)=>quote(item[column])).join(','))].join('\r\n');
      mime = 'text/csv;charset=utf-8';
      filename = 'CyrusAsha-ProxyHub-logs.csv';
    }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([content],{type:mime}));
    link.download = filename;
    document.body.append(link);link.click();link.remove();URL.revokeObjectURL(link.href);
  }

  async function clearLogs() {
    try {
      await api('/api/logs/clear',{method:'POST',body:'{}'});
      events.clear();renderLogs();renderRecent();renderMetrics();showToast(t('action.cleared'),'success');
    } catch (error) { showToast(error.message,'error'); }
  }

  function setAuthSecretState() {
    ['http','socks','upstream'].forEach((prefix)=>{
      const auth = prefix==='http'?'http-auth':prefix==='socks'?'socks-auth':null;
      if (auth) $(`#${prefix}-credentials`).classList.toggle('hidden',!$(`#${auth}`).checked);
    });
    syncSections();
  }

  function wireEvents() {
    document.body.addEventListener('click',setPageFromNavigation);
    $('#language-toggle').addEventListener('click',()=>setLanguage(language==='en'?'fa':'en'));
    $('#save-button').addEventListener('click',saveConfig);
    $('#http-auth').addEventListener('change',syncSections);
    $('#socks-auth').addEventListener('change',syncSections);
    $('#upstream-type').addEventListener('change',syncSections);
    $('#blocked-domains').addEventListener('input',updateRuleCount);
    $('#test-upstream').addEventListener('click',testUpstream);
    $('#log-level').addEventListener('change',renderLogs);
    $('#log-protocol').addEventListener('change',renderLogs);
    $('#log-search').addEventListener('input',renderLogs);
    $('#export-json').addEventListener('click',()=>exportLogs('jsonl'));
    $('#export-csv').addEventListener('click',()=>exportLogs('csv'));
    $('#clear-logs').addEventListener('click',clearLogs);
    $('#log-persist').addEventListener('change',()=>{if(state?.config)state.config.logging.persistToFile=$('#log-persist').checked;});
    $('#ui-theme').addEventListener('change',()=>applyTheme($('#ui-theme').value));
    $('#ui-language').addEventListener('change',()=>setLanguage($('#ui-language').value));
    $$('.listener-toggle').forEach((button)=>button.addEventListener('click',()=>control(button.dataset.action || 'stop',button.dataset.listener)));
    $$('.copy-button').forEach((button)=>button.addEventListener('click',async()=>{
      const text=$(`#${button.dataset.copy}`).textContent;
      try { await navigator.clipboard.writeText(text);showToast(t('action.copied'),'success'); }
      catch { showToast(t('action.copiedFallback')); }
    }));
    $$('[data-reveal]').forEach((button)=>button.addEventListener('click',()=>{const input=$(`#${button.dataset.reveal}`);input.type=input.type==='password'?'text':'password';}));
    $('#dismiss-note').addEventListener('click',()=>$('.note-banner').remove());
    $('#open-guide').addEventListener('click',()=>window.open('https://github.com/hamzeh-asadi/CyrusAsha_ProxyHub/blob/main/docs/USER-GUIDE.md','_blank','noopener,noreferrer'));
    const dialog=$('#confirm-dialog');
    $('#quit-app').addEventListener('click',()=>dialog.showModal());
    dialog.addEventListener('close',()=>{if(dialog.returnValue==='quit')control('quit').then(()=>showToast(t('action.quit')));});
  }

  async function boot() {
    wireEvents();
    setLanguage('en');
    await loadState(true);
    window.setInterval(()=>loadState(false),5000);
  }

  boot();
})();
