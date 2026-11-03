# ThreatScan AI: Chrome Extension Deep Dive
## Complete Architecture, Installation & Presentation Guide

---

## 1. How Was the Extension Inserted / Installed?

When Ma'am asks: *"How did you install this extension into Chrome?"* or *"Did you publish it on the Web Store?"*

### Exact Installation Steps (Show this live if asked):
1. **Open Google Chrome** and in the address bar type:
   ```text
   chrome://extensions
   ```
2. In the top-right corner, toggle on **"Developer mode"**.
3. Click the **"Load unpacked"** button on the top-left toolbar.
4. In the file picker, navigate to your project directory and select the `extension` folder:
   ```text
   C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\extension
   ```
5. Chrome immediately reads `manifest.json`, validates the permissions, and loads **"ThreatScanAI — Gmail Threat & Phishing Scanner"** with its custom shield icon.
6. The extension is now active and will automatically inject its security script whenever `https://mail.google.com` is loaded!

---

## 2. Complete Architecture: How the Extension Works

The extension consists of **4 key parts** working together:

```
┌─────────────────────────────────────────────────────────────┐
│                       GOOGLE CHROME                         │
│                                                             │
│  [ Gmail Web Page: https://mail.google.com ]                │
│                         │                                   │
│   DOM MutationObserver  │ Injected into Gmail DOM           │
│   detects new emails    ▼                                   │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ content/gmail-content-script.js                       │  │
│  │ • Reads sender, subject, and links                    │  │
│  │ • Injects "Scan with ThreatScanAI" action button      │  │
│  │ • Injects threat badge next to sender name            │  │
│  └───────────────────────────────────────────────────────┘  │
│                         │                                   │
│                         │ chrome.runtime.sendMessage()      │
│                         │ (Internal Chrome IPC message)     │
│                         ▼                                   │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ background.js (Manifest V3 Service Worker)            │  │
│  │ • Runs in isolated privileged background environment  │  │
│  │ • Bypasses Gmail CSP & Mixed-Content (HTTPS -> HTTP)  │  │
│  │ • Attaches JWT Bearer Authorization token             │  │
│  └───────────────────────────────────────────────────────┘  │
│                         │                                   │
└─────────────────────────┼───────────────────────────────────┘
                          │
                          │ HTTP POST /api/v1/scans
                          ▼
┌─────────────────────────────────────────────────────────────┐
│     FASTAPI BACKEND SERVER (http://127.0.0.1:8500)          │
│     • Runs ML Fusion, ICANN RDAP, SPF/DMARC analysis        │
│     • Returns Risk Score (0-100) and Explainable Clues      │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. File-by-File Breakdown of the Extension

### 1. `extension/manifest.json` (Configuration & Permissions)
* **Standard**: Google Chrome **Manifest V3** (the latest, modern standard enforced by Google).
* **Key Sections**:
  * `"permissions": ["activeTab", "scripting", "storage"]`:
    * `storage`: Persists the user's JWT auth token and backend URL.
    * `activeTab`: Allows user-initiated inspection of the currently open tab.
  * `"host_permissions"`:
    * `"https://mail.google.com/*"`: Grants access to inspect Gmail pages.
    * `"http://127.0.0.1:8500/*"`: Grants permission to communicate with our local FastAPI backend.
  * `"content_scripts"`:
    * Tells Chrome to automatically execute `content/gmail-content-script.js` and `content/gmail-content-script.css` when the user navigates to `https://mail.google.com/*`.
  * `"background"`:
    * Declares `background.js` as the event-driven **Service Worker**.

---

### 2. `extension/content/gmail-content-script.js` (DOM Injection)
* **What it does**: This script runs inside the context of the Gmail web application.
* **How it handles Gmail's Dynamic SPA (Single Page Application)**:
  * Gmail does not reload the page when you click an email.
  * We use a **`MutationObserver`** that continuously watches the DOM tree for changes (e.g., when a user opens an email reading pane).
* **Two Operating Tiers**:
  1. **Tier 1 — Inbox List Triage**: Scans visible email rows in the inbox, checks cached sender reputation, and adds a small green/red safety pill before the sender's name.
  2. **Tier 2 — Reading Pane Forensics**: When an email is opened, it injects a **"Scan with ThreatScanAI"** button into the email toolbar. When clicked, it extracts the sender email, subject line, and body text.
* **Why it doesn't make direct API calls**:
  * Gmail runs on `https://`. Our local backend runs on `http://127.0.0.1:8500`.
  * If a webpage script on HTTPS tries to call an HTTP API, Chrome blocks it with a **Mixed Content Error** or **Content Security Policy (CSP) violation**.
  * Solution: The content script calls `chrome.runtime.sendMessage({ action: 'scanEmail', payload: ... })` to delegate the request to `background.js`.

---

### 3. `extension/background.js` (The Privileged Bridge)
* **What it does**: Runs in the background as a Chrome Extension Service Worker.
* **Why it is critical**:
  * Service workers have privileged network permissions defined in `host_permissions`. They are **NOT subject to the page's CSP or Mixed Content restrictions**.
  * It listens for messages using `chrome.runtime.onMessage.addListener()`.
  * When `action === 'scanEmail'` is received:
    1. It retrieves the JWT authentication token from `chrome.storage.local`.
    2. It packages the email data into a `FormData` object with `channel = 'email'`.
    3. It performs a standard `fetch('http://127.0.0.1:8500/api/v1/scans', ...)` with the `Authorization: Bearer <token>` header.
    4. When FastAPI replies with the analysis result, `background.js` sends it back to the content script via `sendResponse({ success: true, data })`.
    5. The content script then renders the verdict banner directly above the email body.

---

### 4. `extension/popup/popup.html` & `popup.js` (Toolbar Menu)
* **What it does**: The popup UI that appears when you click the ThreatScan AI shield icon in Chrome's top-right toolbar.
* **Features**:
  * Shows real-time connection status to the backend (`127.0.0.1:8500` - Online/Offline).
  * Quick-scan input field: Allows users to paste any suspicious link, phone number, or SMS text to scan it immediately without leaving their current tab.
  * Shortcut link to open the full ThreatScan AI Web Dashboard (`http://localhost:5200`).

---

## 4. Top 7 Questions Ma'am Will Ask & Exact Answers

### Q1: *"How does the extension know an email is opened without reloading the page?"*
* **Answer**: *"Ma'am, Gmail is a Single Page Application (SPA). It uses JavaScript to dynamically replace the DOM content when an email is clicked. We used JavaScript's native `MutationObserver` API. Our content script attaches an observer to the main container. As soon as Gmail renders the email reading pane elements (such as `div.adn` and `h2.hP`), our script detects the change, extracts the email metadata, and mounts our security button."*

### Q2: *"Why didn't you make the API fetch call directly from `gmail-content-script.js`?"*
* **Answer**: *"Because of browser security policies: **Mixed Content Policy** and **Content Security Policy (CSP)**. Gmail is served over secure HTTPS (`https://mail.google.com`). If a script injected into an HTTPS page tries to call an unencrypted HTTP endpoint (`http://127.0.0.1:8500`), the browser immediately blocks it. By routing the request through our `background.js` service worker via Chrome's internal message passing (`chrome.runtime.sendMessage`), we bypass page-level CSP because service workers possess independent host permissions."*

### Q3: *"What is Manifest V3, and why did you use it instead of Manifest V2?"*
* **Answer**: *"Google has officially deprecated Manifest V2 in favor of Manifest V3. Manifest V3 replaces persistent, memory-heavy background pages with lightweight, event-driven Service Workers. It also enforces stricter security: remote code execution is banned, and all scripts must be packaged locally within the extension. Our extension fully complies with Google's latest standards."*

### Q4: *"Does your extension steal or store my personal emails?"*
* **Answer**: *"Absolutely not, Ma'am. The extension adheres to strict privacy principles:
  1. It only inspects the email that the user explicitly clicks to scan.
  2. It does not send data to any third-party cloud servers or external analytics.
  3. The data is sent strictly to our own local FastAPI server on `127.0.0.1:8500`, where it is analyzed and stored solely inside our local encrypted database."*

### Q5: *"How do you inject the buttons and badges without breaking Gmail's styling?"*
* **Answer**: *"We scoped our CSS inside `extension/content/gmail-content-script.css` using custom prefixed classes like `.threatscan-badge`, `.threatscan-btn`, and `.threatscan-banner`. We use standard Flexbox and inline SVG icons with explicit `z-index` and non-destructive DOM insertion (`insertAdjacentElement`), ensuring Gmail's original layout, reply buttons, and responsive styles remain completely intact."*

### Q6: *"How is authentication handled between the extension and backend?"*
* **Answer**: *"The extension uses `chrome.storage.local` to store the JWT session token. When the user logs in to the ThreatScan AI web dashboard or extension popup, the token is saved. The background worker automatically injects this token as an `Authorization: Bearer <token>` header in all API calls, ensuring all scans are authenticated."*

### Q7: *"Can this extension run on other browsers like Microsoft Edge or Brave?"*
* **Answer**: *"Yes. Because Google Chrome, Microsoft Edge, Brave, and Opera are all based on the Chromium open-source engine, our Manifest V3 extension is 100% compatible with all Chromium-based browsers without any code modification."*
