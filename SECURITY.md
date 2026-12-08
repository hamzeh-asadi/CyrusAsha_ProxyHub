# Security Policy / سیاست امنیتی

## Supported versions / نسخه‌های پشتیبانی‌شده

**English.** Security fixes target the latest tagged CyrusAsha_ProxyHub release. The current development snapshot is an alpha and has not completed a clean-machine Windows release audit.

<div dir="rtl">

**فارسی.** اصلاحات امنیتی برای آخرین نسخهٔ تگ‌شدهٔ CyrusAsha_ProxyHub انجام می‌شوند. تصویر فعلی توسعه، آلفا است و هنوز ممیزی انتشار روی ویندوز تمیز را کامل نکرده است.

</div>

## Report a vulnerability / گزارش آسیب‌پذیری

**English.** Please do not publish an unpatched security issue as a public GitHub issue. Use GitHub's private vulnerability reporting for this repository if enabled; otherwise contact the repository maintainer through a private channel listed on the GitHub profile. Do not include passwords, private proxy URLs, personal traffic logs, or other user data in a report.

<div dir="rtl">

**فارسی.** آسیب‌پذیری اصلاح‌نشده را به شکل Issue عمومی GitHub منتشر نکنید. اگر گزارش آسیب‌پذیری خصوصی برای این مخزن فعال است از همان استفاده کنید؛ در غیر این صورت از راه خصوصی معرفی‌شده در پروفایل GitHub با نگه‌دارندهٔ مخزن تماس بگیرید. گذرواژه، نشانی خصوصی پروکسی، گزارش ترافیک شخصی یا دادهٔ کاربر را در گزارش قرار ندهید.

</div>

## Security posture / وضعیت امنیت

**English.** ProxyHub is local-first software, not an anonymity network or a VPN. HTTP and SOCKS listeners bind to IPv4 loopback by default. A user can explicitly bind an individual listener to a specific RFC1918 private IPv4 address for trusted-LAN use; wildcard, public-IP, and IPv6 binds are rejected. The dashboard always remains on loopback and is not LAN-accessible. LAN binding creates a network service: enable the relevant HTTP/SOCKS5 client authentication and restrict inbound access with the operating-system firewall. Client-to-proxy traffic and credentials are not encrypted, and authentication is not a substitute for network security. Do not expose a listener to a guest/public network or the public Internet. ProxyHub does not change firewall/system-proxy settings or inspect/decrypt HTTPS.

<div dir="rtl">

**فارسی.** ProxyHub نرم‌افزاری با اولویت استفادهٔ محلی است، نه شبکهٔ ناشناس‌ساز یا VPN. شنونده‌های HTTP و SOCKS به‌طور پیش‌فرض به IPv4 Loopback متصل می‌شوند. کاربر می‌تواند برای LAN مورداعتماد، شنونده‌ای را آگاهانه به IPv4 خصوصی RFC1918 مشخصی متصل کند؛ اتصال Wildcard، IP عمومی و IPv6 رد می‌شود. داشبورد همیشه روی Loopback می‌ماند و از LAN در دسترس نیست. اتصال LAN برنامه را به یک سرویس شبکه‌ای تبدیل می‌کند: احراز هویت کلاینت HTTP/SOCKS5 را فعال و دسترسی ورودی را با فایروال سیستم‌عامل محدود کنید. ترافیک کلاینت تا پروکسی و اطلاعات ورود رمزگذاری نمی‌شوند و احراز هویت جایگزین امنیت شبکه نیست. شنونده را در شبکهٔ مهمان/عمومی یا اینترنت عمومی در دسترس نگذارید. ProxyHub قواعد فایروال یا پروکسی سیستم را تغییر نمی‌دهد و HTTPS را بازرسی/رمزگشایی نمی‌کند.

</div>
