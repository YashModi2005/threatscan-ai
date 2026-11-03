# ThreatScan AI — React 19 Frontend Web Console

This directory contains the React 19, TypeScript, and Tailwind CSS frontend application for **ThreatScan AI**.

---

## Features & Views

- **Scan Composer**: Omnichannel submission workspace for Email, SMS, WhatsApp, and QR codes.
- **Staged Verdict Reveal**: Progressive disclosure animation displaying risk score, severity tier, SHAP feature weights, and recommended defensive actions.
- **Forensic Scan History**: Paginated, filterable table of past scans.
- **Threat Trends**: Visual distribution of threat categories and channels using Recharts.
- **Empirical Benchmarks**: Comparative detection lift graphs (Zero-Day ML vs. Static Blocklists).
- **Forensic Admin Dashboard**: Real-time user accounts, database scans, and analytics.

---

## Running the Frontend

### Option 1: Zero-Node Python Serving (Production Bundle)
ThreatScan AI packages the pre-built production distribution in `frontend/dist/`. You can serve it directly with Python:
```bash
python serve_frontend.py
```
This starts the static server with built-in API proxy on `http://127.0.0.1:5200` without requiring Node.js.

### Option 2: Development Server (Node.js)
If you wish to modify components and use Hot Module Replacement (HMR):
```bash
npm install
npm run dev
```

### Building for Production
```bash
npm run build
```
This compiles TypeScript sources and bundles assets into `dist/`.
