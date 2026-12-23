# ThreatScan AI: Complete Project Flow & Codebase Guide
## Capstone Project – II Defense & Evaluation Walkthrough

---

## SECTION 1: How to Present the Live Project (Screen by Screen)

When Ma'am asks you to show the project, follow this exact sequence. Keep your explanation practical and confident.

### Step 1: Open the Application & Show Authentication
* **What you open**: Browser tab at `http://localhost:5200`
* **What Ma'am sees**: The Executive Sign-In modal or Top Navigation Bar.
* **What to say**:
  > *"Ma'am, ThreatScan AI is a multi-channel scam and phishing detection platform. First, access is protected by role-based authentication. Users can sign in using password or a secure 6-digit Email OTP sent directly to their Gmail via SMTP."*
* **What to click**: Sign in as `analyst@threatscan.ai` or demonstrate the OTP sign-in.

---

### Step 2: Show the Executive Threat Dashboard (`/dashboard`)
* **What you open**: `http://localhost:5200/dashboard`
* **What Ma'am sees**:
  * Top Metric Cards: Total scans, Threats detected, Average risk score, and Link model accuracy.
  * Active Threat Posture Ring (e.g., High / Critical).
  * Recent Scans Feed on the left sidebar (`HistoryRail`).
* **What to say**:
  > *"This is our SOC Analyst Dashboard. Instead of just showing a blank scanner, it gives immediate situational awareness. We can see real-time statistics aggregated from our backend database, channel distribution (SMS vs. Email vs. QR), and recent high-risk detections."*

---

### Step 3: Demonstrate Multi-Channel Ingestion (`/scan`)
* **What you open**: Click **"New Scan"** or navigate to `http://localhost:5200/scan`
* **What Ma'am sees**: The Multi-Channel Ingestion Console with 4 selectable channel tabs:
  1. `SMS / Text Message`
  2. `Email Headers & Body`
  3. `WhatsApp / Social Chat`
  4. `QR Code Image (Quishing)`
* **What to say**:
  > *"Ma'am, modern scammers don't just attack through email. They attack via SMS smishing, QR code posters (quishing), and instant messengers. Our console normalizes all these inputs into a single intelligence pipeline."*

---

### Step 4: Perform a Live Scan & Show Staged Verdict
* **What to do**: Select **SMS** channel. Paste this real-world smishing test:
  ```text
  URGENT: Your HDFC bank account is suspended due to KYC non-compliance. Update your pan card immediately at http://hdfc-kyc-update.top to prevent permanent block.
  ```
* **Click**: **"Run ThreatScan Analysis"**
* **What Ma'am sees**:
  * An animated radar scan progress bar showing live checks (Entropy, RDAP, Heuristics).
  * The **Staged Verdict Reveal**: Score ring jumps to **88.5 / 100**, categorized as **CRITICAL**.
* **What to say**:
  > *"Here is our core innovation: Staged Verdict Reveal. The system doesn't just say 'Spam'. It gives a deterministic score of 88.5 (Critical Tier). Then it presents Explainable AI Clues:
  > 1. **Brand New Domain**: It queried ICANN RDAP in real-time and found `hdfc-kyc-update.top` was registered less than 14 days ago (+35 risk points).
  > 2. **High-Risk TLD**: It detected `.top` (+20 risk points).
  > 3. **Urgency & Financial Coercion**: High-urgency words like 'URGENT', 'suspended', 'immediately' (+25 risk points)."*

---

### Step 5: Show Email Forensics & QR Code Quishing
* **What to show**:
  * Switch to **Email Channel**: Show how pasting an email with SPF/DMARC headers parses SPF fail, domain mismatches, and display name spoofing (`HeaderAnalysisView.tsx`).
  * Switch to **QR Channel**: Upload a QR image (`qr_decoder.py` decodes the hidden URL using OpenCV/PyZbar and scores the target destination).
* **What to say**:
  > *"If an attacker uses QR codes to bypass email text filters, our OpenCV decoder extracts the embedded URL and feeds it directly into our domain age and ML engine."*

---

### Step 6: Show the Private Local AI Copilot (`/assistant`)
* **What you open**: Click **"AI Assistant"** tab (`http://localhost:5200/assistant`)
* **What Ma'am sees**: A cybersecurity chat interface.
* **What to say & do**:
  > *"Ma'am, enter a prompt like: 'Explain why the HDFC scan was rated Critical and what containment steps I should take.'
  > Notice that this is powered by a local Ollama daemon running Llama 3.1 on port 11434. No sensitive emails or employee credentials ever leave our local network. It is 100% private and offline-capable."*

---

### Step 7: Show Reports & Admin Telemetry
1. **Export Reports**: Click **"Export Incident PDF"** (ReportLab generates an audit PDF with hash and IOC table) and **"Export Excel Ledger"** (OpenPyXL audit spreadsheet).
2. **Swagger Docs & Admin**:
   * Open `http://localhost:8500/docs`: Show Ma'am the interactive FastAPI Swagger documentation.
   * Open `http://localhost:8500/admin/stats` and `/admin/users`: Show raw JSON telemetry and user management.

---

## SECTION 2: Complete Project Flow (End-to-End Data Flow)

When Ma'am asks: *"Explain how data moves from the browser to the database and back,"* explain these **6 Clear Steps**:

```
[ User Input (Text / File / QR) ]
               │
               ▼
1. Frontend Component (ScanComposer.tsx)
   • Packages inputs into multipart/form-data
               │
               ▼
2. API Service Layer (frontend/src/services/api.ts)
   • Attaches JWT Bearer token from sessionStorage
   • Sends HTTP POST -> http://localhost:8500/api/v1/scans
               │
               ▼
3. FastAPI Router (backend/app/api/scans.py -> create_scan())
   • Validates input using Pydantic schemas
   • Verifies JWT user session via Depends(get_current_user)
               │
               ▼
4. Four Parallel Analysis Services:
   ├── url_engine.py        --> Extracts URLs, queries ICANN RDAP (domain age), computes entropy
   ├── text_classifier.py   --> Scans NLP urgency keywords, financial coercion tokens
   ├── qr_decoder.py        --> Decodes QR image matrix via OpenCV + PyZbar
   └── email_parser.py      --> Parses RFC 822 MIME headers (SPF, DKIM, DMARC alignment)
               │
               ▼
5. ML Fusion Engine (backend/app/services/ml_fusion.py)
   • Combines all signals:
     Score = Message (up to 90) + Link_Points (RDAP age < 14d: +35, fake brand: +35, TLD: +20)
             + Message_And_Link (+15/+25) + Sender_Problems (+25 each, max 50) + XGBoost link model (-5 to +45)
   • Assigns Risk Tier:
     - Critical: >= 85
     - High:     65 - 84
     - Medium:   35 - 64
     - Low:      < 35
               │
               ▼
6. Database Persistence & Response (backend/app/models/user.py)
   • SQLAlchemy async session commits record to SQLite (threatscan.db)
   • Returns Pydantic ScanResponse object
   • Frontend receives JSON -> animates StagedVerdictReveal.tsx
```

---

## SECTION 3: Codebase & File-by-File Details

When Ma'am opens the project in VS Code and clicks on any folder or file, use this exact guide:

### 1. `backend/` Folder (FastAPI + SQLAlchemy + Python)

| File Path | What It Does / Key Responsibilities | Key Functions / Classes Inside |
| :--- | :--- | :--- |
| `backend/app/main.py` | **Application Entry Point**. Creates the FastAPI app instance, configures CORS, handles database startup lifespan, and registers all API routers. | `app = FastAPI(...)`, `lifespan()`, `app.include_router(...)` |
| `backend/app/core/config.py` | **Global Configuration**. Reads `.env` settings using Pydantic Settings (ports, JWT secret keys, DB path, Ollama URL). | `class Settings(BaseSettings)` |
| `backend/app/core/database.py` | **Database Engine**. Sets up async SQLite connection with SQLAlchemy 2.0, manages DB sessions, and provides the `get_db` dependency. | `engine`, `AsyncSessionLocal`, `get_db()`, `init_db()` |
| `backend/app/core/security.py` | **Authentication & Cryptography**. Handles Argon2 password hashing, JWT token creation/verification, and current user extraction. | `hash_password()`, `verify_password()`, `create_access_token()`, `get_current_user()` |
| `backend/app/models/user.py` | **Database ORM Entities**. Defines the relational tables in SQLite: Users, Scans, URLs, QR Codes, Email Headers, and Audit Logs. | `class User(Base)`, `class Scan(Base)`, `class URLRecord(Base)`, `class AuditLog(Base)` |
| `backend/app/schemas/scan.py` | **Pydantic Validation Models**. Validates incoming scan request bodies and outgoing JSON responses. | `class ScanCreate`, `class ScanResponse`, `class URLAnalysisItem` |
| `backend/app/schemas/auth.py` | **Auth Schemas**. Defines schemas for Login, Registration, OTP request, and Token responses. | `class LoginRequest`, `class OTPVerifyRequest`, `class Token` |

#### `backend/app/api/` (Endpoints):
| File Path | What It Does / Key Responsibilities | Key Endpoints |
| :--- | :--- | :--- |
| `api/scans.py` | **Main Scan Controller**. Receives scan submissions (text/files), coordinates all analysis services, saves results, and fetches history. | `POST /scans`, `GET /scans`, `GET /scans/{id}`, `DELETE /scans/{id}` |
| `api/auth.py` | **Authentication Controller**. Manages user registration, password login, email OTP generation and validation, and current session check. | `POST /auth/register`, `POST /auth/login`, `POST /auth/send-otp`, `POST /auth/verify-otp`, `GET /auth/me` |
| `api/assistant.py` | **AI Assistant Controller**. Interfaces with the local Ollama LLM to answer analyst questions and provide mitigation advice. | `POST /assistant/ask`, `GET /assistant/health` |
| `api/admin.py` | **Admin Controller**. Provides administrative endpoints to view all users, all scans, system-wide stats, and filter scans by analyst. | `GET /admin/users`, `GET /admin/scans`, `GET /admin/stats`, `GET /admin/user/{name}/scans` |
| `api/export.py` | **Export Controller**. Generates and streams PDF incident reports and Excel audit workbooks. | `GET /export/pdf/{scan_id}`, `GET /export/excel` |
| `api/trends.py` | **Analytics Controller**. Aggregates threat data over time and calculates channel breakdown percentages for charts. | `GET /trends/summary`, `GET /trends/timeline` |
| `api/metrics.py` | **Model Metrics Controller**. Serves validation benchmarks (accuracy, precision, recall, confusion matrix) to the frontend. | `GET /metrics/benchmarks` |

#### `backend/app/services/` (The Business Logic Engine):
| File Path | What It Does / Key Responsibilities | Key Functions |
| :--- | :--- | :--- |
| `services/ml_fusion.py` | **The Brain of ThreatScan AI**. Merges signals from text, links, RDAP, QR, and email into the final 0–100 score and assigns the risk tier. | `calculate_risk_fusion()` |
| `services/url_engine.py` | **Zero-Day URL Engine**. Extracts URLs from text, queries ICANN RDAP for domain creation date, computes Shannon entropy, and checks TLD risk. | `extract_urls()`, `analyze_url()`, `query_rdap_domain_age()` |
| `services/url_ml_model.py` | **XGBoost Inference**. Loads the trained XGBoost model (`url_risk_model.json`) and predicts the phishing probability from the 35 features in `url_features.py`. | `predict_url_ml_risk()`, `explain_url_ml_risk()` |
| `services/text_classifier.py` | **Message classifier** (rule-based). Uses `message_signals.py` to find what a message asks for (a code, money, an app install) and returns a scam probability and security tips. | `classify_text_intent()`, `extract_suspicious_keywords()` |
| `services/qr_decoder.py` | **Quishing Decoder**. Uses OpenCV and PyZbar to scan image bytes, locate the QR matrix, and extract the embedded destination URL. | `decode_qr_image_bytes()` |
| `services/email_parser.py` | **MIME Header Analyzer**. Parses RFC 822 email headers, extracts SPF, DKIM, and DMARC results, and flags sender spoofing. | `parse_raw_email()`, `check_display_mismatch()` |
| `services/ollama_assistant.py` | **Offline LLM Service**. Formats threat context into a clean prompt and communicates with Ollama (`localhost:11434`) via HTTP POST. | `ask_ollama()`, `check_ollama_health()` |
| `services/pdf_exporter.py` | **PDF Generation**. Uses ReportLab to generate official incident reports with threat badges, evidence tables, and recommendations. | `generate_scan_pdf()` |
| `services/excel_exporter.py` | **Excel Generation**. Uses OpenPyXL to build an audit spreadsheet with headers, formatted cells, and threat formulas. | `export_scans_excel()` |

---

### 2. `frontend/` Folder (React 19 + TypeScript + Vite + Tailwind)

| File Path | What It Does / Key Responsibilities |
| :--- | :--- |
| `frontend/src/main.tsx` | Entry point of the React app; mounts `<App />` into the DOM `root` element. |
| `frontend/src/App.tsx` | The Master Shell. Manages routing (`/dashboard`, `/scan`, `/assistant`, `/history`, `/trends`, `/benchmarks`), tab state, and global modals. |
| `frontend/src/services/api.ts` | Central HTTP client; wraps `fetch` calls to backend endpoints, automatically attaches the JWT Bearer token, and handles errors. |
| `frontend/src/context/AuthContext.tsx` | React Context for auth state (`user`, `token`, `login`, `logout`), keeping the user logged in across page refreshes. |
| `frontend/src/types/scan.ts` | TypeScript type declarations matching backend schemas (`ScanResponse`, `URLDetail`, `RiskTier`, `User`). |

#### `frontend/src/components/` (UI Views):
| Component File | Visual Purpose on Screen |
| :--- | :--- |
| `DashboardView.tsx` | Executive Dashboard showing total scans, zero-day alerts, critical metrics, and threat distribution charts. |
| `ScanComposer.tsx` | The Input Console: tabbed input for SMS text, email body/headers, WhatsApp options, and QR file dropzone. |
| `StagedVerdictReveal.tsx` | The high-impact animated verdict card showing the 0–100 score ring, risk tier badge, and explainable clue tags. |
| `LinkThreatView.tsx` | Deep forensic breakdown for links: shows full destination, domain age in days, Shannon entropy, and TLD safety. |
| `HeaderAnalysisView.tsx` | Email forensic card showing SPF, DKIM, and DMARC pass/fail pills and sender address mismatch alerts. |
| `AIAssistantView.tsx` | The interactive cybersecurity chat panel talking to local Ollama Llama 3.1. |
| `ScanHistoryView.tsx` | Full searchable and filterable table of all past scans with Delete and Re-inspect actions. |
| `TrendsView.tsx` | Threat trends analytics view with visual time-series charts. |
| `BenchmarkView.tsx` | Machine learning model validation dashboard showing the measured scores (90.4% accuracy) and confusion matrix. |
| `AuthModal.tsx` | Pop-up modal supporting Email/Password sign-in, Email OTP registration, and Google Sign-In. |
| `HeaderNav.tsx` | Top navigation bar displaying ThreatScan AI branding, active tab navigation, and user profile pill. |
| `HistoryRail.tsx` | Left-hand sidebar displaying a quick list of recently submitted scans. |
| `ExportButton.tsx` | Reusable button triggers for downloading PDF incident reports and Excel audit files. |

---

### 3. `extension/` Folder (Chrome Manifest V3 Extension)

| File Path | Purpose |
| :--- | :--- |
| `extension/manifest.json` | Chrome Extension configuration file using Manifest V3 standards, declaring permissions (`activeTab`, `storage`) and content script rules. |
| `extension/background.js` | Service worker running in the background, listening for link scan requests and dispatching them to `http://localhost:8500`. |
| `extension/content/gmail-content-script.js` | Injected into the Gmail web page; parses incoming email DOM anchor tags and renders safety indicator badges next to links. |
| `extension/popup/popup.html` & `popup.js` | The extension popup window allowing users to paste and quickly scan any URL from their browser bar. |

---

### 4. `ml_training/` Folder (Model Training & Evaluation)

| File Path | Purpose |
| :--- | :--- |
| `ml_training/train_url_model.py` | Training script. Reads 11,430 real links from `dataset/`, computes the 35 features with the same code as the live app, trains XGBoost, and saves the model and its test scores. |
| `ml_training/models/url_risk_model.json` | Serialized XGBoost model loaded at runtime by `backend/app/services/url_ml_model.py`. |
| `ml_training/models/feature_schema.json` | JSON schema with the 35 feature names and the measured scores shown on the ML Benchmarks page. |

---

## SECTION 4: Quick-Fire Answers to Ma'am's Potential Code Questions

### Question 1: *"Where is the Risk Score calculated? Show me the exact file."*
* **Answer**: Open `backend/app/services/ml_fusion.py`. Show the function `calculate_risk_fusion()` around line 33.
* **Explanation**: Explain that it sums the message points (up to 90), sender problems, link findings (new domain +35, fake brand +35, risky ending +20), the message-and-link combination and the XGBoost link model, then clamps the score between 5.0 and 100.0.

### Question 2: *"Where do you check if a domain is brand new (Zero-Day)?"*
* **Answer**: Open `backend/app/services/url_engine.py`. Show the function `query_rdap_domain_age()`.
* **Explanation**: Explain that it queries the official ICANN RDAP REST API for the domain's registration date and returns its age in days. If there is no answer it returns `None`, and the app shows "Unknown".

### Question 3: *"Where does the Frontend send the scan request to the Backend?"*
* **Answer**: Open `frontend/src/services/api.ts` at `submitScan()` (around line 140).
* **Explanation**: Explain that it packages the text or uploaded file into a `FormData` object, retrieves the JWT token from `sessionStorage`, and performs an asynchronous `fetch` call to `http://localhost:8500/api/v1/scans`.

### Question 4: *"Why do you have both `/api/v1/...` and direct routes like `/scans` in `main.py`?"*
* **Answer**: Open `backend/app/main.py` around line 44–58.
* **Explanation**: Explain that `/api/v1` follows enterprise RESTful API versioning best practices, while the root mounts provide clean convenience routes for browser extensions and quick admin debugging.

### Question 5: *"How does the system ensure data privacy with AI?"*
* **Answer**: Open `backend/app/services/ollama_assistant.py`.
* **Explanation**: Show that the endpoint is `http://127.0.0.1:11434/api/generate`. The request stays completely internal on `localhost`. No data ever touches external cloud LLM servers.
