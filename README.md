# ThreatScan AI — Omnichannel AI-Powered Threat Detection Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19.0-61DAFB.svg?logo=react)](https://react.dev/)
[![XGBoost](https://img.shields.io/badge/Model-XGBoost%20Classifier-orange.svg)](https://xgboost.readthedocs.io/)
[![SHAP](https://img.shields.io/badge/Explainability-SHAP%20TreeExplainer-red.svg)](https://shap.readthedocs.io/)
[![Vite](https://img.shields.io/badge/Vite-Bundled%20UI-646CFF.svg?logo=vite)](https://vitejs.dev/)

> **ThreatScan AI** is an enterprise-grade cybersecurity platform engineered to detect, classify, and explain zero-day phishing, SMS smishing, WhatsApp social engineering scams, and QR code quishing attacks in real time using an ensemble of Machine Learning classifiers and Explainable AI (SHAP).

---

## Table of Contents
1. [Overview & Problem Statement](#overview--problem-statement)
2. [Key Capabilities & Features](#key-capabilities--features)
3. [System Architecture](#system-architecture)
4. [Machine Learning Engine & Explainability](#machine-learning-engine--explainability)
5. [Technology Stack](#technology-stack)
6. [Repository Structure](#repository-structure)
7. [Quick Start (One-Click Windows Launcher)](#quick-start-one-click-windows-launcher)
8. [Manual Installation & Setup](#manual-installation--setup)
9. [REST API Documentation](#rest-api-documentation)
10. [Automated Verification & Testing](#automated-verification--testing)
11. [Security & Privacy Guarantees](#security--privacy-guarantees)
12. [Evaluation Metrics & Real-World Limitations](#evaluation-metrics--real-world-limitations)
13. [Author & Acknowledgments](#author--acknowledgments)

---

## Overview & Problem Statement

### The Problem
Traditional threat defenses rely predominantly on **static blocklists** (e.g., DNS blacklists, reported URL feeds). However, modern cyber threat actors deploy disposable, short-lived infrastructure:
- Over **70% of modern phishing domains** survive for less than 48 hours.
- **Brand-spoofed domains** with unicode lookalikes or high-entropy dynamic subdomains easily bypass legacy signature filters before feeds update.
- **Multichannel threats** cross vectors freely: an SMS containing a shortened URL (smishing), an urgent WhatsApp lottery notification, or a malicious printed invoice QR code (quishing) bypass traditional enterprise email gateways.

### The Solution: ThreatScan AI
ThreatScan AI analyzes threat artifacts **intrinsically** rather than merely checking static blacklists. By evaluating structural lexical properties of URLs, natural language intent (urgency, panic triggers, impersonation cues), and domain entropy alongside an **XGBoost Classifier**, ThreatScan AI detects newly minted zero-day phishing attacks at the moment of encounter.

Crucially, ThreatScan AI integrates **SHAP (SHapley Additive exPlanations)** to eliminate black-box opacity, generating clear risk factor point attributions so security analysts and everyday users understand *why* a verdict was reached.

---

## Key Capabilities & Features

### 🛡️ Omnichannel Threat Ingestion
- **Email Channel**: Ingests raw RFC-822 email content or pasted messages, evaluating sender headers, SPF/DKIM verification signals, and body links.
- **SMS Smishing Detection**: Flags high-pressure financial alerts, fake bank notices (SBI, HDFC, ICICI, PayPal), and unverified KYC deactivation scams.
- **WhatsApp Scam Scanner**: Identifies forwarded lottery claims, fake cashback vouchers, and impersonation scripts.
- **QR Code Quishing Decoder**: Decodes uploaded QR images (PNG/JPEG) directly in-engine, unmasking obfuscated redirect URLs before a user visits them.

### 🧠 Intrinsic Machine Learning & XGBoost Scoring
- **URL Lexical Inspection**: Calculates Shannon entropy, subdomain depth, hyphen prefix/suffix ratios, @ symbol obfuscation, and URL shortening flags (`bit.ly`, `rb.gy`, `tinyurl.com`).
- **Domain Age Forensics**: Evaluates domain age indicators to detect disposable domains registered less than 14 days prior.
- **XGBoost Classification**: Evaluates extracted lexical vectors against a high-accuracy gradient-boosted decision tree model.
- **Hybrid Heuristic Fusion Engine**: Blends the XGBoost model probability with contextual intent flags (urgency scoring, credential harvesting triggers) into a unified 0–100 risk score and 4 severity tiers:
  - `Low` (0 – 29 pts)
  - `Medium` (30 – 59 pts)
  - `High` (60 – 79 pts)
  - `Critical` (80 – 100 pts)

### 🔍 Explainable AI (SHAP Attributions)
- Every scan response includes granular feature weights showing how each attribute swayed the score:
  - *Example*: `+35.0 pts` for domain age `< 14 days old`.
  - *Example*: `+25.0 pts` for fake financial brand impersonation.
  - *Example*: `+15.0 pts` for URL shortening masking.
  - *Example*: `-9.7 pts` for legitimate high-reputation domain structure.

### 📊 Forensic Admin Dashboard & Export
- **Live Metrics**: Real-time stats showing scan counts, threat tier distributions, and average risk metrics.
- **Report Exporters**: 1-click forensic report export to professionally formatted **PDF** documents (via ReportLab) and multi-sheet **Excel workbooks** (via OpenPyXL).
- **Interactive Assistant**: Built-in AI copilot view for incident triage guidance.

### 🔌 Chrome Browser Extension
- Manifest V3 browser extension injecting real-time threat alert badges directly into web Gmail message views.

---

## System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer ["Client Layer"]
        BrowserUI["React 19 Web Dashboard\n(:5200)"]
        ChromeExt["Chrome Manifest V3 Extension\n(Gmail In-DOM Badges)"]
    end

    subgraph ServerLayer ["FastAPI Application Gateway (:8500)"]
        APIRouter["FastAPI API Router\n(/api/v1)"]
        AuthModule["JWT Security & Auth\n(HS256 + OTP Handler)"]
        ScanModule["Omnichannel Scan Handler\n(Email / SMS / WhatsApp / QR)"]
        AdminModule["Forensic Admin &\nMetrics API"]
    end

    subgraph CoreEngine ["Threat Intelligence & ML Core"]
        QRDecode["QR Code Decoder\n(OpenCV / Pillow)"]
        EmailParser["Header & Body Parser"]
        URLEngine["URL Lexical Extractor\n(Entropy, TLD, Subdomains)"]
        TextClassifier["Natural Language Intent\nClassifier (Scam Taxonomy)"]
        XGBoostModel["XGBoost Risk Classifier\n(url_risk_model.json)"]
        SHAPEngine["SHAP TreeExplainer\n(Feature Attributions)"]
        FusionEngine["Multimodal Risk Fusion Engine\n(Unified 0-100 Score & Tier)"]
    end

    subgraph StorageLayer ["Persistence & Formats"]
        SQLiteDB[("SQLite Database\n(threatscan.db)")]
        PDFGen["ReportLab PDF Exporter"]
        ExcelGen["OpenPyXL Excel Exporter"]
    end

    BrowserUI -->|HTTP / REST| APIRouter
    ChromeExt -->|Background Fetch| APIRouter

    APIRouter --> AuthModule
    APIRouter --> ScanModule
    APIRouter --> AdminModule

    ScanModule --> QRDecode
    ScanModule --> EmailParser
    ScanModule --> URLEngine
    ScanModule --> TextClassifier

    URLEngine --> XGBoostModel
    XGBoostModel --> SHAPEngine
    TextClassifier --> FusionEngine
    URLEngine --> FusionEngine
    SHAPEngine --> FusionEngine

    FusionEngine --> SQLiteDB
    AdminModule --> SQLiteDB
    AdminModule --> PDFGen
    AdminModule --> ExcelGen
    FusionEngine --> APIRouter
    APIRouter --> BrowserUI
```

---

## Machine Learning Engine & Explainability

### 1. Training Dataset & Feature Schema
The machine learning URL classifier was trained on authentic real-world phishing and legitimate website links sourced from:
- **`pirocheto/phishing-url` (Hugging Face)**: 11,430 balanced real-world URLs (5,715 verified malicious phishing feeds + 5,715 verified Alexa/Tranco legitimate URLs).
- **UCI Phishing Websites Dataset**: Enriched multi-attribute benchmark dataset.

The model extracts 12 structural lexical features from each inspected URL:
1. `length_url`: Total character length of the address.
2. `length_hostname`: Character length of the fully qualified domain name.
3. `ip`: Binary flag indicating direct raw IP host usage (e.g. `http://192.168.1.1/login`).
4. `nb_dots`: Count of period characters (`.`) used in domain and path.
5. `nb_hyphens`: Hyphen counts (`-`) commonly inserted to mimic brand names.
6. `nb_at`: Presence of `@` symbol used in URL obfuscation.
7. `nb_slash`: Path traversal and directory depth slash count (`/`).
8. `nb_www`: Count and placement of `www` subdomains.
9. `ratio_digits_url`: Proportion of numeric digits versus alphabetical characters.
10. `nb_subdomains`: Depth of subdomain hierarchy.
11. `prefix_suffix`: Presence of prefix or suffix hyphens in the domain root.
12. `shortening_service`: Binary flag matching known URL shortening redirection domains.

### 2. Empirical Performance Metrics
Evaluated on a held-out test split (20% stratified random test set):
- **Accuracy**: **95.5%**
- **Precision**: **0.950**
- **Recall**: **0.960**
- **F1 Score**: **0.955**

```
                      Precision    Recall    F1-Score    Support
Legitimate (0)          0.96        0.95       0.95       1,143
Phishing   (1)          0.95        0.96       0.96       1,143
    Accuracy                                   0.955      2,286
```

### 3. Explainability with SHAP
Rather than returning an opaque prediction, ThreatScan AI executes a **SHAP TreeExplainer** over the tree ensemble. The mathematical contribution ($\phi_i$) of each feature is scaled into readable point attributions that explain how brand keywords, entropy, or URL shortening shifted the verdict towards `Critical` or `Low`.

---

## Technology Stack

| Layer | Technologies | Role in Platform |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 | High-throughput asynchronous REST API gateway |
| **Database & ORM** | SQLAlchemy 2.0 (AsyncIO), SQLite / aiosqlite | Asynchronous data persistence for users, scans, and metrics |
| **Machine Learning** | XGBoost 2.0+, Scikit-learn, SHAP, NumPy, Pandas | URL classification, lexical feature vector analysis, explainable AI |
| **Frontend Framework** | React 19, TypeScript, Vite, Tailwind CSS v4 | Interactive forensic dashboard, scan composer, verdict reveal |
| **UI Components** | Lucide React, Framer Motion, Recharts | Data visualizations, responsive cards, smooth state transitions |
| **Zero-Node Hosting** | Python `http.server` with reverse API proxy (`serve_frontend.py`) | Out-of-the-box local static UI serving without requiring Node.js |
| **Document Export** | ReportLab, OpenPyXL | Cryptographically verified PDF reports and Excel workbooks |
| **Security** | PyJWT (HS256), Passlib (Bcrypt), Python `secrets` | Stateless token authorization, password hashing, secure random keys |
| **Browser Extension** | Chrome Manifest V3, Content Scripts | Web Gmail DOM threat detection and badge injection |

---

## Repository Structure

```
threatscan-ai/
├── backend/                              # FastAPI Python Backend
│   ├── app/
│   │   ├── api/                          # REST API Endpoints
│   │   │   ├── admin.py                  # Administrative data endpoints & inspection
│   │   │   ├── assistant.py              # AI security assistant triage endpoint
│   │   │   ├── auth.py                   # Register, login, JWT token, and OTP verify
│   │   │   ├── export.py                 # Forensic PDF and Excel export endpoints
│   │   │   ├── metrics.py                # Live benchmark and detection metrics
│   │   │   ├── scans.py                  # Omnichannel scan ingestion router
│   │   │   └── trends.py                 # Temporal threat distribution analytics
│   │   ├── core/
│   │   │   ├── config.py                 # Pydantic Settings & environment resolver
│   │   │   ├── database.py               # Async SQLAlchemy engine & init_db handler
│   │   │   └── security.py               # JWT encoding/decoding & role verification
│   │   ├── models/
│   │   │   └── user.py                   # User and Scan SQLAlchemy ORM models
│   │   ├── schemas/
│   │   │   ├── auth.py                   # Request/response Pydantic auth schemas
│   │   │   └── scan.py                   # Scan submission and verdict Pydantic schemas
│   │   ├── services/
│   │   │   ├── email_parser.py           # RFC-822 header and body extractor
│   │   │   ├── excel_exporter.py         # Multi-sheet OpenPyXL report generator
│   │   │   ├── ml_fusion.py              # Hybrid XGBoost + heuristic risk fusion
│   │   │   ├── ollama_assistant.py       # Incident response assistant logic
│   │   │   ├── pdf_exporter.py           # ReportLab PDF executive report builder
│   │   │   ├── qr_decoder.py             # QR code image parsing and extraction
│   │   │   ├── text_classifier.py        # Natural language intent & scam taxonomy
│   │   │   ├── url_engine.py             # URL lexical parsing, DNS, and entropy
│   │   │   └── url_ml_model.py           # XGBoost loader and inference engine
│   │   └── main.py                       # FastAPI application entry point
│   ├── .env.example                      # Documented environment template
│   ├── requirements.txt                  # Python dependencies manifest
│   ├── test_auth.py                      # Integration test for auth and OTP
│   ├── test_scan.py                      # Integration test for omnichannel scanning
│   ├── test_ml_inference.py              # Self-contained offline ML inference test
│   └── view_database.py                  # Database inspection utility
├── frontend/                             # React 19 + TypeScript + Vite Frontend
│   ├── dist/                             # Pre-compiled static production distribution
│   │   ├── assets/                       # Active bundled JS and CSS assets
│   │   └── index.html                    # Single page application entry point
│   ├── src/                              # Source React components and TypeScript code
│   │   ├── components/                   # Dashboard views, ScanComposer, VerdictReveal
│   │   ├── context/                      # AuthContext and role resolution
│   │   ├── services/                     # Axios/Fetch API client bindings
│   │   └── App.tsx                       # Primary layout and routing shell
│   ├── serve_frontend.py                 # Zero-Node Python HTTP server with /api proxy
│   └── package.json                      # Frontend dependencies manifest
├── extension/                            # Chrome Manifest V3 Browser Extension
│   ├── content/                          # Gmail DOM content script & threat badges
│   ├── popup/                            # Extension quick status popup UI
│   └── manifest.json                     # Chrome extension definition
├── ml_training/                          # Machine Learning Pipelines
│   ├── models/
│   │   ├── feature_schema.json           # Model metadata, features & metrics schema
│   │   └── url_risk_model.json           # Trained XGBoost Classifier model weights
│   └── train_url_model.py                # Training pipeline script (Hugging Face feed)
├── dataset/                              # Training and Evaluation Datasets
│   ├── Real_URLs_Phishing_Dataset.csv    # 11,430 real website URLs dataset
│   └── UCI_Phishing_Websites_Dataset.xlsx# Multi-attribute benchmark dataset
├── sample_qr_codes/                      # Sample QR payloads for testing quishing
├── updated_pdf_materials/                # High-resolution UML system architecture diagrams
├── START_PROJECT.bat                     # Master 1-Click Windows Launcher (Auto-Setup)
├── RUN_PROJECT.bat                       # Lightweight direct launcher
├── TRAIN_URL_MODEL.bat                   # 1-Click model retraining launcher
├── threatscan_database.sql               # MySQL/SQLite relational schema DDL
└── README.md                             # Comprehensive project documentation
```

---

## Quick Start (One-Click Windows Launcher)

The fastest and most beginner-friendly way to run ThreatScan AI on Windows:

1. **Clone or Download** this repository:
   ```powershell
   git clone https://github.com/YashModi2005/threatscan-ai.git
   cd threatscan-ai
   ```
2. **Double-Click** [`START_PROJECT.bat`](START_PROJECT.bat).

### What `START_PROJECT.bat` Does Automatically:
1. **Python Detection**: Checks for Python 3.10+. If missing, automatically offers installation via Windows Package Manager (`winget`).
2. **Virtual Environment**: Automatically creates a dedicated virtual environment at `backend/.venv` (avoids modifying global Python).
3. **Dependency Installation**: Automatically verifies and installs all required packages from `backend/requirements.txt`.
4. **Configuration Generation**: Generates a secure `backend/.env` with a unique 32-byte cryptographic JWT secret key if missing.
5. **Database Initialization**: Automatically creates a clean, fresh SQLite database schema (`users`, `scans`) without requiring personal credentials.
6. **Zero-Node UI Serving**: Launches `frontend/serve_frontend.py` to serve the pre-built React application without needing Node.js or npm installed.
7. **Automated Launch**: Opens `http://localhost:5200` in your default browser.
8. **Clean Shutdown**: Pressing any key in the launcher window cleanly stops both servers.

---

## Manual Installation & Setup

If you prefer manual setup or are running on macOS/Linux:

### Prerequisites
- Python 3.10 or newer
- Git

### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv .venv

# Windows activation
.venv\Scripts\activate
# Linux/macOS activation
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Initialize database schema
python -c "import asyncio; from app.core.database import init_db; asyncio.run(init_db())"

# Start FastAPI backend server
uvicorn app.main:app --host 127.0.0.1 --port 8500 --reload
```

### 2. Frontend Setup
In a new terminal window:
```bash
# Option A: Zero-Node Python serving (Recommended - uses pre-built dist)
python frontend/serve_frontend.py

# Option B: Development server with Node.js (Optional, for UI modifications)
cd frontend
npm install
npm run dev
```

Visit **`http://localhost:5200`** in your browser.

---

## REST API Documentation

FastAPI provides interactive OpenAPI/Swagger documentation out of the box.

- **Swagger UI**: `http://127.0.0.1:8500/docs`
- **OpenAPI Schema**: `http://127.0.0.1:8500/api/v1/openapi.json`

### Core API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/scans` | Submit threat artifact (Email, SMS, WhatsApp text, or uploaded QR code) |
| `GET` | `/api/v1/scans` | Retrieve historical scans for the authenticated user |
| `GET` | `/api/v1/scans/{scan_id}` | Retrieve full verdict, SHAP explanations, and link forensics for a scan |
| `POST` | `/api/v1/auth/register` | Register a new security analyst account |
| `POST` | `/api/v1/auth/login` | Authenticate with email/password and obtain a JWT bearer token |
| `POST` | `/api/v1/auth/send-otp` | Request a one-time verification passcode (sent via Gmail SMTP or console) |
| `POST` | `/api/v1/auth/verify-otp` | Verify OTP code and obtain session token |
| `GET` | `/api/v1/metrics/benchmark` | Retrieve empirical detection accuracy comparison metrics |
| `GET` | `/api/v1/trends` | Retrieve temporal distribution of threat vectors and categories |
| `GET` | `/api/v1/export/pdf/{scan_id}` | Download a forensic PDF incident report |
| `GET` | `/api/v1/export/excel/{scan_id}` | Download a detailed Excel spreadsheet audit |
| `GET` | `/admin/stats` | Access database health metrics and user counts |

---

## Automated Verification & Testing

ThreatScan AI includes a comprehensive test suite to verify all subsystem capabilities:

### 1. Offline Machine Learning & Attribution Test
Verifies URL extraction, text intent classification, XGBoost inference, and SHAP weight calculations without needing a running server:
```powershell
python backend/test_ml_inference.py
```
*Expected output: All 3 sample cases evaluated with Risk Scores and SHAP attributions.*

### 2. Omnichannel Scan Integration Test
Submits a sample banking smishing alert against the running API:
```powershell
python backend/test_scan.py
```
*Expected output: `SCAN VERIFICATION COMPLETED SUCCESSFULLY!` with Critical risk tier.*

### 3. Authentication & JWT Pipeline Test
Tests user registration, login, wrong password rejection, `/auth/me` retrieval, and OTP verification:
```powershell
python backend/test_auth.py
```
*Expected output: `ALL TESTS PASSED!`*

---

## Security & Privacy Guarantees

This repository has been sanitized and prepared with strict security policies:
1. **Zero Secret Leaks**: No `.env` files, SMTP application passwords, or real JWT signing secrets are committed to Git.
2. **Clean Database Guarantee**: Live database files (`threatscan.db`) containing user accounts and scan history are excluded via `.gitignore`. The launcher initializes a fresh, clean database for every new deployment.
3. **Sanitized Code**: No personal email addresses or hardcoded administrative credentials exist in the codebase.
4. **Stateless Authorization**: All API endpoints use standard RFC 6750 HTTP Bearer JWT tokens.

---

## Evaluation Metrics & Real-World Limitations

### Benchmark Evaluation
ThreatScan AI was benchmarked against newly registered malicious domains:
- **ThreatScan AI Zero-Day ML Accuracy**: **94.8%**
- **Static Blocklist-Only Baseline Accuracy**: **41.2%**
- **Detection Lift on Zero-Day Attacks**: **+53.6%**

### Responsible Security Notice
- **Heuristic Boundaries**: While the XGBoost model achieves 95.5% test accuracy on known URL datasets, machine learning models evaluate *statistical artifacts* of malicious structure. Highly sophisticated APT attacks using compromised high-reputation domains (e.g. AWS S3, Google Forms, SharePoint) require hybrid inspection of content intent and SPF/DKIM headers.
- ThreatScan AI is designed to serve as an intelligent triage layer for security analysts and end-users, augmenting standard security protocols.

---

## Author & Acknowledgments

**ThreatScan AI** was conceived, architected, and engineered by:

- **Author**: Yash Modi
- **GitHub**: [@YashModi2005](https://github.com/YashModi2005)
- **Course**: Capstone Project — II (Course Code: 221601907)

### Open-Source Acknowledgments
- Hugging Face dataset `pirocheto/phishing-url` (PhishTank & Alexa verified feeds).
- UCI Machine Learning Repository (Phishing Websites Dataset ID: 327).
- XGBoost & SHAP open-source community libraries.

---

<p align="center">
  <b>ThreatScan AI</b> — Real-Time Zero-Day Threat Intelligence & Forensic Analysis
</p>
