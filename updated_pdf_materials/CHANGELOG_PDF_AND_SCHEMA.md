# 📝 ThreatScan AI — Diagram & Schema Updates Changelog

This document summarizes all modifications completed for the **Capstone Project – II** documentation diagrams and database schema.

---

## 🏛️ 1. Database Schema Modernization (`backend/app/models/user.py`)
Database columns were updated using `mapped_column("<new_name>", ...)` while preserving Python ORM attribute names for full backward compatibility with APIs, Pydantic schemas, and frontend clients:

### Table `users`:
- `id` ➔ `user_id` (`VARCHAR(36)`, Primary Key)
- `phone_or_email` ➔ `email` (`VARCHAR(100)`, Unique, Index)
- `display_name` ➔ `full_name` (`VARCHAR(100)`)
- `auth_provider` ➔ `login_method` (`VARCHAR(20)`)
- `hashed_password` ➔ `password_hash` (`VARCHAR(255)`, Nullable)
- `is_verified` ➔ `is_email_verified` (`BOOLEAN`, Default `False`)
- `created_at` ➔ `created_at` (`DATETIME`)

### Table `scans`:
- `id` ➔ `scan_id` (`VARCHAR(36)`, Primary Key)
- `user_id` ➔ `user_id` (`VARCHAR(36)`, `ForeignKey("users.user_id")`)
- `channel` ➔ `scan_channel` (`VARCHAR(20)`, Index)
- `raw_input` ➔ `input_text` (`TEXT`)
- `risk_score` ➔ `risk_score` (`FLOAT`)
- `risk_tier` ➔ `risk_tier` (`VARCHAR(20)`, Index)
- `detected_category` ➔ `scam_category` (`VARCHAR(50)`)
- `detected_language` ➔ `message_language` (`VARCHAR`)
- `header_analysis` ➔ `email_header_report` (`JSON`, Nullable)
- `link_analysis` ➔ `link_reports` (`JSON`, Nullable)
- `shap_explanations` ➔ `risk_factors` (`JSON`, Nullable)
- `decoded_qr_url` ➔ `qr_decoded_url` (`VARCHAR`, Nullable)
- `created_at` ➔ `scanned_at` (`DATETIME`, Index)

---

## 🎨 2. Diagrams & PDF Enhancements (`ThreatScanAI_Diagrams_Updated.pdf`)

### 1. Class Diagram (Page 2)
- **`User` Entity**: Updated attributes to `-user_id: string [PK]`, `-email: string`, `-full_name: string`, `-login_method: string`, `-password_hash: string`, `-is_email_verified: boolean`.
- **`MultiChannel_Scan` Entity**: Updated attributes to `-scan_id: string [PK]`, `-user_id: string [FK]`, `-scan_channel: string`, `-input_text: string`, `-risk_score: float`, `-risk_tier: string`, `-scam_category: string`, `-scanned_at: datetime`.
- **`Admin` Entity**: Removed `admin_id` since no admin database table exists; now contains `[-email: string]`.
- **`Incident_Report` Entity**: Clarified title as `Incident_Report (Generated Document)` representing an exported forensic artifact rather than a standalone relational table.

### 2. Sequence Diagram: Multi-Channel Threat Detection (Page 4)
- Added dedicated **`RDAP Service` Lifeline**: Domain registration age checks now correctly route to the external RDAP service rather than the local database.
- Removed fictitious `"Create High-Severity Alert -> Alert Registered"` step (since no alert table exists). Reworded message to **`Return High-Risk ScanResponse JSON + Risk Factors`**.
- Updated database references to use `scan_id`.

### 3. Sequence Diagram: Authentication & Email OTP (Page 5)
- Updated user verification step to **`Update User 'is_email_verified = True' & Issue Token`**.
- Clarified query step as **`Check Existing User in 'users' Table (by email)`**.

### 4. Data Dictionary (Pages 8, 9, 10)
- **Page 8 (Part A - Stored Tables)**: `users` (PK `user_id`) and `scans` (PK `scan_id`, FK `user_id` -> `users.user_id`). Relationship: `users` 1 -> many `scans`.
- **Page 9 (Part B - Embedded JSON Records)**: `link_reports` and `risk_factors` item structures.
- **Page 10 (Part C - Runtime Data)**: Email verification codes, Detection benchmark (/metrics/benchmark), Incident report, and Scam keywords.

---

## 🔒 3. API & Script Adjustments
- **`backend/app/api/auth.py`**: Removed legacy phone OTP endpoints (`/auth/otp/send`, `/auth/otp/verify`) to ensure 100% alignment with email-based authentication.
- **`view_database.py` (root & backend)**: Updated raw SQL queries and column mappings to new schema columns.
- **`backend/clean_users.py`**: Updated raw SQL column filters to `email` and `user_id`.
- **`docs/scripts/seed_dummy_data.py`**: Updated DDL statements and insert tuples to the new database column names.
- **`backend/test_auth.py`**: Updated test suite to validate Register, Login, 401 handling, `/auth/me`, Email OTP Send, and Email OTP Verify.
- **`backend/test_scan.py`**: Updated to authenticate via email credentials and test SMS smishing detection with risk factors.
