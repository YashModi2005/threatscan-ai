# ThreatScan AI: Capstone Project – II
## Master Presentation & Viva Defense Playbook
**GLS University | FCAIT | IMSc(IT) Semester IX | Academic Year 2026–2027**  
**Group Number: 218**  
- **Student 1**: Yash Utpal Modi (Enrollment: 202201619010159)  
- **Student 2**: Nitya Utpal Modi (Enrollment: 202201619010046)  
- **Project Guide**: `[GUIDE NAME]`, `[DESIGNATION]`

---

## 1. Presentation Strategy & Role Division

A top-tier capstone presentation typically runs **15–20 minutes** total:
- **Presentation Slides (27 Slides)**: 10–12 minutes (~25–30 seconds per slide).
- **Live Interactive Demo**: 3–4 minutes.
- **Viva Voce & Jury Q&A**: 5–8 minutes.

### Suggested Role Division (Group 218)

| Phase | Speaker | Slides / Modules Covered | Key Focus |
| :--- | :--- | :--- | :--- |
| **Part 1: The Problem & Architecture** | **Yash Modi** | Slides 1 – 5 | Motivation, Phishing/Smishing/Quishing epidemic, Objectives, Multi-Signal Pipeline, Tech Stack |
| **Part 2: System Design & UML** | **Nitya Modi** | Slides 6 – 13 | Use Case, Class Diagram, Activity Swimlane, 4 Sequence Diagrams, State Chart |
| **Part 3: Data Dictionary & Schema** | **Nitya Modi** | Slides 14 – 17 | Core Tables, Specialized Tables, Lookup Enums, Architecture Alignment |
| **Part 4: Admin Capabilities** | **Yash Modi** | Slides 18 – 20 | Swagger OpenAPI, User Management, Global Telemetry, Analyst Scans Filter |
| **Part 5: Client Application & Forensics** | **Yash Modi** | Slides 21 – 25 | Authentication, Ingestion Console, Verdicts, Explainable AI, Link Analysis, Email/QR, Copilot & Chrome Extension |
| **Part 6: Reports & Live Demo** | **Both (Yash & Nitya)** | Slide 26 & Live App | Yash drives the live console / SMS / QR; Nitya explains the Email header & PDF/Excel export |
| **Part 7: Conclusion & Wrap-Up** | **Nitya Modi** | Slide 27 | Summary of contributions, Future scope, Academic references |

> [!TIP]
> **Golden Rule of Team Presentations**: Whenever your partner is speaking, maintain positive posture, look at the screen or evaluators, and nod. If the evaluators ask a question directed at the team, either one can start, and the other can add 1 sentence of supplementary technical detail.

---

## 2. Slide-by-Slide Speaking Script (All 27 Slides)

### Phase 1: Motivation & Architecture (Speaker: Yash Modi)

#### Slide 1: Title Slide
- **Script**: *"Respected guides and honorable evaluators, good morning. We are Group 218. My name is Yash Modi, and with me is my project partner, Nitya Modi. Today, we are proud to present our Capstone Project – II titled **ThreatScan AI: Multi-Channel Phishing and Smishing Detection Platform**, developed under the guidance of our project guide at GLS University."*

#### Slide 2: Problem Statement
- **Script**: *"Modern cyberattacks no longer rely solely on obvious email spam. Attackers exploit multiple vectors: SMS smishing, QR code quishing, and zero-day fraudulent domains. Traditional static blacklists fail because phishing domains exist for less than 48 hours. Furthermore, commercial security tools operate as black boxes, providing no human-readable explanations. ThreatScan AI directly solves this gap."*

#### Slide 3: Project Objectives
- **Script**: *"Our project had five core engineering objectives: first, build a unified multi-channel ingestion engine for text, links, emails, and QR codes; second, implement real-time zero-day domain age verification using the ICANN RDAP protocol; third, engineer a lightweight 35-feature XGBoost link classifier, which reaches 90.4% accuracy on test links; fourth, provide an explainable AI dashboard with plain-language risk breakdowns; and fifth, ensure 100% data privacy using an offline local LLM copilot."*

#### Slide 4: Multi-Signal Threat Detection Pipeline
- **Script**: *"Here is our end-to-end detection pipeline. Incoming artifacts pass through four parallel analyzer modules: Link & RDAP analysis, Text NLP & Urgency detection, QR matrix decoding via OpenCV, and Email header SPF/DMARC parsing. These signals feed into our ML Fusion Engine, which outputs a deterministic 0 to 100 risk score and categorizes the threat into Low, Medium, High, or Critical."*

#### Slide 5: Full-Stack Technology Architecture
- **Script**: *"Our technology stack is modern: React 19 and Tailwind CSS on the frontend; FastAPI and Uvicorn providing high-concurrency asynchronous endpoints; SQLite with SQLAlchemy 2.0 ORM; XGBoost for feature inference; ReportLab and OpenPyXL for automated reporting; and a local Ollama daemon hosting Llama 3.1 for private conversational assistance."*

---

### Phase 2: UML Modeling & State Lifecycle (Speaker: Nitya Modi)

#### Slide 6: UML 5.1 Use Case Diagram
- **Script**: *"Now, looking at our system design. The Use Case diagram illustrates three distinct actors: the End User who submits scans and views verdicts; the Security Admin who manages users and reviews telemetry; and the local AI Engine (Ollama) which synthesizes remediation advice. All interactions are protected behind JWT authentication."*

#### Slide 7: UML 5.2 Class Diagram
- **Script**: *"Our Class Diagram reflects clean object-oriented design and domain-driven persistence. The central `User` entity maintains a one-to-many relationship with `Scan`. Each scan encapsulates specialized composition child entities: `URLRecord`, `QRCodeRecord`, and `EmailHeaderRecord`. Audit logs maintain an immutable trace for SOC compliance."*

#### Slide 8: UML 5.3 Activity Diagram (Swimlane)
- **Script**: *"The Activity diagram illustrates parallel workflows across three swimlanes: Client, Backend Engine, and External RDAP. When an input is received, link extraction, domain age fetching, and NLP heuristic extraction run concurrently. The results merge at the Risk Scoring gate, updating the UI and ledger."*

#### Slides 9–12: Sequence Diagrams (5.4.1 – 5.4.4)
- **Slide 9 (Detection)**: *"Sequence 5.4.1 details our multi-channel verdict workflow. Notice how the RDAP query directly informs the ML fusion engine before the four-tier score is committed to the database."*
- **Slide 10 (Auth)**: *"Sequence 5.4.2 shows our secure sign-in process. We support dual-factor validation using timed email OTPs with Argon2 password hashing and 60-minute JWT token issuance."*
- **Slide 11 (AI Explanation)**: *"Sequence 5.4.3 highlights our offline Ollama pipeline. The user's scan context is formatted into a zero-leakage prompt sent over localhost port 11434, ensuring sensitive data never touches cloud APIs."*
- **Slide 12 (Report Export)**: *"Sequence 5.4.4 demonstrates asynchronous document generation where ReportLab compiles cryptographic hashes, domain evidence, and IOC tables into downloadable compliance artifacts."*

#### Slide 13: UML 5.5 State Chart Diagram
- **Script**: *"The State Chart maps the complete lifecycle of a scan. Starting from Idle, authenticated requests enter the Analysing state. Based on our rigorously trained thresholds, scans transition to one of four deterministic states: Critical (score >= 85), High (>= 65), Medium (>= 35), or Low (< 35), with graceful fallback paths for network or model errors."*

---

### Phase 3: Data Dictionary & Schema (Speaker: Nitya Modi)

#### Slides 14–16: Data Dictionary (Parts A, B, C)
- **Script**: *"Our Data Dictionary is divided into three sections: Part A covers our core entities—`users`, `scans`, `urls`, and `qr_codes`. Part B defines forensic tables—`email_headers` storing SPF, DKIM, and DMARC authentication verdicts, and `audit_logs` tracking administrator actions. Part C establishes strictly typed Enums for channel types, risk tiers, and scan statuses."*

#### Slide 17: Schema Alignment & Architecture Mapping
- **Script**: *"To ensure integrity, every field in our relational database maps directly to our Pydantic v2 validation models and TypeScript interfaces. Foreign keys feature cascading deletes to prevent orphaned records, and indexed timestamps enable sub-second telemetry aggregation."*

---

### Phase 4: Administrative Control (Speaker: Yash Modi)

#### Slide 18: Admin Side - Swagger Docs & User Management
- **Script**: *"Switching to administrative interfaces: Slide 18 showcases our FastAPI interactive Swagger documentation at `/docs`, exposing modular API groupings. Beside it is our administrative user ledger, allowing SOC admins to audit analyst privileges and manage account lifecycles."*

#### Slide 19: Admin Side - System Scans & Telemetry Analytics
- **Script**: *"Slide 19 reveals our centralized scan ledger and JSON telemetry endpoints. SOC managers can query real-time threat distribution, channel breakdown percentages, and active zero-day domain frequencies across all users."*

#### Slide 20: Admin Side - Scan Deep-Dive & Analyst Filtering
- **Script**: *"Slide 20 demonstrates forensic deep-diving. Administrators can filter scans specifically by analyst identity or inspect individual JSON payloads containing full RDAP responses, raw HTTP headers, and raw model weights."*

---

### Phase 5: Client Application & Deep Forensics (Speaker: Yash Modi)

#### Slide 21: Client Side - Login & Executive Dashboard
- **Script**: *"On the client side, Slide 21 displays our clean sign-in interface with email OTP verification and our Executive Dashboard. The dashboard gives immediate visual clarity on organizational threat posture, recent high-risk detections, and channel breakdown."*

#### Slide 22: Client Side - Ingestion Console & Staged Verdict Reveal
- **Script**: *"Slide 22 demonstrates our unified ingestion console. A user can paste SMS text, raw email content, or upload QR images. Upon analysis, our staged verdict animation reveals the risk level—in this case, an 88.5 Critical threat—preventing alert fatigue."*

#### Slide 23: Client Side - Explainable AI & Deep Link Analysis
- **Script**: *"Slide 23 demonstrates our core differentiator: Explainable AI. Instead of giving an ambiguous number, we highlight exact risk contributors: a domain registered just 4 days ago, high-risk TLD `.top`, and urgent financial coercion. Our link forensics tab exposes the entire URL anatomy."*

#### Slide 24: Client Side - Email Security & QR Quishing
- **Script**: *"Slide 24 highlights email and QR forensics. The system parses raw MIME headers to verify SPF and DMARC alignment, exposing spoofed sender domains. For QR codes, the matrix is decoded using PyZbar, exposing hidden malicious redirect targets."*

#### Slide 25: Client Side - AI Copilot & Browser Extensions
- **Script**: *"Slide 25 showcases our offline AI Copilot and our Chrome extension. The Copilot operates like a private SOC analyst, answering remediation questions locally. Our Manifest V3 extension intercepts phishing links directly inside web pages and webmail."*

---

### Phase 6: Reports, Benchmarks & Conclusion (Speakers: Yash & Nitya)

#### Slide 26: Reports & Model Benchmarks (Speaker: Nitya Modi)
- **Script**: *"Slide 26 demonstrates our reporting engine and validation metrics. We generate two export formats: a multi-page PDF incident report for compliance, and an Excel audit ledger with formulas. Our XGBoost link model was tested on 3,772 real links kept out of training. It reached 90.4% accuracy and 91.4% recall. On websites it had never seen it reached 85.8% accuracy, which is the fairer guide to new scam sites. One prediction takes a few milliseconds."*

#### Slide 27: Conclusion & References (Speaker: Nitya Modi)
- **Script**: *"In conclusion, ThreatScan AI successfully delivers an explainable, multi-channel threat detection ecosystem that preserves complete data privacy. Future enhancements will explore automated SOAR API integrations and on-device mobile smishing scanning. We thank our guide and evaluators for their time, and we are now ready for the live demonstration and Q&A."*

---

## 3. Live Demonstration Playbook (Fail-Safe)

### Pre-Demo Setup (Do this 15 minutes before the jury arrives):
1. **Ollama Service**:
   ```powershell
   ollama serve
   ollama list   # Verify llama3.1 or llama3.2 is present
   ```
2. **FastAPI Backend (Port 8500)**:
   ```powershell
   cd C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\backend
   .\venv\Scripts\python.exe -m uvicorn app.main:app --port 8500 --host 127.0.0.1
   ```
3. **React Vite Frontend (Port 5200)**:
   ```powershell
   cd C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\frontend
   npm run dev
   ```
4. **Pre-open Tabs in Chrome**:
   - Tab 1: `http://localhost:5200/dashboard` (Client App)
   - Tab 2: `http://localhost:5200/scan` (Scan Console)
   - Tab 3: `http://localhost:8500/docs` (Swagger Admin)
   - Tab 4: Pre-opened PDF incident report in Acrobat Reader / Chrome.

### Live Demo Script (3-Minute Flow):

1. **Step 1: Dashboard Overview (30 sec)**:
   - *"Here is the ThreatScan AI live dashboard running locally on React 19 and FastAPI. We see recent scans, threat scores, and the distribution across SMS, Email, and QR."*
2. **Step 2: Live Phishing SMS Scan (60 sec)**:
   - Navigate to `/scan`. Paste this demo SMS text:
     ```text
     URGENT: Your bank account has been locked due to suspicious activity. Verify your identity immediately at http://secure-login-portal-verify.top or access will be revoked within 24 hours.
     ```
   - Click **Analyze**.
   - Show the staged verdict reveal: **Score 88.5 (Critical Risk)**.
   - Click **Explainable Clues**: Point out:
     - Domain registered $< 14$ days ago ($+35$ points).
     - Urgency keywords detected: "URGENT", "immediately", "revoked" ($+25$ points).
     - Suspicious top-level domain `.top` ($+20$ points).
3. **Step 3: Private AI Copilot (45 sec)**:
   - Click **Ask Copilot** or go to `/assistant`.
   - Ask: *"Why was this flagged as Critical, and what immediate action should the user take?"*
   - Point out that Llama 3.1 responds completely offline via Ollama on port 11434 with zero external API calls.
4. **Step 4: PDF & Excel Export (30 sec)**:
   - Click **Export PDF Report** $\rightarrow$ Show the formatted PDF.
   - Point to the Excel export $\rightarrow$ Show the audit spreadsheet.

> [!IMPORTANT]
> **Demo Fail-Safe**: If local Ollama is slow or the laptop is unplugged, smoothly switch to the pre-rendered screenshots in Slide 25 or show the pre-exported PDF in Adobe Acrobat. Say: *"We have full high-resolution telemetry and generated reports preserved right here."*

---

## 4. Top 15 Viva Voce & Technical Defense Q&As

### Q1: Why did you choose XGBoost over a Deep Learning model like BERT or an LSTM?
- **Answer**: *"Our inputs are 35 numbers taken from the link, and tree models such as XGBoost work very well on that kind of table. It runs in a few milliseconds on a normal CPU, with no GPU. We compared it with Logistic Regression on the same links: XGBoost got 90.4% and Logistic Regression 83.3%. We did not train a deep learning model, so that would be good future work."*

### Q2: How does ThreatScan AI detect "Zero-Day" phishing attacks if the URL is not on any blacklist?
- **Answer**: *"Traditional filters rely on signature databases like Google SafeBrowsing, which lag behind new attacks by 24 to 72 hours. ThreatScan AI looks at the link itself and asks RDAP when the domain was registered: attackers register throwaway domains on cheap TLDs (like `.top`, `.xyz`, or `.buzz`) hours before an SMS blast. When our engine discovers a domain created less than 14 days ago, it adds 35 points, and a fake brand name adds 35 more, even if no blacklist knows the site yet. It does not catch everything: on websites it has never seen, the link model catches about 85% of phishing links."*

### Q3: What is RDAP, and why did you use it instead of legacy WHOIS?
- **Answer**: *"RDAP stands for Registration Data Access Protocol. It is ICANN's modern successor to WHOIS. Legacy WHOIS returns unstructured free-form text that differs between registrars and requires complex regex parsing. RDAP, in contrast, uses a standard RESTful HTTP interface returning standardized JSON. It provides structured timestamps, registrar details, and status flags reliably and quickly."*

### Q4: Why did you implement a local Ollama instance rather than calling the OpenAI or Anthropic API?
- **Answer**: *"Enterprise data privacy and compliance. When employees or analysts scan suspicious emails or text messages, those payloads frequently contain sensitive corporate secrets, proprietary invoice details, or personal PII. Sending this data to third-party cloud APIs violates GDPR and corporate data sovereignty. By running Ollama with Llama 3.1 locally over localhost port 11434, the data never leaves the organization's boundary."*

### Q5: How is your Risk Fusion formula calculated?
- **Answer**: *"Points are added up, then kept between 5 and 100:
  1. Message: up to 90 points, from what the message asks for (a code, a payment, an app install) and the pressure in it.
  2. Email sender: +25 for each serious problem (SPF or DMARC failed, replies going to another domain), at most 50.
  3. Links: fake brand +35, name made of bait words +40, risky ending such as .xyz +20, hidden real address +30, shortener +15, website under 14 days old +35, APK file +20.
  4. Suspicious message together with a link to an unknown website: +15 or +25.
  5. The XGBoost link model: +31 to +45 when it is at least 65% sure the link is phishing, otherwise at most -5.
  The levels are: Low ($< 35$), Medium ($35–64$), High ($65–84$), and Critical ($\ge 85$)."*

### Q6: What is Quishing, and how does your platform detect it?
- **Answer**: *"Quishing is QR-code phishing. Attackers embed malicious URLs inside QR codes in emails, physical posters, or PDF invoices to bypass email text filters. Our backend uses OpenCV and PyZbar to locate, extract, and decode the matrix image. Once the embedded target URL is extracted, it automatically routes through our URL heuristic and RDAP pipelines as if it were a direct link."*

### Q7: Explain SPF, DKIM, and DMARC. How does ThreatScan AI verify them?
- **Answer**:
  - *"**SPF (Sender Policy Framework)**: Checks whether the sending mail server's IP is authorized in the sender domain's DNS TXT record.*
  - *"**DKIM (DomainKeys Identified Mail)**: Verifies a cryptographic public-key signature in the email header to prove the message wasn't tampered with in transit.*
  - *"**DMARC (Domain-based Message Authentication, Reporting, and Conformance)**: Verifies alignment between SPF and DKIM and specifies what policy to apply (none, quarantine, reject) if authentication fails.*
  - *ThreatScan AI parses raw RFC 822 email headers, extracts the `Authentication-Results` block, and flags any spoofed sender headers."*

### Q8: Why did you choose SQLite with SQLAlchemy async rather than MongoDB?
- **Answer**: *"Cybersecurity threat scans have strict relational integrity requirements: a Scan belongs to exactly one User, and has strict one-to-many or one-to-one child records (`URLRecord`, `QRCodeRecord`, `EmailHeaderRecord`, and immutable `AuditLog`). A relational schema guarantees referential integrity, foreign key cascading, and ACID compliance. SQLAlchemy 2.0 with async sessions allows asynchronous non-blocking DB access, and the code can switch to PostgreSQL in production by changing one connection string."*

### Q9: How does the Chrome Extension interact with Gmail?
- **Answer**: *"Our extension is built on Chrome Manifest V3 for optimal security. It injects a sandboxed content script into the Gmail web client. When an email is opened, the script reads DOM anchor tags and displays a discreet safety indicator next to links. If clicked, it sends a message to the background service worker, which queries the ThreatScan AI FastAPI backend for instant link verification."*

### Q10: What features does your URL model use?
- **Answer**: *"There are 35, all taken from the text of the link. The full list is in `backend/app/services/url_features.py`. The main groups are:
  1. Lengths: whole link, website name, path, query, subdomain, longest word.
  2. Counts: dots, hyphens, underscores, slashes, parameters, encoded characters, subdomains.
  3. Share of digits, and how random the name looks (Shannon entropy).
  4. Warning signs: raw IP address, '@', unusual port, second '//', look-alike letters, link shortener, free website host.
  5. Words such as 'login' or 'verify', and brand names in the wrong place.
  6. The ending of the domain (.com, country, or a risky one such as .xyz), the file type, and HTTPS.
  Domain age is not one of them. It is a separate rule, because the live age is not always available. Training and the live app use the same function, so the tested accuracy is what the app's link model really achieves."*

### Q11: What happens if Ollama is offline or the host machine has no GPU?
- **Answer**: *"ThreatScan AI is designed with graceful degradation. The core detection engine—FastAPI, RDAP, OpenCV, and XGBoost—runs 100% independently of Ollama. If Ollama is offline or unavailable, the user still receives the full risk score, the explainable clues breakdown, and the link forensics. The UI simply indicates that the natural-language Copilot assistant is temporarily in offline mode."*

### Q12: How is the Gmail OTP authentication implemented securely?
- **Answer**: *"When a user registers or requests login, our backend generates a cryptographically secure 6-digit random code using Python's `secrets` module. We hash the OTP with Argon2 before storing it with a 5-minute expiry timestamp. It is dispatched via TLS SMTP using Google's secure app credentials. Upon verification, the OTP is invalidated immediately to prevent replay attacks, and a signed JWT token is issued."*

### Q13: What is the difference between Admin and Client roles in your system?
- **Answer**: *"A standard Client user can submit scans, view their personal scan history, query the AI Copilot for their scans, and export their individual reports. An Admin user possesses elevated privileges: they can view aggregate organization-wide telemetry at `/admin/stats`, inspect all user accounts at `/admin/users`, view scans submitted by specific analysts, and inspect system audit logs."*

### Q14: What was the biggest technical challenge during development, and how did you solve it?
- **Answer**: *"One major challenge was the latency of live RDAP queries for domains with slow TLD registries. A blocking RDAP call could stall the FastAPI worker. We solved this by implementing an asynchronous HTTP client (`httpx`) with a strict 3-second timeout and an in-memory TTL cache. If an RDAP server fails or times out, the system falls back gracefully to lexical domain analysis without crashing the scan."*

### Q15: What is the future scope for ThreatScan AI in Capstone Project – II?
- **Answer**: *"Future enhancements include:
  1. Integrating SOAR (Security Orchestration, Automation, and Response) webhooks to automatically trigger firewall domain blocklists.
  2. Developing a native Android application using accessibility services to intercept smishing directly from default SMS apps.
  3. Adding optical character recognition (OCR) inside image attachments to detect text-rendered phishing flyers."*

---

## 5. Day-of-Presentation Practical Checklist

### Tonight (Preparation):
- [ ] Ensure laptops are 100% charged and power cables are packed.
- [ ] Copy the presentation (`.pptx` and `.pdf`) and documentation (`.docx` and `.pdf`) to a USB drive and Google Drive backup.
- [ ] Test the PowerPoint on the laptop you will use. Verify Slide 1 to 27 transitions.
- [ ] Practice the 12-minute run-through together with a stopwatch.

### Tomorrow Morning (30 Minutes Before Presentation):
- [ ] Connect laptop to external display or projector. Test resolution (1920x1080 recommended).
- [ ] Set display to **Duplicate** (so both of you see the same screen).
- [ ] Launch Uvicorn backend (`port 8500`) and Vite frontend (`port 5200`).
- [ ] Open the 4 demo tabs in Chrome.
- [ ] Take a deep breath. Speak clearly, at a measured pace, and smile. You built an incredible, fully working platform!
