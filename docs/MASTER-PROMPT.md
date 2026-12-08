# Corrected Master Prompt / پرامپت اصلی اصلاح‌شده

> Use the English block below as the copy-ready project prompt. The Persian explanation follows each major section. / بلوک انگلیسی زیر را به‌عنوان پرامپت آمادهٔ استفاده به‌کار ببرید؛ توضیح فارسی هر بخش پس از آن آمده است.

## Copy-ready prompt / پرامپت آمادهٔ کپی

```text
# CyrusAsha_ProxyHub — Master Product Specification

## 1. Product identity

- Product/repository name: CyrusAsha_ProxyHub.
- Repository: https://github.com/hamzeh-asadi/CyrusAsha_ProxyHub
- Product description: a Windows-first, portable, local HTTP/SOCKS proxy control center with a bilingual configuration dashboard and privacy-conscious logs.
- Use the shared CyrusAsha artwork already credited in `assets/`; do not invent or replace the brand mark.
- Keep the product name, file names, UI title, logs, documentation, and release artifacts under the CyrusAsha_ProxyHub namespace.

## 2. Primary user outcome

A Windows 10/11 user downloads one trusted release artifact, double-clicks it, and can immediately open a local dashboard and use local HTTP and SOCKS proxy endpoints. The user must not need to install Python, Node.js, Rust, Docker, a package manager, a Windows service, or a third-party runtime. The release artifact must carry every runtime component it needs.

The product must not require administrator privileges for normal operation, change Windows-wide proxy settings automatically, alter DNS/hosts/firewall/VPN/adapter settings, install a root certificate, or silently start at boot. The user chooses which client uses the local proxy. Do not require or assume every Windows account needs access; listeners are per-user and loopback-only by default.

## 3. Architecture and build rules

- Prefer a small, auditable backend and a plain local web UI. A one-file Windows executable may be built with a compiled/native runtime or a bundler that includes its runtime; validate the final artifact on a clean Windows 10/11 machine with no development tools installed.
- Do not call Tauri/WebView2, Electron, Python, Node, or any other component “zero prerequisite” unless the shipped artifact actually includes or is guaranteed to use an OS-provided runtime. Windows WebView2 is not an unconditional prerequisite-free assumption.
- Keep frontend assets local and embedded or bundled. No CDN, remote font, analytics, telemetry, cloud control plane, or remote JavaScript is permitted at runtime.
- Do not download executables or source code at first launch. Pin and verify build inputs in CI. Include the applicable license notices for every bundled upstream binary and asset.
- Start with Windows x64 as the release gate. Add macOS/Linux only after native build, clean-machine launch, routing, packaging, and security tests pass on those platforms.

## 4. Proxy semantics

- Provide an HTTP forward proxy and an HTTPS `CONNECT` tunnel, plus SOCKS5 TCP `CONNECT`. Add SOCKS4/4a only when its behavior is tested and documented. Do not claim SOCKS UDP `ASSOCIATE`, SOCKS `BIND`, FTP proxying, port mapping, or other 3proxy services unless implemented and tested.
- HTTPS `CONNECT` is a byte tunnel. Do not call it HTTPS inspection, TLS decryption, content filtering, or MITM. Do not generate/install certificates or intercept TLS by default.
- Bind proxy listeners and the dashboard to `127.0.0.1` by default. Allow an explicit per-listener LAN bind only to a specific RFC1918 private IPv4 address assigned to the host computer; reject `0.0.0.0`, public IPs, multicast/broadcast, and IPv6. Keep the dashboard loopback-only in every mode. Make LAN mode conspicuous, require clear authentication/firewall guidance, and explain that client-to-proxy traffic is not encrypted.
- Use the operating system's ordinary socket routing for direct outbound traffic. Windows already chooses the active route, interface, DNS resolver, and connected VPN path. Do not claim that the application creates a VPN, bypasses policy, forces a specific adapter, or guarantees censorship circumvention.
- Optionally support a user-configured HTTP or SOCKS5 upstream. Keep credentials out of logs and protect persisted Windows secrets with DPAPI or an equally suitable OS store. Never persist passwords in plaintext.
- Any domain bypass/block rules must have documented matching semantics and tests. A simple hostname list is not equivalent to Privoxy actions, regex filtering, or an ad-block engine.

## 5. Engine integration honesty

The long-term project may bundle and supervise pinned, license-compliant Privoxy and 3proxy Windows builds to deliver their actual capabilities. If using upstream engines:

1. Build or obtain each target binary reproducibly in CI; include required DLLs and notices inside the release artifact.
2. Generate configuration in a private per-user runtime directory; never overwrite system or user files unexpectedly.
3. Define a tested chain/parallel topology and prevent recursive proxy loops.
4. Manage child processes, graceful shutdown, startup failures, ports, and upgrades without administrator rights.
5. Parse documented engine logs, mask secrets, and aggregate them with core events.
6. Do not advertise a feature based solely on its presence in upstream documentation; test it through the packaged artifact.

If upstream engines are not actually packaged, say clearly that the implementation is a CyrusAsha-owned subset and list missing features. Never describe a custom HTTP/SOCKS implementation as a source-code merge of Privoxy and 3proxy.

## 6. User interface

- Provide a local, responsive dashboard with English and Persian translations and correct RTL layout. Every user-facing setting, validation error, empty state, and security warning must have both translations.
- Views: dashboard/status, HTTP/SOCKS listeners, upstream, hostname rules, live logs, settings, and about.
- Allow each listener's bind address and port, enable/disable state, and supported authentication/upstream settings to be changed in the UI; validate before applying; apply changes safely and report effective endpoints, restarts, and bind errors.
- Show the effective local endpoints and route mode. Never change client or Windows system proxy settings without an explicit, separate user action and an undo path.
- Do not show secrets after saving. Provide an explicit way to replace or clear them.

## 7. Logs and privacy

- Stream structured events locally with bounded memory use and UI filters/search/export.
- Log only the metadata needed for diagnostics: timestamp, component/protocol, client, method, host/port, result, duration, and byte counts where available.
- Do not log URL query strings, request/response bodies, credentials, cookies, authorization headers, or full secrets. Document the exact retention and rotation behavior.
- Do not transmit logs or configuration off-device. Keep file logging opt-in and store logs under the user's application-data directory.

## 8. Security requirements

- Loopback binding by default; optional per-listener RFC1918 LAN binding only to a specific local IPv4; reject wildcard/public/IPv6 addresses; keep the dashboard loopback-only. Preserve same-origin UI APIs, no permissive CORS, a per-run UI session token, input validation, safe static-file serving, and bounded request headers/log memory.
- Use unprivileged ports by default. Do not run as administrator, install a service, change firewall policy, or add a system certificate.
- Protect configuration writes with atomic replacement and safe file permissions. On Windows, encrypt persisted credentials using DPAPI for the current user.
- Include a threat model and reproducible security checklist. Treat upstream input, client input, and log text as untrusted; render UI values as text rather than executable HTML.

## 9. Testing and release acceptance

Before a release, require:

- Unit and integration tests for HTTP forwarding, HTTPS CONNECT, SOCKS handshakes, auth success/failure, filtering, upstream success/failure, bind-address validation, default loopback and explicit LAN listener binding, bind errors, secret redaction, and shutdown.
- A clean Windows 10/11 test that launches the release `.exe` without Python/Node/Rust/Docker installed and without administrator rights.
- Tests confirming proxy listeners default to loopback, an explicitly selected private IPv4 binds only that interface address, wildcard/public/IPv6 binds are rejected, the dashboard remains loopback-only, system proxy settings remain unchanged, config/log files stay under the user's profile, and no secret appears in exported logs.
- `curl.exe` verification for HTTP and SOCKS5 from the packaged build, plus a direct-route test on Wi-Fi and a test with a Windows-routed VPN when one is available.
- CI build artifacts, checksums, versioned release notes, and a documented upgrade/rollback path. Do not claim cross-platform support until the same acceptance tests pass on each OS.

## 10. Scope and reporting

Deliver incrementally. For each release, list implemented features, unsupported features, tested OS/builds, artifact names, and known limitations. Privoxy regex/action files, full 3proxy protocol/service parity, SOCKS UDP/BIND, TLS interception, DNS-over-HTTPS, split tunneling beyond tested domain rules, system-wide proxy automation, tray/startup integration, and public-Internet exposure are out of scope until separately designed, implemented, and tested. Trusted-LAN access may be supported only as an explicit, authenticated, firewall-restricted bind to a specific private IPv4 address; never expose the dashboard or a wildcard listener.
```

## Why the original draft needed corrections / چرا پیش‌نویس اولیه اصلاح شد؟

**English.** The original draft used “CyrusAsha Nexus” and a shortened repository URL even though the selected product is `CyrusAsha_ProxyHub`. It also assumed that Tauri always means no Windows runtime prerequisite, attributed HTTPS inspection to a CONNECT tunnel, suggested interface detection even though normal OS routing already honors a selected VPN route, and listed SOCKS/3proxy/Privoxy features that require separate implementation and testing. The corrected prompt fixes the name, distinguishes an HTTP CONNECT tunnel from TLS inspection, and makes shipped-artifact verification the only acceptable basis for “zero prerequisite” claims.

<div dir="rtl">

**فارسی.** پیش‌نویس اولیه از نام «CyrusAsha Nexus» و نشانی کوتاه‌شدهٔ مخزن استفاده می‌کرد، درحالی‌که نام انتخابی `CyrusAsha_ProxyHub` است. همچنین فرض می‌کرد Tauri همیشه یعنی بدون پیش‌نیاز ویندوز، بازرسی HTTPS را به تونل CONNECT نسبت می‌داد، شناسایی کارت شبکه را لازم می‌دانست با آن‌که مسیریابی معمول سیستم مسیر VPN انتخاب‌شده را رعایت می‌کند و قابلیت‌هایی را از SOCKS/3proxy/Privoxy فهرست می‌کرد که به پیاده‌سازی و آزمون جداگانه نیاز دارند. پرامپت اصلاح‌شده نام را درست می‌کند، تونل CONNECT را از بازرسی TLS جدا می‌سازد و تنها آزمون فایل نهایی را مبنای ادعای «بدون پیش‌نیاز» می‌داند.

</div>

**English.** A true merge of the upstream Privoxy and 3proxy capabilities is a larger engineering task than adding a UI. It requires pinned, license-aware engine builds, compatible runtime files, clear chain topology, process supervision, real log parsers, and clean-machine tests. The current 0.1.0 implementation is intentionally honest: it ships its own tested local subset and documents the upstream features that are still missing.

<div dir="rtl">

**فارسی.** ادغام واقعی قابلیت‌های Privoxy و 3proxy کاری بسیار بزرگ‌تر از افزودن یک رابط کاربری است. به ساخت‌های نسخه‌بندی‌شده و سازگار با مجوز، فایل‌های Runtime هماهنگ، توپولوژی روشن زنجیره، مدیریت فرایندها، تجزیه‌گر واقعی گزارش و آزمون روی سیستم تمیز نیاز دارد. نسخهٔ 0.1.0 عمداً شفاف است: زیرمجموعهٔ محلی آزموده‌شدهٔ خود را می‌سازد و قابلیت‌های بالادستِ هنوز پیاده‌نشده را مستند می‌کند.

</div>

## 11. Current implementation status / وضعیت پیاده‌سازی فعلی

**English.** The repository currently contains the Python-standard-library proxy implementation, a no-CDN bilingual dashboard, per-user config, Windows DPAPI secret protection, tests, and release build workflows. Proxy listeners default to loopback and can be explicitly bound per listener to a specific private RFC1918 IPv4 for trusted LAN clients; the dashboard remains loopback-only. LAN clients require deliberate authentication and firewall configuration, and the client-to-proxy hop is not encrypted. The exact delivered and excluded features are tracked in the README and User Guide. Full Privoxy/3proxy binaries are not currently shipped.

<div dir="rtl">

**فارسی.** مخزن پیاده‌سازی پروکسی بر پایهٔ کتابخانهٔ استاندارد Python، داشبورد دوزبانهٔ بدون CDN، تنظیمات کاربر، محافظت DPAPI از گذرواژهٔ ویندوز، آزمون‌ها و گردش‌کار ساخت انتشار را دارد. شنونده‌های پروکسی به‌طور پیش‌فرض Loopback هستند و برای کلاینت LAN می‌توان هر شنونده را آگاهانه به IPv4 خصوصی RFC1918 مشخصی متصل کرد؛ داشبورد همچنان فقط Loopback است. استفادهٔ LAN به تنظیم احراز هویت و فایروال نیاز دارد و مسیر کلاینت تا پروکسی رمزگذاری نمی‌شود. قابلیت‌های تحویل‌شده و کنارگذاشته‌شده در README و راهنمای کاربر ثبت شده‌اند. باینری کامل Privoxy/3proxy همراه پروژه نیست.

</div>
