/**
 * ThreatScanAI — Extension Popup Logic
 *
 * The user signs in with their own ThreatScan account (email + password). The token is kept in
 * chrome.storage.local, which only this extension can read, and is used by the background worker.
 */

document.addEventListener('DOMContentLoaded', () => {
  const backendUrlInput = document.getElementById('backendUrl');
  const saveBtn = document.getElementById('saveBtn');
  const statusDot = document.getElementById('statusDot');
  const statusBadge = document.getElementById('statusBadge');
  const toast = document.getElementById('toast');
  const accountCard = document.getElementById('accountCard');
  const accountEmail = document.getElementById('accountEmail');
  const signOutBtn = document.getElementById('signOutBtn');
  const signInForm = document.getElementById('signInForm');
  const emailInput = document.getElementById('email');
  const passwordInput = document.getElementById('password');
  const signInBtn = document.getElementById('signInBtn');

  const DEFAULT_BACKEND = 'http://127.0.0.1:8500';
  const cleanUrl = (url) => (url || DEFAULT_BACKEND).trim().replace(/\/+$/, '');

  chrome.storage.local.get(['backendUrl', 'authToken', 'accountEmail'], (result) => {
    backendUrlInput.value = result.backendUrl || DEFAULT_BACKEND;
    showAccount(result.authToken ? result.accountEmail || 'your account' : null);
    checkBackendHealth(backendUrlInput.value);
  });

  // Keep the popup in sync if the background worker drops an expired token
  chrome.storage.onChanged.addListener((changes) => {
    if (changes.authToken && !changes.authToken.newValue) showAccount(null);
  });

  function showAccount(email) {
    accountCard.hidden = !email;
    signInForm.hidden = !!email;
    accountEmail.textContent = email || '';
  }

  async function checkBackendHealth(url) {
    statusBadge.textContent = 'Pinging...';
    statusBadge.className = 'status-badge';
    statusDot.className = 'status-dot';
    try {
      const res = await fetch(`${cleanUrl(url)}/`, { method: 'GET' });
      if (!res.ok) throw new Error('Non-200 response');
      statusBadge.textContent = 'CONNECTED';
      statusBadge.className = 'status-badge online';
      statusDot.className = 'status-dot online';
    } catch {
      statusBadge.textContent = 'OFFLINE';
      statusBadge.className = 'status-badge offline';
      statusDot.className = 'status-dot offline';
    }
  }

  saveBtn.addEventListener('click', () => {
    const backendUrl = cleanUrl(backendUrlInput.value);
    // A different server means a different account: revoke the old token on its server, then drop it
    chrome.storage.local.get(['backendUrl', 'authToken'], ({ backendUrl: oldUrl, authToken }) => {
      if (authToken) {
        fetch(`${cleanUrl(oldUrl)}/api/v1/auth/logout`, { method: 'POST', headers: { Authorization: `Bearer ${authToken}` } }).catch(() => undefined);
      }
    });
    chrome.storage.local.set({ backendUrl }, () => {
      chrome.storage.local.remove(['authToken', 'accountEmail'], () => {
        showAccount(null);
        showToast('Server saved. Sign in to continue.');
        checkBackendHealth(backendUrl);
      });
    });
  });

  signInForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = emailInput.value.trim().toLowerCase();
    const password = passwordInput.value;
    if (!email || !password) return showToast('Enter your email and password.', true);

    signInBtn.disabled = true;
    signInBtn.textContent = 'Signing in...';
    try {
      const res = await fetch(`${cleanUrl(backendUrlInput.value)}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.access_token) {
        throw new Error(typeof data.detail === 'string' ? data.detail : `Sign-in failed (HTTP ${res.status})`);
      }
      chrome.storage.local.set({ authToken: data.access_token, accountEmail: data.phone_or_email || email }, () => {
        passwordInput.value = '';
        showAccount(data.phone_or_email || email);
        showToast('Signed in. Open an email in Gmail to scan it.');
      });
    } catch (err) {
      showToast(err.message || 'Backend unreachable', true);
    } finally {
      signInBtn.disabled = false;
      signInBtn.textContent = 'Sign in';
    }
  });

  signOutBtn.addEventListener('click', () => {
    chrome.storage.local.get(['authToken'], async ({ authToken }) => {
      if (authToken) {
        // Revoke the token on the server too; sign out locally even if the server is unreachable
        await fetch(`${cleanUrl(backendUrlInput.value)}/api/v1/auth/logout`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${authToken}` },
        }).catch(() => undefined);
      }
      chrome.storage.local.remove(['authToken', 'accountEmail'], () => {
        showAccount(null);
        showToast('Signed out.');
      });
    });
  });

  function showToast(msg, isError = false) {
    toast.textContent = msg;
    toast.className = isError ? 'toast error' : 'toast';
    toast.style.display = 'block';
    setTimeout(() => { toast.style.display = 'none'; }, 3000);
  }

  backendUrlInput.addEventListener('change', () => checkBackendHealth(backendUrlInput.value));
});
