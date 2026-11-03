"""
Generate Pristine State Chart Diagram (5.5) for ThreatScan AI
Outputs:
1. Documentation/scripts/state_chart.puml
2. Documentation/diagrams/fig_5_5_state_chart.png (300 DPI)
Follows FIX 2:
- Zero clipping, all boxes, text and route arrows well inside the frame with no text overlap
- Plain English: replace SHAP with 'risk factors', no file names
- Verified risk tiers: Critical >= 85, High >= 65, Medium >= 35, Low < 35
- Dedicated error states: OTP Expired, Invalid Token, Ollama Offline
"""

import os
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai"
DOC_DIR = os.path.join(ROOT_DIR, "Documentation")
SCRIPTS_DIR = os.path.join(DOC_DIR, "scripts")
DIAGRAMS_DIR = os.path.join(DOC_DIR, "diagrams")

os.makedirs(SCRIPTS_DIR, exist_ok=True)
os.makedirs(DIAGRAMS_DIR, exist_ok=True)

# 1. Save PlantUML definition
puml_content = """@startuml
skinparam roundcorner 8
skinparam shadowing false
skinparam monochrome false

[*] --> Idle : System Initialized

state Idle {
  Idle : Waiting for user interaction
}

Idle --> Authenticating : User logs in
state Authenticating {
  Authenticating : Check credentials / Send 6-digit OTP
}

Authenticating --> OTPExpired : Code expired (>5 min) / Wrong code
OTPExpired --> Idle : Show error alert, retry permitted

Authenticating --> InvalidToken : Expired or tampered session token
InvalidToken --> Idle : Clear session, return to login

Authenticating --> SignedIn : Valid password / OTP verified
state SignedIn {
  SignedIn : Active session, token stored
}

SignedIn --> InputReady : User picks channel (Email, SMS, WhatsApp, QR)
state InputReady {
  InputReady : Input staged (Text message, Email headers, or QR image)
}

InputReady --> Analysing : User clicks 'Analyze Threat'
state Analysing {
  state "1. Message Text Intent (Scam phrasing in English, Hindi, Gujarati)" as Step1
  state "2. Link Forensics & Domain Age (Flags <14 days, entropy, typosquatting)" as Step2
  state "3. QR Image Matrix Decoding & Email Header Verification (SPF/DMARC)" as Step3
  state "4. Machine Learning Threat Probability (Pattern analysis across features)" as Step4
  state "5. Multi-Signal Score Fusion & Risk Factors (Calculate 0-100 risk score)" as Step5

  [*] --> Step1
  Step1 --> Step2
  Step2 --> Step3
  Step3 --> Step4
  Step4 --> Step5
  Step5 --> [*]
}

Analysing --> Scored : 0-100 Risk Score calculated

state Scored {
  state "Low Risk (< 35) : Safe Content" as Low
  state "Medium Risk (35 - 64) : Suspicious" as Med
  state "High Risk (65 - 84) : Likely Phishing" as High
  state "Critical Risk (>= 85) : Confirmed Scam" as Crit
}

Scored --> Saved : Save scan audit record to database
state Saved {
  Saved : Scan recorded with unique scan ID
}

Saved --> AIAdvice : User requests AI remediation advice
state AIAdvice {
  AIAdvice : Local AI model explains threat in plain English
}

AIAdvice --> OllamaOffline : Local AI service unreachable
OllamaOffline --> Saved : Show built-in safety guidance checklist
AIAdvice --> Saved : Plain-language remediation delivered

Saved --> ExportReport : User clicks 'Export PDF' or 'Export Excel'
state ExportReport {
  ExportReport : Forensic audit report generated and downloaded
}
ExportReport --> Saved : Download finished

Saved --> Idle : User starts new scan or views dashboard
Saved --> [*] : User logs out
@enduml
"""

puml_path = os.path.join(SCRIPTS_DIR, "state_chart.puml")
with open(puml_path, "w", encoding="utf-8") as f:
    f.write(puml_content)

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

def generate_state_chart_image():
    # 11.5 x 15.5 inches @ 300 dpi
    fig, ax = plt.subplots(figsize=(11.5, 15.5), dpi=300)
    ax.set_xlim(0, 1000)
    ax.set_ylim(1400, 0)
    ax.axis("off")

    # Outer border matching UML diagrams frame
    border = patches.Rectangle((25, 25), 950, 1350, edgecolor="#1e293b", facecolor="#ffffff", linewidth=2.0)
    ax.add_patch(border)

    # Title block
    ax.text(50, 60, "State Chart Diagram", fontsize=18, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.text(50, 82, "ThreatScan AI — Scan Execution & Threat Verdict Lifecycle", fontsize=10.5, fontweight="bold", fontfamily="sans-serif", color="#2563eb")
    ax.text(50, 100, "Operational State Transitions, Dedicated Error Handling & Code-Verified Risk Tiers", fontsize=8.0, fontfamily="sans-serif", color="#64748b")

    def draw_state(x, y, w, h, title, subtext="", fill="#f8fafc", border_c="#0284c7", title_c="#0f172a"):
        box = patches.FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.25", edgecolor=border_c, facecolor=fill, linewidth=1.3, zorder=3)
        ax.add_patch(box)
        header_h = 24
        ax.plot([x - w/2, x + w/2], [y - h/2 + header_h, y - h/2 + header_h], color=border_c, linewidth=0.9)
        ax.text(x, y - h/2 + header_h/2, title, fontsize=8.2, fontweight="bold", ha="center", va="center", fontfamily="sans-serif", color=title_c)
        if subtext:
            ax.text(x, y + header_h/2 + 2, subtext, fontsize=7.2, ha="center", va="center", fontfamily="sans-serif", color="#334155")

    # Start circle
    start_c = patches.Circle((75, 175), 11, facecolor="#1e293b", edgecolor="#1e293b", zorder=4)
    ax.add_patch(start_c)
    draw_geom_arrow(ax, 87, 175, 130, 175)

    # 1. State: IDLE
    draw_state(210, 175, 150, 62, "IDLE", "Platform ready\nWaiting for user interaction")

    # Transition to Authenticating
    draw_geom_arrow(ax, 285, 175, 385, 175)
    ax.text(335, 163, "Initiate Login", fontsize=7.2, color="#475569", ha="center")

    # 2. State: AUTHENTICATING
    draw_state(470, 175, 160, 62, "AUTHENTICATING", "Verify password /\nDispatch 6-digit email OTP")

    # Error State: OTP Expired (top right)
    draw_geom_arrow(ax, 550, 155, 680, 155, color="#dc2626")
    ax.text(615, 133, "Timeout (>5 min) / Invalid code", fontsize=6.8, fontweight="bold", color="#dc2626", ha="center")
    draw_state(775, 155, 175, 52, "OTP Expired", "Alert shown, retry allowed", fill="#fee2e2", border_c="#dc2626", title_c="#991b1b")
    # Return from OTP Expired back to Idle
    ax.plot([775, 775, 210, 210], [129, 115, 115, 144], color="#dc2626", linewidth=1.1, linestyle="--")
    draw_geom_arrow(ax, 210, 115, 210, 144, color="#dc2626")

    # Error State: Invalid Token (middle right)
    draw_geom_arrow(ax, 550, 195, 680, 195, color="#dc2626")
    ax.text(615, 209, "Expired / Tampered Token", fontsize=6.8, fontweight="bold", color="#dc2626", ha="center")
    draw_state(775, 225, 175, 52, "Invalid Token", "Session reset, redirect /login", fill="#fee2e2", border_c="#dc2626", title_c="#991b1b")
    # Return from Invalid Token back to Idle
    ax.plot([775, 775, 250, 250], [251, 260, 260, 206], color="#dc2626", linewidth=1.1, linestyle="--")
    draw_geom_arrow(ax, 250, 260, 250, 206, color="#dc2626")

    # Successful Auth -> SIGNED IN
    draw_geom_arrow(ax, 470, 206, 470, 285, color="#16a34a")
    ax.text(482, 245, "Credentials Verified (JWT Issued)", fontsize=7.2, fontweight="bold", color="#16a34a")

    # 3. State: SIGNED IN
    draw_state(470, 315, 170, 56, "SIGNED IN", "Session active, Bearer token stored", fill="#ecfdf5", border_c="#10b981", title_c="#065f46")

    # Transition to INPUT READY
    draw_geom_arrow(ax, 385, 315, 275, 315)
    ax.text(330, 332, "Select Channel (Email/SMS/WA/QR)", fontsize=7.0, color="#475569", ha="center")

    # 4. State: INPUT READY
    draw_state(200, 315, 145, 56, "INPUT READY", "Content staged (Text / EML / QR)")

    # Transition to ANALYSING
    draw_geom_arrow(ax, 200, 343, 200, 410)
    ax.text(208, 377, "Click 'Analyze Threat'", fontsize=7.5, fontweight="bold", color="#0f172a")

    # 5. Composite State: ANALYSING
    comp_box = patches.FancyBboxPatch((55, 410), 890, 320, boxstyle="round,pad=0.3", edgecolor="#d97706", facecolor="#fffbeb", linewidth=1.5, zorder=2)
    ax.add_patch(comp_box)
    ax.text(500, 434, "ANALYSING — Multi-Channel Detection Pipeline", fontsize=11.0, fontweight="bold", ha="center", fontfamily="sans-serif", color="#92400e")
    ax.text(500, 452, "Sequential intrinsic feature extraction across multiple signals prior to risk fusion", fontsize=7.5, ha="center", fontfamily="sans-serif", color="#b45309")

    pipeline_steps = [
        (500, 480, "1. Message Text Intent Classification", "Evaluates scam keywords & urgency patterns across English, Hindi, and Gujarati"),
        (500, 535, "2. URL Structure & Domain Age Forensics", "Extracts links, queries live RDAP/WHOIS for domain age (<14 days), checks entropy & typosquatting"),
        (500, 590, "3. QR Matrix Decoding & Email Authentication", "Decodes hidden QR link destinations via OpenCV/pyzbar; inspects SPF/DMARC email headers"),
        (500, 645, "4. Machine Learning Structural Probability", "Evaluates 12 intrinsic domain & link features using trained classifier (93.1% benchmark)"),
        (500, 700, "5. Multi-Signal Score Fusion & Risk Factors", "Weighs all signals into a normalized 0–100 score and calculates plain-language risk factors")
    ]

    for sx, sy, stitle, sdesc in pipeline_steps:
        sbox = patches.FancyBboxPatch((sx - 410, sy - 21), 820, 42, boxstyle="round,pad=0.2", edgecolor="#f59e0b", facecolor="#ffffff", linewidth=1.0, zorder=3)
        ax.add_patch(sbox)
        ax.text(sx - 395, sy - 7, stitle, fontsize=8.2, fontweight="bold", fontfamily="sans-serif", color="#1e293b")
        ax.text(sx - 395, sy + 10, sdesc, fontsize=7.0, fontfamily="sans-serif", color="#64748b")
        if sy < 700:
            draw_geom_arrow(ax, sx, sy + 21, sx, sy + 34, color="#d97706", lw=1.0, arrow_size=6)

    # Transition from ANALYSING to SCORED
    draw_geom_arrow(ax, 500, 730, 500, 780)
    ax.text(508, 755, "0–100 Score Calculated", fontsize=7.8, fontweight="bold", color="#0f172a")

    # 6. Composite State: SCORED (Code-Verified Risk Tiers)
    scored_frame = patches.FancyBboxPatch((55, 780), 890, 115, boxstyle="round,pad=0.3", edgecolor="#0284c7", facecolor="#f0f9ff", linewidth=1.5, zorder=2)
    ax.add_patch(scored_frame)
    ax.text(500, 802, "SCORED — Code-Verified Threat Risk Tiers", fontsize=10.5, fontweight="bold", ha="center", fontfamily="sans-serif", color="#0369a1")

    tiers = [
        (160, 850, 185, 60, "LOW RISK", "Score < 35.0\nSafe message / Legitimate", "#ecfdf5", "#10b981", "#065f46"),
        (385, 850, 185, 60, "MEDIUM RISK", "35.0 <= Score < 65.0\nSuspicious / Caution advised", "#fffbeb", "#f59e0b", "#92400e"),
        (610, 850, 185, 60, "HIGH RISK", "65.0 <= Score < 85.0\nLikely Phishing attack", "#fff1f2", "#f43f5e", "#9f1239"),
        (835, 850, 185, 60, "CRITICAL RISK", "Score >= 85.0\nConfirmed Scam / High Danger", "#fef2f2", "#ef4444", "#991b1b")
    ]

    for tx, ty, tw, th, ttitle, tdesc, tfill, tborder, ttext in tiers:
        tbox = patches.FancyBboxPatch((tx - tw/2, ty - th/2), tw, th, boxstyle="round,pad=0.2", edgecolor=tborder, facecolor=tfill, linewidth=1.3, zorder=3)
        ax.add_patch(tbox)
        ax.text(tx, ty - 14, ttitle, fontsize=8.0, fontweight="bold", ha="center", fontfamily="sans-serif", color=ttext)
        ax.text(tx, ty + 12, tdesc, fontsize=6.8, ha="center", fontfamily="sans-serif", color=ttext)

    # Transition from SCORED to SAVED
    draw_geom_arrow(ax, 500, 895, 500, 955)
    ax.text(508, 925, "Commit Scan Record to SQLite Database", fontsize=7.2, color="#475569")

    # 7. State: SAVED
    draw_state(500, 990, 230, 68, "SAVED", "Scan audit logged with unique scan ID\nAvailable in user history & admin directory", fill="#f8fafc", border_c="#3b82f6", title_c="#1d4ed8")

    # Two action branches from SAVED:
    # Branch A: Left -> AI ADVICE ASKED
    draw_geom_arrow(ax, 385, 990, 235, 990)
    ax.text(310, 978, "Query AI Assistant", fontsize=7.0, color="#475569", ha="center")

    draw_state(155, 990, 155, 65, "AI ADVICE ASKED", "Prompt assembled with\nscan context & risk factors", fill="#faf5ff", border_c="#a855f7", title_c="#6b21a8")

    # Error: Ollama Offline
    draw_geom_arrow(ax, 155, 1023, 155, 1100, color="#dc2626")
    ax.text(163, 1062, "Local Ollama Unreachable", fontsize=6.8, fontweight="bold", color="#dc2626")
    draw_state(155, 1135, 155, 55, "Ollama Offline", "Static safety guidance\nchecklist delivered", fill="#fee2e2", border_c="#dc2626", title_c="#991b1b")
    # Return loop from offline to Saved
    ax.plot([233, 330, 330, 385], [1135, 1135, 1005, 1005], color="#dc2626", linewidth=1.1, linestyle="--")
    draw_geom_arrow(ax, 330, 1005, 385, 1005, color="#dc2626")

    # Success: AI response delivered back to Saved
    ax.plot([155, 155, 410, 410], [957, 935, 935, 965], color="#a855f7", linewidth=1.1, linestyle="-")
    draw_geom_arrow(ax, 410, 935, 410, 965, color="#a855f7")
    ax.text(280, 925, "Remediation Advice Delivered", fontsize=6.8, color="#a855f7", ha="center")

    # Branch B: Right -> REPORT EXPORTED
    draw_geom_arrow(ax, 615, 990, 765, 990)
    ax.text(690, 978, "Click 'Export PDF' / 'Excel'", fontsize=7.0, color="#475569", ha="center")

    draw_state(845, 990, 155, 65, "REPORT EXPORTED", "Download PDF Summary\nor Excel Telemetry XLSX", fill="#f0fdf4", border_c="#22c55e", title_c="#15803d")

    # Return loop from Export back to Saved
    ax.plot([845, 845, 615, 615], [1023, 1065, 1065, 1005], color="#22c55e", linewidth=1.1, linestyle="--")
    draw_geom_arrow(ax, 615, 1065, 615, 1005, color="#22c55e")
    ax.text(730, 1055, "Export Completed", fontsize=6.8, color="#15803d", ha="center")

    # Return to IDLE from SAVED (route along bottom and up left margin cleanly)
    ax.plot([500, 500, 45, 45, 135], [1024, 1260, 1260, 195, 195], color="#64748b", linewidth=1.1, linestyle="--")
    draw_geom_arrow(ax, 45, 195, 135, 195, color="#64748b")
    ax.text(280, 1250, "Return to Dashboard / New Scan Session", fontsize=7.5, color="#475569", ha="center")

    # Final End node (Logout)
    draw_geom_arrow(ax, 500, 1024, 500, 1110)
    ax.text(508, 1070, "User Logout", fontsize=7.0, color="#475569")
    end_outer = patches.Circle((500, 1135), 14, facecolor="none", edgecolor="#1e293b", linewidth=1.5, zorder=4)
    end_inner = patches.Circle((500, 1135), 8, facecolor="#1e293b", edgecolor="#1e293b", zorder=5)
    ax.add_patch(end_outer)
    ax.add_patch(end_inner)

    out_png = os.path.join(DIAGRAMS_DIR, "fig_5_5_state_chart.png")
    fig.savefig(out_png, dpi=300, facecolor="#ffffff", edgecolor="none", bbox_inches="tight")
    plt.close(fig)
    print(f"Generated pristine unclipped state chart at: {out_png}")

if __name__ == "__main__":
    generate_state_chart_image()
