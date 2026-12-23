# ThreatScan AI — FastAPI Backend Service

This directory contains the Python FastAPI backend service, machine learning inference engine, authentication pipeline, and database models for **ThreatScan AI**.

---

## Architecture & Subsystems

- **`app/api/`**: REST API routes for authentication (`/auth`), omnichannel threat scans (`/scans`), benchmark metrics (`/metrics`), trends (`/trends`), administrative inspection (`/admin`), and exports (`/export`).
- **`app/services/`**: Core processing engines:
  - `url_ml_model.py`: XGBoost URL risk classifier inference loader.
  - `ml_fusion.py`: Adds up the 0–100 risk score and writes the reasons.
  - `url_features.py`: The 35 link features, shared by model training and the live app.
  - `message_signals.py`: Finds what a message asks for, in English, Hinglish, Hindi and Gujarati.
  - `url_engine.py`: Link checks and the real domain age from RDAP ("Unknown" if there is no answer).
  - `text_classifier.py`: Names the type of scam (rule-based).
  - `qr_decoder.py`: QR code image parser and destination URL extractor.
  - `pdf_exporter.py` & `excel_exporter.py`: Executive incident report generators.
- **`app/models/`**: SQLAlchemy asynchronous models (`User`, `Scan`).
- **`app/core/`**: JWT security, database initialization, and Pydantic configuration.

---

## Getting Started

### 1. Environment Setup
```bash
# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate   # On Windows
# source .venv/bin/activate # On Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env
```

### 2. Database and Demo Logins
```bash
python seed_demo.py
```

### 3. Launching the Backend Server
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8500 --reload
```

Interactive Swagger documentation is available at: **`http://127.0.0.1:8500/docs`**

---

## Running Automated Tests

```bash
# Scoring: links, messages, email headers, model
python test_scoring.py

# Security
python test_security.py

# Live Scan Integration Test
python test_scan.py

# Authentication & OTP Test
python test_auth.py
```
