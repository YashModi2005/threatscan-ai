# 🌐 ThreatScan AI — FastAPI Backend Links, Endpoints & Database Guide

> **Complete Reference of Full API URL Links, Documentation Dashboards, and Database Storage Details.**

---

## 📑 Table of Contents
1. [Interactive Documentation & Schema Dashboards](#1-interactive-documentation--schema-dashboards)
2. [Authentication & User Management Endpoints](#2-authentication--user-management-endpoints)
3. [Multi-Channel Threat Scanning Endpoints](#3-multi-channel-threat-scanning-endpoints)
4. [Forensic PDF & JSON Export Endpoints](#4-forensic-pdf--json-export-endpoints)
5. [AI Cybersecurity Assistant (Ollama LLM) Endpoints](#5-ai-cybersecurity-assistant-ollama-llm-endpoints)
6. [Analytics, Trends & Benchmark Metrics Endpoints](#6-analytics-trends--benchmark-metrics-endpoints)
7. [Admin Management Endpoints](#7-admin-management-endpoints)
8. [Database Storage & User Credentials Inspection](#8-database-storage--user-credentials-inspection)

---

## 1. Interactive Documentation & Schema Dashboards

When your FastAPI backend is running on `http://localhost:8000`:

* 🔗 **Swagger UI (Interactive API Dashboard)**:
  `http://localhost:8000/docs`
  *(Test and execute any API endpoint live in your browser)*
* 🔗 **ReDoc (Publication Documentation View)**:
  `http://localhost:8000/redoc`
* 🔗 **Raw OpenAPI JSON Schema**:
  `http://localhost:8000/openapi.json`
* 🔗 **Backend Root Health Check**:
  `http://localhost:8000/`
* 🌐 **Frontend React Web UI**:
  `http://localhost:5173`

---

## 2. Authentication & User Management Endpoints

| Method | Full Endpoint URL | Payload / Parameters | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `http://localhost:8000/api/v1/auth/register` | `{"email": "user@example.com", "password": "...", "display_name": "..."}` | Register new user account |
| `POST` | `http://localhost:8000/api/v1/auth/login` | `{"phone_or_email": "...", "password": "..."}` | Login with username/password & receive JWT token |
| `POST` | `http://localhost:8000/api/v1/auth/send-otp` | `{"email": "user@example.com", "display_name": "..."}` | Generate & dispatch 6-digit email OTP via Gmail SMTP |
| `POST` | `http://localhost:8000/api/v1/auth/verify-otp` | `{"email": "user@example.com", "otp": "123456"}` | Verify OTP code & return signed JWT access token |
| `POST` | `http://localhost:8000/api/v1/auth/google` | `{"token": "google_oauth_jwt"}` | Authenticate via Google OAuth token |
| `POST` | `http://localhost:8000/api/v1/auth/phone` | `{"phone": "+919876543210", "display_name": "..."}` | Authenticate via phone number |

---

## 3. Multi-Channel Threat Scanning Endpoints

| Method | Full Endpoint URL | Payload / Parameters | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `http://localhost:8000/api/v1/scans` | Form Data: `channel`, `raw_input`, `image_file`, `is_forwarded`, `has_apk` | **Submit a Threat Scan** (Email text, SMS, WhatsApp, or QR image) |
| `GET` | `http://localhost:8000/api/v1/scans` | `Bearer <JWT_TOKEN>` | Retrieve historical scan list for the logged-in user |
| `GET` | `http://localhost:8000/api/v1/scans/{scan_id}` | `scan_id` (e.g. `scn_20975b9866`) | Retrieve full forensic verdict & SHAP breakdown for a scan |
| `DELETE`| `http://localhost:8000/api/v1/scans/{scan_id}` | `scan_id` | Delete a scan record from the database |

---

## 4. Forensic PDF & JSON Export Endpoints

| Method | Full Endpoint URL | Format | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `http://localhost:8000/api/v1/scans/{scan_id}/export?format=pdf` | `application/pdf` | **Download Forensic Audit PDF Report** *(ReportLab buffer stream)* |
| `GET` | `http://localhost:8000/api/v1/scans/{scan_id}/export?format=json` | `application/json` | Export complete raw forensic scan metadata in JSON |

---

## 5. AI Cybersecurity Assistant (Ollama LLM) Endpoints

| Method | Full Endpoint URL | Payload / Parameters | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `http://localhost:8000/api/v1/assistant/chat` | `{"message": "What should I do?", "scan_context": {...}}` | Send question to Local Ollama AI with active scan context |
| `GET` | `http://localhost:8000/api/v1/assistant/status` | None | Check if local Ollama daemon is active on port `11434` |

---

## 6. Analytics, Trends & Benchmark Metrics Endpoints

| Method | Full Endpoint URL | Description |
| :--- | :--- | :--- |
| `GET` | `http://localhost:8000/api/v1/trends` | Fetch 7-day scam category trends & volume statistics |
| `GET` | `http://localhost:8000/api/v1/metrics` | Fetch ML evaluation benchmarks (Accuracy, Precision, Recall, F1) |

---

## 7. Admin Management Endpoints

| Method | Full Endpoint URL | Permission | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `http://localhost:8000/api/v1/admin/users` | Admin JWT | List all registered platform users |
| `GET` | `http://localhost:8000/api/v1/admin/scans` | Admin JWT | List all historical scans system-wide |
| `GET` | `http://localhost:8000/api/v1/admin/stats` | Admin JWT | Platform totals & risk tier distribution stats |

---

## 8. Database Storage & User Credentials Inspection

### 📍 Storage Location:
* **SQLite Database File**: `backend/threatscan.db`
* **Desktop Backup Location**: `C:\Users\yashu\OneDrive\Desktop\threatscan-ai-backup\backend\threatscan.db`

### 🔒 Security Implementation:
* **Password Security**: Passwords are encrypted using **Bcrypt (12 salt rounds)**, e.g. `$2b$12$IavQHOUXz9hMSvkFiU3vc...`. Plain passwords are never stored.
* **Tokens**: Sessions use stateless **JWT (JSON Web Tokens)** signed with `HS256`.
* **OTP Codes**: 6-digit codes are stored in memory with a 5-minute epoch timestamp.

### 🔍 How to View Database Records:
Run the included database inspector script in your terminal:
```powershell
cd backend
python view_database.py
```
This will print all registered accounts and historical threat scan logs in formatted tables.
