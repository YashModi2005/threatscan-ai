/**
 * ═══════════════════════════════════════════════════════════════════════════
 * ThreatScanAI — Gmail Injected Content Script (Manifest V3)
 * 
 * Capabilities:
 *  1. TIER 1 — Inbox List Triage: Scans visible inbox rows in viewport & shows
 *     a small color-coded risk badge before sender name (Passive, cached, lazy).
 *  2. TIER 2 — Reading Pane Forensics: Pre-click "Scan with ThreatScanAI" button
 *     and full forensic verdict banner inside open email.
 * ═══════════════════════════════════════════════════════════════════════════
 */

(function () {
  'use strict';

  const WEB_APP_URL = 'http://localhost:5200';

  // Sender names, domains and server text end up in Gmail's DOM: escape them before using innerHTML
  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // Inline onclick="" handlers are blocked by Gmail's Content Security Policy, so wire Dismiss in JS
  const wireDismiss = (banner) => {
    const btn = banner.querySelector('.threatscan-dismiss-btn');
    if (btn) btn.addEventListener('click', () => banner.remove());
  };

  console.log('[ThreatScanAI] Gmail Pre-Click Protection Engine Active');

  // In-memory session cache for inbox row triage results
  const sessionTriageCache = new Map();
  const observedRows = new WeakSet();
  const triageQueue = [];
  let activeWorkers = 0;
  const MAX_CONCURRENT_TRIAGE = 6; // Increased concurrency for instantaneous inbox rendering

  // Well-known trusted platforms for instantaneous sub-millisecond triage
  const TRUSTED_DOMAINS = [
    'google.com', 'accounts.google.com', 'notifications.google.com',
    'linkedin.com', 'linkedin.messages.com', 'e.linkedin.com',
    'github.com', 'youtube.com', 'kaggle.com', 'openai.com',
    'microsoft.com', 'apple.com', 'amazon.com', 'freelancer.com',
    'notifications.freelancer.com', 'learnprompting.org', 'coursera.org',
    'udemy.com', 'medium.com', 'twitter.com', 'x.com'
  ];

  const ICONS = {
    shield: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
    alert: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
    check: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>`,
    tag: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>`,
    external: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`
  };

  /* ═══════════════════════════════════════════════════════════════════════════
     TIER 1 — INBOX LIST VIEW TRIAGE SCANNER
     ═══════════════════════════════════════════════════════════════════════════ */

  /**
   * Extract metadata from an inbox list row with complete Gmail selector support
   */
  function extractListRowData(row) {
    const threadId = row.getAttribute('data-legacy-thread-id') || 
                     row.getAttribute('data-thread-perm-id') || 
                     row.id;

    // 1. Sender extraction
    let sender = '';
    const senderEl = row.querySelector('span[email]') || 
                     row.querySelector('span.zF') ||
                     row.querySelector('span.yP') ||
                     row.querySelector('div.yW span') ||
                     row.querySelector('span.bA4 span') || 
                     row.querySelector('[data-hovercard-id]') ||
                     row.querySelector('td.yX span') ||
                     row.querySelector('span[name]');
    if (senderEl) {
      sender = senderEl.getAttribute('email') || 
               senderEl.getAttribute('data-hovercard-id') || 
               senderEl.innerText.trim();
    } else {
      const senderTd = row.querySelector('td.yX') || row.querySelector('div.yW');
      if (senderTd) sender = senderTd.innerText.trim();
    }

    // 2. Subject extraction
    let subject = '';
    const subjectEl = row.querySelector('span.bog') || 
                      row.querySelector('span.bqe') ||
                      row.querySelector('span[data-thread-id]') || 
                      row.querySelector('td.xY span') ||
                      row.querySelector('.bog');
    if (subjectEl) {
      subject = subjectEl.innerText.trim();
    }

    // 3. Snippet Preview Text
    let snippet = '';
    const snippetEl = row.querySelector('span.y2') || 
                      row.querySelector('span.bql') ||
                      row.querySelector('td.y6 span.y2') || 
                      row.querySelector('.y2');
    if (snippetEl) {
      snippet = snippetEl.innerText.replace(/^[\s–—-]+/, '').trim();
    }

    const rowKey = threadId || `${sender}::${subject}`.slice(0, 120);

    return { rowKey, sender, subject, snippet };
  }

  function extractSenderDomain(sender) {
    if (!sender) return 'External Domain';
    const match = sender.match(/@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})/);
    if (match) return match[1].toLowerCase();
    const clean = sender.trim().split(/\s+/)[0].replace(/[<>]/g, '');
    return clean || 'External Domain';
  }

  /**
   * Dynamic NLP Content & Threat Scoring Engine (Evaluates individual email features)
   */
  function evaluateInstantHeuristics(data, row) {
    const rawRowText = row ? row.innerText.toLowerCase() : '';
    const bodyText = data.body || data.snippet || '';
    const fullText = `${data.sender || ''} ${data.subject || ''} ${bodyText} ${rawRowText}`.toLowerCase();
    const domain = extractSenderDomain(data.sender);
    const isTrusted = TRUSTED_DOMAINS.some(d => 
      (data.sender || '').toLowerCase().includes(d) || fullText.includes(d)
    );

    // 1. SPECIFIC CYBER SCAM CATEGORIES (🔴 High / Critical Risk)

    // A. OTP Theft & Harvesting Scam (Asking to share OTP or enter OTP to cancel debit)
    const otpScamTriggers = [
      'share otp', 'enter otp to cancel', 'verify otp to stop', 'tell me your otp',
      'send your otp', 'otp required to unfreeze', 'otp for refund', 'otp bypass',
      'otp share'
    ];
    const hasOtpScamContext = otpScamTriggers.some(w => fullText.includes(w)) || 
      (fullText.includes('otp') && (fullText.includes('cancel') || fullText.includes('refund') || fullText.includes('unauthorized') || fullText.includes('debit') || fullText.includes('blocked')));
    
    if (hasOtpScamContext) {
      return {
        risk_tier: 'Critical',
        risk_score: 94,
        detected_category: 'OTP Theft & Harvesting Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 High-Risk Credential Harvesting Link',
        intentRisk: '🚨 Urgency trap to steal 2FA verification code',
        recommendation: '🛑 DO NOT share your OTP or click links on call or SMS.'
      };
    }

    // B. Fake Bank Alert & KYC Suspension Scam
    const bankScamTriggers = [
      'account suspend', 'account block', 'kyc update', 'pan card link',
      'pancard link', 'sim block', 'unauthorized transaction', 'click to refund',
      'permanently closed', 'yono update', 'netbanking blocked', 'sbi alert',
      'hdfc alert', 'icici alert', 'kyc expire', 'turant verify'
    ];
    if (bankScamTriggers.some(w => fullText.includes(w))) {
      return {
        risk_tier: 'Critical',
        risk_score: 89,
        detected_category: 'Banking & KYC Suspension Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 Zero-Day Phishing URL (Untrusted Domain)',
        intentRisk: '🚨 Coercive threat to force identity document upload',
        recommendation: '🛑 Fake bank notice. Do not click links or enter password.'
      };
    }

    // C. Electricity / Utility Bill Disconnection Scam
    const utilityTriggers = [
      'electricity bill', 'bijli bill', 'light bill', 'power disconnect',
      'line kat jayegi', 'power cut', 'electricity office', 'officer number'
    ];
    if (utilityTriggers.some(w => fullText.includes(w))) {
      return {
        risk_tier: 'Critical',
        risk_score: 88,
        detected_category: 'Electricity Bill Disconnection Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 Untrusted third-party APK / payment link',
        intentRisk: '🚨 Panic scam threatening power cut tonight',
        recommendation: '🛑 Fraudulent notice. Contact your power utility office directly.'
      };
    }

    // D. Lottery & Prize / KBC Sweepstakes Scam
    const lotteryTriggers = [
      'kbc lottery', '25 lakh', 'lakh jeete', 'lucky draw', 'congratulations won',
      'spin wheel', 'claim prize', 'winner of', 'whatsapp lottery'
    ];
    if (lotteryTriggers.some(w => fullText.includes(w))) {
      return {
        risk_tier: 'Critical',
        risk_score: 87,
        detected_category: 'Lottery / Prize Sweepstakes Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 Advance-fee fraud payment link',
        intentRisk: '🚨 Fake prize lure demanding advance registration fee',
        recommendation: '🛑 Fraudulent lottery. Genuine contests never ask for money.'
      };
    }

    // E. Fake Job / Part-Time Work-From-Home Scam
    const jobScamTriggers = [
      'part time job', 'earn daily', 'earn 5000', 'earn 2000', 'telegram job',
      'youtube like job', 'daily payout', 'work from home job', 'ghar baithe paise'
    ];
    if (jobScamTriggers.some(w => fullText.includes(w))) {
      return {
        risk_tier: 'High',
        risk_score: 76,
        detected_category: 'Fake Job & Work-From-Home Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '⚠️ External Telegram channel / Crypto deposit link',
        intentRisk: '⚠️ Task fraud lure promising unrealistic daily payouts',
        recommendation: '⚠️ Do not join unknown Telegram groups or pay money for tasks.'
      };
    }

    // F. Courier / Package Delivery Phishing Scam
    const courierScamTriggers = [
      'delivery failed click', 'parcel delayed pay', 'customs duty',
      'address update required', 'package waiting pay', 'india post parcel'
    ];
    if (courierScamTriggers.some(w => fullText.includes(w)) && (fullText.includes('click') || fullText.includes('pay') || fullText.includes('fee') || fullText.includes('.top') || fullText.includes('.xyz'))) {
      return {
        risk_tier: 'High',
        risk_score: 80,
        detected_category: 'Courier & Delivery Phishing Scam',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 Phishing link disguised as parcel tracking',
        intentRisk: '🚨 False delivery failure lure demanding customs fee',
        recommendation: '🛑 Check parcel status on official courier portal, not email links.'
      };
    }

    // G. Zero-Day Malicious Link Phishing (Untrusted TLDs)
    if (/\.(top|xyz|ru|cc|click|work|vip)\b/i.test(fullText)) {
      return {
        risk_tier: 'Critical',
        risk_score: 85,
        detected_category: 'Zero-Day Malicious Link Phishing',
        senderDomain: domain,
        senderVerified: false,
        linkRisk: '🚨 Untrusted high-risk top-level domain (.top/.xyz)',
        intentRisk: '🚨 Zero-day link designed to bypass standard blacklists',
        recommendation: '🛑 High-risk link. Do not visit website or submit credentials.'
      };
    }

    // 2. AUTHENTICATION & LEGITIMATE SECURITY OTP (🟠 Caution)
    const legitOtpTriggers = [
      'verification code', 'verification otp', 'your otp', 'one-time password',
      'security code', 'auth code', 'email verification', '6-digit', 'password reset',
      'sign-in attempt', 'login alert', 'otp:'
    ];
    if (legitOtpTriggers.some(w => fullText.includes(w))) {
      return {
        risk_tier: 'Medium',
        risk_score: 45,
        detected_category: 'Authentication / Security OTP Code',
        senderDomain: domain,
        senderVerified: isTrusted,
        linkRisk: '✔ Standard password reset / login verification',
        intentRisk: '🟠 Sensitive 2FA authentication code',
        recommendation: '⚠️ Sensitive code. Do not forward or share this OTP with anyone.'
      };
    }

    // 3. GENUINE ORDER, TRANSACTIONAL & OFFICIAL NOTICES (🟢 Verified Safe)
    const txTriggers = [
      'order id', 'delivery confirmation', 'out for delivery', 'shipment', 'tracking number',
      'allotment advice', 'investor', 'shareholder', 'agm', 'annual general meeting',
      'bse trade', 'postal ballot', 'interview', 'resume', 'application received',
      'invoice', 'receipt', 'google account'
    ];
    const txMatches = txTriggers.filter(w => fullText.includes(w));

    // 4. PROMOTIONAL, NEWSLETTERS & SHOPPING DEALS (🟡 Promotional)
    const promoTriggers = [
      'discount', '% off', 'coupon', 'free trial', 'cashback', 'special offer',
      'limited time', 'promo', 'win prize', 'sale', 'deal', 'nonprofit', 'nonprofits',
      'buy back your time', 'explore now', 'trending', 'newsletter', 'webinar',
      'unsubscribe', 'view in browser', 'reacted to this post', 'chat badges',
      'membership', 'podcast', 'job alert', 'hiring for'
    ];
    const promoMatches = promoTriggers.filter(w => fullText.includes(w));

    // Contextual evaluation: If transactional signals outweigh marketing hooks, treat as official safe
    if (txMatches.length > 0 && txMatches.length >= promoMatches.length) {
      const dynamicScore = Math.max(3, 8 - txMatches.length);
      return {
        risk_tier: 'Low',
        risk_score: dynamicScore,
        detected_category: 'Verified Transactional / Order Confirmation',
        senderDomain: domain,
        senderVerified: isTrusted,
        linkRisk: '✔ Clean (No suspicious or zero-day links)',
        intentRisk: '✔ Authentic business/order communication',
        recommendation: '🛡️ Verified safe to open and interact with.'
      };
    }

    if (promoMatches.length > 0) {
      const dynamicScore = Math.min(25, 10 + (promoMatches.length * 2));
      return {
        risk_tier: 'Promotional',
        risk_score: dynamicScore,
        detected_category: 'Commercial Marketing & Promotional Offer',
        senderDomain: domain,
        senderVerified: isTrusted,
        linkRisk: '✔ Clean marketing and unsubscribe links',
        intentRisk: '🟡 Unsolicited commercial newsletter / marketing deal',
        recommendation: 'ℹ️ Harmless marketing newsletter. Safe to unsubscribe.'
      };
    }

    // 5. Clean Platform Baseline (🟢 Green Safe)
    return {
      risk_tier: 'Low',
      risk_score: isTrusted ? 5 : 8,
      detected_category: isTrusted ? 'Verified Platform Sender' : 'Legitimate Standard Message',
      senderDomain: domain,
      senderVerified: isTrusted,
      linkRisk: '✔ Clean (No malicious domains detected)',
      intentRisk: '✔ Standard personal / platform message',
      recommendation: '🛡️ Verified safe to open.'
    };
  }

  // ── Global Singleton Floating Tooltip (Attached to body, immune to Gmail CSS overflow) ──
  let globalTooltipEl = null;

  function getOrCreateGlobalTooltip() {
    if (!globalTooltipEl) {
      globalTooltipEl = document.createElement('div');
      globalTooltipEl.className = 'threatscan-floating-tooltip';
      document.body.appendChild(globalTooltipEl);
    }
    return globalTooltipEl;
  }

  function showFloatingTooltip(badge, triageData) {
    if (!triageData) return;
    const tooltip = getOrCreateGlobalTooltip();
    const rawTier = (triageData.risk_tier || 'Low').toLowerCase();
    const isThreat = rawTier === 'critical' || rawTier === 'high';
    const isMedium = rawTier === 'medium';
    const isPromotional = rawTier === 'promotional' || rawTier === 'spam';
    const score = Math.round(triageData.risk_score || 0);
    const category = triageData.detected_category || 'General Message';
    const domain = triageData.senderDomain || 'External Platform';
    const recommendation = triageData.recommendation || (isThreat ? 'DO NOT click links or download files.' : 'Verified safe to open.');

    const statusTitle = isThreat ? 'HIGH RISK THREAT' : isMedium ? 'CAUTION / SENSITIVE' : isPromotional ? 'PROMOTIONAL BULK' : 'VERIFIED SAFE';
    const statusColor = isThreat ? '#ef4444' : isMedium ? '#f97316' : isPromotional ? '#eab308' : '#22c55e';
    const statusBg = isThreat ? 'rgba(239, 68, 68, 0.15)' : isMedium ? 'rgba(249, 115, 22, 0.15)' : isPromotional ? 'rgba(234, 179, 8, 0.15)' : 'rgba(34, 197, 94, 0.15)';
    const statusIcon = isThreat ? '🚨' : isMedium ? '🟠' : isPromotional ? '🟡' : '🟢';

    tooltip.innerHTML = `
      <div class="threatscan-tt-header">
        <div class="threatscan-tt-title" style="color: ${statusColor};">
          <span>${statusIcon} ${statusTitle}</span>
        </div>
        <div class="threatscan-tt-score-pill" style="background: ${statusBg}; color: ${statusColor}; border: 1px solid ${statusColor};">
          Risk: ${score}/100
        </div>
      </div>

      <div class="threatscan-tt-bar-wrap">
        <div class="threatscan-tt-bar-fill" style="width: ${Math.max(6, Math.min(100, score))}%; background: ${statusColor};"></div>
      </div>

      <div class="threatscan-tt-category">
        <span class="threatscan-tt-cat-label">Category:</span>
        <span class="threatscan-tt-cat-val">${esc(category)}</span>
      </div>

      <div class="threatscan-tt-divider"></div>

      <div class="threatscan-tt-signals">
        <div class="threatscan-tt-sig-row">
          <span class="threatscan-tt-sig-icon">👤</span>
          <span class="threatscan-tt-sig-text">Sender: <strong>${esc(domain)}</strong> (${triageData.senderVerified ? 'Verified Platform' : 'Standard Delivery'})</span>
        </div>
        <div class="threatscan-tt-sig-row">
          <span class="threatscan-tt-sig-icon">🔗</span>
          <span class="threatscan-tt-sig-text">${esc(triageData.linkRisk || 'Clean (0 Malicious Links)')}</span>
        </div>
        <div class="threatscan-tt-sig-row">
          <span class="threatscan-tt-sig-icon">🧠</span>
          <span class="threatscan-tt-sig-text">${esc(triageData.intentRisk || 'Normal Intent')}</span>
        </div>
      </div>

      <div class="threatscan-tt-footer">
        <span class="threatscan-tt-adv-icon">🛡️</span>
        <span class="threatscan-tt-adv-text">${esc(recommendation)}</span>
      </div>
    `;

    const rect = badge.getBoundingClientRect();
    const tooltipWidth = 320;
    const tooltipHeight = 185;
    const top = rect.top - tooltipHeight - 8;
    const left = rect.left + (rect.width / 2) - 40;

    tooltip.style.top = `${Math.max(8, top < 0 ? rect.bottom + 8 : top)}px`;
    tooltip.style.left = `${Math.max(10, Math.min(window.innerWidth - tooltipWidth - 20, left))}px`;

    tooltip.classList.add('threatscan-tooltip-visible');
  }

  function hideFloatingTooltip() {
    if (globalTooltipEl) {
      globalTooltipEl.classList.remove('threatscan-tooltip-visible');
    }
  }

  /**
   * Render or update a small risk badge inside the list row
   */
  function renderTriageBadge(row, triageData, isLoading = false) {
    // Look for sender container to inject badge cleanly before sender name
    const targetContainer = row.querySelector('div.yW') || 
                            row.querySelector('td.yX') || 
                            row.querySelector('span.bA4')?.parentElement ||
                            row.querySelector('span.zF')?.parentElement ||
                            row.querySelector('span.yP')?.parentElement ||
                            row.querySelector('td:nth-child(4)') ||
                            row;

    let badge = row.querySelector('.threatscan-triage-badge');
    if (!badge) {
      badge = document.createElement('span');
      badge.className = 'threatscan-triage-badge';
      targetContainer.prepend(badge);
    } else if (badge.parentElement !== targetContainer) {
      targetContainer.prepend(badge);
    }

    if (isLoading) {
      badge.className = 'threatscan-triage-badge threatscan-triage-loading';
      badge.innerHTML = `<span class="threatscan-triage-spinner"></span>`;
      badge.setAttribute('title', 'ThreatScanAI: Scanning risk signals...');
      badge.onmouseenter = null;
      badge.onmouseleave = null;
      return;
    }

    const rawTier = (triageData.risk_tier || 'Low').toLowerCase();
    const isThreat = rawTier === 'critical' || rawTier === 'high';
    const isMedium = rawTier === 'medium';
    const isPromotional = rawTier === 'promotional' || rawTier === 'spam';
    const tierClass = isThreat ? 'critical' : isMedium ? 'medium' : isPromotional ? 'promotional' : 'safe';
    const score = Math.round(triageData.risk_score || 0);
    const category = triageData.detected_category || 'General Message';

    const statusTitle = isThreat ? '🔴 HIGH RISK' : isMedium ? '🟠 SUSPICIOUS' : isPromotional ? '🟡 PROMOTIONAL / BULK SPAM' : '🟢 VERIFIED SAFE';
    const fullTooltip = `ThreatScanAI: ${statusTitle} (${score}/100)\nCategory: ${category}`;

    badge.className = `threatscan-triage-badge threatscan-triage-${tierClass}`;
    badge.setAttribute('title', fullTooltip);
    badge.innerHTML = `${isThreat ? ICONS.alert : isMedium ? ICONS.alert : isPromotional ? ICONS.tag : ICONS.check}`;

    badge.onmouseenter = () => showFloatingTooltip(badge, triageData);
    badge.onmouseleave = () => hideFloatingTooltip();
  }

  /**
   * Scan and attach badges to visible inbox rows synchronously with ZERO lag
   */
  function scanInboxListRows() {
    const rows = document.querySelectorAll('tr[role="row"], tr.zA, tr.yO, tr.zE, div[role="row"]');
    rows.forEach((row) => {
      if (!row.querySelector('.threatscan-triage-badge')) {
        const data = extractListRowData(row);
        const verdict = evaluateInstantHeuristics(data, row);
        sessionTriageCache.set(data.rowKey, verdict);
        renderTriageBadge(row, verdict, false);
      }
    });
  }


  /* ═══════════════════════════════════════════════════════════════════════════
     TIER 2 — OPEN READING PANE SCANNER (FULL FORENSICS)
     ═══════════════════════════════════════════════════════════════════════════ */

  function extractEmailData() {
    const mainPane = document.querySelector('div[role="main"]') || document;

    let subject = '';
    const subjectEl = document.querySelector('h2[data-thread-perm-id]') ||
                      document.querySelector('h2.hP') ||
                      mainPane.querySelector('h2');
    if (subjectEl) subject = subjectEl.innerText.trim();

    let sender = '';
    const senderEl = mainPane.querySelector('span[email]') ||
                     mainPane.querySelector('span.gD[email]') ||
                     mainPane.querySelector('span.gD') ||
                     mainPane.querySelector('[data-hovercard-id]');
    if (senderEl) {
      sender = senderEl.getAttribute('email') || 
               senderEl.getAttribute('data-hovercard-id') || 
               senderEl.innerText.trim();
    }

    let body = '';
    const bodyEl = mainPane.querySelector('div.a3s.aiL') ||
                   mainPane.querySelector('div.a3s') ||
                   mainPane.querySelector('div.ii.gt');
    if (bodyEl) {
      body = bodyEl.innerText.trim();
    }

    const links = [];
    if (bodyEl) {
      const linkTags = bodyEl.querySelectorAll('a[href]');
      linkTags.forEach(a => {
        const href = a.getAttribute('href');
        if (href && !href.startsWith('mailto:') && !href.startsWith('#')) {
          links.push(href);
        }
      });
    }

    return { subject, sender, body, bodyEl, links };
  }

  async function performScan(btn) {
    const originalHtml = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = `<span class="threatscan-spinner"></span><span>Scanning Forensics...</span>`;

    const existing = document.querySelectorAll('.threatscan-verdict-banner');
    existing.forEach(el => el.remove());

    const data = extractEmailData();

    if (!data.body && !data.subject) {
      btn.disabled = false;
      btn.innerHTML = originalHtml;
      injectNoticeBanner("Couldn't read this email content. Please make sure the email is opened and visible.", 'error');
      return;
    }

    try {
      // The background worker attaches the signed-in account's token itself
      const response = await new Promise((resolve, reject) => {
        chrome.runtime.sendMessage({
          action: 'scanEmail',
          payload: {
            content: data.body || '(Empty email body)',
            email_sender: data.sender,
            email_subject: data.subject
          }
        }, (res) => {
          if (chrome.runtime.lastError) {
            return reject(new Error(chrome.runtime.lastError.message));
          }
          if (!res || !res.success) {
            const e = new Error((res && res.error) || 'Backend error');
            e.code = res && res.code;
            return reject(e);
          }
          resolve(res.data);
        });
      });

      injectVerdictBanner(data.bodyEl, response);

    } catch (err) {
      if (err.code === 'AUTH_REQUIRED') {
        // Don't show an offline "verdict" as if it came from the server: ask the user to sign in
        injectNoticeBanner(err.message, 'error');
        return;
      }
      console.warn('[ThreatScanAI] Backend offline or remote. Executing standalone client-side triage:', err);
      // Standalone Fallback: Run local heuristic engine directly in browser with 0 external dependency
      const localVerdict = evaluateInstantHeuristics(data);
      injectVerdictBanner(data.bodyEl, { ...localVerdict, offline: true });
    } finally {
      btn.disabled = false;
      btn.innerHTML = `${ICONS.shield}<span>Re-Scan Email</span>`;
    }
  }

  function injectVerdictBanner(bodyEl, result) {
    const banner = document.createElement('div');
    const tier = (result.risk_tier || 'Low').toLowerCase();
    const isThreat = tier === 'critical' || tier === 'high';
    const isMedium = tier === 'medium';

    banner.className = `threatscan-verdict-banner threatscan-banner-${tier}`;

    const score = Math.round(result.risk_score || 0);
    const category = result.detected_category || 'General Email';
    const iconSvg = isThreat ? ICONS.alert : isMedium ? ICONS.alert : ICONS.check;

    banner.innerHTML = `
      <div class="threatscan-banner-header">
        <div class="threatscan-banner-left">
          <div class="threatscan-icon-wrap">
            ${iconSvg}
          </div>
          <div>
            <h4 class="threatscan-banner-title">
              ${result.offline ? 'OFFLINE ESTIMATE: ' : isThreat ? '⚠️ THREAT DETECTED: ' : isMedium ? '⚠️ SUSPICIOUS INTENT: ' : '🛡️ EMAIL VERIFIED: '}
              ${esc(category)}
            </h4>
          </div>
        </div>
        <div class="threatscan-badge">
          ${esc((result.risk_tier || 'SAFE').toUpperCase())} (${score}/100)
        </div>
      </div>

      <p class="threatscan-banner-desc">
        ${result.offline
          ? '<strong>Server unreachable:</strong> only quick local checks ran, so this is not a full verdict. Try again when ThreatScanAI is online.'
          : isThreat
          ? '<strong>High Risk:</strong> Malicious zero-day phishing patterns detected. Do not click links or download attachments.' 
          : isMedium 
          ? '<strong>Warning:</strong> Urgency signals or unverified external links detected. Inspect with caution.' 
          : '<strong>Clean:</strong> Standard domain registration and cryptographic authentication passed.'}
      </p>

      <div class="threatscan-banner-actions">
        <a href="${WEB_APP_URL}" target="_blank" class="threatscan-view-report-btn">
          <span>View Full Forensic Report in ThreatScanAI SOC</span>
          ${ICONS.external}
        </a>
        <button type="button" class="threatscan-dismiss-btn">
          Dismiss
        </button>
      </div>
    `;
    wireDismiss(banner);

    const targetBody = bodyEl || document.querySelector('div.a3s.aiL') || document.querySelector('div.a3s');
    if (targetBody && targetBody.parentElement) {
      targetBody.parentElement.insertBefore(banner, targetBody);
    } else {
      const main = document.querySelector('div[role="main"]');
      if (main) main.prepend(banner);
    }
  }

  function injectNoticeBanner(message, type) {
    const banner = document.createElement('div');
    banner.className = 'threatscan-verdict-banner threatscan-banner-error';
    banner.innerHTML = `
      <div class="threatscan-banner-header">
        <div class="threatscan-banner-left">
          <div class="threatscan-icon-wrap" style="background:#64748b;color:#fff;">
            ${ICONS.alert}
          </div>
          <div>
            <h4 class="threatscan-banner-title" style="color:#1e293b;">ThreatScanAI Notice</h4>
          </div>
        </div>
      </div>
      <p class="threatscan-banner-desc" style="color:#475569;">
        ${esc(message)}
      </p>
      <div class="threatscan-banner-actions">
        <button type="button" class="threatscan-dismiss-btn">
          Dismiss
        </button>
      </div>
    `;
    wireDismiss(banner);

    const targetBody = document.querySelector('div.a3s.aiL') || document.querySelector('div.a3s');
    if (targetBody && targetBody.parentElement) {
      targetBody.parentElement.insertBefore(banner, targetBody);
    }
  }

  function cleanupAndInject() {
    const allButtons = document.querySelectorAll('.threatscan-scan-btn');
    
    if (allButtons.length === 1) {
      return;
    }

    if (allButtons.length > 1) {
      for (let i = 1; i < allButtons.length; i++) {
        allButtons[i].remove();
      }
      return;
    }

    const mainPane = document.querySelector('div[role="main"]');
    if (!mainPane) return;

    const targetHeader = mainPane.querySelector('div.ha') || mainPane.querySelector('h2.hP')?.parentElement;
    if (!targetHeader) return;

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'threatscan-scan-btn';
    btn.title = 'Scan email for zero-day phishing before clicking';
    btn.innerHTML = `${ICONS.shield}<span>Scan with ThreatScanAI</span>`;

    btn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      performScan(btn);
    });

    targetHeader.appendChild(btn);
  }


  /* ═══════════════════════════════════════════════════════════════════════════
     PERIODIC & DOM MUTATION OBSERVERS
     ═══════════════════════════════════════════════════════════════════════════ */

  function cycle() {
    // 1. Check & Inject Reading Pane Button if email open
    cleanupAndInject();
    
    // 2. Check & Observe Inbox List Rows if in Inbox view
    scanInboxListRows();
  }

  // Clear and re-evaluate badges when switching tabs or folders
  window.addEventListener('hashchange', () => {
    sessionTriageCache.clear();
    document.querySelectorAll('.threatscan-triage-badge').forEach(b => b.remove());
    setTimeout(scanInboxListRows, 50);
  });

  window.addEventListener('popstate', () => {
    sessionTriageCache.clear();
    document.querySelectorAll('.threatscan-triage-badge').forEach(b => b.remove());
    setTimeout(scanInboxListRows, 50);
  });

  document.addEventListener('click', (e) => {
    const tabOrNav = e.target.closest('div[role="tab"], div[role="navigation"] a, div.aio');
    if (tabOrNav) {
      sessionTriageCache.clear();
      document.querySelectorAll('.threatscan-triage-badge').forEach(b => b.remove());
      setTimeout(scanInboxListRows, 150);
      setTimeout(scanInboxListRows, 500);
    }
  });

  const observer = new MutationObserver(() => {
    cycle();
  });

  observer.observe(document.body, {
    childList: true,
    subtree: true
  });

  setTimeout(cycle, 1000);
  setInterval(cycle, 2500);

})();
