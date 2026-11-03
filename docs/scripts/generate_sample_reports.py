"""
ThreatScan AI — Sample Scan Report Generator (PDF and Excel)
Generates:
1. docs/output/sample_report.pdf — Official incident report using backend's ReportLab exporter
2. docs/output/sample_report.xlsx — Multi-tab Excel audit report using openpyxl
3. docs/screenshots/report_pdf_sample.png — Visual preview for documentation
4. docs/screenshots/report_excel_sample.png — Visual preview for documentation
"""

import os
import sys
import json
import sqlite3
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import matplotlib.pyplot as plt
import matplotlib.patches as patches

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(DOCS_DIR, "output")
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

BACKEND_DIR = os.path.abspath(os.path.join(DOCS_DIR, "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.services.pdf_exporter import pdf_exporter

def get_sample_scan_data():
    db_path = os.path.join(BACKEND_DIR, "threatscan.db")
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM scans WHERE risk_tier IN ('Critical', 'High') ORDER BY created_at DESC LIMIT 1")
        row = cur.fetchone()
        conn.close()
        if row:
            return {
                "id": row["id"],
                "channel": row["channel"],
                "raw_input": row["raw_input"],
                "risk_score": row["risk_score"],
                "risk_tier": row["risk_tier"],
                "detected_category": row["detected_category"],
                "detected_language": row["detected_language"],
                "header_analysis": json.loads(row["header_analysis"]) if row["header_analysis"] else {},
                "link_analysis": json.loads(row["link_analysis"]) if row["link_analysis"] else [],
                "shap_explanations": json.loads(row["shap_explanations"]) if row["shap_explanations"] else [],
                "decoded_qr_url": row["decoded_qr_url"],
                "created_at": row["created_at"],
                "security_recommendations": [
                    "Do NOT click any links or download attachments in this message.",
                    "Never disclose OTP codes, debit card numbers, or NetBanking credentials.",
                    "Report this incident to the National Cyber Crime Reporting Portal (cybercrime.gov.in) or dial 1930.",
                    "Verify the status of your account directly with your bank branch or official customer service number.",
                    "Block the sender number/email address immediately to prevent future scam attempts."
                ],
                "submitted_by": "Security Analyst (analyst@threatscan.ai)"
            }

    # Fallback representative sample data
    return {
        "id": "scn_a1e7f7d6d2",
        "channel": "email",
        "raw_input": "Dear Customer, Your SBI YONO NetBanking will be suspended in 24 hours due to pending KYC verification. Please click here immediately to update: http://sbi-kyc-verify-portal.top/update",
        "risk_score": 87.5,
        "risk_tier": "Critical",
        "detected_category": "OTP / Banking KYC Theft",
        "detected_language": "English",
        "header_analysis": {
            "spf_status": "FAIL",
            "dkim_status": "NONE",
            "dmarc_status": "FAIL",
            "sender_address": "support@bank-alerts-notice.xyz",
            "display_name": "SBI Bank Security",
            "mismatch_detected": True
        },
        "link_analysis": [
            {
                "url": "http://sbi-kyc-verify-portal.top/update",
                "display": "Click Here to Update KYC",
                "domain": "sbi-kyc-verify-portal.top",
                "domain_age_days": 4,
                "domain_age_verified": True,
                "is_shortener": False,
                "suspicious_tld": True,
                "entropy": 3.92,
                "impersonated_brand": "SBI",
                "risk_contribution": "Zero-Day Domain (< 14 days), High-Risk .top TLD, Brand Spoofing (SBI), Display Mismatch"
            }
        ],
        "shap_explanations": [
            {
                "feature_name": "🚨 Urgent Warning Combined with Link (Phishing Trap)",
                "impact_direction": "increases_risk",
                "plain_text": "This message pairs a threatening warning (account suspension in 24 hours) with an external link. This is the #1 tactic used in cyber fraud to scare victims into clicking and typing passwords on a clone website.",
                "weight": 25.0
            },
            {
                "feature_name": "🚨 Brand New Website (Registered Under 14 Days Ago)",
                "impact_direction": "increases_risk",
                "plain_text": "The website in this link was registered only 4 days ago. Scammers create brand new websites quickly to launch attacks before security filters can detect them.",
                "weight": 35.0
            },
            {
                "feature_name": "⚠️ High-Pressure or Threatening Words Detected",
                "impact_direction": "increases_risk",
                "plain_text": "The message uses urgent, threatening language to panic you into taking immediate action without thinking.",
                "weight": 32.5
            },
            {
                "feature_name": "⚠️ Website Uses Suspicious / Cheap Domain Extension (.top)",
                "impact_direction": "increases_risk",
                "plain_text": "The domain ends with .top, an extension commonly abused for automated scams due to low cost.",
                "weight": 15.0
            }
        ],
        "decoded_qr_url": None,
        "created_at": "2026-10-14 10:15:30 UTC",
        "security_recommendations": [
            "Do NOT click any links or download attachments in this message.",
            "Never disclose OTP codes, debit card numbers, or NetBanking credentials.",
            "Report this incident to the National Cyber Crime Reporting Portal (cybercrime.gov.in) or dial 1930.",
            "Verify the status of your account directly with your bank branch or official customer service number.",
            "Block the sender number/email address immediately to prevent future scam attempts."
        ],
        "submitted_by": "Security Analyst (analyst@threatscan.ai)"
    }

def generate_pdf_report(scan_data):
    pdf_bytes = pdf_exporter.generate_scan_pdf(scan_data)
    out_pdf_path = os.path.join(OUTPUT_DIR, "sample_report.pdf")
    with open(out_pdf_path, "wb") as f:
        f.write(pdf_bytes)
    print(f"[PDF] Generated sample incident report at: {out_pdf_path} ({len(pdf_bytes)} bytes)")
    return out_pdf_path

def generate_excel_report(scan_data):
    wb = openpyxl.Workbook()
    
    # ─── Sheet 1: Executive Summary ───
    ws1 = wb.active
    ws1.title = "Incident Summary"
    ws1.views.sheetView[0].showGridLines = True

    # Styling definitions
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    sub_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    sub_font = Font(name="Calibri", size=11, bold=True, color="0F172A")
    data_font = Font(name="Calibri", size=10, color="1E293B")
    bold_data = Font(name="Calibri", size=10, bold=True, color="1E293B")
    border_thin = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )

    ws1.merge_cells("A1:F1")
    title_cell = ws1["A1"]
    title_cell.value = "THREATSCAN AI — OFFICIAL INCIDENT AUDIT REPORT"
    title_cell.font = header_font
    title_cell.fill = header_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[1].height = 35

    summary_rows = [
        ("Scan ID", scan_data["id"], "Threat Channel", scan_data["channel"].upper()),
        ("Overall Safety Score", f"{scan_data['risk_score']} / 100", "Risk Tier Classification", scan_data["risk_tier"].upper()),
        ("Detected Threat Intent", scan_data["detected_category"], "Message Language", scan_data["detected_language"]),
        ("Scan Timestamp", scan_data["created_at"], "Audited By", scan_data.get("submitted_by", "Analyst"))
    ]

    curr_row = 3
    for r1_label, r1_val, r2_label, r2_val in summary_rows:
        ws1[f"A{curr_row}"] = r1_label
        ws1[f"A{curr_row}"].font = sub_font
        ws1[f"A{curr_row}"].fill = sub_fill
        ws1[f"B{curr_row}"] = r1_val
        ws1[f"B{curr_row}"].font = bold_data

        ws1[f"D{curr_row}"] = r2_label
        ws1[f"D{curr_row}"].font = sub_font
        ws1[f"D{curr_row}"].fill = sub_fill
        ws1[f"E{curr_row}"] = r2_val
        ws1[f"E{curr_row}"].font = bold_data
        curr_row += 1

    # Raw Message Content
    curr_row += 1
    ws1[f"A{curr_row}"] = "Analyzed Content Payload"
    ws1[f"A{curr_row}"].font = sub_font
    ws1[f"A{curr_row}"].fill = sub_fill
    curr_row += 1
    ws1.merge_cells(f"A{curr_row}:F{curr_row+1}")
    msg_cell = ws1[f"A{curr_row}"]
    msg_cell.value = scan_data["raw_input"]
    msg_cell.font = data_font
    msg_cell.alignment = Alignment(wrap_text=True, vertical="top")
    curr_row += 3

    # Clues Breakdown Table Header
    ws1.merge_cells(f"A{curr_row}:F{curr_row}")
    clue_title = ws1[f"A{curr_row}"]
    clue_title.value = "AI RISK FACTOR & EVIDENCE BREAKDOWN (REASONS FOR SCORE)"
    clue_title.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    clue_title.fill = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
    curr_row += 1

    ws1[f"A{curr_row}"] = "No."
    ws1[f"B{curr_row}"] = "Evidence Trigger / Clue Name"
    ws1[f"C{curr_row}"] = "Detailed Plain-English Explanation"
    ws1[f"D{curr_row}"] = "Impact Direction"
    ws1[f"E{curr_row}"] = "Weight (Points)"
    for col in ["A", "B", "C", "D", "E"]:
        ws1[f"{col}{curr_row}"].font = sub_font
        ws1[f"{col}{curr_row}"].fill = sub_fill

    curr_row += 1
    for idx, shap in enumerate(scan_data.get("shap_explanations", []), 1):
        ws1[f"A{curr_row}"] = idx
        ws1[f"B{curr_row}"] = shap.get("feature_name", "Detection Clue")
        ws1[f"C{curr_row}"] = shap.get("plain_text", "")
        direction = shap.get("impact_direction", "increases_risk")
        ws1[f"D{curr_row}"] = "Raises Threat Risk (+)" if direction == "increases_risk" else "Reassuring / Safe (-)"
        ws1[f"E{curr_row}"] = shap.get("weight", 20.0)

        for col in ["A", "B", "C", "D", "E"]:
            ws1[f"{col}{curr_row}"].font = data_font
            ws1[f"{col}{curr_row}"].border = border_thin
        curr_row += 1

    # ─── Sheet 2: Link & Domain Forensics ───
    ws2 = wb.create_sheet(title="Link Forensics")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:F1")
    l_title = ws2["A1"]
    l_title.value = "EXTRACTED HYPERLINKS & ZERO-DAY DOMAIN FORENSICS"
    l_title.font = header_font
    l_title.fill = header_fill
    l_title.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 30

    link_headers = ["Domain Name", "Full Target URL", "Real Domain Age", "Randomness (Entropy)", "Impersonated Brand", "Risk Findings"]
    for i, h in enumerate(link_headers, 1):
        cell = ws2.cell(row=3, column=i, value=h)
        cell.font = sub_font
        cell.fill = sub_fill

    for r_idx, l in enumerate(scan_data.get("link_analysis", []), 4):
        ws2.cell(row=r_idx, column=1, value=l.get("domain", "N/A")).font = bold_data
        ws2.cell(row=r_idx, column=2, value=l.get("url", "N/A")).font = data_font
        age = l.get("domain_age_days")
        ws2.cell(row=r_idx, column=3, value=f"{age} days (< 14 days Zero-Day)" if age else "Under 14 Days").font = bold_data
        ws2.cell(row=r_idx, column=4, value=l.get("entropy", 3.5)).font = data_font
        ws2.cell(row=r_idx, column=5, value=l.get("impersonated_brand") or "None").font = data_font
        ws2.cell(row=r_idx, column=6, value=l.get("risk_contribution", "Normal")).font = data_font

    # Set column widths
    ws1.column_dimensions['A'].width = 8
    ws1.column_dimensions['B'].width = 30
    ws1.column_dimensions['C'].width = 50
    ws1.column_dimensions['D'].width = 22
    ws1.column_dimensions['E'].width = 15
    ws1.column_dimensions['F'].width = 15

    ws2.column_dimensions['A'].width = 28
    ws2.column_dimensions['B'].width = 45
    ws2.column_dimensions['C'].width = 25
    ws2.column_dimensions['D'].width = 20
    ws2.column_dimensions['E'].width = 22
    ws2.column_dimensions['F'].width = 45

    out_xlsx_path = os.path.join(OUTPUT_DIR, "sample_report.xlsx")
    wb.save(out_xlsx_path)
    print(f"[XLSX] Generated sample Excel audit report at: {out_xlsx_path}")
    return out_xlsx_path

def generate_report_previews(scan_data):
    # Preview 1: PDF Document Mockup
    fig, ax = plt.subplots(figsize=(8.5, 11), dpi=300)
    ax.set_xlim(0, 850)
    ax.set_ylim(1100, 0)
    ax.axis("off")

    page_border = patches.Rectangle((30, 30), 790, 1040, edgecolor="#1e293b", facecolor="#ffffff", linewidth=1.5)
    ax.add_patch(page_border)

    # Top header banner
    banner = patches.Rectangle((30, 30), 790, 80, edgecolor="none", facecolor="#1e3a8a")
    ax.add_patch(banner)
    ax.text(50, 75, "THREATSCAN AI — OFFICIAL INCIDENT AUDIT REPORT", fontsize=13, fontweight="bold", fontfamily="sans-serif", color="#ffffff")
    ax.text(50, 95, f"Scan ID: {scan_data['id']}  |  Generated: {scan_data['created_at']}  |  Audited By: {scan_data['submitted_by']}", fontsize=8, fontfamily="sans-serif", color="#cbd5e1")

    # Score Card Banner
    tier_color = "#dc2626" if scan_data["risk_tier"] == "Critical" else "#ea580c"
    card = patches.FancyBboxPatch((50, 130), 750, 90, boxstyle="round,pad=0.2", edgecolor=tier_color, facecolor="#fef2f2", linewidth=1.5)
    ax.add_patch(card)
    ax.text(70, 165, f"OVERALL THREAT VERDICT: {scan_data['risk_tier'].upper()} ({scan_data['risk_score']} / 100)", fontsize=13, fontweight="bold", fontfamily="sans-serif", color=tier_color)
    ax.text(70, 195, f"Primary Scam Intent: {scan_data['detected_category']}  |  Channel: {scan_data['channel'].upper()}  |  Language: {scan_data['detected_language']}", fontsize=9, fontfamily="sans-serif", color="#4b5563")

    # Section 1: Analyzed Payload
    ax.text(50, 250, "1. Analyzed Content Payload", fontsize=11, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.plot([50, 800], [258, 258], color="#0284c7", linewidth=1.2)
    pbox = patches.FancyBboxPatch((50, 270), 750, 60, boxstyle="round,pad=0.2", edgecolor="#cbd5e1", facecolor="#f8fafc", linewidth=1)
    ax.add_patch(pbox)
    ax.text(65, 295, f"\"{scan_data['raw_input'][:120]}...\"", fontsize=8.5, fontfamily="sans-serif", color="#1e293b")

    # Section 2: AI Risk Factor & Evidence Breakdown
    ax.text(50, 360, "2. AI Risk Factor & Evidence Breakdown (Transparent Step-by-Step Clues)", fontsize=11, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.plot([50, 800], [368, 368], color="#0284c7", linewidth=1.2)

    cy = 385
    for shap in scan_data.get("shap_explanations", [])[:4]:
        cbox = patches.FancyBboxPatch((50, cy), 750, 65, boxstyle="round,pad=0.2", edgecolor="#e2e8f0", facecolor="#f8fafc", linewidth=1)
        ax.add_patch(cbox)
        ax.text(65, cy + 20, shap["feature_name"], fontsize=9, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
        ax.text(730, cy + 20, f"+{shap['weight']} Risk", fontsize=8.5, fontweight="bold", fontfamily="monospace", color="#dc2626")
        ax.text(65, cy + 42, shap["plain_text"][:110] + "...", fontsize=7.5, fontfamily="sans-serif", color="#475569")
        cy += 75

    # Section 3: Extracted Hyperlinks
    ax.text(50, cy + 20, "3. Deep Link & Zero-Day Domain Analysis", fontsize=11, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.plot([50, 800], [cy + 28, cy + 28], color="#0284c7", linewidth=1.2)
    lbox = patches.FancyBboxPatch((50, cy + 40), 750, 80, boxstyle="round,pad=0.2", edgecolor="#cbd5e1", facecolor="#ffffff", linewidth=1)
    ax.add_patch(lbox)
    l_item = scan_data["link_analysis"][0] if scan_data["link_analysis"] else {}
    ax.text(65, cy + 65, f"Target URL: {l_item.get('url', 'N/A')}", fontsize=8.5, fontweight="bold", fontfamily="monospace", color="#0369a1")
    ax.text(65, cy + 85, f"Domain Age: {l_item.get('domain_age_days', 4)} days (Zero-Day Domain)  |  Entropy: {l_item.get('entropy', 3.92)}  |  Spoofed Brand: {l_item.get('impersonated_brand', 'SBI')}", fontsize=8, fontfamily="sans-serif", color="#334155")
    ax.text(65, cy + 105, f"Risk Signals: {l_item.get('risk_contribution', 'Suspicious')}", fontsize=7.5, fontfamily="sans-serif", color="#b91c1c")

    # Section 4: Immediate Playbook
    cy += 140
    ax.text(50, cy + 20, "4. Immediate Remediation Action Checklist", fontsize=11, fontweight="bold", fontfamily="sans-serif", color="#0f172a")
    ax.plot([50, 800], [cy + 28, cy + 28], color="#0284c7", linewidth=1.2)
    rbox = patches.FancyBboxPatch((50, cy + 40), 750, 110, boxstyle="round,pad=0.2", edgecolor="#16a34a", facecolor="#f0fdf4", linewidth=1)
    ax.add_patch(rbox)
    for ri, rec in enumerate(scan_data["security_recommendations"][:4]):
        ax.text(65, cy + 62 + (ri * 22), f"• {rec}", fontsize=8, fontfamily="sans-serif", color="#166534")

    # Footer
    ax.text(425, 1050, "ThreatScan AI Security Platform  |  Official Incident Audit Documentation  |  Page 1 of 1", fontsize=8, ha="center", fontfamily="sans-serif", color="#94a3b8")

    pdf_preview_path = os.path.join(SCREENSHOTS_DIR, "report_pdf_sample.png")
    plt.tight_layout()
    plt.savefig(pdf_preview_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[PNG] Generated PDF report visual preview at: {pdf_preview_path}")

    # Preview 2: Excel Spreadsheet Mockup
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=300)
    ax.set_xlim(0, 1100)
    ax.set_ylim(750, 0)
    ax.axis("off")

    x_border = patches.Rectangle((30, 30), 1040, 690, edgecolor="#cbd5e1", facecolor="#ffffff", linewidth=1.5)
    ax.add_patch(x_border)

    # Excel Ribbon Header
    ribbon = patches.Rectangle((30, 30), 1040, 45, edgecolor="none", facecolor="#107c41")
    ax.add_patch(ribbon)
    ax.text(50, 58, "ThreatScan_AI_Incident_Audit_scn_a1e7f7d6d2.xlsx — Microsoft Excel", fontsize=11, fontweight="bold", fontfamily="sans-serif", color="#ffffff")

    # Formula bar
    fbar = patches.Rectangle((30, 75), 1040, 28, edgecolor="#cbd5e1", facecolor="#f1f5f9", linewidth=1)
    ax.add_patch(fbar)
    ax.text(45, 93, "fx  =THREAT_SCORE(C4:E4)", fontsize=9, fontfamily="monospace", color="#64748b")

    # Table Grid
    cols = [("A", 70), ("B", 260), ("C", 400), ("D", 160), ("E", 150)]
    start_x = 30
    header_y = 103

    for col_name, width in cols:
        cell = patches.Rectangle((start_x, header_y), width, 25, edgecolor="#cbd5e1", facecolor="#e2e8f0", linewidth=1)
        ax.add_patch(cell)
        ax.text(start_x + width/2, header_y + 16, col_name, fontsize=8.5, fontweight="bold", ha="center", fontfamily="sans-serif", color="#475569")
        start_x += width

    rows_data = [
        ("1", "THREATSCAN AI AUDIT SUMMARY", "", "", ""),
        ("2", "Scan Identifier", scan_data["id"], "Threat Channel", scan_data["channel"].upper()),
        ("3", "Composite Safety Score", f"{scan_data['risk_score']} / 100", "Risk Tier", scan_data["risk_tier"].upper()),
        ("4", "Primary Scam Intent", scan_data["detected_category"], "Message Language", scan_data["detected_language"]),
        ("5", "Domain Age (RDAP)", "4 Days (Zero-Day)", "Target Brand", "SBI (Spoofed)"),
        ("6", "EVIDENCE FINDINGS", "", "", ""),
        ("7", "🚨 Urgent Threat + Link Trap", "Account blocked in 24 hours threat with link", "Raises Risk (+)", "+25.0 pts"),
        ("8", "🚨 Brand New Domain (<14d)", "Domain registered 4 days ago by attacker", "Raises Risk (+)", "+35.0 pts"),
        ("9", "⚠️ High-Pressure Language", "Artificial urgency words to prevent caution", "Raises Risk (+)", "+32.5 pts"),
        ("10", "⚠️ High-Risk .top Extension", "Cheap TLD used for spam campaigns", "Raises Risk (+)", "+15.0 pts"),
        ("11", "ACTION CHECKLIST", "", "", ""),
        ("12", "Step 1: Do Not Click", "Block unverified portal access", "Immediate", "Completed"),
        ("13", "Step 2: Contact Bank", "Call verified branch number directly", "Critical", "Pending"),
        ("14", "Step 3: File Cyber Crime", "Dial 1930 / cybercrime.gov.in", "Mandatory", "Pending")
    ]

    r_y = 128
    for r_num, c1, c2, c3, c4 in rows_data:
        start_x = 30
        is_sec = "SUMMARY" in c1 or "EVIDENCE" in c1 or "CHECKLIST" in c1
        row_bg = "#dbeafe" if is_sec else ("#f8fafc" if int(r_num) % 2 == 0 else "#ffffff")
        row_font_c = "#1e3a8a" if is_sec else "#0f172a"
        row_weight = "bold" if is_sec else "normal"

        for idx, (col_name, width) in enumerate(cols):
            cell = patches.Rectangle((start_x, r_y), width, 24, edgecolor="#cbd5e1", facecolor=row_bg, linewidth=0.8)
            ax.add_patch(cell)
            val = [r_num, c1, c2, c3, c4][idx]
            ax.text(start_x + (15 if idx > 0 else width/2), r_y + 16, val, fontsize=8, fontweight=row_weight, ha="left" if idx > 0 else "center", fontfamily="sans-serif", color=row_font_c)
            start_x += width
        r_y += 24

    # Bottom Sheet Tabs
    tab_bar = patches.Rectangle((30, 710), 1040, 30, edgecolor="#cbd5e1", facecolor="#f1f5f9", linewidth=1)
    ax.add_patch(tab_bar)
    t1 = patches.Rectangle((40, 710), 140, 30, edgecolor="#cbd5e1", facecolor="#ffffff", linewidth=1)
    ax.add_patch(t1)
    ax.text(110, 728, "Incident Summary", fontsize=8.5, fontweight="bold", ha="center", fontfamily="sans-serif", color="#107c41")
    t2 = patches.Rectangle((185, 710), 140, 30, edgecolor="#cbd5e1", facecolor="#e2e8f0", linewidth=1)
    ax.add_patch(t2)
    ax.text(255, 728, "Link Forensics", fontsize=8.5, ha="center", fontfamily="sans-serif", color="#64748b")

    excel_preview_path = os.path.join(SCREENSHOTS_DIR, "report_excel_sample.png")
    plt.tight_layout()
    plt.savefig(excel_preview_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[PNG] Generated Excel report visual preview at: {excel_preview_path}")

if __name__ == "__main__":
    scan_data = get_sample_scan_data()
    generate_pdf_report(scan_data)
    generate_excel_report(scan_data)
    generate_report_previews(scan_data)
    print("Report generation and preview compilation complete!")
