/**
 * ThreatScanAI — Background Service Worker (Manifest V3)
 * Proxies API calls from Gmail (HTTPS) to the backend, bypassing Mixed-Content and CSP restrictions.
 *
 * Authentication: the user signs in from the extension popup with their own ThreatScan account; the
 * popup stores that account's token in chrome.storage.local. There is no automatic fallback account:
 * scans always belong to the signed-in user.
 */

const DEFAULT_BACKEND_URL = 'http://127.0.0.1:8500';

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  // Only this extension's own content scripts and popup may use the proxy
  if (sender.id !== chrome.runtime.id) return false;

  if (request.action === 'scanEmail') {
    handleScanEmail(request.payload || {})
      .then((data) => sendResponse({ success: true, data }))
      .catch((err) => sendResponse({ success: false, error: err.message || 'Backend connection failed', code: err.code }));
    return true; // Keep message channel open for async response
  }

  if (request.action === 'checkHealth') {
    getSettings()
      .then((s) => checkHealth(s.backendUrl))
      .then((status) => sendResponse({ success: true, status }))
      .catch(() => sendResponse({ success: false, status: 'offline' }));
    return true;
  }
  return false;
});

function getSettings() {
  return new Promise((resolve) => {
    chrome.storage.local.get(['backendUrl', 'authToken'], (result) => {
      resolve({
        backendUrl: (result.backendUrl || DEFAULT_BACKEND_URL).replace(/\/+$/, ''),
        authToken: result.authToken || '',
      });
    });
  });
}

function authRequired(message) {
  const err = new Error(message);
  err.code = 'AUTH_REQUIRED';
  return err;
}

async function handleScanEmail(payload) {
  // Backend URL and token come from the extension's own storage, never from the page
  const { backendUrl, authToken } = await getSettings();
  if (!authToken) {
    throw authRequired('Sign in from the ThreatScanAI extension popup to scan emails.');
  }

  const formData = new FormData();
  formData.append('channel', 'email');
  formData.append('content', String(payload.content || '(Empty body)').slice(0, 100000));
  if (payload.email_sender) formData.append('email_sender', String(payload.email_sender).slice(0, 1000));
  if (payload.email_subject) formData.append('email_subject', String(payload.email_subject).slice(0, 1000));

  const response = await fetch(`${backendUrl}/api/v1/scans`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${authToken}` },
    body: formData,
  });

  if (response.status === 401) {
    // Expired or revoked: forget it so the popup shows the sign-in form
    await chrome.storage.local.remove('authToken');
    throw authRequired('Your ThreatScanAI session expired. Sign in again from the extension popup.');
  }

  if (!response.ok) {
    let errMsg = `Server returned HTTP ${response.status}`;
    try {
      const errJson = await response.json();
      if (typeof errJson.detail === 'string') errMsg = errJson.detail;
    } catch { /* non-JSON error body */ }
    throw new Error(errMsg);
  }

  return response.json();
}

async function checkHealth(url) {
  const res = await fetch(`${url}/`, { method: 'GET' });
  return res.ok ? 'online' : 'offline';
}
