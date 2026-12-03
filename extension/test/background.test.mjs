// Runs the real extension service worker (background.js) in Node with a stubbed `chrome` API, against a
// running ThreatScan backend. Not part of the packaged extension (nothing in manifest.json loads it).
//
//   BACKEND_URL=http://127.0.0.1:8600 USER_A=a@x.test USER_B=b@x.test PASSWORD=... node extension/test/background.test.mjs
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const BACKEND = process.env.BACKEND_URL;
const { USER_A, USER_B, PASSWORD } = process.env;
if (!BACKEND || !USER_A || !USER_B || !PASSWORD) throw new Error('Set BACKEND_URL, USER_A, USER_B and PASSWORD');

const EXTENSION_ID = 'threatscan-test-extension';
const storage = { backendUrl: BACKEND };
let listener = null;
const chrome = {
  runtime: { id: EXTENSION_ID, onMessage: { addListener: (fn) => { listener = fn; } } },
  storage: {
    local: {
      get: (keys, cb) => cb(Object.fromEntries(keys.map((k) => [k, storage[k]]))),
      set: (obj, cb) => { Object.assign(storage, obj); cb?.(); },
      remove: (keys, cb) => { [].concat(keys).forEach((k) => delete storage[k]); cb?.(); return Promise.resolve(); },
    },
  },
};
vm.runInNewContext(readFileSync(new URL('../background.js', import.meta.url), 'utf8'), { chrome, fetch, FormData, console });

const send = (request, senderId = EXTENSION_ID) => new Promise((resolve) => {
  const keepOpen = listener(request, { id: senderId }, resolve);
  if (!keepOpen) resolve('NO_RESPONSE');
});
const scan = (payload = {}) => send({ action: 'scanEmail', payload: { content: 'Your parcel is held, pay at http://dhl-fee.top/pay', email_sender: 'x@dhl-fee.top', email_subject: 'Parcel', ...payload } });

// What the popup does
async function signIn(email) {
  const res = await fetch(`${BACKEND}/api/v1/auth/login`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password: PASSWORD }) });
  const data = await res.json();
  if (!res.ok || !data.access_token) throw new Error(`sign-in failed: ${res.status}`);
  storage.authToken = data.access_token;
  storage.accountEmail = email;
  return data.access_token;
}
async function signOut() {
  await fetch(`${BACKEND}/api/v1/auth/logout`, { method: 'POST', headers: { Authorization: `Bearer ${storage.authToken}` } });
  // Deliberately keep the token in storage to test that the worker handles a revoked token itself
}
const owner = async (scanId, token) => (await fetch(`${BACKEND}/api/v1/scans/${scanId}`, { headers: { Authorization: `Bearer ${token}` } })).status;

const results = [];
const check = (label, ok, detail = '') => { results.push(ok); console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${ok ? '' : `  (${JSON.stringify(detail).slice(0, 200)})`}`); };

let r = await scan();
check('no sign-in: scan refused with AUTH_REQUIRED (no fallback account)', r.success === false && r.code === 'AUTH_REQUIRED', r);

r = await send({ action: 'scanEmail', payload: {} }, 'some-other-extension');
check('messages from other extensions are ignored', r === 'NO_RESPONSE', r);

const tokenA = await signIn(USER_A);
r = await scan({ authToken: 'attacker-token', backendUrl: 'http://evil.example' });
check('signed in as A: scan succeeds; page-supplied token and URL are ignored', r.success === true && !!r.data?.id, r);
const scanA = r.data?.id;

const tokenB = await signIn(USER_B);
r = await scan();
check('after switching to B, scans are saved to B', r.success === true && await owner(r.data.id, tokenB) === 200 && await owner(r.data.id, tokenA) === 404, r);
check("B cannot read A's scan", await owner(scanA, tokenB) === 404 && await owner(scanA, tokenA) === 200);

await signOut();
r = await scan();
check('revoked token: AUTH_REQUIRED and the token is dropped from storage', r.success === false && r.code === 'AUTH_REQUIRED' && !('authToken' in storage), r);

storage.authToken = 'not-a-real-token';
r = await scan();
check('garbage token: AUTH_REQUIRED, dropped', r.code === 'AUTH_REQUIRED' && !('authToken' in storage), r);

r = await send({ action: 'checkHealth' });
check('health check reports online', r.success === true && r.status === 'online', r);

console.log(`\n${results.filter(Boolean).length}/${results.length} extension worker checks passed`);
process.exit(results.every(Boolean) ? 0 : 1);
