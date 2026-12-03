// Stub of the chrome APIs the content script uses, plus a runner the test driver calls as
// window.runHarness(). Each response simulates what the background worker can return.
const HOSTILE = '<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>';
window.__nextResponse = null;
window.chrome = {
  runtime: {
    lastError: null,
    sendMessage(message, callback) {
      window.__lastMessage = message;
      setTimeout(() => callback(window.__nextResponse), 50);
    },
  },
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function scanWith(response) {
  window.__nextResponse = response;
  document.querySelector('.threatscan-scan-btn').click();
  await sleep(400);
  return document.querySelector('.threatscan-verdict-banner');
}
const injected = (el) => !!el && !!el.querySelector('img[src="x"], script');

window.runHarness = async () => {
  const out = [];
  const check = (label, ok) => out.push(`${ok ? 'PASS' : 'FAIL'}  ${label}`);
  for (let i = 0; i < 30 && !document.querySelector('.threatscan-scan-btn'); i++) await sleep(200);
  check('scan button injected into the open email', !!document.querySelector('.threatscan-scan-btn'));

  let banner = await scanWith({ success: true, data: { risk_tier: 'Critical', risk_score: 97, detected_category: HOSTILE } });
  check('server verdict banner shown', !!banner && banner.textContent.includes('THREAT DETECTED'));
  check('hostile category rendered as text, not HTML', !injected(banner) && banner.textContent.includes('<img src=x'));
  check('message sent to the worker carries no token or backend URL',
    !('authToken' in window.__lastMessage.payload) && !('backendUrl' in window.__lastMessage.payload));
  banner.querySelector('.threatscan-dismiss-btn').click();
  check('Dismiss works under a Gmail-like CSP', !document.querySelector('.threatscan-verdict-banner'));

  banner = await scanWith({ success: true, data: { risk_tier: '"><img src=x onerror=alert(1)>', risk_score: 10, detected_category: 'ok' } });
  check('hostile risk tier rendered safely', !injected(banner));
  banner.querySelector('.threatscan-dismiss-btn').click();

  banner = await scanWith({ success: false, code: 'AUTH_REQUIRED', error: 'Sign in from the ThreatScanAI extension popup to scan emails.' });
  check('not signed in: sign-in notice, no verdict', !!banner && banner.textContent.includes('Sign in from the ThreatScanAI extension popup')
    && !banner.textContent.includes('VERIFIED') && !banner.textContent.includes('THREAT DETECTED'));
  banner.querySelector('.threatscan-dismiss-btn').click();

  banner = await scanWith({ success: false, error: 'Failed to fetch' });
  check('server offline: labelled OFFLINE ESTIMATE, never "verified"', !!banner && banner.textContent.includes('OFFLINE ESTIMATE')
    && !banner.textContent.includes('EMAIL VERIFIED') && banner.textContent.includes('not a full verdict'));
  banner.querySelector('.threatscan-dismiss-btn').click();

  const badge = document.querySelector('.threatscan-triage-badge');
  badge?.dispatchEvent(new MouseEvent('mouseenter'));
  await sleep(100);
  const tooltip = document.querySelector('.threatscan-floating-tooltip, .threatscan-tt, [class*="tooltip"]');
  check('inbox badge rendered for the row', !!badge);
  check('hostile sender/subject in the inbox tooltip rendered safely', !injected(tooltip) && !injected(badge));
  check('no injected script ran', window.__xss === undefined);
  return out;
};
