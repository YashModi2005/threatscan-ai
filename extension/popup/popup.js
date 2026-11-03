/**
 * ThreatScanAI — Extension Popup Logic
 */

document.addEventListener('DOMContentLoaded', async () => {
  const backendUrlInput = document.getElementById('backendUrl');
  const authTokenInput = document.getElementById('authToken');
  const saveBtn = document.getElementById('saveBtn');
  const quickAuthBtn = document.getElementById('quickAuthBtn');
  const statusDot = document.getElementById('statusDot');
  const statusBadge = document.getElementById('statusBadge');
  const toast = document.getElementById('toast');

  const DEFAULT_BACKEND = 'http://127.0.0.1:8500';

  // Load existing settings
  chrome.storage.local.get(['backendUrl', 'authToken'], (result) => {
    backendUrlInput.value = result.backendUrl || DEFAULT_BACKEND;
    authTokenInput.value = result.authToken || '';
    checkBackendHealth(backendUrlInput.value);
  });

  // Check backend server status via service worker or direct
  async function checkBackendHealth(url) {
    statusBadge.textContent = 'Pinging...';
    statusBadge.className = 'status-badge';
    statusDot.className = 'status-dot';

    const cleanUrl = (url || DEFAULT_BACKEND).replace(/\/+$/, '');
    try {
      const res = await fetch(`${cleanUrl}/`, { method: 'GET' });
      if (res.ok) {
        statusBadge.textContent = 'CONNECTED';
        statusBadge.className = 'status-badge online';
        statusDot.className = 'status-dot online';
      } else {
        throw new Error('Non-200 response');
      }
    } catch {
      // Fallback try with 127.0.0.1 if localhost failed
      if (cleanUrl.includes('localhost')) {
        try {
          const fallback = cleanUrl.replace('localhost', '127.0.0.1');
          const res2 = await fetch(`${fallback}/`, { method: 'GET' });
          if (res2.ok) {
            backendUrlInput.value = fallback;
            chrome.storage.local.set({ backendUrl: fallback });
            statusBadge.textContent = 'CONNECTED';
            statusBadge.className = 'status-badge online';
            statusDot.className = 'status-dot online';
            return;
          }
        } catch {}
      }
      statusBadge.textContent = 'OFFLINE';
      statusBadge.className = 'status-badge offline';
      statusDot.className = 'status-dot offline';
    }
  }

  // Save settings
  saveBtn.addEventListener('click', () => {
    const backendUrl = backendUrlInput.value.trim() || DEFAULT_BACKEND;
    const authToken = authTokenInput.value.trim();

    chrome.storage.local.set({ backendUrl, authToken }, () => {
      showToast('Settings saved successfully!');
      checkBackendHealth(backendUrl);
    });
  });

  // Quick Connect Dev Mode
  quickAuthBtn.addEventListener('click', async () => {
    const backendUrl = backendUrlInput.value.trim() || DEFAULT_BACKEND;
    quickAuthBtn.disabled = true;
    quickAuthBtn.textContent = 'Connecting...';

    try {
      const cleanUrl = backendUrl.replace(/\/+$/, '');
      const loginRes = await fetch(`${cleanUrl}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: 'analyst@threatscan.ai',
          password: 'Password@123'
        })
      });

      if (loginRes.ok) {
        const data = await loginRes.json();
        if (data.access_token) {
          authTokenInput.value = data.access_token;
          chrome.storage.local.set({ backendUrl, authToken: data.access_token }, () => {
            showToast('Connected as Analyst (Dev)!');
            checkBackendHealth(backendUrl);
          });
        }
      } else {
        showToast('Connected to Backend!');
        checkBackendHealth(backendUrl);
      }
    } catch (err) {
      console.error(err);
      showToast('Backend unreachable');
    } finally {
      quickAuthBtn.disabled = false;
      quickAuthBtn.textContent = '⚡ Dev Connect';
    }
  });

  function showToast(msg) {
    toast.textContent = msg;
    toast.style.display = 'block';
    setTimeout(() => {
      toast.style.display = 'none';
    }, 2500);
  }

  backendUrlInput.addEventListener('change', () => {
    checkBackendHealth(backendUrlInput.value.trim());
  });
});
