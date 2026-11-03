# 🚀 ThreatScan AI — Quick Access API Links & Inspection Guide

This document contains all direct links, API endpoints, Swagger UI documentation, and direct zero-auth browser links for ThreatScan AI.

---

## 🌐 1. Direct Data Inspection Links (Zero Auth / Browser Direct)
*No login or password needed. Simply copy and paste these URLs directly into your browser address bar:*

### 👥 **A. User Accounts**
* **View All Registered Users (JSON)**:
  ```text
  http://localhost:8000/admin/users
  ```

### 🛡️ **B. All Security Scans**
* **View All Saved Security Scans (JSON)**:
  ```text
  http://localhost:8000/admin/scans
  ```

### 👤 **C. Scans of a Particular User (Search by Username / Display Name / Email)**
* *View all scans performed by username **Yash**:*
  ```text
  http://localhost:8000/admin/user/Yash/scans
  ```
* *View all scans performed by **Security Analyst**:*
  ```text
  http://localhost:8000/admin/user/Security Analyst/scans
  ```
* *View all scans by email (**analyst@threatscan.ai**):*
  ```text
  http://localhost:8500/admin/user/analyst@threatscan.ai/scans
  ```
* *View all scans performed by **Nitya**:*
  ```text
  http://localhost:8000/admin/user/Nitya/scans
  ```
  *(Replace `Yash` in the URL with any Username, Display Name, Email, or User ID!)*

### 🔍 **D. Specific Scan Details (By Scan ID)**
* *View full raw text, SHAP feature explanations, headers, and recommendations for a specific scan ID:*
  ```text
  http://localhost:8000/admin/scan/scn_a1e7f7d6d2
  ```
  *(Replace `scn_a1e7f7d6d2` with any scan ID from the scans list!)*

### 📊 **E. Database Overview & Statistics**
* **View Database Stats & Record Counts**:
  ```text
  http://localhost:8000/admin/stats
  ```

---

## 💡 2. What is Swagger UI & Why is it Used?

1. **Interactive Testing Portal**: It allows evaluators, developers, or your professor/ma'am to test all backend APIs live from the browser without needing Postman or writing frontend code.
2. **Real-time API Sandbox**: You can trigger real AI security scans, test different email/SMS/WhatsApp messages, and see the exact JSON response and threat score returned by the backend server.
3. **API Contract Specification**: It automatically documents all request parameters, response schemas, status codes, and security rules for the system.

---

## 📘 3. Interactive Swagger UI & API Documentation Links

* **Interactive Swagger UI**:
  ```text
  http://127.0.0.1:8000/docs
  ```
* **ReDoc Technical Format**:
  ```text
  http://127.0.0.1:8000/redoc
  ```
* **OpenAPI JSON Schema**:
  ```text
  http://127.0.0.1:8000/openapi.json
  ```

---

## 💻 4. Frontend Application Link
* **ThreatScan AI Web App**:
  ```text
  http://localhost:5173/
  ```

---

## 🛡️ 5. Key Backend Endpoints Reference Table

| Purpose | Method | URL Endpoint | Auth Required |
| :--- | :---: | :--- | :---: |
| **Run Security Scan** | `POST` | `http://127.0.0.1:8000/api/v1/scans` | Yes (Bearer) |
| **Get My Scan History** | `GET` | `http://127.0.0.1:8000/api/v1/scans` | Yes (Bearer) |
| **Download PDF Audit Report** | `GET` | `http://127.0.0.1:8000/api/v1/export/pdf/{scan_id}` | Yes (Bearer) |
| **Email OTP Login / Register** | `POST` | `http://127.0.0.1:8000/api/v1/auth/send-otp` | No |
| **Verify Email OTP** | `POST` | `http://127.0.0.1:8000/api/v1/auth/verify-otp` | No |
| **Password Login** | `POST` | `http://127.0.0.1:8000/api/v1/auth/login` | No |
| **Global Threat Analytics** | `GET` | `http://127.0.0.1:8000/api/v1/trends` | No |
| **Inspect User Scans by Username** | `GET` | `http://localhost:8000/admin/user/{username}/scans` | No |
| **Inspect Specific Scan by ID** | `GET` | `http://localhost:8000/admin/scan/{scan_id}` | No |

---

## 🔑 6. How to Authorize inside Swagger UI (`/docs`)
1. Open `http://127.0.0.1:8000/docs` in your browser.
2. Click the green **Authorize** button at the top right.
3. Under `HTTPBearer (http, Bearer)`, paste any valid Bearer Token (e.g. `usr_demo123`).
4. Click **Authorize** to unlock all protected endpoints!
