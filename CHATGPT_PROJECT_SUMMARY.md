# ThreatScan AI — Master Project Overview for AI Reviewers
**Capstone Project – II (Course: 221601907) | IMSc(IT) Sem IX (2026–2027)**  
**GLS University, Faculty of Computer Applications & Information Technology (FCAIT)**  
**Group Number: 218**  
* **Student 1**: Yash Utpal Modi (Enrollment: 202201619010159)  
* **Student 2**: Nitya Utpal Modi (Enrollment: 202201619010046)  
* **Project Guide**: `[GUIDE NAME]`, `[DESIGNATION]`

---

## 1. Executive Summary & Problem Solved
ThreatScan AI is a real-time, explainable, multi-channel threat intelligence platform engineered to detect zero-day phishing, smishing (SMS phishing), quishing (QR-code phishing), and email spoofing.

### Why Traditional Tools Fail & What ThreatScan AI Solves:
1. **The Zero-Day Lag**: Google SafeBrowsing and antivirus blacklists take 24 to 72 hours to index new fraudulent domains. ThreatScan AI queries the **ICANN RDAP protocol** directly to calculate domain age; any domain registered less than 14 days ago receives an immediate zero-day penalty (+35 risk points).
2. **Multi-Channel Coverage**: Email gateways only inspect email. ThreatScan AI unifies SMS, WhatsApp, QR codes, and raw MIME emails into a single detection engine.
3. **Explainable AI (XAI)**: Instead of a black-box label, the system returns a deterministic 0–100 score with human-readable clue factors (e.g., *"Brand-new domain created 4 days ago"*, *"Urgency financial coercion tokens detected"*, *"SPF authentication failed"*).
4. **100% Data Privacy**: Features an offline private AI Copilot powered by a local Ollama daemon (Llama 3.1) running on `localhost:11434`, ensuring sensitive emails and PII never touch third-party cloud APIs.

---

## 2. Technology Stack & Key Libraries
* **Frontend**: React 19.2.8, Vite 8.2.0, Tailwind CSS 4.3.3, Lucide React icons (Port 5200).
* **Backend**: Python FastAPI 0.141.1, Uvicorn 0.52.0 ASGI server (Port 8500).
* **Database & ORM**: SQLite 3, SQLAlchemy 2.0 async sessions (`threatscan.db`).
* **Machine Learning**: XGBoost 3.3.0, Scikit-learn 1.9.0 (35-feature URL classifier: 90.4% accuracy on 3,772 test links, 85.8% on websites never seen in training).
* **Training Dataset**: Hugging Face `pirocheto/phishing-url` (11,430 real links, half phishing).
* **QR Matrix Forensics (Quishing)**: OpenCV 5.0.0.93, PyZbar 0.1.9.
* **Domain Age Verification**: ICANN RDAP RESTful protocol via `httpx` async client.
* **Email Forensics**: RFC 822 MIME parsing for SPF, DKIM, DMARC, and display-name spoofing.
* **Private Local LLM**: Ollama hosting Llama 3.1 (`http://127.0.0.1:11434`).
* **Reporting Engine**: ReportLab 5.0.0 (PDF incident reports) and OpenPyXL 3.1.5 (Excel audit sheets).
* **Browser Extension**: Google Chrome Manifest V3 with Gmail DOM injection content script.

---

## 3. End-to-End Data & Execution Flow
```
[ User Input (SMS / Email / WhatsApp / QR Code) ]
                        │
                        ▼
Step 1: Frontend (ScanComposer.tsx)
   • Packages input into multipart/form-data.
                        │
                        ▼
Step 2: API Client (frontend/src/services/api.ts)
   • Attaches JWT Bearer token from sessionStorage.
   • Sends HTTP POST -> http://localhost:8500/api/v1/scans
                        │
                        ▼
Step 3: FastAPI Router (backend/app/api/scans.py -> create_scan())
   • Validates input using Pydantic schemas.
   • Verifies user authentication via Depends(get_current_user).
                        │
                        ▼
Step 4: Four Parallel Forensic Services:
   ├── url_engine.py      --> Extracts URLs, queries ICANN RDAP (domain age), computes entropy.
   ├── text_classifier.py --> Scans NLP urgency keywords, bank alerts, financial coercion.
   ├── qr_decoder.py      --> Decodes QR image matrix via OpenCV + PyZbar.
   └── email_parser.py    --> Parses RFC 822 MIME headers (SPF, DKIM, DMARC alignment).
                        │
                        ▼
Step 5: ML Fusion Engine (backend/app/services/ml_fusion.py)
   • Merges signals:
     Score = Base_NLP (up to 65) + ZeroDay_RDAP (+35 if <14d) + Risky_TLD (+20)
             + Urgency_Combo (+25) + Header_Mismatches (+25) + XGBoost_Adjustment (+/- 10)
   • Assigns Risk Tier:
     - Critical: >= 85
     - High:     65 - 84
     - Medium:   35 - 64
     - Low:      < 35
                        │
                        ▼
Step 6: Database Persistence & UI Response
   • SQLAlchemy commits Scan record to SQLite (threatscan.db).
   • Returns Pydantic ScanResponse JSON.
   • StagedVerdictReveal.tsx renders the animated score gauge and explainable clue tags.
```

---

## 4. Codebase Directory Structure
```
threatscan-ai/
├── backend/
│   ├── app/
│   │   ├── api/          # Endpoints (scans.py, auth.py, admin.py, assistant.py, export.py, trends.py)
│   │   ├── core/         # Config (config.py), Database (database.py), Security/JWT (security.py)
│   │   ├── models/       # SQLAlchemy ORM models (user.py: User, Scan, URLRecord, AuditLog)
│   │   ├── schemas/      # Pydantic v2 validation models (scan.py, auth.py)
│   │   ├── services/     # Business logic:
│   │   │   ├── ml_fusion.py        # Score calculation and risk tiering
│   │   │   ├── url_engine.py       # ICANN RDAP domain age & Shannon entropy
│   │   │   ├── url_ml_model.py     # XGBoost 35-feature model inference
│   │   │   ├── text_classifier.py  # Multilingual NLP smishing engine
│   │   │   ├── qr_decoder.py       # OpenCV & PyZbar QR code decoder
│   │   │   ├── email_parser.py     # SPF/DKIM/DMARC header analysis
│   │   │   ├── ollama_assistant.py # Local Ollama LLM client
│   │   │   ├── pdf_exporter.py     # ReportLab PDF report generation
│   │   │   └── excel_exporter.py   # OpenPyXL audit workbook generation
│   │   └── main.py       # FastAPI application entry point & CORS
│   └── requirements.txt  # Python backend dependencies
├── frontend/
│   ├── src/
│   │   ├── components/   # UI views (DashboardView, ScanComposer, StagedVerdictReveal, etc.)
│   │   ├── context/      # AuthContext.tsx (User auth state & token management)
│   │   ├── services/     # api.ts (Axios/fetch client with JWT interceptor)
│   │   ├── types/        # TypeScript declarations matching backend schemas
│   │   ├── App.tsx       # Master routing and shell view state
│   │   └── main.tsx      # React root DOM mount
│   ├── package.json      # Frontend npm dependencies
│   └── vite.config.ts    # Vite bundler configuration
├── extension/            # Chrome Manifest V3 Extension
│   ├── manifest.json     # Extension manifest V3 configuration & host permissions
│   ├── background.js     # Service worker proxying API calls to localhost:8500
│   ├── content/          # gmail-content-script.js (Injected Gmail DOM scanner & badges)
│   └── popup/            # Extension toolbar popup interface
└── ml_training/          # Model training pipeline
    ├── train_url_model.py          # Trains XGBoost on 11,430 real links
    └── models/
        ├── url_risk_model.json     # Trained XGBoost model artifact
        └── feature_schema.json     # 35-feature schema and evaluation metrics
```

---

## 5. Division of Work (Group 218)
* **Yash Utpal Modi**: Backend API architecture, FastAPI endpoints, ICANN RDAP zero-day domain engine, Shannon entropy calculations, OpenCV/PyZbar QR quishing engine, and Chrome Extension background service worker.
* **Nitya Utpal Modi**: Machine Learning pipeline (XGBoost training & evaluation on UCI dataset), React 19 UI & Staged Verdict animation, MIME email header SPF/DMARC forensics, ReportLab PDF and OpenPyXL Excel reporting engines.
