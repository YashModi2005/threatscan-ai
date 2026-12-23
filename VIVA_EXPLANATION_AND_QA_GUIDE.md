# 🎓 ThreatScan AI — Complete Project Viva & Presentation Master Guide

> **Everything you need to know for your Project Defense / Final Viva tomorrow.**
> This guide covers **A-to-Z architecture, algorithms, equations, file locations, and Top 15 Viva Examiner Questions & Answers.**

---

## 🌟 1. One-Minute Elevator Pitch (How to Introduce Your Project)

> *"Good morning/afternoon, Respected Examiners. My project is **ThreatScan AI**, an intelligent, multi-channel cyber threat detection and forensic intelligence platform.*
> 
> *Modern cyber criminals don't just use email—they attack through **SMS (Smishing)**, **WhatsApp**, and **QR Codes (Quishing)** using localized regional languages and brand-new zero-day phishing domains that traditional antivirus and blocklists fail to catch.*
> 
> *To solve this, ThreatScan AI combines **Computer Vision QR decoding**, **Multilingual NLP intent classification (supporting English, Hindi, Gujarati, and Hinglish)**, **Zero-Day Domain Entropy and RDAP Registration Age analysis**, a **Hybrid ML Risk Fusion Engine (0-100 score)**, **SHAP Explainable AI weights**, and a **Local Ollama AI Cybersecurity Assistant (Llama 3.1)** for real-time remediation planning.*
> 
> *The entire system is powered by a high-performance **FastAPI backend (Python)** and an interactive **React + TypeScript + Tailwind CSS frontend**."*

---

## 🏗️ 2. High-Level Architecture (A to Z Workflow)

```
[ USER INTERACTION (React + TypeScript UI) ]
   │
   ├── 📧 Email Scanning (Raw Text / MIME Headers)
   ├── 📱 SMS Smishing (Multilingual Text)
   ├── 💬 WhatsApp Message (Text + Forwarding/APK metadata)
   └── 📷 QR Code (Quishing Image / Camera Upload)
         │
         ▼  (HTTP POST /api/v1/scans)
[ FASTAPI DETECTION CONTROLLER (backend/app/api/scans.py) ]
   │
   ├── 1. Computer Vision QR Decoder (OpenCV + PyZbar + QReader)
   ├── 2. MIME Header & Spoofing Analyzer (SPF / DKIM / Return-Path)
   ├── 3. URL Extraction & Zero-Day Engine (Shannon Entropy + RDAP Age)
   ├── 4. Multilingual NLP Intent Classifier (Regex + Token Weights)
   │
   ▼
[ HYBRID ML RISK FUSION & SHAP ENGINE (backend/app/services/ml_fusion.py) ]
   │  Formula: Final Risk = min(100, Base_NLP + Headers + ZeroDay + Meta)
   │  Assigns Tier: CRITICAL (>=80), HIGH (>=60), MEDIUM (>=35), LOW (<35)
   │  Computes SHAP Explainable AI Feature Attribution
   │
   ▼
[ PERSISTENCE & OUTPUT ]
   ├── SQLite Database (users, scans with embedded JSON link_reports & risk_factors)
   ├── ReportLab PDF Exporter (/api/v1/scans/{id}/export)
   └── Local Ollama Llama 3.1 LLM Assistant (/api/v1/assistant/chat)
```

---

## 🔍 3. Deep Dive into the 4 Core Scanning Channels

### 📧 Channel 1: How Email Scanning Works
* **File**: `backend/app/services/email_parser.py`
* **Step 1 — MIME & Header Extraction**: The backend parses incoming email text into structured headers: `From:`, `Reply-To:`, `Return-Path:`, `Received-SPF:`, and `Authentication-Results:`.
* **Step 2 — Header Spoofing Detection**:
  * **Display Name Mismatch**: Catches tricks where display name is `"State Bank of India <attacker@scam.com>"` or `"security@paypal.com <admin@fake.xyz>"`.
  * **Return-Path vs From Mismatch**: Detects when the envelope sender bounces to a completely different domain than what the user sees.
* **Step 3 — SPF & DKIM Validation**: Checks if `Received-SPF: pass` or `fail/softfail`. If SPF fails, adds a **+20.0 to +25.0 risk penalty**.
* **Step 4 — Body Link Extraction**: Recursively extracts all hyperlinks and inspects display text vs actual `href` destination.

---

### 📱 Channel 2: How SMS Smishing Detection Works
* **File**: `backend/app/services/text_classifier.py`
* **Step 1 — Multilingual Tokenization & Unicode Detection**:
  * Scans for Devanagari Hindi characters (`[\u0900-\u097F]`), Gujarati characters (`[\u0A80-\u0AFF]`), and English/Hinglish phrasing.
* **Step 2 — Intent Categorization**: Matches weighted scam intent dictionaries:
  * **OTP / KYC Theft**: *"Aadhaar suspend ho gaya"*, *"KYC update karo"*, *"ઓટીપી શેર કરો"*, *"તમારું બેંક એકાઉન્ટ બ્લોક થઈ ગયું છે"*.
  * **Electricity Bill Fraud**: *"Bijli bill unpaid"*, *"Line kat jayegi"*, *"લાઇટ બિલ અપડેટ કરો"*.
  * **Bank Account Suspension / Lottery**: *"SBI Yono update"*, *"25 Lakh won in KBC lottery"*.
* **Step 3 — NLP Probability Score**: Computes base text scam probability ($0.0$ to $1.0$), which contributes up to **65 points** to the total risk score.

---

### 💬 Channel 3: How WhatsApp Scam Detection Works
* **File**: `backend/app/services/ml_fusion.py` & `backend/app/api/scans.py`
* **Step 1 — Forwarding & Social Proof Analysis**:
  * Evaluates metadata flags: `is_forwarded_many_times` (Forwarded chain message) adds **+15.0 risk penalty**.
* **Step 2 — Malicious APK Distribution**:
  * Scans for dangerous `.apk` attachments or download links (e.g., `"Update_SBI_Yono.apk"`, `"Free_Recharge_App.apk"`). Adding **+25.0 risk points**.
* **Step 3 — Financial Coercion & Fake Job Scams**:
  * Matches patterns like *"Work from home earn 5000/day"*, *"Telegram crypto task scam"*, and suspicious invite shorteners.

---

### 📷 Channel 4: How QR Code Quishing Detection Works
* **File**: `backend/app/services/qr_decoder.py`
* **Step 1 — Image Ingestion**: Accepts raw image bytes (PNG, JPEG, WEBP) from camera capture or file upload.
* **Step 2 — Computer Vision Multi-Stage Preprocessing**:
  1. *Primary Decode*: Runs OpenCV `cv2.QRCodeDetector().detectAndDecode(img)`.
  2. *Grayscale & Contrast Enhancement*: Converts to Grayscale (`cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)`) if lighting is poor.
  3. *Otsu Threshold Binarization*: Applies `cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)` to separate distorted QR modules from the background.
  4. *PyZbar / QReader Fallback*: If OpenCV fails due to perspective tilt, runs PyZbar / QReader neural decoder.
* **Step 3 — Forensic Link Pipeline**: The extracted hidden URL string is immediately passed into the **Zero-Day URL Engine** and **NLP Classifier**!

---

## 🌐 4. Zero-Day Domain & Entropy Engine

* **File**: `backend/app/services/url_engine.py`
* Traditional tools fail against brand-new phishing domains created 2 hours ago because they are **not yet on any blacklist**. ThreatScan AI uses **intrinsic mathematical features**:

### A. Shannon Character Entropy ($H$)
$$\text{Entropy } H = - \sum_{i=1}^{n} P(c_i) \cdot \log_2(P(c_i))$$
* **Normal Domain**: `google.com` $\rightarrow$ Entropy $\approx 2.65$ (Low randomness).
* **Suspicious Domain**: `x89z-secure-sbi-login8821.xyz` $\rightarrow$ Entropy $\approx 4.19$ ($>3.80$ threshold).
* High entropy is a weak clue on its own (+5 points): long honest names can score high too. It is mainly one of the 35 inputs of the link model.

### B. RDAP / WHOIS Domain Registration Age
* Asks the public RDAP service when the domain was registered. If there is no answer, the app shows "Unknown". It never guesses an age.
* **Domain Age $< 14$ Days**: **+35.0 points**.
* **Suspicious TLDs**: Flags high-abuse TLDs (`.xyz`, `.top`, `.icu`, `.cfd`, `.buzz`).
* **URL Shorteners**: Flags obfuscators (`bit.ly`, `tinyurl.com`, `t.co`).

---

## 📊 5. Hybrid ML Risk Fusion & SHAP Explainable AI

* **File**: `backend/app/services/ml_fusion.py`

### The Mathematical Fusion Formula:
$$\text{Total Score} = \min(100, \text{Message} + \text{Email\_Sender} + \text{Links} + \text{Channel} + \text{Combination} + \text{Link\_Model})$$

Points are added up, then kept between 5 and 100:
  1. Message: up to 90 points, from what the message asks for (a code, a payment, an app install) and the pressure in it.
  2. Email sender: +25 for each serious problem (SPF or DMARC failed, replies going to another domain), at most 50.
  3. Links: fake brand +35, name made of bait words +40, risky ending such as .xyz +20, hidden real address +30, shortener +15, website under 14 days old +35, APK file +20.
  4. Suspicious message together with a link to an unknown website: +15 or +25.
  5. The XGBoost link model: +31 to +45 when it is at least 65% sure the link is phishing, otherwise at most -5.
  The levels are: Low ($< 35$), Medium ($35–64$), High ($65–84$), and Critical ($\ge 85$).

| Risk Tier | Score Range | Meaning & Action |
| :--- | :--- | :--- |
| 🔴 **CRITICAL** | **$85.0 - 100.0$** | Active high-confidence attack (Zero-Day link + KYC/OTP theft). Block immediately. |
| 🟠 **HIGH** | **$65.0 - 84.9$** | Strong phishing indicators (Suspicious TLD / Header spoofing). Do not click. |
| 🟡 **MEDIUM** | **$35.0 - 64.9$** | Unverified sender / moderate urgency. Verify independently. |
| 🟢 **LOW / SAFE** | **$0.0 - 34.9$** | Normal communication, authenticated domain, low entropy. |

### What is SHAP (Explainable AI - XAI)?
**SHAP (SHapley Additive exPlanations)** measures how much each input pushed a model's answer up or down. We use it for the link model: the app names the clues that counted most for that link.

The points shown next to the other findings are fixed rules, not SHAP values. For example:
* `+35.0` points $\rightarrow$ *Newly registered zero-day domain (under 14 days old)*
* `+30.0` points $\rightarrow$ *Hyperlink display mismatch (Text says 'paypal.com' but points to 'evil-login.xyz')*
* `+35.0` points $\rightarrow$ *A brand name on a website the brand does not own*
* `+25.0` points $\rightarrow$ *SPF check failed*
* An SPF or DMARC pass removes no points: a scammer's own domain can pass both.

---

## 🤖 6. How the Local Ollama AI Assistant Works

* **File**: `backend/app/services/ollama_assistant.py` & `backend/app/api/assistant.py`
* **Local Privacy First**: Uses a locally hosted LLM (`llama3.1:latest` running on `http://localhost:11434`), meaning **no confidential customer data or emails are sent to third-party cloud APIs**.
* **Dynamic Context Injection**: When the user clicks *"Ask AI About This Scan"*, the backend bundles:
  * Scanned Channel (`email`, `sms`, `whatsapp`, `qr`)
  * Risk Score & Tier (`88/100 - Critical`)
  * Detected Category (`OTP Theft Attempt`)
  * Zero-Day & SHAP Attributes
* **Fast Response Optimization**:
  * `keep_alive: "10m"` keeps the model in GPU/RAM cache.
  * Auto-detects installed models via `GET /api/tags`.
  * Generates concrete mitigation steps (e.g., *"Change netbanking password immediately and call 1930 Cyber Helpline"*).

---

## 💡 7. Top 15 Viva Questions & Direct Answers

### Q1: What makes ThreatScan AI different from standard antivirus or spam filters?
> **Answer**: Standard tools rely on static blocklists and signature databases, which fail against zero-day phishing links created just hours ago. ThreatScan AI analyzes **intrinsic features**—Shannon character entropy, RDAP registration age, multilingual intent (Hindi/Gujarati/Hinglish), and email header checks. The link model scores **90.4%** on 3,772 test links kept out of training, and **85.8%** on websites it has never seen. The second number is the fairer one for new scam sites.

### Q2: What is "Quishing" and how does your project detect it?
> **Answer**: Quishing is QR-code phishing, where malicious links are embedded in QR images to bypass traditional text-based email filters. We use OpenCV image binarization and PyZbar to decode the matrix, extract the target URL, and check it with our link rules and the XGBoost link model.

### Q3: How do you calculate Shannon Character Entropy?
> **Answer**: Shannon entropy measures the unpredictability or randomness of characters in a domain name. High entropy ($>3.80$) can mean a computer-generated name. It is only one small clue, because long honest names can score high too.

### Q4: Why did you choose FastAPI for the backend instead of Flask or Django?
> **Answer**: FastAPI is built on ASGI (`Starlette` and `Uvicorn`), providing native `async/await` asynchronous concurrency. This allows our backend to execute network RDAP queries, QR image decoding, and ML risk fusion concurrently with ultra-low latency ($<120$ms).

### Q5: How does your authentication and OTP system work?
> **Answer**: When a user registers or logs in, the backend creates a cryptographically secure 6-digit OTP stored in memory with a 5-minute epoch timestamp. It sends the OTP via Gmail SMTP TLS on port 587. Upon verification, the user receives a signed JWT access token (`HS256`).

### Q6: How does the Multilingual NLP classifier handle Hinglish and Gujarati?
> **Answer**: Unicode ranges tell us the script (`[\u0A80-\u0AFF]` for Gujarati, `[\u0900-\u097F]` for Hindi). Then rules in `message_signals.py` look for what the message asks for, such as *"OTP bhejo"* or *"bijli kat jayega"*, in all four languages. It is a rule-based classifier, not a trained language model.

### Q7: What is SHAP and why is it important in cybersecurity?
> **Answer**: SHAP shows how much each input pushed a model's answer up or down. We use it to explain the XGBoost link model, for example "words such as login or verify". The other findings are rules with fixed points, so they explain themselves.

### Q8: What database is used in ThreatScan AI?
> **Answer**: We use **SQLite** with asynchronous SQLAlchemy (`aiosqlite`). It persists records into the `users` table and `scans` table (storing JSON fields for link analysis, header forensic metadata, and SHAP weights).

### Q9: How is the AI chatbot integrated?
> **Answer**: We integrate a local Ollama instance running Llama 3.1. When a user asks a question, the FastAPI route `POST /api/v1/assistant/chat` injects the active scan's risk score and evidence into the prompt context and streams back conversational security mitigation advice.

### Q10: How do you export the PDF Incident Report?
> **Answer**: We use Python's **ReportLab** library to dynamically compile the threat severity badge, SHAP feature bars, detected links, and remediation checklist into a byte stream returned directly to the browser with `application/pdf` MIME type.

### Q11: What are the 4 risk tiers and their thresholds?
> **Answer**:
> - **Critical** ($\ge 80$): Immediate active threat.
> - **High** ($60 - 79$): Strong scam/spoofing indicators.
> - **Medium** ($35 - 59$): Unverified sender / moderate urgency.
> - **Low** ($< 35$): Normal legitimate communication.

### Q12: How do you prevent SPF/DKIM spoofing?
> **Answer**: We parse the email headers and compare the `From:` display name and address against `Return-Path:` and `Authentication-Results:`. A mismatch or SPF `fail` adds an immediate penalty of +25 points.

### Q13: What happens if Ollama is offline or not installed?
> **Answer**: The system has a graceful fallback mechanism. If `http://localhost:11434` cannot be reached within a 3-second timeout, the assistant returns an informative offline diagnostic message while all core ML threat scanning features continue to work 100% normally.

### Q14: How does the Frontend communicate with the Backend?
> **Answer**: The frontend is built with React 19 + TypeScript + Vite. It uses a centralized `api.ts` service module that makes asynchronous HTTP requests using `fetch` with Bearer JWT tokens to the FastAPI REST endpoints.

### Q15: What are the future enhancements planned for ThreatScan AI?
> **Answer**:
> 1. Real-time browser extension for automated Gmail/WhatsApp Web protection.
> 2. Voice phishing (Vishing) audio call transcript analysis.
> 3. Integration with SIEM platforms (Splunk, Microsoft Sentinel) via Webhooks.

---

## 🎯 Final Tips for Tomorrow's Viva
1. **Be Confident**: You built an impressive, production-grade system with cutting-edge capabilities.
2. **Highlight the Zero-Day & Multilingual USP**: Emphasize that static blocklists miss zero-day scams, while your link model, real domain age and Gujarati/Hindi message rules can catch many of them. Do not claim it catches all: the link model misses about 1 in 7 phishing links on new websites.
3. **Show the 10-Page PDF**: Reference the `ThreatScan_AI_UML_Diagrams_and_Data_Dictionary.pdf` to show complete academic UML design rigour!
