# 🛡️ ThreatScan AI — System Architecture, DFD & Data Dictionary

This document provides a balanced, technical yet clear reference for **ThreatScan AI**, designed specifically for project evaluation and presentation documentation.

---

## 🏛️ 1. System Architecture Diagram

ThreatScan AI is structured as a **Decoupled Client-Server Architecture** with specialized sub-engines:

```mermaid
flowchart TD
    subgraph Frontend ["Presentation Layer (React + Vite + TailwindCSS)"]
        UI["Dashboard UI"]
        Composer["Scan Composer (Email, SMS, WhatsApp, QR)"]
        ResultUI["Staged Verdict & SHAP Reveal UI"]
    end

    subgraph API ["API & Gateway Security Layer (FastAPI)"]
        Router["FastAPI Router /api/v1"]
        Security["JWT Bearer Authentication Engine"]
        DBConn["Async SQLAlchemy ORM"]
    end

    subgraph Engines ["Forensic Scanners & ML Sub-Engines"]
        EmailEngine["Header & SPF/DKIM Parser (email_parser.py)"]
        NLPEngine["Multilingual NLP Intent Engine (text_classifier.py)"]
        URLEngine["Zero-Day Domain & Entropy Engine (url_engine.py)"]
        QREngine["Computer Vision QR Decoder (qr_decoder.py)"]
        FusionEngine["Hybrid ML Fusion & SHAP XAI Engine (ml_fusion.py)"]
    end

    subgraph Data ["Data Persistence Layer"]
        DB[("SQLite Database (threatscan.db)")]
    end

    UI -->|HTTP Requests / Form Data| Router
    Router --> Security
    Router --> DBConn

    Router -->|Raw Email Source| EmailEngine
    Router -->|Text Message| NLPEngine
    Router -->|Extracted Links| URLEngine
    Router -->|QR Screenshots| QREngine

    EmailEngine -->|Header Mismatch Points| FusionEngine
    NLPEngine -->|Scam Intent Probability| FusionEngine
    URLEngine -->|Zero-Day & Entropy Signals| FusionEngine
    QREngine -->|Decoded QR URL| URLEngine

    FusionEngine -->|0-100 Risk Score & SHAP Weights| Router
    DBConn -->|Persist Scan Record| DB
```

---

## 🔄 2. Data Flow Diagram (DFD Level 1)

Shows how user input flows through feature extraction, ML risk fusion, and database persistence:

```mermaid
flowchart TD
    A["1️⃣ Input Capture\nUser submits Email, SMS, WhatsApp text, or QR screenshot"] --> B["2️⃣ Parallel Feature Extraction\n• Header & Sender Spoofing Check (SPF/DKIM)\n• Multilingual Intent Detection (English, Hinglish, Hindi, Gujarati)\n• Link Analysis (Shannon Entropy & RDAP Domain Registration Age)"]
    B --> C["3️⃣ Hybrid ML Risk Fusion & SHAP Attribution\nCombines signals into 0-100 Score, 4 Risk Tiers (Critical/High/Medium/Low), & Feature Weights"]
    C --> D["4️⃣ Database Persistence & UI Display\nSaves to 'scans' table & renders Staged Verdict, SHAP breakdown, & Action Checklist"]
```

---

## ⏱️ 3. Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Analyst
    participant FE as React Frontend
    participant API as FastAPI Backend (/api/v1/scans)
    participant Scanners as Forensic Scanners (NLP / Header / URL / CV)
    participant Fusion as ML Fusion & SHAP Engine
    participant DB as SQLite Database (threatscan.db)

    User->>FE: Select Channel & Submit Payload
    FE->>API: POST /api/v1/scans (Form Data + Bearer Token)
    API->>API: Verify JWT Token Authentication
    API->>Scanners: Run Feature Extraction Scanners
    Scanners-->>API: Return Intent Prob, Header Points, Domain Age & Entropy
    API->>Fusion: Aggregate Risk Score & Compute SHAP Feature Weights
    Fusion-->>API: Return Risk Score (0-100), Risk Tier & SHAP Attributions
    API->>DB: Save Record to 'scans' Table
    DB-->>API: Record Persisted (scn_xxxx)
    API-->>FE: Return ScanResponse JSON
    FE-->>User: Display Verdict, SHAP Explanation & Action Playbook
```

---

## 📊 4. Database Data Dictionary

Managed via **SQLAlchemy Async ORM** inside `threatscan.db`.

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
