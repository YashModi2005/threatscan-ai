# 📊 ThreatScan AI — Database Data Dictionary

This document reflects the database schema, internal JSON record structures, and runtime data models of ThreatScan AI.

---

## PART A - STORED TABLES (2)

### Table: users (PK user_id)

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

### Table: scans (PK scan_id, FK user_id -> users.user_id)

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

## PART B - RECORDS STORED INSIDE scans AS JSON
*(no own PK/FK; each belongs to the scan that holds it)*

### link_reports item:
* `url`: Extracted target hyperlink URL
* `display_text`: Visible anchor text or label shown in message body
* `domain`: Fully qualified root domain name
* `domain_age_days`: Registration age in days (under 14 = new domain)
* `domain_age_verified`: True if WHOIS/RDAP verification succeeded
* `entropy`: Shannon character randomness score (over 3.8 = suspicious)
* `is_shortener`: True if domain is a known URL shortening service
* `suspicious_tld`: True if extension is high-risk (.xyz, .top, .ru, .cc, etc.)
* `mismatch`: True if anchor text and destination domain mismatch
* `impersonated_brand`: Legitimate brand detected in URL path or subdomain
* `risk_contribution`: Explanatory reasons text for risk score contribution

### risk_factors item:
* `feature_name`: Name of evaluated risk feature or detection signal
* `impact_direction`: 'increases_risk' or 'decreases_risk'
* `weight`: Points added or removed from baseline score (+35.0, -25.0)
* `plain_text`: Simple plain-language explanation of why feature affected score

### email_header_report item:
* `from_header`: Sender email from header
* `reply_to`: Reply-To address
* `return_path`: Return-Path envelope bounce address
* `spf_status`: SPF validation verdict ('pass', 'fail', 'none')
* `dmarc_status`: DMARC policy check result ('pass', 'fail', 'none')
* `received_hops`: Count of intermediate relay server hops (integer)
* `mismatches`: List of detected header inconsistencies and spoofing warnings

---

## PART C - RUNTIME DATA (not stored in the database)

### Email verification codes:
In-memory dict in `auth.py`:
`{email -> otp, expires_at (5 min), pending full name, pending password hash}`

### Link model scores:
Measured by `ml_training/train_url_model.py` and returned by `/metrics/benchmark`:
* `accuracy`: 0.904
* `precision`: 0.897
* `recall`: 0.914
* `f1_score`: 0.905
* `test_samples`: 3,772
* `unseen_websites.accuracy`: 0.858

### Incident report:
Generated per request as PDF/JSON/Excel (`scan_id`, `file_name`, `risk_tier`, `created_time`); not stored.

### Scam keywords:
Computed at runtime from keyword lists in `text_classifier.py` across English, Hinglish, Hindi, and Gujarati.
