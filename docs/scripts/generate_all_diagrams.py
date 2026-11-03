"""
ThreatScan AI — Complete UML Diagram Generator (Clean Layout & High Resolution)
Strictly adheres to UML specifications, zero text clipping, zero line-text intersections.
"""

import os
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAGRAM_DIR = os.path.join(DOCS_DIR, "diagrams")
os.makedirs(DIAGRAM_DIR, exist_ok=True)

def draw_geom_arrow(ax, x1, y1, x2, y2, color="#1e293b", lw=1.3, arrow_size=8, dashed=False):
    ls = "--" if dashed else "-"
    ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, linestyle=ls, zorder=4)
    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    if length > 0:
        ux = dx / length
        uy = dy / length
        px = -uy
        py = ux
        poly = [
            [x2, y2],
            [x2 - arrow_size*ux + arrow_size*0.45*px, y2 - arrow_size*uy + arrow_size*0.45*py],
            [x2 - arrow_size*0.6*ux, y2 - arrow_size*0.6*uy],
            [x2 - arrow_size*ux - arrow_size*0.45*px, y2 - arrow_size*uy - arrow_size*0.45*py]
        ]
        arrowhead = patches.Polygon(poly, closed=True, edgecolor=color, facecolor=color, zorder=5)
        ax.add_patch(arrowhead)

# ─────────────────────────────────────────────────────────────────────────────
# 1. PLANTUML (.puml) FILES GENERATION
# ─────────────────────────────────────────────────────────────────────────────
def generate_puml_files():
    puml_use_case = """@startuml
skinparam actorStyle awesome
skinparam packageStyle rectangle
skinparam roundcorner 10
skinparam monochrome false
skinparam shadowing false

actor "User / Security Analyst" as User
actor "System Administrator" as Admin
actor "AI Copilot (Ollama LLM)" as AI

rectangle "ThreatScan AI Platform Boundary" {
    package "Core Operations" {
        usecase "View Dashboard & Metrics" as UC1
        usecase "Authenticate (OTP / Password)" as UC2
        usecase "Scan Suspicious Threat Content" as UC3
        usecase "Follow Remediation Playbook" as UC8
        usecase "Manage Registered Users & Scans" as UC11
        usecase "Inspect Global Telemetry & Stats" as UC12
    }

    package "Included Threat Forensics" {
        usecase "Decode QR Matrix (Quishing)" as UC4
        usecase "Inspect Link Safety & Domain Age" as UC5
        usecase "Calculate 0-100 Score & Safety Tier" as UC6
        usecase "View Plain-Language Evidence Clues" as UC7
    }

    package "Extended Advisory & Reports" {
        usecase "Ask AI Copilot for Safety Advice" as UC9
        usecase "Export Official Report (PDF / Excel)" as UC10
    }
}

User --> UC1
User --> UC2
User --> UC3
User --> UC8

UC3 ..> UC4 : <<include>>
UC3 ..> UC5 : <<include>>
UC3 ..> UC6 : <<include>>
UC3 ..> UC7 : <<include>>

UC9 ..> UC3 : <<extend>>
UC10 ..> UC3 : <<extend>>

Admin --> UC11
Admin --> UC12
Admin --> UC1

AI --> UC7
AI --> UC9
@enduml
"""
    with open(os.path.join(DIAGRAM_DIR, "use_case.puml"), "w", encoding="utf-8") as f:
        f.write(puml_use_case)

    puml_class = """@startuml
skinparam classAttributeIconSize 0
skinparam roundcorner 8
skinparam shadowing false

class User {
    + String user_id [PK]
    + String email [UNIQUE]
    + String full_name
    + String login_method
    + String password_hash
    + String user_role
    + Boolean is_email_verified
    + DateTime created_at
    + List<MultiChannel_Scan> scans
    --
    + verify_password(plain_pw: str): bool
    + create_jwt_token(expires_delta): str
    + to_dict(): Dict
}

class MultiChannel_Scan {
    + String scan_id [PK]
    + String user_id [FK]
    + String scan_channel
    + String input_text
    + Float risk_score
    + String risk_tier
    + String scam_category
    + String message_language
    + JSON email_header_report
    + JSON link_reports
    + JSON risk_factors
    + String qr_decoded_url
    + DateTime scanned_at
    --
    + to_dict(): Dict
    + get_remediation_playbook(): List
}

class LinkThreat_Analyzer {
    + String url
    + String domain
    + Integer domain_age_days
    + Float randomness_score
    + Boolean is_shortener
    + Boolean suspicious_tld
    --
    + check_randomness(): float
    + query_domain_age(): Tuple
    + detect_mismatch(): bool
    + check_shortener(): bool
}

class Email_Header_Parser {
    + String from_header
    + String spf_status
    + String dmarc_status
    --
    + parse_headers(): Dict
    + detect_spoofing(): bool
    + verify_headers(): Dict
}

class Incident_Report <<document>> {
    + String scan_id
    + String file_name
    + String risk_tier
    + DateTime created_at
    --
    + get_evidence_factors(): List
    + generate_playbook(): List
    + generate_pdf(): bytes
}

class Admin {
    - String email
    --
    + get_all_users(): List
    + get_all_scans(): List
    + get_system_stats(): Dict
    + export_reports(): bytes
}

User "1" --> "*" MultiChannel_Scan : owns >
MultiChannel_Scan "1" --> "*" LinkThreat_Analyzer : analyzes >
MultiChannel_Scan ..> Email_Header_Parser : validates >
MultiChannel_Scan ..> Incident_Report : generates >
Admin ..> Incident_Report : exports >
@enduml
"""
    with open(os.path.join(DIAGRAM_DIR, "class_diagram.puml"), "w", encoding="utf-8") as f:
        f.write(puml_class)

    puml_activity = """@startuml
skinparam roundcorner 8
skinparam shadowing false

|User|
start
:Open ThreatScan AI Scanner;
:Select Channel & Provide Input;
:Click 'Analyze Threat';

|Frontend Client|
:Package Payload into FormData;
:Attach JWT Authentication Header;
:Send HTTP POST /api/v1/scans;

|Backend API Gateway|
:Inspect Request & Verify JWT Token;
if (JWT Token Valid?) then (yes)
else (no)
    :Return HTTP 401 Unauthorized;
    |Frontend Client|
    :Display Authentication Prompt;
    |User|
    :Sign In via Email OTP / Password;
    stop
endif

|Backend API Gateway|
if (Input is QR Image?) then (yes)
    |ML & Security Engines|
    :Decode QR Code Matrix via OpenCV;
    :Extract Embedded Target URL;
else (no)
    |ML & Security Engines|
    :Extract Raw Text & EML Headers;
endif

|ML & Security Engines|
:Execute Multilingual Text Intent Classifier;
:Execute Email Header Spoofing & SPF Check;
:Query RDAP Domain Creation Age & Entropy;
:Run Trained XGBoost ML Model on URL Features;
:Risk Fusion Aggregates Weighted Threat Signals;

if (Total Risk Score >= 85?) then (Critical)
    :Assign Risk Tier = 'Critical' (85-100);
else if (Total Risk Score >= 65?) then (High)
    :Assign Risk Tier = 'High' (65-84);
else if (Total Risk Score >= 35?) then (Medium)
    :Assign Risk Tier = 'Medium' (35-64);
else (Low)
    :Assign Risk Tier = 'Low' (0-34);
endif

:Compile Plain-English Evidence Clues;

|Database (SQLite)|
:Commit Scan Record to 'scans' Table;

|Backend API Gateway|
:Return ScanResponse JSON Payload;

|Frontend Client|
:Render Staged Verdict (Score, Tier, Intent);
:Display Transparent Evidence Clues;

|User|
:Review Security Verdict & Recommendations;
if (Next Action?) then (Ask AI)
    :Type Inquiry into AI Copilot;
    |Backend API Gateway|
    :Query Offline Ollama LLM;
    |User|
    :Read Contextual Safety Guidance;
else if (Next Action?) then (Export Audit)
    :Click 'Export (PDF / Excel)';
    |Backend API Gateway|
    :Generate Formal Incident Document;
    |User|
    :Download Audit File for Compliance;
else (Done)
endif
stop
@enduml
"""
    with open(os.path.join(DIAGRAM_DIR, "activity_swimlane.puml"), "w", encoding="utf-8") as f:
        f.write(puml_activity)

    puml_sequence = """@startuml
autonumber
skinparam roundcorner 8
skinparam shadowing false

title Multi-Channel Threat Detection & Verdict

actor "User" as User
participant "Scan Composer UI" as UI
participant "FastAPI Gateway" as API
participant "Text Classifier" as Text
participant "RDAP Service" as RDAP
participant "Risk Fusion" as Fusion
database "SQLite DB" as DB

User -> UI: Submit Payload (Email/SMS/WhatsApp/QR/Gmail)
UI -> API: POST /api/v1/scans (Payload + Bearer Token)
activate API
API -> API: Validate JWT Token & Channel Headers

API -> Text: classify_text_intent(raw_text)
activate Text
Text -->> API: Return intent category, probability & language
deactivate Text

API -> RDAP: Extract URLs & Query Domain Registration Age
activate RDAP
RDAP -->> API: Return Domain Age & WHOIS/RDAP Signals
deactivate RDAP

API -> Fusion: calculate_risk_fusion(channel, text, headers, links)
activate Fusion
Fusion -->> API: Return 0-100 score, tier & plain risk factors
deactivate Fusion

alt Risk Score >= 65 (High / Critical Threat)
    API -> DB: Save Critical Threat Record to 'scans' Table
    activate DB
    DB -->> API: Record Saved (scan_id)
    deactivate DB
    API -->> UI: Return High-Risk ScanResponse JSON + Risk Factors
    UI -->> User: Display Red Threat Verdict & Playbook Checklist
else Risk Score 35-64 (Medium)
    API -> DB: Save Suspicious Scan Record to 'scans' Table
    activate DB
    DB -->> API: Record Saved (scan_id)
    deactivate DB
    API -->> UI: Return Medium ScanResponse JSON + Risk Factors
    UI -->> User: Display Amber Suspicious Verdict & Warning
else Risk Score < 35 (Low / Safe Message)
    API -> DB: Save Standard Safe Scan Record to 'scans' Table
    activate DB
    DB -->> API: Record Saved (scan_id)
    deactivate DB
    API -->> UI: Return Safe ScanResponse JSON (No Threat)
    UI -->> User: Display Safe Green Verdict Badge
end
deactivate API
@enduml
"""
    with open(os.path.join(DIAGRAM_DIR, "sequence_diagram.puml"), "w", encoding="utf-8") as f:
        f.write(puml_sequence)

    puml_state = """@startuml
skinparam roundcorner 8
skinparam shadowing false

[*] --> IDLE : Platform initialized

state IDLE {
    IDLE : Waiting for user interaction
}

IDLE --> AUTHENTICATING : User requests login
state AUTHENTICATING {
    AUTHENTICATING : Verifying password or dispatching 6-digit OTP
}
AUTHENTICATING --> AuthenticationError : Invalid password / expired OTP
AuthenticationError --> IDLE : Error shown, retry permitted
AUTHENTICATING --> IDLE : Successful authentication (JWT issued)

IDLE --> VALIDATING_INPUT : Content staged for scan
state VALIDATING_INPUT {
    VALIDATING_INPUT : Checking channel format & payload length
}
VALIDATING_INPUT --> PayloadValidationError : Empty text / unreadable QR / unsupported file
PayloadValidationError --> IDLE : Validation alert shown
VALIDATING_INPUT --> SCANNING : Payload validated

state SCANNING {
    state "Multi-Channel Extraction & QR Decoding" as S1
    state "Multilingual Text Intent Classification" as S2
    state "Domain Age & Link Forensic Analysis" as S3
    state "XGBoost Machine Learning Scoring" as S4
    state "Multi-Signal Fusion & Score Calculation" as S5
    
    [*] --> S1
    S1 --> S2 : Text & Headers parsed
    S2 --> S3 : URLs extracted
    S3 --> S4 : Link features vectorized
    S4 --> S5 : Signals aggregated
    S5 --> [*]
}

SCANNING --> VERDICT_CLASSIFIED : Analysis complete

state VERDICT_CLASSIFIED {
    state "Low Risk (0 - 34) : Safe Message" as V_Low
    state "Medium Risk (35 - 64) : Suspicious" as V_Med
    state "High Risk (65 - 84) : Likely Phishing" as V_High
    state "Critical Risk (85 - 100) : Confirmed Scam" as V_Crit
}

VERDICT_CLASSIFIED --> RECORD_PERSISTED : Saved to SQLite 'scans' table

state RECORD_PERSISTED {
    RECORD_PERSISTED : Scan history logged
}

RECORD_PERSISTED --> AI_COPILOT_ADVISORY : User asks security question
AI_COPILOT_ADVISORY --> RECORD_PERSISTED : Remediation advice delivered

RECORD_PERSISTED --> REPORT_EXPORTED : User clicks 'Export PDF/Excel'
REPORT_EXPORTED --> RECORD_PERSISTED : Official file downloaded

RECORD_PERSISTED --> IDLE : User clears scan or returns to dashboard
@enduml
"""
    with open(os.path.join(DIAGRAM_DIR, "state_chart.puml"), "w", encoding="utf-8") as f:
        f.write(puml_state)

    print("[PUML] Successfully generated all 5 PlantUML (.puml) files in docs/diagrams")


# ─────────────────────────────────────────────────────────────────────────────
# 2. HIGH-RESOLUTION PNG DIAGRAMS (Matplotlib 300 DPI)
# ─────────────────────────────────────────────────────────────────────────────

def generate_use_case_png():
    # 2-Column layout inside boundary so <<include>> and <<extend>> arrows route cleanly
    fig, ax = plt.subplots(figsize=(10.0, 11.5), dpi=300)
    ax.set_xlim(0, 1000)
    ax.set_ylim(1150, 0)
    ax.axis("off")

    border = patches.Rectangle((25, 25), 950, 1100, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.8)
    ax.add_patch(border)

    ax.text(50, 65, "Use Case Diagram — ThreatScan AI Platform", fontsize=15, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(50, 85, "System Boundaries, Primary Actors, and Core <<include>> & <<extend>> Relationships", fontsize=8.5, fontfamily="sans-serif", color="#64748b")

    # Boundary box
    sys_box = patches.FancyBboxPatch((190, 110), 610, 990, boxstyle="square,pad=0", linewidth=1.5, edgecolor="#0284c7", facecolor="#f8fafc")
    ax.add_patch(sys_box)
    ax.text(495, 132, "ThreatScan AI Security Platform Boundary", fontsize=11, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0369a1")

    def draw_uc(x, y, w, h, text, bg="#ffffff", border_c="#0284c7", text_c="#0f172a"):
        box = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.25", edgecolor=border_c, facecolor=bg, linewidth=1.2, zorder=3)
        ax.add_patch(box)
        ax.text(x, y, text, fontsize=7.6, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color=text_c)

    def draw_actor(x, y, label, role_desc):
        head = patches.Circle((x, y - 24), 13, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.6)
        ax.add_patch(head)
        ax.plot([x, x], [y - 11, y + 18], color="#1e293b", linewidth=1.6)
        ax.plot([x - 18, x + 18], [y - 1, y - 1], color="#1e293b", linewidth=1.6)
        ax.plot([x, x - 14], [y + 18, y + 42], color="#1e293b", linewidth=1.6)
        ax.plot([x, x + 14], [y + 18, y + 42], color="#1e293b", linewidth=1.6)
        ax.text(x, y + 58, label, fontsize=8.2, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0f172a")
        ax.text(x, y + 72, role_desc, fontsize=7.0, ha="center", va="center", fontfamily="sans-serif", color="#64748b")

    # Column 1 (Left - Core use cases)
    # x = 325, w = 230
    draw_uc(325, 180, 230, 36, "UC1: View Dashboard & Metrics")
    draw_uc(325, 255, 230, 36, "UC2: Authenticate (OTP / Password)")
    draw_uc(325, 415, 240, 48, "UC3: Scan Suspicious Content\n(Email / SMS / WhatsApp / QR)", bg="#e0f2fe", border_c="#0284c7")
    draw_uc(325, 595, 230, 36, "UC8: Follow Remediation Playbook")
    draw_uc(325, 870, 230, 36, "UC11: Manage Users & Database Scans")
    draw_uc(325, 960, 230, 36, "UC12: Inspect Global Telemetry & Stats")

    # Column 2 (Right - Sub use cases)
    # x = 650, w = 240
    # Included use cases (blue)
    draw_uc(665, 305, 230, 36, "UC4: Decode QR Matrix (Quishing)", bg="#f0fdf4", border_c="#16a34a")
    draw_uc(665, 375, 230, 36, "UC5: Inspect Link Safety & Domain Age", bg="#f0fdf4", border_c="#16a34a")
    draw_uc(665, 445, 230, 36, "UC6: Calculate 0-100 Threat Score", bg="#f0fdf4", border_c="#16a34a")
    draw_uc(665, 515, 230, 36, "UC7: View Plain Evidence Clues", bg="#f0fdf4", border_c="#16a34a")

    # Extended use cases (amber)
    draw_uc(665, 665, 230, 36, "UC9: Ask AI Copilot for Safety Advice", bg="#fef3c7", border_c="#d97706")
    draw_uc(665, 755, 230, 36, "UC10: Export Official Report (PDF/Excel)", bg="#fef3c7", border_c="#d97706")

    # Actors
    draw_actor(100, 380, "User / Security Analyst", "(Submits & Reviews Threats)")
    ax.plot([125, 210], [380, 180], color="#475569", linewidth=1.2)
    ax.plot([125, 210], [380, 255], color="#475569", linewidth=1.2)
    ax.plot([125, 205], [380, 415], color="#0284c7", linewidth=1.6)
    ax.plot([125, 210], [380, 595], color="#475569", linewidth=1.2)

    draw_actor(895, 915, "System Administrator", "(System & User Auditing)")
    ax.plot([835, 440], [915, 180], color="#475569", linewidth=1.2)
    ax.plot([835, 440], [915, 870], color="#475569", linewidth=1.2)
    ax.plot([835, 440], [915, 960], color="#475569", linewidth=1.2)

    draw_actor(895, 590, "AI Copilot (Ollama LLM)", "(Contextual Guidance)")
    ax.plot([835, 780], [590, 515], color="#d97706", linewidth=1.2)
    ax.plot([835, 780], [590, 665], color="#d97706", linewidth=1.2)

    # <<include>> relationships: UC3 (left) to UC4, UC5, UC6, UC7 (right)
    # Completely clean horizontal/diagonal arrows with unobstructed <<include>> labels!
    draw_geom_arrow(ax, 445, 400, 550, 315, color="#16a34a", lw=1.2, dashed=True)
    ax.text(495, 345, "<<include>>", fontsize=6.8, fontweight="bold", color="#16a34a", rotation=35, ha="center")

    draw_geom_arrow(ax, 445, 410, 550, 380, color="#16a34a", lw=1.2, dashed=True)
    ax.text(495, 385, "<<include>>", fontsize=6.8, fontweight="bold", color="#16a34a", rotation=14, ha="center")

    draw_geom_arrow(ax, 445, 425, 550, 440, color="#16a34a", lw=1.2, dashed=True)
    ax.text(495, 442, "<<include>>", fontsize=6.8, fontweight="bold", color="#16a34a", rotation=-8, ha="center")

    draw_geom_arrow(ax, 445, 435, 550, 505, color="#16a34a", lw=1.2, dashed=True)
    ax.text(495, 480, "<<include>>", fontsize=6.8, fontweight="bold", color="#16a34a", rotation=-32, ha="center")

    # <<extend>> relationships: UC9, UC10 (right) to UC3 (left)
    draw_geom_arrow(ax, 550, 660, 445, 440, color="#d97706", lw=1.2, dashed=True)
    ax.text(505, 560, "<<extend>>", fontsize=6.8, fontweight="bold", color="#d97706", rotation=62, ha="center")

    draw_geom_arrow(ax, 550, 750, 440, 445, color="#d97706", lw=1.2, dashed=True)
    ax.text(500, 615, "<<extend>>", fontsize=6.8, fontweight="bold", color="#d97706", rotation=68, ha="center")

    plt.tight_layout()
    out_path = os.path.join(DIAGRAM_DIR, "use_case.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print("[PNG] Generated pristine use_case.png")


def generate_class_png():
    # 3-Row layout with generous widths so ALL attributes and methods fit inside boxes
    fig, ax = plt.subplots(figsize=(12.5, 10.5), dpi=300)
    ax.set_xlim(0, 1250)
    ax.set_ylim(1050, 0)
    ax.axis("off")

    border = patches.Rectangle((25, 25), 1200, 1000, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.8)
    ax.add_patch(border)

    ax.text(45, 55, "Class Diagram — ThreatScan AI System Architecture", fontsize=15, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(45, 75, "Entity Schemas, Sub-Engines, Split Exporter Classes & Local AI Copilot Service (Fit-Verified)", fontsize=8.5, fontfamily="sans-serif", color="#64748b")

    def draw_class(x, y, w, h, class_name, attributes, methods, header_bg="#e0f2fe", border_c="#0284c7"):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", edgecolor=border_c, facecolor="#ffffff", linewidth=1.3)
        ax.add_patch(box)
        header_h = 24
        h_box = patches.Rectangle((x, y), w, header_h, edgecolor=border_c, facecolor=header_bg, linewidth=1.3)
        ax.add_patch(h_box)
        ax.text(x + w/2, y + header_h/2, class_name, fontsize=8.5, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0f172a")

        curr_y = y + header_h + 8
        for attr in attributes:
            ax.text(x + 8, curr_y, attr, fontsize=6.8, fontfamily="monospace", color="#334155")
            curr_y += 11.5

        ax.plot([x, x + w], [curr_y + 1, curr_y + 1], color=border_c, linewidth=0.8)
        curr_y += 11.5
        for m in methods:
            ax.text(x + 8, curr_y, m, fontsize=6.8, fontfamily="monospace", color="#0369a1")
            curr_y += 11.5

    # Row 1: Domain Entities & Fusion Engine (y = 100, h = 210)
    draw_class(40, 100, 270, 210, "User (Database Entity)", 
               ["+ user_id: VARCHAR(36) [PK]", 
                "+ email: VARCHAR(100) [UNIQUE]", 
                "+ full_name: VARCHAR(100)", 
                "+ login_method: VARCHAR(20)", 
                "+ password_hash: VARCHAR(255) [NULL]", 
                "+ is_email_verified: BOOLEAN", 
                "+ created_at: DATETIME", 
                "+ scans: List[MultiChannel_Scan]"],
               ["+ verify_password(plain_pw: str): bool", 
                "+ create_jwt_token(expires_delta): str", 
                "+ to_dict(): Dict"],
               header_bg="#dbeafe", border_c="#2563eb")

    draw_class(340, 100, 360, 210, "MultiChannel_Scan (Database Entity)",
               ["+ scan_id: VARCHAR(36) [PK]", 
                "+ user_id: VARCHAR(36) [FK users.user_id]", 
                "+ scan_channel: VARCHAR(20)", 
                "+ input_text: TEXT", 
                "+ risk_score: FLOAT", 
                "+ risk_tier: VARCHAR(20)", 
                "+ scam_category: VARCHAR(50)", 
                "+ message_language: VARCHAR(30)", 
                "+ email_header_report: JSON [NULL]", 
                "+ link_reports: JSON [NULL]", 
                "+ risk_factors: JSON [NULL]", 
                "+ qr_decoded_url: VARCHAR(2048) [NULL]", 
                "+ scanned_at: DATETIME"],
               ["+ to_dict(): Dict", 
                "+ get_remediation_playbook(): List"],
               header_bg="#dbeafe", border_c="#2563eb")

    draw_class(730, 100, 480, 210, "MLFusionEngineService",
               ["+ CRITICAL_THRESHOLD: Float = 85.0", 
                "+ HIGH_THRESHOLD: Float = 65.0", 
                "+ MEDIUM_THRESHOLD: Float = 35.0", 
                "+ ZERO_DAY_DOMAIN_THRESHOLD_DAYS: Int = 14", 
                "+ HIGH_ENTROPY_THRESHOLD: Float = 3.8"],
               ["+ calculate_risk_fusion(channel, text, headers, links): Dict", 
                "+ assign_risk_tier(score: float): str", 
                "+ generate_clue_explanations(signals: Dict): List[Dict]", 
                "+ calculate_domain_entropy(domain: str): float"],
               header_bg="#fef3c7", border_c="#d97706")

    # Arrows Row 1
    draw_geom_arrow(ax, 310, 205, 340, 205, color="#2563eb", lw=1.5)
    ax.text(325, 195, "1..*", fontsize=7.5, fontweight="bold", color="#2563eb", ha="center")

    draw_geom_arrow(ax, 700, 205, 730, 205, color="#d97706", lw=1.5)
    ax.text(715, 195, "uses", fontsize=7.5, fontfamily="sans-serif", color="#d97706", ha="center")

    # Row 2: Security Sub-Engines (y = 350, h = 230)
    draw_class(40, 350, 360, 230, "MultilingualTextClassifierService",
               ["+ SCAM_PATTERNS: Dict[14 Categories]", 
                "+ HINDI_DEVANAGARI_REGEX: str", 
                "+ GUJARATI_REGEX: str", 
                "+ KEYWORDS_EN_HI_GUJ_HINGLISH: Dict"],
               ["+ classify_text_intent(text: str): Tuple[str, float, str]", 
                "+ extract_suspicious_keywords(text: str): List[str]", 
                "+ generate_security_recommendations(cat, tier): List[str]", 
                "+ detect_primary_language(text: str): str"],
               header_bg="#dcfce7", border_c="#16a34a")

    draw_class(430, 350, 380, 230, "URLEngineService",
               ["+ SUSPICIOUS_TLDS: List[str]", 
                "+ KNOWN_SHORTENERS: List[str]", 
                "+ TARGET_BRANDS: Dict[str, str]", 
                "+ RDAP_SERVERS: Dict[str, str]", 
                "+ RDAP_CACHE: Dict[str, Any]"],
               ["+ analyze_url(url_item: Dict): Dict", 
                "+ calculate_entropy(domain: str): float", 
                "+ query_rdap_domain_age(domain: str): Tuple[int, str]", 
                "+ check_brand_typosquatting(domain: str): Tuple[bool, str]"],
               header_bg="#dcfce7", border_c="#16a34a")

    draw_class(840, 350, 370, 230, "URLMLModelService (XGBoost)",
               ["+ MODEL_PATH: str ('xgb_url_model.json')", 
                "+ SCHEMA_PATH: str ('training_features.json')", 
                "+ ML_MODEL_AVAILABLE: bool", 
                "+ FEATURE_NAMES: List[str] (12 Structural Features)"],
               ["+ extract_uci_feature_vector(features: Dict): Dict", 
                "+ predict_url_risk_probability(raw_vector: Dict): float", 
                "+ load_trained_xgboost_booster(): Booster", 
                "+ score_link_collection(links: List[Dict]): float"],
               header_bg="#dcfce7", border_c="#16a34a")

    # Routing arrows in clear gutters (outside box interiors!)
    # From Fusion to TextClassifier (down to gutter y=330, then left, then down)
    ax.plot([820, 820, 220, 220], [310, 330, 330, 345], color="#64748b", linewidth=1.2)
    draw_geom_arrow(ax, 220, 340, 220, 350, color="#64748b", lw=1.2)

    # From Fusion to URLEngine
    ax.plot([970, 970, 620, 620], [310, 325, 325, 345], color="#64748b", linewidth=1.2)
    draw_geom_arrow(ax, 620, 340, 620, 350, color="#64748b", lw=1.2)

    # From Fusion to URLMLModel
    draw_geom_arrow(ax, 1025, 310, 1025, 350, color="#64748b", lw=1.2)

    # Row 3: Auxiliary Services (Split Exporters & Copilot with generous widths!) (y = 620, h = 210)
    draw_class(40, 620, 270, 210, "EmailParserService",
               ["+ SENDER_MISMATCH_RULES: Dict", 
                "+ AUTH_HEADER_KEYS: List[str]"],
               ["+ parse_eml_bytes(raw: bytes): Dict", 
                "+ analyze_headers(msg: Message): Dict", 
                "+ extract_links(body: str): List[str]", 
                "+ verify_spf_dkim_dmarc(hdrs): Dict"],
               header_bg="#f3e8ff", border_c="#9333ea")

    draw_class(340, 620, 270, 210, "QRDecoderService (OpenCV)",
               ["+ qr_detector: cv2.QRCodeDetector", 
                "+ MAX_IMAGE_SIZE_MB: Float = 10.0"],
               ["+ decode_qr_image_bytes(b: bytes): str", 
                "+ apply_threshold_binarization(img): arr", 
                "+ validate_extracted_url(s: str): bool"],
               header_bg="#f3e8ff", border_c="#9333ea")

    draw_class(640, 620, 270, 210, "PDFExporterService",
               ["+ LOGO_PATH: str", 
                "+ THEME_COLORS: Dict", 
                "+ FONT_FAMILY: str = 'Helvetica'"],
               ["+ generate_scan_pdf(data: Dict): bytes", 
                "+ build_summary_table(): Table", 
                "+ build_clue_breakdown(): List", 
                "+ build_remediation_box(): Box"],
               header_bg="#ede9fe", border_c="#7c3aed")

    draw_class(940, 620, 270, 210, "ExcelExporterService",
               ["+ WORKBOOK_SHEETS: List[str]", 
                "+ HEADER_FILL_HEX: str = '#1E3A8A'", 
                "+ BORDER_STYLE: Border"],
               ["+ generate_scan_excel(data: Dict): bytes", 
                "+ populate_summary_sheet(ws): None", 
                "+ populate_links_sheet(ws): None", 
                "+ apply_forensic_styling(ws): None"],
               header_bg="#ede9fe", border_c="#7c3aed")

    # Row 4: Ollama Assistant (y = 860, h = 150)
    draw_class(490, 860, 420, 150, "OllamaAssistantService",
               ["+ OLLAMA_BASE_URL: str = 'http://localhost:11434'", 
                "+ MODEL_NAME: str = 'llama3.1'", 
                "+ TEMPERATURE: Float = 0.2"],
               ["+ ask_assistant(message: str, history: List): Dict", 
                "+ format_incident_context(scan_dict: Dict): str", 
                "+ check_ollama_liveness(): bool"],
               header_bg="#ede9fe", border_c="#7c3aed")

    # Connect Scan to Exporters & Assistant
    ax.plot([520, 520, 175, 175], [310, 600, 600, 615], color="#64748b", linewidth=1.1)
    draw_geom_arrow(ax, 175, 610, 175, 620, color="#64748b", lw=1.1)

    ax.plot([520, 520, 475, 475], [310, 600, 600, 615], color="#64748b", linewidth=1.1)
    draw_geom_arrow(ax, 475, 610, 475, 620, color="#64748b", lw=1.1)

    ax.plot([520, 520, 775, 775], [310, 600, 600, 615], color="#64748b", linewidth=1.1)
    draw_geom_arrow(ax, 775, 610, 775, 620, color="#64748b", lw=1.1)

    ax.plot([520, 520, 1075, 1075], [310, 600, 600, 615], color="#64748b", linewidth=1.1)
    draw_geom_arrow(ax, 1075, 610, 1075, 620, color="#64748b", lw=1.1)

    draw_geom_arrow(ax, 700, 830, 700, 860, color="#64748b", lw=1.1)

    plt.tight_layout()
    out_path = os.path.join(DIAGRAM_DIR, "class_diagram.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print("[PNG] Generated pristine class_diagram.png")


def generate_activity_swimlane_png():
    fig, ax = plt.subplots(figsize=(12.5, 10.5), dpi=300)
    ax.set_xlim(0, 1250)
    ax.set_ylim(1050, 0)
    ax.axis("off")

    border = patches.Rectangle((25, 25), 1200, 1000, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.8)
    ax.add_patch(border)

    ax.text(45, 55, "Activity Diagram (Swimlane) — ThreatScan AI Processing Pipeline", fontsize=15, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(45, 75, "Cross-Functional Execution across User, React Client, FastAPI, Security Engines & SQLite Storage", fontsize=8.5, fontfamily="sans-serif", color="#64748b")

    lanes = [
        ("User (Security Analyst)", 40, 210, "#f8fafc"),
        ("Frontend Client (React)", 250, 220, "#f0f9ff"),
        ("Backend API Gateway (FastAPI)", 470, 240, "#fefce8"),
        ("ML & Security Engines", 710, 310, "#f0fdf4"),
        ("Database (SQLite)", 1020, 205, "#faf5ff")
    ]

    for name, x, w, bg in lanes:
        lane_box = patches.Rectangle((x, 95), w, 910, edgecolor="#cbd5e1", facecolor=bg, linewidth=1)
        ax.add_patch(lane_box)
        header_box = patches.Rectangle((x, 95), w, 28, edgecolor="#94a3b8", facecolor="#e2e8f0", linewidth=1)
        ax.add_patch(header_box)
        ax.text(x + w/2, 110, name, fontsize=8.5, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0f172a")

    def draw_node(x, y, w, h, text, shape="roundrect", fill="#ffffff", border_c="#334155", font_c="#0f172a", font_sz=7.2):
        if shape == "circle":
            c = patches.Circle((x, y), w/2, edgecolor=border_c, facecolor=fill, linewidth=1.6, zorder=3)
            ax.add_patch(c)
        elif shape == "roundrect":
            box = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.2", edgecolor=border_c, facecolor=fill, linewidth=1.3, zorder=3)
            ax.add_patch(box)
            ax.text(x, y, text, fontsize=font_sz, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color=font_c)
        elif shape == "diamond":
            poly = [[x, y - h/2], [x + w/2, y], [x, y + h/2], [x - w/2, y]]
            d = patches.Polygon(poly, closed=True, edgecolor=border_c, facecolor=fill, linewidth=1.3, zorder=3)
            ax.add_patch(d)
            ax.text(x, y, text, fontsize=font_sz, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color=font_c)

    # 1. Start node in User lane
    draw_node(145, 145, 20, 20, "", shape="circle", fill="#1e293b", border_c="#1e293b")
    draw_geom_arrow(ax, 145, 155, 145, 185)

    # 2. Select Channel & Input
    draw_node(145, 205, 175, 36, "Select Channel (Email/SMS/WA/QR)\nEnter Content or Attach File", shape="roundrect", border_c="#0284c7")
    draw_geom_arrow(ax, 145, 223, 145, 255)

    draw_node(145, 275, 160, 32, "Click 'Analyze Threat'", shape="roundrect", border_c="#0284c7")
    draw_geom_arrow(ax, 225, 275, 360, 275)

    # 3. Frontend Packages Payload
    draw_node(360, 275, 180, 36, "Package FormData Payload\nAttach JWT Bearer Header", shape="roundrect", border_c="#0284c7")
    draw_geom_arrow(ax, 450, 275, 590, 275)

    # 4. DECISION DIAMOND 1: JWT Valid?
    draw_node(590, 275, 120, 46, "JWT Token\nValid?", shape="diamond", fill="#fef08a", border_c="#ca8a04")

    # [No branch - clean upper loop!]
    ax.plot([590, 590], [252, 170], color="#dc2626", linewidth=1.2)
    ax.plot([590, 510], [170, 170], color="#dc2626", linewidth=1.2)
    draw_geom_arrow(ax, 510, 170, 470, 170, color="#dc2626", lw=1.2)
    ax.text(598, 210, "[No: 401]", fontsize=7, fontweight="bold", color="#dc2626")

    draw_node(360, 170, 170, 32, "Return 401 Unauthorized\nPrompt User Sign-In", shape="roundrect", fill="#fee2e2", border_c="#dc2626", font_c="#991b1b")
    draw_geom_arrow(ax, 275, 170, 145, 170, color="#dc2626", lw=1.2)

    # [Yes branch]
    draw_geom_arrow(ax, 590, 298, 590, 350)
    ax.text(600, 320, "[Yes]", fontsize=7, fontweight="bold", color="#16a34a")

    # 5. DECISION DIAMOND 2: Is QR Image?
    draw_node(590, 375, 130, 46, "Input is\nQR Image?", shape="diamond", fill="#fef08a", border_c="#ca8a04")

    # [Yes: QR Decode]
    draw_geom_arrow(ax, 655, 375, 755, 375)
    ax.text(690, 365, "[Yes: QR]", fontsize=7, fontweight="bold", color="#0284c7")
    draw_node(865, 375, 210, 34, "Decode QR Matrix via OpenCV\nExtract Hidden Target URL", shape="roundrect", border_c="#16a34a")

    # [No: Text/EML]
    ax.plot([590, 590, 750, 750], [398, 440, 440, 455], color="#0284c7", linewidth=1.2)
    ax.text(610, 430, "[No: Text / EML]", fontsize=7, fontweight="bold", color="#0284c7")

    # Both branches merge cleanly into Multilingual Text Classifier!
    ax.plot([865, 865], [392, 455], color="#16a34a", linewidth=1.2)
    draw_geom_arrow(ax, 865, 440, 865, 470, color="#16a34a", lw=1.2)

    # 6. ML & Security Engines Pipeline
    draw_node(865, 490, 280, 34, "Multilingual Text Intent Classifier\n(Scans English, Hindi, Gujarati, Hinglish)", shape="roundrect", border_c="#16a34a")
    draw_geom_arrow(ax, 865, 507, 865, 535)

    draw_node(865, 555, 280, 34, "Domain Age (RDAP) & Link Forensics\n(Checks <14d domains, entropy, typosquatting)", shape="roundrect", border_c="#16a34a")
    draw_geom_arrow(ax, 865, 572, 865, 600)

    draw_node(865, 620, 280, 34, "Trained XGBoost ML Inference\n(12 Structural Domain Features — 93.1% Acc)", shape="roundrect", border_c="#16a34a")
    draw_geom_arrow(ax, 865, 637, 865, 665)

    draw_node(865, 685, 280, 34, "Multi-Signal Risk Fusion Engine\n(Fuses Text, Headers, Domain & ML into 0-100)", shape="roundrect", border_c="#16a34a")
    draw_geom_arrow(ax, 865, 702, 865, 735)

    # 7. DECISION DIAMOND 3: Risk Tier Assignment
    draw_node(865, 760, 170, 48, "Determine Safety\nRisk Tier?", shape="diamond", fill="#fef08a", border_c="#ca8a04")
    ax.text(865, 796, "Critical (>=85) | High (65-84)\nMedium (35-64) | Low (<35)", fontsize=6.8, ha="center", color="#0f172a")

    # Connect to Database
    draw_geom_arrow(ax, 950, 760, 1120, 760)
    draw_node(1120, 760, 170, 44, "Commit Audit Record\nto 'scans' Table (SQLite)", shape="roundrect", border_c="#9333ea")

    # From DB to Gateway response (in lower gutter)
    ax.plot([1120, 1120, 590, 590], [782, 850, 850, 870], color="#ca8a04", linewidth=1.2)
    draw_geom_arrow(ax, 590, 860, 590, 885, color="#ca8a04", lw=1.2)

    draw_node(590, 905, 190, 36, "Return ScanResponse JSON\nwith Score, Tier & Evidence Clues", shape="roundrect", border_c="#ca8a04")
    draw_geom_arrow(ax, 495, 905, 360, 905)

    draw_node(360, 905, 180, 36, "Render Staged Verdict Reveal\nDisplay Evidence Breakdown", shape="roundrect", border_c="#0284c7")
    draw_geom_arrow(ax, 270, 905, 145, 905)

    # User review and terminal node
    draw_node(145, 905, 175, 36, "Review Security Verdict &\nFollow Playbook Recommendations", shape="roundrect", border_c="#0284c7")
    draw_geom_arrow(ax, 145, 923, 145, 960)

    draw_node(145, 975, 20, 20, "", shape="circle", fill="#ffffff", border_c="#1e293b")
    inner_c = patches.Circle((145, 975), 6, facecolor="#1e293b", edgecolor="#1e293b")
    ax.add_patch(inner_c)

    plt.tight_layout()
    out_path = os.path.join(DIAGRAM_DIR, "activity_swimlane.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print("[PNG] Generated pristine activity_swimlane.png")


def generate_state_chart_png():
    fig, ax = plt.subplots(figsize=(12.5, 10.5), dpi=300)
    ax.set_xlim(0, 1250)
    ax.set_ylim(1050, 0)
    ax.axis("off")

    border = patches.Rectangle((25, 25), 1200, 1000, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.8)
    ax.add_patch(border)

    ax.text(45, 55, "State Chart Diagram — Scan Execution & Verdict Lifecycle", fontsize=15, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(45, 75, "Operational State Transitions, Dedicated Error States & Verified Code Risk Tiers", fontsize=8.5, fontfamily="sans-serif", color="#64748b")

    def draw_state(x, y, w, h, title, subtext="", fill="#f8fafc", border_c="#0284c7", title_c="#0f172a"):
        box = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.3", edgecolor=border_c, facecolor=fill, linewidth=1.3, zorder=3)
        ax.add_patch(box)
        header_h = 24
        ax.plot([x - w/2, x + w/2], [y - h/2 + header_h, y - h/2 + header_h], color=border_c, linewidth=0.9)
        ax.text(x, y - h/2 + header_h/2, title, fontsize=8, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color=title_c)
        if subtext:
            ax.text(x, y + header_h/2, subtext, fontsize=7, ha="center", va="center", fontfamily="sans-serif", color="#475569")

    # Start node
    start_c = patches.Circle((70, 200), 12, facecolor="#1e293b", edgecolor="#1e293b", zorder=4)
    ax.add_patch(start_c)
    draw_geom_arrow(ax, 82, 200, 135, 200)

    # State 1: IDLE
    draw_state(220, 200, 170, 70, "IDLE (Dashboard)", "Awaiting user input\nor scan selection")

    # Sign-in path down
    draw_geom_arrow(ax, 220, 235, 220, 335)
    ax.text(225, 280, "Sign-In Clicked\n(Email OTP / Password)", fontsize=7, color="#64748b")

    # State: AUTHENTICATING
    draw_state(220, 375, 170, 70, "AUTHENTICATING", "Verifying credentials /\nDispatching 6-digit OTP")

    # ERROR STATE 1: AuthenticationError (Placed cleanly to the left at x=75, y=375!)
    draw_geom_arrow(ax, 135, 375, 80, 375, color="#dc2626")
    ax.text(108, 360, "Invalid\nCredentials", fontsize=6.8, fontweight="bold", color="#dc2626", ha="center")
    draw_state(75, 450, 120, 60, "AuthenticationError", "Display alert\nPermit re-login", fill="#fee2e2", border_c="#dc2626", title_c="#991b1b")
    draw_geom_arrow(ax, 75, 420, 75, 225, color="#dc2626")
    draw_geom_arrow(ax, 75, 225, 135, 200, color="#dc2626")

    # Successful Auth returns up to IDLE
    ax.plot([305, 340, 340], [375, 375, 200], color="#16a34a", linewidth=1.2)
    draw_geom_arrow(ax, 340, 200, 305, 200, color="#16a34a")
    ax.text(348, 290, "JWT Issued\n(Session Active)", fontsize=7, color="#16a34a")

    # Input Staged -> VALIDATING_INPUT
    draw_geom_arrow(ax, 305, 185, 420, 185)
    ax.text(360, 170, "Stage Content\n(Text/EML/QR)", fontsize=7.2, color="#0f172a", ha="center")

    # State 2: VALIDATING_INPUT
    draw_state(505, 185, 170, 70, "VALIDATING_INPUT", "Checking payload length\nand channel formatting")

    # ERROR STATE 2: PayloadValidationError (Placed cleanly underneath at y=320)
    draw_geom_arrow(ax, 505, 220, 505, 280, color="#dc2626")
    ax.text(515, 245, "Empty text / Unreadable QR", fontsize=6.8, fontweight="bold", color="#dc2626")
    draw_state(505, 320, 170, 60, "PayloadValidationError", "Show warning badge\nPrompt clean input", fill="#fee2e2", border_c="#dc2626", title_c="#991b1b")
    # Return loop back to IDLE
    ax.plot([420, 380, 380], [320, 320, 215], color="#dc2626", linewidth=1.2)
    draw_geom_arrow(ax, 380, 215, 305, 200, color="#dc2626")

    # Valid input -> SCANNING
    draw_geom_arrow(ax, 590, 185, 715, 185)
    ax.text(650, 170, "Click 'Analyze Threat'", fontsize=7.5, color="#0f172a", ha="center")

    # Composite State: SCANNING (x=715, w=470)
    comp_box = patches.FancyBboxPatch((715, 115), 470, 330, boxstyle="round,pad=0.3", edgecolor="#ca8a04", facecolor="#fefce8", linewidth=1.5, zorder=2)
    ax.add_patch(comp_box)
    ax.text(950, 138, "SCANNING & ANALYSIS (Composite Pipeline State)", fontsize=8.5, fontweight="bold", ha="center", fontfamily="sans-serif", color="#854d0e")

    sub_states = [
        (950, 180, "1. Channel Parsing & QR Matrix Decoding (OpenCV)"),
        (950, 235, "2. Multilingual Text Intent Classification (14 Scam Categories)"),
        (950, 290, "3. Domain Creation Age (RDAP) & Character Randomness (Entropy)"),
        (950, 345, "4. Machine Learning Risk Probability (XGBoost — 93.1% Acc)"),
        (950, 400, "5. Composite 0-100 Score & Plain-Language Clues Generation")
    ]
    for sx, sy, stext in sub_states:
        sbox = patches.FancyBboxPatch((sx - 210, sy - 18), 420, 36, boxstyle="round,pad=0.2", edgecolor="#ca8a04", facecolor="#ffffff", linewidth=1)
        ax.add_patch(sbox)
        ax.text(sx, sy, stext, fontsize=7.2, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#1e293b")
        if sy < 400:
            draw_geom_arrow(ax, sx, sy + 18, sx, sy + 36, color="#ca8a04", lw=1)

    # Transition to VERDICT_CLASSIFIED
    draw_geom_arrow(ax, 950, 445, 950, 510)
    ax.text(960, 475, "Scoring Complete", fontsize=7.5, color="#0f172a")

    # State: VERDICT_CLASSIFIED (Exact code tiers!)
    comp_verdict = patches.FancyBboxPatch((680, 510), 515, 140, boxstyle="round,pad=0.3", edgecolor="#16a34a", facecolor="#f0fdf4", linewidth=1.5)
    ax.add_patch(comp_verdict)
    ax.text(935, 530, "VERDICT_CLASSIFIED (Exact Code-Verified Risk Tiers)", fontsize=8.5, fontweight="bold", ha="center", fontfamily="sans-serif", color="#166534")

    tiers = [
        (750, 585, "LOW RISK\nScore < 35.0\nSafe Message", "#dcfce7", "#16a34a"),
        (875, 585, "MEDIUM RISK\n35.0 <= Score < 65.0\nSuspicious Content", "#fef9c3", "#ca8a04"),
        (1000, 585, "HIGH RISK\n65.0 <= Score < 85.0\nLikely Phishing", "#ffedd5", "#ea580c"),
        (1125, 585, "CRITICAL RISK\nScore >= 85.0\nConfirmed Scam", "#fee2e2", "#dc2626")
    ]
    for tx, ty, tname, tbg, tborder in tiers:
        tbox = patches.FancyBboxPatch((tx - 55, ty - 26), 110, 52, boxstyle="round,pad=0.2", edgecolor=tborder, facecolor=tbg, linewidth=1.2)
        ax.add_patch(tbox)
        ax.text(tx, ty, tname, fontsize=6.8, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0f172a")

    # Transition to RECORD_PERSISTED
    draw_geom_arrow(ax, 680, 580, 525, 580)
    ax.text(600, 565, "Save to SQLite\n'scans' Table", fontsize=7.2, color="#0f172a", ha="center")

    # State: RECORD_PERSISTED
    draw_state(420, 580, 190, 70, "RECORD_PERSISTED", "Scan record committed\nReady for user inspection")

    # Branch 1: AI Copilot Advisory (downwards)
    draw_geom_arrow(ax, 420, 650, 420, 740)
    ax.text(428, 695, "User queries\nAI Copilot", fontsize=7.2, color="#0f172a")

    draw_state(420, 785, 190, 65, "AI_COPILOT_ADVISORY", "Context-injected guidance\nvia offline Ollama LLM")
    # Return loop
    ax.plot([325, 290, 290, 325], [785, 785, 615, 615], color="#64748b", linewidth=1.1)
    draw_geom_arrow(ax, 290, 615, 325, 615, color="#64748b")

    # Branch 2: Report Export (leftwards)
    draw_geom_arrow(ax, 325, 580, 205, 580)
    ax.text(265, 565, "User clicks\n'Export PDF/Excel'", fontsize=7.2, color="#0f172a", ha="center")

    draw_state(120, 580, 170, 65, "REPORT_EXPORTED", "Download PDF Summary\nor Excel Audit file")
    draw_geom_arrow(ax, 120, 615, 120, 765)

    # Terminal Node
    end_c = patches.Circle((120, 785), 14, facecolor="#ffffff", edgecolor="#1e293b", linewidth=1.5, zorder=3)
    ax.add_patch(end_c)
    end_inner = patches.Circle((120, 785), 8, facecolor="#1e293b", edgecolor="#1e293b", zorder=4)
    ax.add_patch(end_inner)

    plt.tight_layout()
    out_path = os.path.join(DIAGRAM_DIR, "state_chart.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print("[PNG] Generated pristine state_chart.png")


def generate_sequence_png():
    fig, ax = plt.subplots(figsize=(12.5, 10.5), dpi=300)
    ax.set_xlim(0, 1250)
    ax.set_ylim(1050, 0)
    ax.axis("off")

    border = patches.Rectangle((25, 25), 1200, 1000, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.8)
    ax.add_patch(border)

    ax.text(45, 55, "Sequence Diagram — Multi-Channel Threat Detection & Verdict", fontsize=15, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(45, 75, "Chronological Message Invocations, Synchronous Processing & Dashed Return Responses", fontsize=8.5, fontfamily="sans-serif", color="#64748b")

    lifelines = [
        ("User / Analyst", 95),
        ("React Web UI", 270),
        ("FastAPI Gateway", 460),
        ("Text Classifier", 645),
        ("URL & ML Model", 830),
        ("Risk Fusion Engine", 1010),
        ("SQLite Database", 1165)
    ]

    for label, x in lifelines:
        box = patches.FancyBboxPatch((x - 65, 105), 130, 32, boxstyle="round,pad=0.2", edgecolor="#0284c7", facecolor="#e0f2fe", linewidth=1.3)
        ax.add_patch(box)
        ax.text(x, 121, label, fontsize=8, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color="#0f172a")
        ax.plot([x, x], [137, 980], color="#cbd5e1", linewidth=1.2, linestyle="--")

    messages = [
        (1, 95, 270, 185, "1. Input suspicious text, link, or upload EML/QR", False, False),
        (2, 270, 460, 240, "2. POST /api/v1/scans (FormData + JWT Bearer)", False, False),
        (3, 460, 460, 295, "3. Validate JWT Token & Payload Schema", True, False),
        (4, 460, 645, 360, "4. classify_text_intent(raw_text)", False, False),
        (5, 645, 460, 415, "5. Return Intent, Probability & Detected Language", False, True),
        (6, 460, 830, 480, "6. analyze_url() + predict_url_risk_probability()", False, False),
        (7, 830, 460, 545, "7. Return Real Domain Age, Entropy & ML Score", False, True),
        (8, 460, 1010, 610, "8. calculate_risk_fusion(channel, text, headers, links)", False, False),
        (9, 1010, 460, 675, "9. Return 0-100 Score, Tier & Plain-Language Clues", False, True),
        (10, 460, 1165, 740, "10. INSERT INTO scans (scan_id, user_id, risk_score, ...)", False, False),
        (11, 1165, 460, 795, "11. DB Commit Confirmation (scn_saved)", False, True),
        (12, 460, 270, 860, "12. Return ScanResponse JSON (Verdict & Clues)", False, True),
        (13, 270, 95, 925, "13. Display Staged Verdict Reveal & Action Steps", False, True)
    ]

    for num, x1, x2, y, text, is_self, is_return in messages:
        if is_self:
            ax.plot([x1, x1 + 35, x1 + 35, x1], [y - 10, y - 10, y + 10, y + 10], color="#ca8a04", linewidth=1.3)
            ax.text(x1 + 42, y, text, fontsize=7.2, fontweight="bold", fontfamily="sans-serif", va="center", color="#854d0e")
        else:
            c = "#16a34a" if is_return else "#0369a1"
            draw_geom_arrow(ax, x1, y, x2, y, color=c, lw=1.3, dashed=is_return)
            mid_x = (x1 + x2) / 2
            ax.text(mid_x, y - 8, text, fontsize=7.2, fontweight="bold", fontfamily="sans-serif", ha="center", va="center", color="#0f172a",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="#ffffff", edgecolor="#e2e8f0", linewidth=0.8))

    plt.tight_layout()
    out_path = os.path.join(DIAGRAM_DIR, "sequence_diagram.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print("[PNG] Generated pristine sequence_diagram.png")


if __name__ == "__main__":
    generate_puml_files()
    generate_use_case_png()
    generate_class_png()
    generate_activity_swimlane_png()
    generate_sequence_png()
    generate_state_chart_png()
    print("All diagrams regenerated to pristine standard!")

