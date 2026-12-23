# 🛡️ ThreatScan AI — System Architecture, Data Flow Diagrams & Data Dictionary

This document provides a comprehensive technical reference for **ThreatScan AI**, including System Architecture Diagrams, Data Flow Diagrams (DFD), Sequence Diagrams, and the complete Database Data Dictionary updated to reflect the latest project flow (including the **Gmail Browser Extension**, **XGBoost ML URL Forensics Model**, and **Clean Risk Factor Evidence Breakdown**).

---

## 🏛️ 1. System Architecture Diagram

The ThreatScan AI platform follows a decoupled **Client-Server Micro-Engine Architecture**:

```mermaid
flowchart TD
    subgraph Client ["Frontend & Extension Layer (React + Vite & Chrome MV3 Extension)"]
        UI["Web Dashboard Scanner (React + Vite)"]
        Ext["Gmail Inbox & Email Extension (Chrome MV3)"]
        AuthUI["Email OTP / Google Auth Modal"]
        ResultUI["Staged Verdict & Risk Factors UI"]
    end

    subgraph API ["API Gateway & Security Layer (FastAPI)"]
        Router["FastAPI Router /api/v1"]
        Security["JWT Bearer Authentication Engine"]
        DBConn["SQLAlchemy Async ORM"]
    end

    subgraph Engines ["Threat Detection & ML Engines"]
        TextEngine["Multilingual NLP Intent Engine (text_classifier.py)"]
        EmailEngine["Header & SPF/DKIM Parser (email_parser.py)"]
        URLEngine["Zero-Day Domain & Entropy Engine (url_engine.py)"]
        MLEngine["Trained XGBoost URL Classifier (url_ml_model.py)"]
        QREngine["Computer Vision QR Decoder (qr_decoder.py)"]
        FusionEngine["Risk Fusion & Evidence Engine (ml_fusion.py)"]
        AIEngine["Local Ollama GenAI Assistant (ollama_assistant.py)"]
    end

    subgraph Data ["Data Persistence Layer"]
        SQLiteDB[("SQLite Database (threatscan.db)")]
        UsersTable["users Table"]
        ScansTable["scans Table"]
    end

    UI -->|HTTP Requests / Form Data| Router
    Ext -->|Background Service Worker Scans| Router
    AuthUI -->|Email OTP Credentials| Security
    Router --> Security
    Router --> DBConn
    
    Router -->|Text Payload| TextEngine
    Router -->|Raw Email Source| EmailEngine
    Router -->|Extracted Hyperlinks| URLEngine
    URLEngine -->|Structural Link Features| MLEngine
    Router -->|QR Image Screenshot| QREngine
    
    TextEngine -->|Scam Intent Probability| FusionEngine
    EmailEngine -->|Header Mismatch Points| FusionEngine
    URLEngine -->|Zero-Day & Entropy Signals| FusionEngine
    MLEngine -->|ML Phishing Probability| FusionEngine
    QREngine -->|Decoded QR URL| URLEngine
    
    FusionEngine -->|0-100 Risk Score & Evidence Factors| Router
    Router -->|Remediation Queries| AIEngine
    
    DBConn -->|Persist Scan History| SQLiteDB
    SQLiteDB --- UsersTable
    SQLiteDB --- ScansTable
```

---

## 🔄 2. Data Flow Diagram (DFD Level 1)

This diagram tracks how user input moves through validation, multi-channel extraction, machine learning classification, and persistent storage:

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Analyst
    participant FE as React Web UI / Gmail Extension
    participant API as FastAPI Backend (/api/v1/scans)
    participant NLP as Multilingual NLP Classifier
    participant URL as Domain & Entropy Engine
    participant ML as Trained XGBoost URL Classifier
    participant CV as OpenCV QR Decoder
    participant Fusion as Risk Scoring & Evidence Engine
    participant DB as SQLite Database

    User->>FE: Select Channel (Email, SMS, WhatsApp, QR) or Scan via Gmail
    FE->>API: POST /api/v1/scans (Form Data + Bearer Token)
    API->>API: Validate JWT Auth & User Session
    
    alt Channel == 'qr' Image
        API->>CV: Process QR Screenshot Matrix
        CV-->>API: Extracted Decoded URL Payload
    end

    API->>NLP: Classify Text Intent (English, Hinglish, Hindi, Gujarati)
    NLP-->>API: Scam Intent Probability & Intent Category
    
    API->>URL: Analyze Embedded Hyperlinks
    URL->>URL: Compute Shannon Entropy & RDAP Domain Age
    URL->>ML: Evaluate 35 URL Features
    ML-->>URL: ML Phishing Probability (0.0 to 1.0)
    URL-->>API: Link Mismatches, TLD Risk, Entropy & ML Confidence
    
    API->>Fusion: Calculate Risk Score (NLP + Headers + Links + ML Model)
    Fusion-->>API: 0-100 Risk Score, 4-Tier Verdict & Risk Factor Evidence
    
    API->>DB: Save Scan Record to 'scans' Table
    DB-->>API: Persistent Record Created (id: scn_xxxx)
    
    API-->>FE: Return ScanResponse JSON
    FE-->>User: Render Staged Verdict, Evidence Breakdown & Action Checklist
```

---

## 📊 3. Database Data Dictionary

ThreatScan AI uses a normalized relational database schema managed via **SQLAlchemy Async ORM** and stored in `threatscan.db`.

### PART A - STORED TABLES (2)

#### Table: users (PK user_id)

| Field Name | Data Type | Key | Null | Description |
| :--- | :--- | :---: | :---: | :--- |
| `user_id` | `VARCHAR(36)` | **PK** | NotNull | Unique user ID (e.g. usr_3f9a1c20bd) |
| `full_name` | `VARCHAR(100)` | - | NotNull | User's full name |
| `email` | `VARCHAR(100)` | UNIQUE | NotNull | Registered email address |
| `login_method` | `VARCHAR(20)` | - | NotNull | 'email' or 'google' |
| `password_hash` | `VARCHAR(255)` | - | Null | Bcrypt hash (empty for Google login) |
| `is_email_verified` | `BOOLEAN` | - | NotNull | True after email OTP is verified |
| `user_role` | `VARCHAR(20)` | - | NotNull | 'analyst' or 'admin' |
| `created_at` | `DATETIME` | - | NotNull | Registration time |

#### Table: scans (PK scan_id, FK user_id -> users.user_id)

| Field Name | Data Type | Key | Null | Description |
| :--- | :--- | :---: | :---: | :--- |
| `scan_id` | `VARCHAR(36)` | **PK** | NotNull | Unique scan ID (e.g. scn_412bc2466a) |
| `user_id` | `VARCHAR(36)` | **FK** | NotNull | User who ran the scan |
| `scan_channel` | `VARCHAR(20)` | - | NotNull | 'email','sms','whatsapp','qr' |
| `input_text` | `TEXT` | - | NotNull | Message, email body or QR payload submitted |
| `risk_score` | `FLOAT` | - | NotNull | Risk score (0.0 to 100.0) |
| `risk_tier` | `VARCHAR(20)` | - | NotNull | 'Critical','High','Medium','Low' |
| `scam_category` | `VARCHAR(50)` | - | NotNull | Scam type (default 'General Phishing') |
| `message_language` | `VARCHAR(30)` | - | NotNull | Detected language (default 'English') |
| `email_header_report` | `JSON` | - | Null | Sender/header check results (email scans) |
| `link_reports` | `JSON` | - | Null | List of link records (see Part B) |
| `risk_factors` | `JSON` | - | Null | List of risk factor records (see Part B) |
| `qr_decoded_url` | `VARCHAR(2048)` | - | Null | Link decoded from a QR image |
| `scanned_at` | `DATETIME` | - | NotNull | Scan time |

**Relationship:** `users` 1 -> many `scans` (the only foreign key in the database).

---

### PART B - RECORDS STORED INSIDE scans AS JSON
*(no own PK/FK; each belongs to the scan that holds it)*

* **link_reports item**: `url`, `display_text`, `domain`, `domain_age_days` (under 14 = new domain), `domain_age_verified`, `entropy` (over 3.8 = suspicious), `is_shortener`, `suspicious_tld`, `mismatch`, `impersonated_brand`, `risk_contribution` (reasons text)
* **risk_factors item**: `feature_name`, `impact_direction` ('increases_risk' or 'decreases_risk'), `weight` (points added/removed), `plain_text` (simple explanation)
* **email_header_report item**: `from_header`, `reply_to`, `return_path`, `spf_status` ('pass'/'fail'/'none'), `dmarc_status` ('pass'/'fail'/'none'), `received_hops` INT, `mismatches` list of strings

---

### PART C - RUNTIME DATA (not stored in the database)

* **Email verification codes**: in-memory dict `EMAIL_OTP_STORE` in `backend/app/api/auth.py` with structure `{email: {otp_hash, full_name, password_hash, expires_at, attempts}}`
* **Link model scores**: `/metrics/benchmark` returns the scores saved by `ml_training/train_url_model.py` in `feature_schema.json` (`accuracy` 0.904, `precision` 0.897, `recall` 0.914, `f1_score` 0.905, `test_samples` 3,772, `unseen_websites.accuracy` 0.858)
* **Incident report**: generated per request as PDF/JSON/Excel (`scan_id`, `file name`, `risk_tier`, `created time`); not stored
* **Scam keywords**: computed at runtime from keyword lists in `text_classifier.py`

---

## 🛠️ 4. Key Subsystem Component Breakdown

| Subsystem Module | File Path | Technical Responsibility |
| :--- | :--- | :--- |
| **FastAPI Main Router** | [`backend/app/main.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/main.py) | Application entry point, CORS middleware, API routing |
| **Authentication Security** | [`backend/app/core/security.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/core/security.py) | JWT token creation/decoding, HTTP Bearer authentication |
| **Scan Endpoint Router** | [`backend/app/api/scans.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/api/scans.py) | Form submission handler, channel routing, scan orchestration |
| **NLP Intent Engine** | [`backend/app/services/text_classifier.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/text_classifier.py) | Multilingual regex tokenization & scam intent probability |
| **Domain & Entropy Engine** | [`backend/app/services/url_engine.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/url_engine.py) | Shannon entropy calculation & RDAP ISO domain age querying |
| **XGBoost ML URL Model** | [`backend/app/services/url_ml_model.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/url_ml_model.py) | XGBoost Classifier trained on 11,430 real links |
| **Email Header Parser** | [`backend/app/services/email_parser.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/email_parser.py) | MIME header parsing, Display Name spoofing, SPF/DKIM checks |
| **QR Code Computer Vision** | [`backend/app/services/qr_decoder.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/qr_decoder.py) | OpenCV matrix binarization & QR payload extraction |
| **Hybrid Risk Fusion Engine** | [`backend/app/services/ml_fusion.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/ml_fusion.py) | Risk score aggregation (0-100), 4-tier verdict, evidence factors |
| **Local AI Assistant** | [`backend/app/services/ollama_assistant.py`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/backend/app/services/ollama_assistant.py) | Ollama Llama 3 / Mistral integration for scan QA chatbox |
| **Gmail Chrome Extension** | [`extension/content/gmail-content-script.js`](file:///C:/Users/yashu/.gemini/antigravity/scratch/threatscan-ai/extension/content/gmail-content-script.js) | Inbox list triage pre-scan badges & reading pane verdict banner |
