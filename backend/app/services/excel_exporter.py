"""
ThreatScan AI — Enterprise Forensic Excel Report Exporter
Generates multi-sheet Excel (.xlsx) workbooks containing:
1. Executive Incident Summary
2. Link & Zero-Day Domain Forensics
"""

import io
from typing import Dict, Any
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

class ExcelExporterService:
    @staticmethod
    def generate_scan_xlsx(scan_data: Dict[str, Any]) -> bytes:
        wb = openpyxl.Workbook()

        # ─── Sheet 1: Incident Summary ───
        ws1 = wb.active
        ws1.title = "Incident Summary"
        ws1.views.sheetView[0].showGridLines = True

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
            ("Scan ID", scan_data.get("id", "N/A"), "Threat Channel", str(scan_data.get("channel", "N/A")).upper()),
            ("Threat Risk Score", f"{scan_data.get('risk_score', 0.0)} / 100", "Risk Tier", str(scan_data.get("risk_tier", "N/A")).upper()),
            ("Scam Intent Category", scan_data.get("detected_category", "N/A"), "Message Language", scan_data.get("detected_language", "English")),
            ("Scan Timestamp", scan_data.get("created_at", "N/A"), "Audited By", scan_data.get("submitted_by", "Analyst"))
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

        curr_row += 1
        ws1[f"A{curr_row}"] = "Analyzed Content Payload"
        ws1[f"A{curr_row}"].font = sub_font
        ws1[f"A{curr_row}"].fill = sub_fill
        curr_row += 1
        ws1.merge_cells(f"A{curr_row}:F{curr_row+1}")
        msg_cell = ws1[f"A{curr_row}"]
        msg_cell.value = scan_data.get("raw_input", "")
        msg_cell.font = data_font
        msg_cell.alignment = Alignment(wrap_text=True, vertical="top")
        curr_row += 3

        # Evidence Clues Table
        ws1.merge_cells(f"A{curr_row}:F{curr_row}")
        clue_title = ws1[f"A{curr_row}"]
        clue_title.value = "AI RISK FACTOR & EVIDENCE BREAKDOWN (REASONS FOR SCORE)"
        clue_title.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        clue_title.fill = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
        curr_row += 1

        ws1[f"A{curr_row}"] = "No."
        ws1[f"B{curr_row}"] = "Evidence Clue Name"
        ws1[f"C{curr_row}"] = "Detailed Explanation"
        ws1[f"D{curr_row}"] = "Impact Direction"
        ws1[f"E{curr_row}"] = "Weight (Points)"
        for col in ["A", "B", "C", "D", "E"]:
            ws1[f"{col}{curr_row}"].font = sub_font
            ws1[f"{col}{curr_row}"].fill = sub_fill

        curr_row += 1
        for idx, clue in enumerate(scan_data.get("shap_explanations", []), 1):
            ws1[f"A{curr_row}"] = idx
            ws1[f"B{curr_row}"] = clue.get("feature_name", "Detection Clue")
            ws1[f"C{curr_row}"] = clue.get("plain_text", "")
            direction = clue.get("impact_direction", "increases_risk")
            ws1[f"D{curr_row}"] = "Raises Threat Risk (+)" if direction == "increases_risk" else "Reassuring / Safe (-)"
            ws1[f"E{curr_row}"] = clue.get("weight", 0.0)

            for col in ["A", "B", "C", "D", "E"]:
                ws1[f"{col}{curr_row}"].font = data_font
                ws1[f"{col}{curr_row}"].border = border_thin
            curr_row += 1

        # ─── Sheet 2: Link Forensics ───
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

        links = scan_data.get("link_analysis", [])
        if not links:
            ws2.cell(row=4, column=1, value="No external hyperlinks found in analyzed payload.").font = data_font
        else:
            for r_idx, l in enumerate(links, 4):
                ws2.cell(row=r_idx, column=1, value=l.get("domain", "N/A")).font = bold_data
                ws2.cell(row=r_idx, column=2, value=l.get("url", "N/A")).font = data_font
                age = l.get("domain_age_days") if l.get("domain_age_verified") else None
                age_text = f"{age} days (new, under 14 days)" if (age is not None and age < 14) else (f"{age} days" if age is not None else "Unknown")
                ws2.cell(row=r_idx, column=3, value=age_text).font = bold_data
                ws2.cell(row=r_idx, column=4, value=l.get("entropy", 0.0)).font = data_font
                ws2.cell(row=r_idx, column=5, value=l.get("impersonated_brand") or "None").font = data_font
                ws2.cell(row=r_idx, column=6, value=l.get("risk_contribution", "Normal")).font = data_font

        # Column widths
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

        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()

excel_exporter = ExcelExporterService()
