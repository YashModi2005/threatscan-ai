import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from typing import Dict, Any
from xml.sax.saxutils import escape as _xml_escape


def _esc(value) -> str:
    return _xml_escape(str(value))

class PDFExporterService:
    @staticmethod
    def generate_scan_pdf(scan_data: Dict[str, Any]) -> bytes:
        """
        Generates a professional, high-contrast, executive-grade PDF security audit report.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        story = []
        styles = getSampleStyleSheet()

        # High-Contrast Professional Palette
        COLOR_PRIMARY = colors.HexColor("#0F172A")    # Deep Slate / Navy
        COLOR_SECONDARY = colors.HexColor("#1E293B")  # Charcoal Header
        COLOR_TEXT_MAIN = colors.HexColor("#0F172A")  # Sharp Dark Text (High Contrast)
        COLOR_TEXT_MUTED = colors.HexColor("#475569") # Muted Slate
        COLOR_BORDER = colors.HexColor("#CBD5E1")     # Clean Slate Border
        COLOR_BG_LIGHT = colors.HexColor("#F8FAFC")   # Light Box Background
        COLOR_BG_ALT = colors.HexColor("#F1F5F9")     # Alternating Row BG

        # Risk Tier Dynamic Colors
        tier = scan_data.get("risk_tier", "Low").capitalize()
        score = scan_data.get("risk_score", 0.0)

        if tier == "Critical":
            COLOR_RISK_BG = colors.HexColor("#991B1B")
            COLOR_RISK_TEXT = colors.white
        elif tier == "High":
            COLOR_RISK_BG = colors.HexColor("#C2410C")
            COLOR_RISK_TEXT = colors.white
        elif tier == "Medium":
            COLOR_RISK_BG = colors.HexColor("#D97706")
            COLOR_RISK_TEXT = colors.white
        else:
            COLOR_RISK_BG = colors.HexColor("#15803D")
            COLOR_RISK_TEXT = colors.white

        # Typography Styles
        style_doc_title = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=18,
            leading=22,
            textColor=colors.white,
            alignment=0
        )

        style_doc_sub = ParagraphStyle(
            'DocSub',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#94A3B8")
        )

        style_section_heading = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=16,
            textColor=COLOR_PRIMARY,
            spaceBefore=10,
            spaceAfter=4
        )

        style_label_bold = ParagraphStyle(
            'LabelBold',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=COLOR_TEXT_MAIN
        )

        style_cell_text = ParagraphStyle(
            'CellText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            textColor=COLOR_TEXT_MAIN
        )

        style_code_box = ParagraphStyle(
            'CodeBoxText',
            parent=styles['Normal'],
            fontName='Courier',
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#1E293B")
        )

        style_recommendation = ParagraphStyle(
            'RecText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=13,
            textColor=COLOR_TEXT_MAIN
        )

        # ── 1. HEADER BANNER ──────────────────────────────────────────
        header_table_data = [
            [
                Paragraph("THREATSCAN AI — FORENSIC THREAT ASSESSMENT REPORT", style_doc_title),
                Paragraph(f"<b>CONFIDENTIAL</b><br/>Ref: {scan_data.get('id', 'N/A')}", ParagraphStyle('RightH', fontName='Helvetica-Bold', fontSize=9, leading=12, textColor=colors.HexColor("#38BDF8"), alignment=2))
            ],
            [
                Paragraph("Automated Zero-Day Security Scan & Machine Learning Feature Analysis", style_doc_sub),
                Paragraph(f"Date: {scan_data.get('created_at', 'N/A')}", ParagraphStyle('RightD', fontName='Helvetica', fontSize=8, leading=10, textColor=colors.HexColor("#94A3B8"), alignment=2))
            ]
        ]
        header_table = Table(header_table_data, colWidths=[380, 160])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), COLOR_PRIMARY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 10))

        # ── 2. EXECUTIVE SUMMARY META TABLE ───────────────────────────
        # User-controlled text is escaped: ReportLab parses Paragraph text as markup (<img src> can read local files)
        submitted_by = _esc(scan_data.get("submitted_by", "Authenticated User"))
        channel_str = scan_data.get("channel", "email").upper()
        cat_str = scan_data.get("detected_category", "N/A")
        lang_str = scan_data.get("detected_language", "English")

        meta_grid = [
            [
                Paragraph("<b>REF SCAN ID:</b>", style_label_bold),
                Paragraph(str(scan_data.get("id")), style_cell_text),
                Paragraph("<b>VERDICT TIER:</b>", style_label_bold),
                Paragraph(f"<b>{tier.upper()} RISK</b>", ParagraphStyle('V', fontName='Helvetica-Bold', fontSize=10, textColor=COLOR_RISK_TEXT, backColor=COLOR_RISK_BG, alignment=1))
            ],
            [
                Paragraph("<b>SUBMITTED BY:</b>", style_label_bold),
                Paragraph(submitted_by, style_cell_text),
                Paragraph("<b>RISK SCORE:</b>", style_label_bold),
                Paragraph(f"<b>{score} / 100</b>", ParagraphStyle('Score', fontName='Helvetica-Bold', fontSize=10, textColor=COLOR_PRIMARY))
            ],
            [
                Paragraph("<b>CHANNEL:</b>", style_label_bold),
                Paragraph(f"{channel_str}", style_cell_text),
                Paragraph("<b>PRIMARY CATEGORY:</b>", style_label_bold),
                Paragraph(cat_str, style_cell_text)
            ],
            [
                Paragraph("<b>LANGUAGE:</b>", style_label_bold),
                Paragraph(lang_str, style_cell_text),
                Paragraph("<b>SCAN TIMESTAMP:</b>", style_label_bold),
                Paragraph(str(scan_data.get("created_at")), style_cell_text)
            ]
        ]

        meta_table = Table(meta_grid, colWidths=[100, 170, 120, 150])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), COLOR_BG_LIGHT),
            ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 12))

        # ── 3. SUBMITTED MESSAGE CONTENT & HEADER METADATA ─────────────
        story.append(Paragraph("1. Submitted Message Content & Header Details", style_section_heading))
        story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

        header_info = scan_data.get("header_analysis") or {}
        if isinstance(header_info, str):
            import json
            try:
                header_info = json.loads(header_info)
            except Exception:
                header_info = {}
        if not isinstance(header_info, dict):
            header_info = {}

        sender_info = _esc(header_info.get("from") or header_info.get("sender") or "N/A")
        subject_info = _esc(header_info.get("subject") or "N/A")

        raw_input = scan_data.get("raw_input", "").strip()
        if len(raw_input) > 800:
            raw_input_display = raw_input[:800] + " ... [Truncated for PDF]"
        else:
            raw_input_display = raw_input

        # Format header lines if available
        header_summary = ""
        if channel_str == "EMAIL":
            header_summary = f"<b>From Address:</b> {sender_info}<br/><b>Subject Line:</b> {subject_info}<br/>"

        message_box_content = f"""
        {header_summary}<b>Raw Message Body:</b><br/>
        <font color="#334155">{raw_input_display.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br/>')}</font>
        """

        message_table = Table([[Paragraph(message_box_content, style_code_box)]], colWidths=[540])
        message_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), COLOR_BG_LIGHT),
            ('BOX', (0, 0), (-1, -1), 0.75, COLOR_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(message_table)
        story.append(Spacer(1, 14))

        # ── 4. SHAP EXPLANATIONS & RISK TRIGGERS ───────────────────────
        story.append(Paragraph("2. Threat Analysis & SHAP Feature Attributions", style_section_heading))
        story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

        shap_items = scan_data.get("shap_explanations") or []
        if isinstance(shap_items, str):
            import json
            try:
                shap_items = json.loads(shap_items)
            except Exception:
                shap_items = []
        if not isinstance(shap_items, list):
            shap_items = []
        if shap_items:
            shap_table_data = [
                [
                    Paragraph("<b>Trigger Signal / Feature</b>", style_label_bold),
                    Paragraph("<b>Forensic Analysis & Description</b>", style_label_bold),
                    Paragraph("<b>Risk Impact</b>", style_label_bold)
                ]
            ]
            for item in shap_items:
                fname = item.get("feature_name", "Detection Rule").replace("Suspicious Suspicious", "Suspicious")
                text = item.get("plain_text", "")
                direction = item.get("impact_direction", "increases_risk")
                
                impact_badge = "<b>+ HIGH RISK</b>" if direction == "increases_risk" else "<b>- BENIGN</b>"
                impact_style = ParagraphStyle(
                    'Imp',
                    parent=styles['Normal'],
                    fontName='Helvetica-Bold',
                    fontSize=8,
                    textColor=colors.HexColor("#991B1B") if direction == "increases_risk" else colors.HexColor("#15803D")
                )

                shap_table_data.append([
                    Paragraph(f"<b>{fname}</b>", style_cell_text),
                    Paragraph(text, style_cell_text),
                    Paragraph(impact_badge, impact_style)
                ])

            shap_table = Table(shap_table_data, colWidths=[160, 290, 90])
            shap_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), COLOR_SECONDARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, COLOR_BG_ALT]),
            ]))
            story.append(shap_table)
        else:
            story.append(Paragraph("No elevated threat triggers detected for this content.", style_cell_text))

        story.append(Spacer(1, 14))

        # ── 5. EXTRACTED LINKS & ZERO-DAY DOMAIN INTELLIGENCE ──────────
        links = scan_data.get("link_analysis") or []
        if isinstance(links, str):
            import json
            try:
                links = json.loads(links)
            except Exception:
                links = []
        if not isinstance(links, list):
            links = []
        if links:
            story.append(Paragraph("3. Extracted URLs & Zero-Day Domain Intelligence", style_section_heading))
            story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

            link_table_data = [
                [
                    Paragraph("<b>Extracted URL / Domain</b>", style_label_bold),
                    Paragraph("<b>Domain Age</b>", style_label_bold),
                    Paragraph("<b>Entropy</b>", style_label_bold),
                    Paragraph("<b>Threat Assessment Signal</b>", style_label_bold)
                ]
            ]
            for l in links:
                raw_url = l.get("url") or l.get("domain") or "N/A"
                if len(raw_url) > 40:
                    raw_url = raw_url[:37] + "..."
                
                age_days = l.get("domain_age_days")
                age_str = f"{age_days} days" if age_days is not None else "Zero-Day / New"
                entropy_str = f"{l.get('entropy', 0.0):.2f}" if l.get('entropy') is not None else "N/A"
                risk_contrib = l.get("risk_contribution") or "Suspicious URL pattern"

                link_table_data.append([
                    Paragraph(f"<font color='#2563EB'><u>{_esc(raw_url)}</u></font>", style_cell_text),
                    Paragraph(age_str, style_cell_text),
                    Paragraph(entropy_str, style_cell_text),
                    Paragraph(risk_contrib, style_cell_text)
                ])

            link_table = Table(link_table_data, colWidths=[170, 90, 65, 215])
            link_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), COLOR_SECONDARY),
                ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, COLOR_BG_ALT]),
            ]))
            story.append(link_table)
            story.append(Spacer(1, 14))

        # ── 6. RECOMMENDED RESPONSE ACTIONS ────────────────────────────
        recs = scan_data.get("security_recommendations") or [
            "Do not click on links or open attached files contained in this message.",
            "Verify the sender's identity through an official external contact method.",
            "Report this message to your security operations team or email provider as phishing."
        ]

        rec_content = [Paragraph("<b>4. Actionable Security Recommendations</b>", style_section_heading)]
        rec_content.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

        rec_items_html = "<br/>".join([f"• <b>{r}</b>" for r in recs])
        rec_table_data = [[Paragraph(rec_items_html, style_recommendation)]]
        
        rec_table = Table(rec_table_data, colWidths=[540])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FEF2F2") if tier in ["Critical", "High"] else COLOR_BG_LIGHT),
            ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#FCA5A5") if tier in ["Critical", "High"] else COLOR_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]))
        rec_content.append(rec_table)

        story.append(KeepTogether(rec_content))
        story.append(Spacer(1, 16))

        # ── 7. FOOTER STAMP ─────────────────────────────────────────────
        footer_text = "Generated automatically by ThreatScan AI Forensic Engine v2.4 • Confidential Security Audit Document"
        story.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_BORDER, spaceBefore=6, spaceAfter=6))
        story.append(Paragraph(footer_text, ParagraphStyle('Footer', fontName='Helvetica', fontSize=8, leading=10, textColor=COLOR_TEXT_MUTED, alignment=1)))

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

pdf_exporter = PDFExporterService()
