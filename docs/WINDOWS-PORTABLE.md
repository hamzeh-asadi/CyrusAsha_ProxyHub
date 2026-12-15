# ProxyHub portable for Windows
Windows x64: download/copy **dist/CyrusAsha_ProxyHub-Windows-x64.exe** and run it. No separate Python, Tcl/Tk, SDK, browser runtime or installer is required for the desktop app. The executable is not code-signed. Its checksum is in dist/SHA256SUMS.txt.

## Proxy and trusted LAN
1. Connect your existing VPN if you intend to share that VPN route. ProxyHub is not a VPN client and does not embed a VPN or change routing rules.
2. Choose HTTP or SOCKS5 and start it. Loopback is for the same laptop. For another device on a trusted LAN, explicitly configure the intended LAN interface and a proxy password is recommended; do not expose to the internet or forward the router port.
3. Configure the client with the indicated host, port, and matching protocol. Check the output route from that client; VPN application split tunnel rules and apps that ignore proxy settings can change behavior. Do not assume every device/application is tunneled.

## Power
In the collapsible panel directly below Start/Stop in the **Proxy / پراکسی** tab, enter 1–720 minutes and select Start timer. It is off on launch. The countdown resets on a new start, and the request clears on timeout, Cancel timer, Stop proxy, or exit. The display can still turn off. Manual Sleep, lid-close policy and critical battery protection are not overridden. This is Windows idle-sleep prevention only; no permanent power settings change. [Windows API reference](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate).

## Build and validation
Built with Python 3.14.9, PyInstaller 6.22.3, onefile/windowed, optimize 2. The existing Windows TCP proxy does not terminate TLS; the Windows build drops optional OpenSSL-backed _hashlib and retains CPython constant-time compare_digest fallback. Python/Tk remain bundled. Build with scripts/build.py using the dev virtual environment. The Windows smoke script runs the packed program with system-only PATH and an isolated configuration, validates icon and window, and exercises HTTP CONNECT and SOCKS5 authentication against loopback test fixtures.

Download each platform’s freshly built artifact from the matching tag on GitHub Releases. The Power timer is available on Windows only. A fresh Windows VM and a physical LAN/VPN client test are separate acceptance steps. No external destination was contacted by smoke tests.

On Windows, the first-run address comes from an active physical adapter with a private IPv4. No valid address means loopback. Saved choices are retained; after a network change, use **Use current LAN address** in the Proxy tab. Passwords are optional. Windows desktop can start without a password only after confirming the trusted network; clients are limited to the detected private hardware subnet. If the subnet cannot be verified, use credentials or loopback.

در ویندوز، آدرس اولیه از کارت شبکهٔ فیزیکی فعال تشخیص داده می‌شود. اگر IPv4 خصوصی پیدا نشود، آدرس محلی 127.0.0.1 استفاده می‌شود. آدرس ذخیره‌شده خودکار تغییر نمی‌کند؛ بعد از تغییر شبکه، «استفاده از IP فعلی شبکه» را بزنید. گذرواژه اختیاری است. بدون رمز، فقط پس از تأیید در ویندوز و از زیرشبکهٔ خصوصی همین کارت شبکه می‌توان وصل شد.

**Startup and connection status:** Windows reads the active hardware adapter and subnet via IP Helper inside the app, without PowerShell, DNS or traffic probes. The Proxy tab shows the number of active clients; brief connections remain visible in Activity & logs. Windows may show its own firewall prompt for a new executable path. Only allow LAN access on a network you trust; ProxyHub does not change firewall, route or VPN settings.
