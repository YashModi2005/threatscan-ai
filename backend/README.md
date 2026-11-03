# ThreatScan AI — FastAPI Backend Service

This directory contains the Python FastAPI backend service, machine learning inference engine, authentication pipeline, and database models for **ThreatScan AI**.

---

## Architecture & Subsystems

- **`app/api/`**: REST API routes for authentication (`/auth`), omnichannel threat scans (`/scans`), benchmark metrics (`/metrics`), trends (`/trends`), administrative inspection (`/admin`), and exports (`/export`).
- **`app/services/`**: Core processing engines:
  - `url_ml_model.py`: XGBoost URL risk classifier inference loader.
  - `ml_fusion.py`: Multimodal fusion engine calculating 0–100 risk score, risk tier, and SHAP feature attributions.
  - `url_engine.py`: Lexical analysis, DNS resolution, domain age calculation, and Shannon entropy.
  - `text_classifier.py`: Natural language intent classifier and scam taxonomy detector.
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

### 2. Database Initialization
```bash
python -c "import asyncio; from app.core.database import init_db; asyncio.run(init_db())"
```

### 3. Launching the Backend Server
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8500 --reload
```

Interactive Swagger documentation is available at: **`http://127.0.0.1:8500/docs`**

---

## Running Automated Tests

```bash
# Offline Machine Learning & SHAP Attribution Test
python test_ml_inference.py

# Live Scan Integration Test
python test_scan.py

# Authentication & OTP Test
python test_auth.py
```
