(() => {
  'use strict';

  const token = document.querySelector('meta[name="cyrusasha-session"]')?.content || '';
  const $ = (selector) => document.querySelector(selector);
  const byId = (id) => document.getElementById(id);
  const NAVIGATORS = { http: { box: 'enable-http', endpoint: 'endpoint-http', status: 'status-http', copy: 'copy-http', label: 'HTTP' },
                       socks5: { box: 'enable-socks5', endpoint: 'endpoint-socks5', status: 'status-socks5', copy: 'copy-socks5', label: 'SOCKS5' } };
  const NAMES = ['http', 'socks5'];
  const messages = {
    en: {
      statusStopped: 'Not running', statusRunning: 'Proxy is running', statusError: 'Could not start',
      listenerRunning: 'Running on {endpoint}', listenerOff: 'Not running',
      passwordSaved: 'A password is saved. Leave blank to keep it or enter a new one.',
      authRequired: 'Enter both a username and password, or turn off password protection.',
      copied: 'Address copied.', copyFailed: 'Select and copy the address manually.',
      saved: 'Settings saved.', stopped: 'Proxy stopped.', exiting: 'ProxyHub is stopping. You can close this page.',
      startFailed: 'Could not start the proxy.',
      pickOne: 'Turn on at least one listener (HTTP, SOCKS5, or both).',
    },
    fa: {
      statusStopped: 'در حال اجرا نیست', statusRunning: 'پروکسی فعال است', statusError: 'شروع نشد',
      listenerRunning: 'فعال روی {endpoint}', listenerOff: 'در حال اجرا نیست',
      passwordSaved: 'گذرواژه ذخیره شده؛ خالی بگذارید تا حفظ شود یا مقدار تازه وارد کنید.',
      authRequired: 'نام کاربری و گذرواژه را وارد کنید یا محافظت با گذرواژه را خاموش کنید.',
      copied: 'نشانی کپی شد.', copyFailed: 'نشانی را انتخاب و دستی کپی کنید.',
      saved: 'تنظیمات ذخیره شد.', stopped: 'پروکسی متوقف شد.', exiting: 'ProxyHub در حال توقف است؛ می‌توانید این صفحه را ببندید.',
      startFailed: 'شروع پروکسی ممکن نشد.',
      pickOne: 'حداقل یک شنونده را فعال کنید (HTTP، SOCKS5 یا هر دو).',
    },
  };

  let state = null;
  let language = 'en';
  let passwordSaved = false;

  function t(key) { return messages[language]?.[key] || messages.en[key] || key; }
  function configOf(name) { return state?.config?.proxies?.[name] || {}; }
  function listenerState(name) { return state?.proxies?.[name] || {}; }
  function runningNames() { return NAMES.filter((name) => Boolean(listenerState(name).running)); }
  function enabledNames() { return NAMES.filter((name) => byId(NAVIGATORS[name].box).checked); }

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

  function fillFromConfig() {
    if (!state) return;
    passwordSaved = false;
    for (const name of NAMES) {
      const ui = NAVIGATORS[name];
      const current = configOf(name);
      byId(ui.box).checked = Boolean(current.enabled);
      byId(ui.endpoint).value = `${current.bindAddress || '127.0.0.1'}:${current.port || (name === 'http' ? 8118 : 1080)}`;
      passwordSaved = passwordSaved || Boolean(current.passwordSet || current.password);
    }
    $('#auth-enabled').checked = NAMES.some((name) => Boolean(configOf(name).authEnabled));
    $('#username').value = NAMES.map((name) => configOf(name).username || '').find((value) => value) || '';
    $('#password').value = '';
    $('#password-help').textContent = passwordSaved ? t('passwordSaved') : '';
    syncCredentials();
    setMessage('');
    renderStatus();
  }

  function syncCredentials() {
    $('#credentials').classList.toggle('hidden', !$('#auth-enabled').checked);
  }

  function renderStatus() {
    if (!state) return;
    const running = runningNames();
    const anyError = NAMES.some((name) => Boolean(listenerState(name).error));
    for (const name of NAMES) {
      const ui = NAVIGATORS[name];
      const listener = listenerState(name);
      const row = byId(ui.status);
      const isRunning = Boolean(listener.running);
      row.classList.toggle('online', isRunning);
      row.classList.toggle('error', Boolean(listener.error));
      row.textContent = isRunning
        ? t('listenerRunning').replace('{endpoint}', listener.endpoint)
        : (listener.error || t('listenerOff'));
    }
    $('#status-dot').classList.toggle('online', running.length > 0);
    $('#status-dot').classList.toggle('error', running.length === 0 && anyError);
    $('#status-text').textContent = running.length > 0 ? t('statusRunning') : (anyError ? t('statusError') : t('statusStopped'));
    $('#status-endpoint').textContent = running.map((name) => `${NAVIGATORS[name].label} ${listenerState(name).endpoint}`).join('  ');
    const locked = running.length > 0;
    for (const name of NAMES) {
      const ui = NAVIGATORS[name];
      byId(ui.box).disabled = locked;
      byId(ui.endpoint).disabled = locked;
      byId(ui.copy).disabled = false;
    }
    $('#auth-enabled').disabled = locked;
    $('#username').disabled = locked;
    $('#password').disabled = locked;
    $('#start-button').disabled = locked;
    $('#stop-button').disabled = running.length === 0;
  }

  function parseEndpoint(raw, label) {
    if (raw.split(':').length !== 2) throw new Error(`${label}: enter an IPv4 address and port, such as 192.168.1.25:8118.`);
    const [bindAddress, portText] = raw.split(':').map((part) => part.trim());
    const port = Number(portText);
    if (!/^[0-9.]+$/.test(bindAddress) || !Number.isInteger(port) || port < 1024 || port > 65535) {
      throw new Error(`${label}: enter a numeric IPv4 address and a port from 1024 to 65535.`);
    }
    return { bindAddress, port };
  }

  function makeConfig(starting) {
    const config = JSON.parse(JSON.stringify(state.config));
    config.ui.language = language;
    const authEnabled = $('#auth-enabled').checked;
    const username = $('#username').value.trim();
    const password = $('#password').value;
    if (starting) {
      if (enabledNames().length === 0) throw new Error(t('pickOne'));
      if (authEnabled && (!username || (!password && !passwordSaved))) throw new Error(t('authRequired'));
    }
    for (const name of NAMES) {
      const ui = NAVIGATORS[name];
      const enabled = starting && byId(ui.box).checked;
      config.proxies[name].enabled = enabled;
      if (!enabled) continue;
      const { bindAddress, port } = parseEndpoint(byId(ui.endpoint).value.trim(), ui.label);
      Object.assign(config.proxies[name], {
        bindAddress,
        port,
        authEnabled,
        username: authEnabled ? username : '',
        password: authEnabled ? password : '',
        clearPassword: !authEnabled,
      });
    }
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
        passwordSaved = NAMES.some((name) => Boolean(state.config.proxies[name].passwordSet));
        $('#password-help').textContent = passwordSaved ? t('passwordSaved') : '';
        const running = runningNames();
        const errors = NAMES
          .filter((name) => byId(NAVIGATORS[name].box).checked && !listenerState(name).running)
          .map((name) => `${NAVIGATORS[name].label}: ${listenerState(name).error || t('startFailed')}`);
        if (errors.length > 0) {
          setMessage(errors.join(' · '), true);
        } else {
          setMessage(running.length > 0 ? t('saved') : t('startFailed'), running.length === 0);
        }
      } else {
        setMessage(t('stopped'));
      }
      renderStatus();
    } catch (error) {
      renderStatus();
      setMessage(error.message || t('startFailed'), true);
    }
  }

  async function copyAddress(name) {
    const ui = NAVIGATORS[name];
    const listener = listenerState(name);
    const value = (listener.running && listener.endpoint) ? listener.endpoint : byId(ui.endpoint).value.trim();
    try {
      await navigator.clipboard.writeText(value);
      setMessage(t('copied'));
    } catch {
      byId(ui.endpoint).focus();
      byId(ui.endpoint).select();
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
      applyLanguage(language);
      fillFromConfig();
    } catch (error) {
      setMessage(error.message || 'ProxyHub is not responding. Restart the app.', true);
      $('#start-button').disabled = true;
    }
  }

  for (const name of NAMES) {
    byId(NAVIGATORS[name].box).addEventListener('change', renderStatus);
    byId(NAVIGATORS[name].copy).addEventListener('click', () => copyAddress(name));
  }
  $('#auth-enabled').addEventListener('change', syncCredentials);
  $('#language-toggle').addEventListener('click', () => {
    const next = language === 'en' ? 'fa' : 'en';
    if (state) state.config.ui.language = next;
    applyLanguage(next);
  });
  $('#start-button').addEventListener('click', () => applySettings(true));
  $('#stop-button').addEventListener('click', () => applySettings(false));
  $('#quit-button').addEventListener('click', quitApp);
  init();
})();
