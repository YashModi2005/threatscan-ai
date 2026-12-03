// Mounts the real popup (markup from popup.html, logic from popup.js) with an in-memory chrome.storage,
// pointed at the backend given in ?backend=... Drive it with window.runPopupHarness(email, password).
const params = new URLSearchParams(location.search);
const storage = { backendUrl: params.get('backend') || 'http://127.0.0.1:8600' };
const changeListeners = [];
window.__storage = storage;
window.chrome = {
  storage: {
    local: {
      get: (keys, cb) => cb(Object.fromEntries([].concat(keys).map((k) => [k, storage[k]]))),
      set: (obj, cb) => { Object.assign(storage, obj); cb?.(); },
      remove: (keys, cb) => {
        const changes = {};
        [].concat(keys).forEach((k) => { changes[k] = { oldValue: storage[k] }; delete storage[k]; });
        changeListeners.forEach((fn) => fn(changes));
        cb?.();
      },
    },
    onChanged: { addListener: (fn) => changeListeners.push(fn) },
  },
};

const mounted = (async () => {
  const html = await (await fetch('../popup/popup.html')).text();
  const doc = new DOMParser().parseFromString(html, 'text/html');
  doc.querySelectorAll('style').forEach((s) => document.head.appendChild(s));
  doc.querySelectorAll('script').forEach((s) => s.remove());
  document.body.innerHTML = doc.body.innerHTML;
  await new Promise((resolve) => {
    const s = document.createElement('script');
    s.src = `../popup/popup.js?t=${Date.now()}`; // never test a cached copy
    s.onload = resolve;
    document.body.appendChild(s);
  });
  document.dispatchEvent(new Event('DOMContentLoaded'));
})();

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const $ = (id) => document.getElementById(id);
async function until(fn, ms = 5000) {
  for (let t = 0; t < ms; t += 100) { if (fn()) return true; await sleep(100); }
  return false;
}

window.runPopupHarness = async (email, password) => {
  await mounted;
  const out = [];
  const check = (label, ok) => out.push(`${ok ? 'PASS' : 'FAIL'}  ${label}`);
  check('backend status shows CONNECTED', await until(() => $('statusBadge').textContent === 'CONNECTED'));
  check('signed out: sign-in form shown, no account card', !$('signInForm').hidden && $('accountCard').hidden);

  $('email').value = email; $('password').value = 'definitely-wrong-password';
  $('signInForm').requestSubmit();
  check('wrong password: error shown, no token stored',
    await until(() => $('toast').classList.contains('error')) && !storage.authToken && /Invalid email or password/.test($('toast').textContent));

  $('password').value = password;
  $('signInForm').requestSubmit();
  check('right password: signed in as that account', await until(() => !$('accountCard').hidden) && $('accountEmail').textContent === email && !!storage.authToken);
  check('password field cleared after sign-in', $('password').value === '');
  const token = storage.authToken;
  const backend = storage.backendUrl;
  check('token works for this user', (await fetch(`${backend}/api/v1/auth/me`, { headers: { Authorization: `Bearer ${token}` } })).status === 200);

  $('signOutBtn').click();
  check('sign out: form shown again and storage cleared', await until(() => !$('signInForm').hidden) && !storage.authToken && !storage.accountEmail);
  check('sign out revoked the token on the server', (await fetch(`${backend}/api/v1/auth/me`, { headers: { Authorization: `Bearer ${token}` } })).status === 401);

  $('password').value = password;
  $('signInForm').requestSubmit();
  await until(() => !$('accountCard').hidden);
  const second = storage.authToken;
  $('backendUrl').value = backend + '/';
  $('saveBtn').click();
  check('changing the server drops the stored token', await until(() => !$('signInForm').hidden) && !storage.authToken && storage.backendUrl === backend);
  await sleep(800); // the revoke request is fire-and-forget
  check('...and revokes it on the old server',
    (await fetch(`${backend}/api/v1/auth/me`, { headers: { Authorization: `Bearer ${second}` } })).status === 401);
  return out;
};
