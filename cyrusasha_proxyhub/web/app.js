(() => {
  'use strict';

  const token = document.querySelector('meta[name="cyrusasha-session"]')?.content || '';
  const $ = (selector) => document.querySelector(selector);
  const messages = {
    en: {
      statusStopped: 'Not running', statusRunning: 'Proxy is running', statusError: 'Could not start',
      passwordSaved: 'A password is saved. Leave blank to keep it or enter a new one.',
      authRequired: 'Enter both a username and password, or turn off password protection.',
      copied: 'Address copied.', copyFailed: 'Select and copy the address manually.',
      saved: 'Settings saved.', stopped: 'Proxy stopped.', exiting: 'ProxyHub is stopping. You can close this page.',
      startFailed: 'Could not start the proxy.',
    },
    fa: {
      statusStopped: 'در حال اجرا نیست', statusRunning: 'پروکسی فعال است', statusError: 'شروع نشد',
      passwordSaved: 'گذرواژه ذخیره شده؛ خالی بگذارید تا حفظ شود یا مقدار تازه وارد کنید.',
      authRequired: 'نام کاربری و گذرواژه را وارد کنید یا محافظت با گذرواژه را خاموش کنید.',
      copied: 'نشانی کپی شد.', copyFailed: 'نشانی را انتخاب و دستی کپی کنید.',
      saved: 'تنظیمات ذخیره شد.', stopped: 'پروکسی متوقف شد.', exiting: 'ProxyHub در حال توقف است؛ می‌توانید این صفحه را ببندید.',
      startFailed: 'شروع پروکسی ممکن نشد.',
    },
  };

  let state = null;
  let language = 'en';
  let passwordSaved = false;

  function t(key) { return messages[language]?.[key] || messages.en[key] || key; }
  function protocol() { return document.querySelector('input[name="protocol"]:checked')?.value || 'http'; }

  async function api(path, options = {}) {
    const headers = new Headers(options.headers || {});
    headers.set('X-CyrusAsha-Token', token);
    if (options.body && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json');
    const response = await fetch(path, { ...options, headers, cache: 'no-store', credentials: 'omit' });
    let data = {};
    try { data = await response.json(); } catch { /* no response body */ }
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    return data;
  }

  function setMessage(text, isError = false) {
    const message = $('#message');
    message.textContent = text;
    message.classList.toggle('error', isError);
  }

  function applyLanguage(value) {
    language = value === 'fa' ? 'fa' : 'en';
    document.documentElement.lang = language;
    document.documentElement.dir = language === 'fa' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-en][data-fa]').forEach((element) => {
      element.textContent = element.dataset[language];
    });
    $('#language-toggle').textContent = language === 'en' ? 'فارسی' : 'English';
    document.title = 'CyrusAsha ProxyHub';
    $('#password-help').textContent = passwordSaved ? t('passwordSaved') : '';
    renderStatus();
  }

  function selectedConfig() { return state?.config?.proxies?.[protocol()]; }

  function loadProtocol() {
    if (!state) return;
    const current = selectedConfig();
    if (!current) return;
    $('#endpoint').value = `${current.bindAddress || '127.0.0.1'}:${current.port || (protocol() === 'http' ? 8118 : 1080)}`;
    $('#auth-enabled').checked = Boolean(current.authEnabled);
    $('#username').value = current.username || '';
    $('#password').value = '';
    passwordSaved = Boolean(current.passwordSet || current.password);
    $('#password-help').textContent = passwordSaved ? t('passwordSaved') : '';
    syncCredentials();
    setMessage('');
    renderStatus();
  }

  function syncCredentials() {
    const enabled = $('#auth-enabled').checked;
    $('#credentials').classList.toggle('hidden', !enabled);
  }

  function renderStatus() {
    if (!state) return;
    const selected = state.proxies?.[protocol()];
    if (!selected) return;
    const running = Boolean(selected.running);
    $('#status-dot').classList.toggle('online', running);
    $('#status-dot').classList.toggle('error', Boolean(selected.error) && !running);
    $('#status-text').textContent = selected.error && !running ? t('statusError') : t(running ? 'statusRunning' : 'statusStopped');
    $('#status-endpoint').textContent = running ? selected.endpoint : '';
    $('#start-button').disabled = running;
    $('#stop-button').disabled = !running;
    for (const element of document.querySelectorAll('input[name="protocol"], #endpoint, #auth-enabled, #username, #password')) {
      element.disabled = running;
    }
    $('#copy-button').disabled = false;
  }

  function makeConfig(starting) {
    const config = JSON.parse(JSON.stringify(state.config));
    config.ui.language = language;
    config.ui.proxyProtocol = protocol();
    for (const name of ['http', 'socks5']) {
      config.proxies[name].enabled = starting && name === protocol();
    }
    if (!starting) return config;

    const raw = $('#endpoint').value.trim();
    if (raw.split(':').length !== 2) throw new Error('Enter an IPv4 address and port, such as 127.0.0.1:8118.');
    const [bindAddress, portText] = raw.split(':').map((part) => part.trim());
    const port = Number(portText);
    if (!/^[0-9.]+$/.test(bindAddress) || !Number.isInteger(port) || port < 1024 || port > 65535) {
      throw new Error('Enter a numeric IPv4 address and a port from 1024 to 65535.');
    }
    const authEnabled = $('#auth-enabled').checked;
    const username = $('#username').value.trim();
    const password = $('#password').value;
    if (authEnabled && (!username || (!password && !passwordSaved))) throw new Error(t('authRequired'));

    const current = config.proxies[protocol()];
    Object.assign(current, {
      enabled: true,
      bindAddress,
      port,
      authEnabled,
      username: authEnabled ? username : '',
      password: authEnabled ? password : '',
      clearPassword: !authEnabled,
    });
    return config;
  }

  async function applySettings(starting) {
    if (!state) return;
    $('#start-button').disabled = true;
    $('#stop-button').disabled = true;
    setMessage('');
    try {
      const result = await api('/api/config', { method: 'POST', body: JSON.stringify(makeConfig(starting)) });
      state.config = result.config;
      state.proxies = result.proxies;
      if (starting) {
        $('#password').value = '';
        passwordSaved = Boolean(state.config.proxies[protocol()].passwordSet);
        $('#password-help').textContent = passwordSaved ? t('passwordSaved') : '';
        const selected = state.proxies[protocol()];
        setMessage(selected.running ? t('saved') : (selected.error || t('startFailed')), !selected.running);
      } else {
        setMessage(t('stopped'));
      }
      renderStatus();
    } catch (error) {
      renderStatus();
      setMessage(error.message || t('startFailed'), true);
    }
  }

  async function copyAddress() {
    const value = $('#status-endpoint').textContent || $('#endpoint').value.trim();
    try {
      await navigator.clipboard.writeText(value);
      setMessage(t('copied'));
    } catch {
      $('#endpoint').focus();
      $('#endpoint').select();
      setMessage(t('copyFailed'));
    }
  }

  async function quitApp() {
    if (!window.confirm(language === 'fa' ? 'با خروج ProxyHub متوقف می‌شود. ادامه می‌دهید؟' : 'Exit ProxyHub and stop the proxy?')) return;
    try {
      await api('/api/control', { method: 'POST', body: JSON.stringify({ action: 'quit' }) });
      setMessage(t('exiting'));
      $('#start-button').disabled = true;
      $('#stop-button').disabled = true;
      $('#quit-button').disabled = true;
    } catch (error) {
      setMessage(error.message, true);
    }
  }

  async function init() {
    try {
      state = await api('/api/state');
      language = state.config.ui.language || 'en';
      document.querySelector(`input[name="protocol"][value="${state.config.ui.proxyProtocol || 'http'}"]`).checked = true;
      applyLanguage(language);
      loadProtocol();
    } catch (error) {
      setMessage(error.message || 'ProxyHub is not responding. Restart the app.', true);
      $('#start-button').disabled = true;
    }
  }

  document.querySelectorAll('input[name="protocol"]').forEach((radio) => radio.addEventListener('change', loadProtocol));
  $('#auth-enabled').addEventListener('change', syncCredentials);
  $('#language-toggle').addEventListener('click', () => {
    const next = language === 'en' ? 'fa' : 'en';
    if (state) state.config.ui.language = next;
    applyLanguage(next);
  });
  $('#start-button').addEventListener('click', () => applySettings(true));
  $('#stop-button').addEventListener('click', () => applySettings(false));
  $('#copy-button').addEventListener('click', copyAddress);
  $('#quit-button').addEventListener('click', quitApp);
  init();
})();
