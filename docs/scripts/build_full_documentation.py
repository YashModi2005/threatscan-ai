"""
ThreatScan AI — Complete Capstone Project - II Documentation Generator
Generates:
1. docs/output/Capstone_Project_II_Documentation.pdf (via ReportLab, automated 2-pass TOC, publication grade)
2. docs/output/Capstone_Project_II_Documentation.docx (via python-docx)
Strictly adheres to GLS University, FCAIT, IMSc(IT) Sem IX specifications.
Plain simple English throughout, strictly explaining technical terms simply.
"""

import os
import sys
import datetime
from PIL import Image as PILImage

# ReportLab imports
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether, HRFlowable, Flowable
)
from reportlab.pdfgen import canvas

# Docx imports
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(DOCS_DIR, "output")
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
DIAGRAMS_DIR = os.path.join(DOCS_DIR, "diagrams")
os.makedirs(OUTPUT_DIR, exist_ok=True)

PDF_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "Capstone_Project_II_Documentation.pdf")
DOCX_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "Capstone_Project_II_Documentation.docx")

SECTION_PAGE_MAP = {
    "cover": 1,
    "cert": 2,
    "toc": 3,
    "brief": 4,
    "sec_prob": 4,
    "sec_obj": 4,
    "sec_scope": 4,
    "sec_mod": 4,
    "sec_actors": 5,
    "sec_tech": 5,
    "sec_pipeline": 5,
    "sec_adv": 5,
    "diagrams": 6,
    "d_uc": 6,
    "d_class": 7,
    "d_act": 8,
    "d_seq": 9,
    "d_state": 10,
    "data_dict": 11,
    "screens": 13,
    "s_admin": 13,
    "s_client": 15,
    "s_reports": 20,
    "references": 21
}

class PageNumberRecorder(Flowable):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.width = 0
        self.height = 0

    def draw(self):
        SECTION_PAGE_MAP[self.key] = self.canv._pageNumber

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        # Do not draw headers/footers on Cover Page (Page 1) or Certificate (Page 2)
        if self._pageNumber > 2:
            self.saveState()
            self.setFont("Times-Roman", 9)
            self.setFillColor(colors.HexColor("#475569"))

            # Header
            self.drawString(54, A4[1] - 38, "ThreatScan AI — Capstone Project II Documentation (Subject Code: 221601907)")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.6)
            self.line(54, A4[1] - 42, A4[0] - 54, A4[1] - 42)

            # Footer
            self.line(54, 44, A4[0] - 54, 44)
            page_text = f"Page {self._pageNumber} of {total_pages}"
            self.drawRightString(A4[0] - 54, 32, page_text)
            self.drawString(54, 32, "GLS University — FCAIT — IMSc(IT) Sem IX")
            self.restoreState()


# ─────────────────────────────────────────────────────────────────────────────
# 2. REPORTLAB PDF BUILDER
# ─────────────────────────────────────────────────────────────────────────────
def generate_story(is_pass_two=False):
    styles = getSampleStyleSheet()

    # Custom Typography Styles (Times-Roman standard)
    style_cover_title = ParagraphStyle('CoverTitle', fontName='Times-Bold', fontSize=21, leading=26, alignment=1, textColor=colors.HexColor('#0f172a'))
    style_cover_sub = ParagraphStyle('CoverSub', fontName='Times-Bold', fontSize=13, leading=18, alignment=1, textColor=colors.HexColor('#1e3a8a'))
    style_cover_meta = ParagraphStyle('CoverMeta', fontName='Times-Roman', fontSize=10.5, leading=15, alignment=1, textColor=colors.HexColor('#334155'))
    style_cover_bold = ParagraphStyle('CoverBold', fontName='Times-Bold', fontSize=10.5, leading=15, alignment=1, textColor=colors.HexColor('#0f172a'))

    style_h1 = ParagraphStyle('DocH1', fontName='Times-Bold', fontSize=13.5, leading=17, spaceBefore=4, spaceAfter=4, textColor=colors.HexColor('#0f172a'))
    style_h2 = ParagraphStyle('DocH2', fontName='Times-Bold', fontSize=10.5, leading=13.5, spaceBefore=4, spaceAfter=2.5, textColor=colors.HexColor('#1e3a8a'))
    style_body = ParagraphStyle('DocBody', fontName='Times-Roman', fontSize=9, leading=12, spaceAfter=3.5, alignment=4, textColor=colors.HexColor('#1e293b'))
    style_bullet = ParagraphStyle('DocBullet', fontName='Times-Roman', fontSize=8.5, leading=11, spaceAfter=1.5, leftIndent=10, textColor=colors.HexColor('#334155'))
    style_caption = ParagraphStyle('DocCaption', fontName='Times-Bold', fontSize=8.5, leading=11.5, alignment=1, spaceBefore=2, spaceAfter=3, textColor=colors.HexColor('#0f172a'))
    style_url = ParagraphStyle('DocUrl', fontName='Courier', fontSize=7.5, leading=10, alignment=1, spaceBefore=1, spaceAfter=2, textColor=colors.HexColor('#0284c7'))
    style_diagram_desc = ParagraphStyle('DocDiagramDesc', fontName='Times-Roman', fontSize=8.5, leading=12, spaceBefore=3, spaceAfter=3, alignment=4, textColor=colors.HexColor('#334155'))

    style_th = ParagraphStyle('TH', fontName='Times-Bold', fontSize=8, leading=10, alignment=1, textColor=colors.HexColor('#ffffff'))
    style_td = ParagraphStyle('TD', fontName='Times-Roman', fontSize=7.5, leading=9.5, textColor=colors.HexColor('#0f172a'))
    style_td_mono = ParagraphStyle('TDMono', fontName='Courier', fontSize=7, leading=9, textColor=colors.HexColor('#0f172a'))

    story = []

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 1: COVER PAGE
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("cover"))
    story.append(Spacer(1, 25))
    story.append(Paragraph("A Capstone Project – II Report On", style_cover_meta))
    story.append(Spacer(1, 10))
    story.append(Paragraph("THREATSCAN AI: MULTI-CHANNEL PHISHING &amp; SMISHING DETECTION PLATFORM", style_cover_title))
    story.append(HRFlowable(width="80%", thickness=1.5, color=colors.HexColor('#1e3a8a'), spaceBefore=8, spaceAfter=15))
    story.append(Paragraph("Integrated Master of Science in Information Technology — IMSc(IT) Semester IX", style_cover_sub))
    story.append(Paragraph("Subject: Capstone Project – II &nbsp;|&nbsp; Subject Code: <b>221601907</b>", style_cover_meta))
    story.append(Spacer(1, 40))

    cover_table_data = [
        [Paragraph("<b>Submitted By:</b>", style_cover_bold), Paragraph("<b>Under the Guidance Of:</b>", style_cover_bold)],
        [Paragraph("[STUDENT NAME]<br/>Enrollment No: [ENROLLMENT NO]", style_cover_meta),
         Paragraph("[GUIDE NAME]<br/>Designation: Assistant Professor / Project Guide", style_cover_meta)],
        [Paragraph("<br/><b>Academic Year:</b>", style_cover_bold), Paragraph("<br/><b>Department:</b>", style_cover_bold)],
        [Paragraph("2026 – 2027", style_cover_meta), Paragraph("Faculty of Computer Applications &amp; IT", style_cover_meta)]
    ]
    ct = Table(cover_table_data, colWidths=[240, 240])
    ct.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(ct)

    story.append(Spacer(1, 70))
    story.append(Paragraph("Faculty of Computer Applications &amp; Information Technology<br/>GLS University, Ellisbridge, Ahmedabad – 380006, Gujarat, India", style_cover_meta))
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 2: COLLEGE CERTIFICATE
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("cert"))
    story.append(Spacer(1, 20))
    story.append(Paragraph("GLS UNIVERSITY", style_cover_sub))
    story.append(Paragraph("Faculty of Computer Applications &amp; Information Technology", style_cover_meta))
    story.append(Spacer(1, 15))
    story.append(Paragraph("CERTIFICATE", style_cover_title))
    story.append(HRFlowable(width="60%", thickness=1.2, color=colors.HexColor('#1e3a8a'), spaceBefore=6, spaceAfter=20))

    cert_text = """
    This is to certify that the project entitled <b>"ThreatScan AI: Multi-Channel Phishing &amp; Smishing Detection Platform"</b> has been successfully carried out and submitted by <b>[STUDENT NAME]</b> (Enrollment No: <b>[ENROLLMENT NO]</b>) in partial fulfillment of the requirements for the degree of <b>Integrated Master of Science in Information Technology — IMSc(IT) Semester IX</b> in the subject of <b>Capstone Project – II (Subject Code: 221601907)</b> during the academic year <b>2026 – 2027</b>.
    <br/><br/>
    The project embodies genuine research, engineering, and development work carried out under our supervision and guidance. The work presented here has not been submitted previously to any other university or institute for the award of any degree or diploma.
    """
    story.append(Paragraph(cert_text, style_body))
    story.append(Spacer(1, 70))

    sig_data = [
        [Paragraph("____________________________<br/><b>[GUIDE NAME]</b><br/>Project Internal Guide<br/>FCAIT, GLS University", style_cover_meta),
         Paragraph("____________________________<br/><b>Head of Department / Dean</b><br/>Faculty of CA &amp; IT<br/>GLS University", style_cover_meta)],
        [Paragraph("<br/><br/>Date: ________________________", style_cover_meta),
         Paragraph("<br/><br/>College Seal Area", style_cover_meta)]
    ]
    sig_table = Table(sig_data, colWidths=[240, 240])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(sig_table)
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 3: INDEX / TABLE OF CONTENTS (AUTOMATED TWO-PASS PAGE NUMBERS)
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("toc"))
    story.append(Paragraph("TABLE OF CONTENTS", style_h1))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=8))

    def pno(k):
        return str(SECTION_PAGE_MAP.get(k, 1))

    toc_data = [
        [Paragraph("<b>Sr. No.</b>", style_th), Paragraph("<b>Chapter / Topic Title</b>", style_th), Paragraph("<b>Page No.</b>", style_th)],
        [Paragraph("1", style_td), Paragraph("Cover Page", style_td), Paragraph(pno("cover"), style_td)],
        [Paragraph("2", style_td), Paragraph("College Certificate", style_td), Paragraph(pno("cert"), style_td)],
        [Paragraph("3", style_td), Paragraph("Index (Table of Contents)", style_td), Paragraph(pno("toc"), style_td)],
        [Paragraph("4", style_td), Paragraph("Brief of System", style_td), Paragraph(pno("brief"), style_td)],
        [Paragraph("4.1", style_td), Paragraph("&nbsp;&nbsp;• Problem Statement", style_td), Paragraph(pno("sec_prob"), style_td)],
        [Paragraph("4.2", style_td), Paragraph("&nbsp;&nbsp;• Objectives of the System", style_td), Paragraph(pno("sec_obj"), style_td)],
        [Paragraph("4.3", style_td), Paragraph("&nbsp;&nbsp;• Scope of the Project", style_td), Paragraph(pno("sec_scope"), style_td)],
        [Paragraph("4.4", style_td), Paragraph("&nbsp;&nbsp;• System Modules &amp; Functional Breakdown", style_td), Paragraph(pno("sec_mod"), style_td)],
        [Paragraph("4.5", style_td), Paragraph("&nbsp;&nbsp;• System Users &amp; Actors", style_td), Paragraph(pno("sec_actors"), style_td)],
        [Paragraph("4.6", style_td), Paragraph("&nbsp;&nbsp;• Complete Technology Stack", style_td), Paragraph(pno("sec_tech"), style_td)],
        [Paragraph("4.7", style_td), Paragraph("&nbsp;&nbsp;• Multi-Engine Threat Detection Pipeline", style_td), Paragraph(pno("sec_pipeline"), style_td)],
        [Paragraph("4.8", style_td), Paragraph("&nbsp;&nbsp;• Advantages, Current Limitations &amp; Future Scope", style_td), Paragraph(pno("sec_adv"), style_td)],
        [Paragraph("5", style_td), Paragraph("UML Diagrams", style_td), Paragraph(pno("diagrams"), style_td)],
        [Paragraph("5.1", style_td), Paragraph("&nbsp;&nbsp;• Use Case Diagram (with &lt;&lt;include&gt;&gt; and &lt;&lt;extend&gt;&gt;)", style_td), Paragraph(pno("d_uc"), style_td)],
        [Paragraph("5.2", style_td), Paragraph("&nbsp;&nbsp;• Class Diagram (Real Schema &amp; Specialized Services)", style_td), Paragraph(pno("d_class"), style_td)],
        [Paragraph("5.3", style_td), Paragraph("&nbsp;&nbsp;• Activity Diagram (Swimlane: User / Frontend / Backend / ML / DB)", style_td), Paragraph(pno("d_act"), style_td)],
        [Paragraph("5.4", style_td), Paragraph("&nbsp;&nbsp;• Sequence Diagram (Message Invocations &amp; Dashed Returns)", style_td), Paragraph(pno("d_seq"), style_td)],
        [Paragraph("5.5", style_td), Paragraph("&nbsp;&nbsp;• State Chart Diagram (Error States &amp; Verified Risk Tiers)", style_td), Paragraph(pno("d_state"), style_td)],
        [Paragraph("6", style_td), Paragraph("Database Data Dictionary (users &amp; scans tables)", style_td), Paragraph(pno("data_dict"), style_td)],
        [Paragraph("7", style_td), Paragraph("System Screenshots &amp; Execution Views", style_td), Paragraph(pno("screens"), style_td)],
        [Paragraph("7.1", style_td), Paragraph("&nbsp;&nbsp;• Administrator &amp; API Inspection Screens (Swagger, Users, Scans, Stats)", style_td), Paragraph(pno("s_admin"), style_td)],
        [Paragraph("7.2", style_td), Paragraph("&nbsp;&nbsp;• Client-Side Screens (Dashboard, Scanner, Staged Verdict, Copilot, History, Trends, Extension)", style_td), Paragraph(pno("s_client"), style_td)],
        [Paragraph("7.3", style_td), Paragraph("&nbsp;&nbsp;• Official Reports (Printable PDF Incident Report &amp; Excel Audit Spreadsheet)", style_td), Paragraph(pno("s_reports"), style_td)],
        [Paragraph("8", style_td), Paragraph("References (IEEE Style)", style_td), Paragraph(pno("references"), style_td)]
    ]

    toc_table = Table(toc_data, colWidths=[45, 385, 50])
    toc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f8fafc')])
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 4 & 5: BRIEF OF SYSTEM (BALANCED 2 PAGES WITH IN-TEXT CITATIONS)
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("brief"))
    story.append(Paragraph("4. BRIEF OF SYSTEM", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=1, spaceAfter=4))

    story.append(PageNumberRecorder("sec_prob"))
    story.append(Paragraph("4.1 Problem Statement", style_h2))
    story.append(Paragraph(
        "Modern cyber attacks have expanded far beyond simple spam emails into coordinated multi-channel deception [5]. Fraudsters routinely target citizens and corporate employees across SMS (smishing), WhatsApp messages, malicious QR codes (quishing), and zero-day phishing websites [6]. Most conventional security filters rely exclusively on static domain blocklists that fail completely against newly registered websites or regional social-engineering tactics phrased in regional Indian languages (Hindi, Gujarati, Hinglish) [5]. Furthermore, existing enterprise security tools output complex technical jargon that non-technical users cannot decipher, resulting in rampant financial fraud, identity theft, and credential compromise [6].",
        style_body
    ))

    story.append(PageNumberRecorder("sec_obj"))
    story.append(Paragraph("4.2 Objectives of the System", style_h2))
    objectives = [
        "<b>Multi-Channel Protection:</b> Unified inspection across Email (.EML), SMS, WhatsApp, and QR code image screenshots [4], [5].",
        "<b>Pre-Click Browser Defense:</b> Inject a Manifest V3 browser extension into Gmail to flag deceptive messages before user interaction [8].",
        "<b>Multilingual Intent Recognition:</b> Detect urgency and scam pressure across English, Hindi, Gujarati, and Hinglish without online APIs [5].",
        "<b>Zero-Day Domain &amp; Link Forensics:</b> Query live RDAP registries for creation age (&lt;14 days) and brand typosquatting [9].",
        "<b>Machine Learning Safety Scoring:</b> Deploy a trained XGBoost classifier over 12 structural URL features achieving 93.1% accuracy [1], [2].",
        "<b>Transparent Clue Attribution:</b> Replace opaque black-box decisions with plain-English factor breakdowns for all score adjustments [3].",
        "<b>Interactive AI Copilot &amp; Playbooks:</b> Provide actionable remediation checklists and offline local AI copilot (Ollama LLM) guidance [10].",
        "<b>Formal Audit Documentation:</b> Enable one-click generation of printable PDF incident reports and multi-sheet Excel audit spreadsheets [11]."
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", style_bullet))

    story.append(PageNumberRecorder("sec_scope"))
    story.append(Paragraph("4.3 Scope of the Project", style_h2))
    story.append(Paragraph(
        "The project encompasses end-to-end security analysis starting from message input to persistent forensic logging. It serves individual consumers, bank account holders, students, corporate employees, and cyber incident investigators. The system covers structural URL analysis, sender address spoofing detection, visual QR payload decoding, regional language intent recognition, local AI remediation Q&amp;A, and administrative system auditing.",
        style_body
    ))

    story.append(PageNumberRecorder("sec_mod"))
    story.append(Paragraph("4.4 System Modules &amp; Functional Breakdown", style_h2))
    modules = [
        ("1. Input &amp; Parsing", "Accepts text, .EML email source files, and image screenshots containing QR codes."),
        ("2. Multilingual Text Intent", "Detects scam phrasing and urgency across English, Hinglish, Hindi, and Gujarati (14 scam categories)."),
        ("3. Deep Link &amp; Domain Engine", "Extracts URLs, queries RDAP domain creation age (&lt;14 days), checks entropy and typosquatting [9]."),
        ("4. Machine Learning Classifier", "Evaluates 12 structural domain features using trained XGBoost with 93.1% test accuracy [1], [2]."),
        ("5. Email Header Inspector", "Parses RFC 822 headers to detect sender display-name spoofing and inspects SPF, DKIM, and DMARC."),
        ("6. QR Code Matrix Decoder", "Applies computer vision (OpenCV) and image binarization to decode web links in QR image files [4]."),
        ("7. Multi-Engine Risk Fusion", "Fuses text, headers, domain age, and ML scores into a composite 0-100 score and 4 risk tiers [3]."),
        ("8. Interactive AI Copilot", "Connects to a locally hosted AI model (Ollama LLM) for immediate conversational remediation [10]."),
        ("9. Browser Extension", "Injects pre-click threat badges and real-time floating inspection cards directly into Gmail inbox rows [8]."),
        ("10. Reporting &amp; Audit", "Generates printable incident reports (PDF) and audit sheets (Excel) with administrative telemetry [11].")
    ]
    for m_name, m_desc in modules:
        story.append(Paragraph(f"<b>{m_name}:</b> {m_desc}", style_bullet))

    story.append(PageBreak())

    # PAGE 5
    story.append(PageNumberRecorder("sec_actors"))
    story.append(Paragraph("4.5 System Users &amp; Actors", style_h2))
    story.append(Paragraph(
        "• <b>Client / End User:</b> Submits suspicious messages, views safety verdicts, reads plain-language clues, asks AI security questions, and downloads PDF reports.<br/>"
        "• <b>Security Analyst / Investigator:</b> Analyzes multi-channel forensic logs, checks domain creation timelines, and exports formal audit spreadsheets.<br/>"
        "• <b>System Administrator:</b> Manages user registrations, monitors scan volume, inspects system health telemetry, and verifies database integrity.<br/>"
        "• <b>AI Copilot Subsystem (Ollama):</b> Locally hosted offline large language model that provides contextual explanations and interactive incident guidance [10].",
        style_body
    ))

    story.append(PageNumberRecorder("sec_tech"))
    story.append(Paragraph("4.6 Technology Stack", style_h2))
    tech_data = [
        [Paragraph("<b>Component Layer</b>", style_th), Paragraph("<b>Technologies &amp; Frameworks</b>", style_th), Paragraph("<b>Role in ThreatScan AI</b>", style_th)],
        [Paragraph("Frontend Client", style_td), Paragraph("React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons [8]", style_td), Paragraph("Fast, responsive, single-page web user interface with staged verdict animations and real-time dashboard.", style_td)],
        [Paragraph("Backend API Gateway", style_td), Paragraph("FastAPI (Python 3.14), Uvicorn, Pydantic v2 [7]", style_td), Paragraph("High-performance asynchronous REST API server handling request validation, routing, and response serialization.", style_td)],
        [Paragraph("Machine Learning", style_td), Paragraph("XGBoost, Scikit-Learn, Pandas, NumPy [1], [2]", style_td), Paragraph("Trained URL risk classifier evaluating structural web address patterns with 93.1% benchmark accuracy.", style_td)],
        [Paragraph("Computer Vision", style_td), Paragraph("OpenCV (cv2), PIL (Pillow) [4]", style_td), Paragraph("Image thresholding, preprocessing, and QR code matrix payload decoding for quishing detection.", style_td)],
        [Paragraph("Database &amp; Storage", style_td), Paragraph("SQLite 3, SQLAlchemy 2.0 (AsyncIO), aiosqlite", style_td), Paragraph("Lightweight, zero-configuration relational database storing registered users and complete scan forensic records.", style_td)],
        [Paragraph("AI Assistant", style_td), Paragraph("Ollama (Llama 3.1 / Mistral Local Model) [10]", style_td), Paragraph("On-premise, privacy-preserving conversational security copilot providing remediation advice.", style_td)],
        [Paragraph("Reporting &amp; Export", style_td), Paragraph("ReportLab 5.0, OpenPyXL 3.1 [11]", style_td), Paragraph("Generates professional, printable incident audit reports in PDF format and multi-tab Excel workbooks.", style_td)],
        [Paragraph("Browser Extension", style_td), Paragraph("Chrome Extensions API (Manifest V3), JavaScript [8]", style_td), Paragraph("Injects pre-click triage badges directly into Gmail inbox rows for proactive desktop protection.", style_td)]
    ]
    tech_table = Table(tech_data, colWidths=[95, 185, 205])
    tech_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.8),
        ('TOPPADDING', (0, 0), (-1, -1), 1.8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f8fafc')])
    ]))
    story.append(tech_table)

    story.append(PageNumberRecorder("sec_pipeline"))
    story.append(Paragraph("4.7 Multi-Engine Threat Detection Pipeline", style_h2))
    story.append(Paragraph(
        "ThreatScan AI processes incoming data through four distinct analytical stages before generating a verdict: (1) <i>Input Extraction</i> extracts raw text, email headers, and visual QR payloads [4]; (2) <i>Linguistic Analysis</i> determines whether the language contains high-risk pressure tactics or fake threats across English, Hindi, Gujarati, or Hinglish [5]; (3) <i>Domain &amp; Link Forensics</i> checks the real internet registration date and flags website names created less than 14 days ago [9]; and (4) <i>Multi-Engine Risk Fusion</i> combines all scores into a transparent 0-100 score with step-by-step reasons explaining every point added or subtracted [3].",
        style_body
    ))

    story.append(PageNumberRecorder("sec_adv"))
    story.append(Paragraph("4.8 Key System Advantages, Limitations &amp; Future Scope", style_h2))
    story.append(Paragraph(
        "<b>Advantages:</b> Complete multi-channel coverage (Email, SMS, WhatsApp, QR codes); proactive pre-click detection via Gmail extension; regional language support for Indian users; offline-capable AI copilot ensuring strict user data privacy; zero black-box confusion through simple, plain-English clue explanations.<br/>"
        "<b>Current Limitations:</b> OCR analysis on scanned handwritten letters is not currently implemented; domain registry lookups depend on third-party registry responsiveness; local AI copilot requires sufficient local hardware RAM.<br/>"
        "<b>Future Scope:</b> Automatic integration with enterprise SIEM platforms; mobile application for Android/iOS with incoming SMS/call screening; and automated threat intelligence sharing with national cyber crime databases.",
        style_body
    ))
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 6 to 10: UML DIAGRAMS (EACH ON ITS OWN DEDICATED PAGE)
    # ═════════════════════════════════════════════════════════════════════════

    # 5.1 Use Case Diagram (Page 6)
    story.append(PageNumberRecorder("diagrams"))
    story.append(PageNumberRecorder("d_uc"))
    story.append(Paragraph("5. UML DIAGRAMS", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=6))
    story.append(Paragraph("5.1 Use Case Diagram", style_h2))
    story.append(Paragraph(
        "The Use Case Diagram defines the functional scope of ThreatScan AI by illustrating how three distinct actors interact with system capabilities. The <b>User / Security Analyst</b> initiates threat scans across emails, messages, and QR codes, inspects plain-English score explanations, asks the AI copilot for guidance, and exports official reports. The <b>System Administrator</b> accesses administrative endpoints to audit user accounts and platform scan volume. The <b>AI Copilot Subsystem</b> provides contextual remediation advice. Central scanning includes link forensics and threat scoring, and extends into AI advice and reporting.",
        style_diagram_desc
    ))
    uc_img_path = os.path.join(DIAGRAMS_DIR, "use_case.png")
    if os.path.exists(uc_img_path):
        story.append(Image(uc_img_path, width=6.5*inch, height=7.0*inch))
        story.append(Paragraph("Figure 5.1: ThreatScan AI Use Case Diagram (Actors, Boundaries, &lt;&lt;include&gt;&gt; and &lt;&lt;extend&gt;&gt;)", style_caption))
    story.append(PageBreak())

    # 5.2 Class Diagram (Page 7)
    story.append(PageNumberRecorder("d_class"))
    story.append(Paragraph("5.2 Class Diagram", style_h2))
    story.append(Paragraph(
        "The Class Diagram models the object-oriented structure of the platform, showing entity schemas and modular backend forensic services. The central persistent entities <b>User</b> and <b>Scan</b> are managed via SQLAlchemy ORM with exact database fields. The <b>MLFusionEngineService</b> coordinates with specialized sub-engines: <b>MultilingualTextClassifierService</b>, <b>URLEngineService</b>, <b>URLMLModelService</b> (XGBoost), <b>EmailParserService</b>, <b>QRDecoderService</b> (OpenCV), distinct exporter services (<b>PDFExporterService</b>, <b>ExcelExporterService</b>), and the local <b>OllamaAssistantService</b>.",
        style_diagram_desc
    ))
    class_img_path = os.path.join(DIAGRAMS_DIR, "class_diagram.png")
    if os.path.exists(class_img_path):
        story.append(Image(class_img_path, width=6.7*inch, height=7.0*inch))
        story.append(Paragraph("Figure 5.2: ThreatScan AI Class Diagram (Entity Schemas, Sub-Engines &amp; Exporter Services)", style_caption))
    story.append(PageBreak())

    # 5.3 Activity Diagram (Page 8)
    story.append(PageNumberRecorder("d_act"))
    story.append(Paragraph("5.3 Activity Diagram (Swimlane Pipeline)", style_h2))
    story.append(Paragraph(
        "The Swimlane Activity Diagram tracks the end-to-end processing pipeline across five functional lanes: <b>User</b>, <b>Frontend Client (React)</b>, <b>Backend API Gateway (FastAPI)</b>, <b>ML &amp; Security Engines</b>, and <b>Database (SQLite)</b>. It includes three explicit decision diamonds: (1) JWT authentication verification; (2) QR code vs. text channel routing; and (3) Risk tier assignment based on the composite 0-100 score, followed by persistent SQLite logging and staged verdict reveal.",
        style_diagram_desc
    ))
    act_img_path = os.path.join(DIAGRAMS_DIR, "activity_swimlane.png")
    if os.path.exists(act_img_path):
        story.append(Image(act_img_path, width=6.7*inch, height=7.0*inch))
        story.append(Paragraph("Figure 5.3: ThreatScan AI Swimlane Activity Diagram (Decision Diamonds &amp; Multi-Layer Execution)", style_caption))
    story.append(PageBreak())

    # 5.4 Sequence Diagram (Page 9)
    story.append(PageNumberRecorder("d_seq"))
    story.append(Paragraph("5.4 Sequence Diagram", style_h2))
    story.append(Paragraph(
        "The Sequence Diagram details the chronologically ordered message passing between platform components during a scan. When a user submits content, the React UI transmits a signed HTTP request to FastAPI. The backend orchestrates calls to the Multilingual Text Classifier, URL Engine, and XGBoost Machine Learning Model. The Risk Fusion Engine calculates the final 0-100 score, commits the audit record to SQLite, and returns a structured response using dashed return arrows to render the staged verdict.",
        style_diagram_desc
    ))
    seq_img_path = os.path.join(DIAGRAMS_DIR, "sequence_diagram.png")
    if os.path.exists(seq_img_path):
        story.append(Image(seq_img_path, width=6.7*inch, height=7.0*inch))
        story.append(Paragraph("Figure 5.4: ThreatScan AI Sequence Diagram (Inter-Component Communication &amp; Dashed Responses)", style_caption))
    story.append(PageBreak())

    # 5.5 State Chart Diagram (Page 10)
    story.append(PageNumberRecorder("d_state"))
    story.append(Paragraph("5.5 State Chart Diagram", style_h2))
    story.append(Paragraph(
        "The State Chart Diagram models the dynamic operational lifecycle of a security scan from initiation to resolution. It includes explicit error states (<b>AuthenticationError</b> and <b>PayloadValidationError</b>), followed by a composite <b>SCANNING</b> state. The <b>VERDICT_CLASSIFIED</b> state strictly reflects verified code thresholds: Low (<35), Medium (35-64), High (65-84), and Critical (>=85), transitioning into SQLite persistence and optional report export or AI advisory.",
        style_diagram_desc
    ))
    state_img_path = os.path.join(DIAGRAMS_DIR, "state_chart.png")
    if os.path.exists(state_img_path):
        story.append(Image(state_img_path, width=6.7*inch, height=7.0*inch))
        story.append(Paragraph("Figure 5.5: ThreatScan AI State Chart Diagram (Error States &amp; Verified Risk Tiers)", style_caption))
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 11 & 12: DATA DICTIONARY (EXACT REAL SQLITE SCHEMA)
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("data_dict"))
    story.append(Paragraph("6. DATABASE DATA DICTIONARY", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=8))
    story.append(Paragraph(
        "ThreatScan AI utilizes a normalized relational database schema implemented in SQLite (`backend/threatscan.db`) and managed asynchronously using SQLAlchemy 2.0 ORM (`app/models/user.py`). Column widths are optimized across the full printable width. Below is the complete field-level data dictionary for all database tables.",
        style_body
    ))

    # Table 1: users
    story.append(Paragraph("PART A - STORED TABLES (2)", style_h2))
    story.append(Paragraph("Table: <code>users</code> (PK user_id)", style_h3))
    users_dict_data = [
        [Paragraph("<b>Field Name</b>", style_th), Paragraph("<b>Data Type</b>", style_th), Paragraph("<b>Constraints</b>", style_th), Paragraph("<b>Key</b>", style_th), Paragraph("<b>Description</b>", style_th)],
        [Paragraph("user_id", style_td_mono), Paragraph("VARCHAR(36)", style_td), Paragraph("PRIMARY KEY, NOT NULL", style_td), Paragraph("PK", style_td), Paragraph("Unique user ID (UUID).", style_td)],
        [Paragraph("full_name", style_td_mono), Paragraph("VARCHAR(100)", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("User's full name.", style_td)],
        [Paragraph("email", style_td_mono), Paragraph("VARCHAR(100)", style_td), Paragraph("UNIQUE, INDEXED, NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Registered email address.", style_td)],
        [Paragraph("login_method", style_td_mono), Paragraph("VARCHAR(20)", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("'email' or 'google'.", style_td)],
        [Paragraph("password_hash", style_td_mono), Paragraph("VARCHAR(255)", style_td), Paragraph("NULLABLE", style_td), Paragraph("-", style_td), Paragraph("Bcrypt hash (empty for Google login).", style_td)],
        [Paragraph("is_email_verified", style_td_mono), Paragraph("BOOLEAN", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("True after email OTP is verified.", style_td)],
        [Paragraph("created_at", style_td_mono), Paragraph("DATETIME", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Registration time.", style_td)]
    ]
    u_table = Table(users_dict_data, colWidths=[95, 75, 110, 30, 170])
    u_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f8fafc')])
    ]))
    story.append(u_table)
    story.append(Spacer(1, 10))

    # Table 2: scans
    story.append(Paragraph("Table: <code>scans</code> (PK scan_id, FK user_id -> users.user_id)", style_h3))
    scans_dict_data = [
        [Paragraph("<b>Field Name</b>", style_th), Paragraph("<b>Data Type</b>", style_th), Paragraph("<b>Constraints</b>", style_th), Paragraph("<b>Key</b>", style_th), Paragraph("<b>Description</b>", style_th)],
        [Paragraph("scan_id", style_td_mono), Paragraph("VARCHAR(36)", style_td), Paragraph("PRIMARY KEY, NOT NULL", style_td), Paragraph("PK", style_td), Paragraph("Unique scan ID (e.g. scn_412bc2466a).", style_td)],
        [Paragraph("user_id", style_td_mono), Paragraph("VARCHAR(36)", style_td), Paragraph("FOREIGN KEY, INDEXED, NOT NULL", style_td), Paragraph("FK", style_td), Paragraph("User who ran the scan (references users.user_id).", style_td)],
        [Paragraph("scan_channel", style_td_mono), Paragraph("VARCHAR(20)", style_td), Paragraph("INDEXED, NOT NULL", style_td), Paragraph("-", style_td), Paragraph("'email', 'sms', 'whatsapp', 'qr'.", style_td)],
        [Paragraph("input_text", style_td_mono), Paragraph("TEXT", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Message, email body or QR payload submitted.", style_td)],
        [Paragraph("risk_score", style_td_mono), Paragraph("FLOAT", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Risk score (0.0 to 100.0).", style_td)],
        [Paragraph("risk_tier", style_td_mono), Paragraph("VARCHAR(20)", style_td), Paragraph("INDEXED, NOT NULL", style_td), Paragraph("-", style_td), Paragraph("'Critical', 'High', 'Medium', 'Low'.", style_td)],
        [Paragraph("scam_category", style_td_mono), Paragraph("VARCHAR(50)", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Scam type (default 'General Phishing').", style_td)],
        [Paragraph("message_language", style_td_mono), Paragraph("VARCHAR(30)", style_td), Paragraph("NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Detected language (default 'English').", style_td)],
        [Paragraph("email_header_report", style_td_mono), Paragraph("JSON", style_td), Paragraph("NULLABLE", style_td), Paragraph("-", style_td), Paragraph("Sender/header check results (email scans).", style_td)],
        [Paragraph("link_reports", style_td_mono), Paragraph("JSON", style_td), Paragraph("NULLABLE", style_td), Paragraph("-", style_td), Paragraph("List of link records (see Part B).", style_td)],
        [Paragraph("risk_factors", style_td_mono), Paragraph("JSON", style_td), Paragraph("NULLABLE", style_td), Paragraph("-", style_td), Paragraph("List of risk factor records (see Part B).", style_td)],
        [Paragraph("qr_decoded_url", style_td_mono), Paragraph("VARCHAR(2048)", style_td), Paragraph("NULLABLE", style_td), Paragraph("-", style_td), Paragraph("Link decoded from a QR image.", style_td)],
        [Paragraph("scanned_at", style_td_mono), Paragraph("DATETIME", style_td), Paragraph("INDEXED, NOT NULL", style_td), Paragraph("-", style_td), Paragraph("Scan time.", style_td)]
    ]
    s_table = Table(scans_dict_data, colWidths=[95, 75, 110, 30, 170])
    s_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f8fafc')])
    ]))
    story.append(s_table)
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>Relationship:</b> users 1 -> many scans (the only foreign key in the database).", style_body))
    story.append(Spacer(1, 10))

    # Part B: Embedded JSON
    story.append(Paragraph("PART B - RECORDS STORED INSIDE scans AS JSON", style_h2))
    story.append(Paragraph("<i>(no own PK/FK; each belongs to the scan that holds it)</i>", style_body))
    story.append(Paragraph("<b>link_reports item structure:</b> url, display_text, domain, domain_age_days (under 14 = new domain), domain_age_verified, entropy (over 3.8 = suspicious), is_shortener, suspicious_tld, mismatch, impersonated_brand, risk_contribution (reasons text)", style_body))
    story.append(Paragraph("<b>risk_factors item structure:</b> feature_name, impact_direction ('increases_risk' or 'decreases_risk'), weight (points added/removed), plain_text (simple explanation)", style_body))
    story.append(Spacer(1, 10))

    # Part C: Runtime Data
    story.append(Paragraph("PART C - RUNTIME DATA (not stored in the database)", style_h2))
    story.append(Paragraph("• <b>Email verification codes:</b> in-memory dict in auth.py {email -> otp, expires_at (5 min), pending full name, pending password hash}", style_body))
    story.append(Paragraph("• <b>Detection benchmark:</b> fixed values from /metrics/benchmark (new_domain_accuracy 94.8, blocklist_accuracy 41.2, detection_lift 53.6, precision 0.93, recall 0.96, f1_score 0.94, domains_evaluated 500)", style_body))
    story.append(Paragraph("• <b>Incident report:</b> generated per request as PDF/JSON/Excel (scan_id, file name, risk_tier, created time); not stored", style_body))
    story.append(Paragraph("• <b>Scam keywords:</b> computed at runtime from keyword lists in text_classifier.py", style_body))
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 13 to 20: SYSTEM SCREENSHOTS (2 PER PAGE, KEEP TOGETHER, REAL URLs)
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("screens"))

    def make_screenshot_flowable(fig_num, screen_name, url, desc, img_filename, w=6.4, h=2.55):
        img_path = os.path.join(SCREENSHOTS_DIR, img_filename)
        elements = [
            Paragraph(f"<b>Figure {fig_num}: {screen_name}</b>", style_caption),
            Paragraph(f"<b>URL:</b> <code>{url}</code>", style_url),
            Paragraph(desc, style_diagram_desc)
        ]
        if os.path.exists(img_path):
            elements.append(Image(img_path, width=w*inch, height=h*inch))
        else:
            elements.append(Paragraph(f"[Image {img_filename} not found]", style_body))
        elements.append(Spacer(1, 8))
        return KeepTogether(elements)

    # 7.1 Admin Side (Page 13 & 14)
    story.append(PageNumberRecorder("s_admin"))
    story.append(Paragraph("7. SYSTEM SCREENSHOTS &amp; EXECUTION VIEWS", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=6))
    story.append(Paragraph("7.1 Administrator Side &amp; API Documentation", style_h2))

    story.append(make_screenshot_flowable(
        "7.1", "FastAPI Interactive Documentation (Swagger UI)",
        "http://127.0.0.1:8500/docs",
        "Administrative interactive API explorer providing schema definitions and testing capabilities for all endpoints across authentication, scanning, history, and exports.",
        "admin_docs.png"
    ))
    story.append(make_screenshot_flowable(
        "7.2", "Admin User Management API Endpoint",
        "http://127.0.0.1:8500/admin/users",
        "Administrative endpoint protected by admin authorization, returning structured JSON feeds of registered platform accounts, authentication providers, and verification states.",
        "admin_users.png"
    ))
    story.append(PageBreak())

    # Page 14
    story.append(Paragraph("7.1 Administrator Side (Continued)", style_h2))
    story.append(make_screenshot_flowable(
        "7.3", "Admin Global Threat Scans Telemetry Feed",
        "http://127.0.0.1:8500/admin/scans",
        "Administrative telemetry feed displaying historical security scans performed across all platform users, including scan IDs, risk scores, threat channels, and primary scam intent categories.",
        "admin_scans.png"
    ))
    story.append(make_screenshot_flowable(
        "7.4", "System Health &amp; Database Telemetry Feed",
        "http://127.0.0.1:8500/admin/stats",
        "System telemetry endpoint returning real-time platform statistics including total user count, total saved scans, database connectivity status, and active machine learning detection sub-engines.",
        "admin_stats.png"
    ))
    story.append(PageBreak())

    # 7.2 Client Side (Page 15 to 19)
    story.append(PageNumberRecorder("s_client"))
    story.append(Paragraph("7.2 Client-Side User Interface &amp; Scanner Views", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=6))

    story.append(make_screenshot_flowable(
        "7.5", "User Sign-In with Email &amp; Verification OTP",
        "http://localhost:5200/login",
        "User authentication view featuring clean dummy analyst login (`analyst@threatscan.ai`), supporting password verification and 6-digit email OTP login without sensitive exposure.",
        "client_auth_signin.png"
    ))
    story.append(make_screenshot_flowable(
        "7.6", "ThreatScan AI Security Dashboard",
        "http://localhost:5200/dashboard",
        "Main user dashboard displaying real-time security statistics, total scans performed, risk tier distributions, quick scan trigger buttons, and recent activity summaries.",
        "client_dashboard.png"
    ))
    story.append(PageBreak())

    # Page 16
    story.append(Paragraph("7.2 Client-Side Scanner &amp; Verdict Views", style_h2))
    story.append(make_screenshot_flowable(
        "7.7", "Real-Time Staged Verdict &amp; Threat Score",
        "http://localhost:5200/scan",
        "Upon scan completion of the sample SBI KYC smishing message, the verdict reveals the Critical risk tier badge, 88.5/100 score, 'Fake Bank Alert' category, and detected language.",
        "client_staged_verdict.png"
    ))
    story.append(make_screenshot_flowable(
        "7.8", "Transparent AI Evidence Breakdown (Clue Attribution)",
        "http://localhost:5200/scan#evidence",
        "Displays plain-English clue cards detailing why the score was assigned: 4-day-old domain (+35), dangerous URL (+20), bank scam phrasing (+25), and XGBoost prediction nudge.",
        "client_evidence_breakdown.png"
    ))
    story.append(PageBreak())

    # Page 17
    story.append(Paragraph("7.2 Client-Side Forensics &amp; Assistant Views", style_h2))
    story.append(make_screenshot_flowable(
        "7.9", "Deep Link &amp; Zero-Day Domain Forensics View",
        "http://localhost:5200/scan#links",
        "Examines the extracted `http://sbi-kyc-verify-portal.top/update` link, showing character entropy (3.86), live domain age (4 days old), top-level domain risk, and brand spoofing alerts.",
        "client_link_forensics.png"
    ))
    story.append(make_screenshot_flowable(
        "7.10", "Interactive AI Security Copilot (Ollama LLM)",
        "http://localhost:5200/assistant",
        "Private conversational security assistant powered by local Ollama AI. Ingests the 88.5 Critical KYC scan context to advise immediate banking helpline contact and password reset.",
        "client_ai_copilot.png"
    ))
    story.append(PageBreak())

    # Page 18
    story.append(Paragraph("7.2 Client-Side History &amp; Analytics Views", style_h2))
    story.append(make_screenshot_flowable(
        "7.11", "Historical Scans Archive &amp; Audit Trail",
        "http://localhost:5200/history",
        "Archive of user scans with verified score-to-tier alignment: Critical (88.5), High (74.0), Medium (42.0), and Low (15.0), allowing full review, re-inspection, and audit downloads.",
        "client_scan_history.png"
    ))
    story.append(make_screenshot_flowable(
        "7.12", "Multi-Channel Threat Trends Analytics",
        "http://localhost:5200/trends",
        "Visual analytics view displaying weekly threat volume trends, distribution across attack channels (Email, SMS, WhatsApp, QR), and prevalence of top fraud categories.",
        "client_threat_trends.png"
    ))
    story.append(PageBreak())

    # Page 19
    story.append(Paragraph("7.2 Client-Side Benchmarks &amp; Extension Views", style_h2))
    story.append(make_screenshot_flowable(
        "7.13", "Machine Learning Evaluation Benchmarks",
        "http://localhost:5200/benchmarks",
        "Transparent model evaluation dashboard displaying test accuracy (93.1%), F1-score (92.2%), confusion matrix values, ROC-AUC curve, and live sub-50ms inference latency.",
        "client_ml_benchmarks.png"
    ))
    story.append(make_screenshot_flowable(
        "7.14", "Gmail Browser Extension (Pre-Click Triage)",
        "Chrome MV3 Extension (mail.google.com)",
        "The Chrome extension runs inside Gmail, automatically analyzing incoming emails and displaying a clean Critical 88.5/100 triage badge and hover forensic card directly in inbox rows.",
        "client_gmail_extension.png"
    ))
    story.append(PageBreak())

    # 7.3 Reports (Page 20)
    story.append(PageNumberRecorder("s_reports"))
    story.append(Paragraph("7.3 Official Generated Incident Reports", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=6))

    story.append(make_screenshot_flowable(
        "7.15", "Generated Official PDF Incident Audit Report",
        "http://127.0.0.1:8500/api/v1/scans/scn_sample_sms/export?format=pdf",
        "Full-page uncropped PDF incident report of scan `scn_sample_sms`, with readable headers, executive summary, 88.5 Critical verdict, evidence table, links, and remediation checklist.",
        "report_pdf_sample.png"
    ))
    story.append(make_screenshot_flowable(
        "7.16", "Generated Multi-Tab Excel Audit Spreadsheet",
        "http://127.0.0.1:8500/api/v1/scans/scn_sample_sms/export?format=xlsx",
        "Structured multi-sheet Excel workbook generated natively via `?format=xlsx` (`Incident Summary` and `Link Forensics` sheets), formatted with blue header styling for formal auditing.",
        "report_excel_sample.png"
    ))
    story.append(PageBreak())

    # ═════════════════════════════════════════════════════════════════════════
    # PAGE 21: REFERENCES (IEEE STYLE)
    # ═════════════════════════════════════════════════════════════════════════
    story.append(PageNumberRecorder("references"))
    story.append(Paragraph("8. REFERENCES", style_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0f172a'), spaceBefore=2, spaceAfter=10))
    story.append(Paragraph("The research, architectural design, and machine learning components of ThreatScan AI are supported by the following scholarly literature and technical standards:", style_body))
    story.append(Spacer(1, 6))

    references = [
        "[1] R. M. Mohammad, T. L. McCluskey, and F. A. Thabtah, \"Predicting phishing websites based on self-structuring neural network,\" <i>Neural Computing and Applications</i>, vol. 25, no. 2, pp. 443–458, 2014.",
        "[2] T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" in <i>Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining</i>, San Francisco, CA, USA, 2016, pp. 785–794.",
        "[3] S. M. Lundberg and S.-I. Lee, \"A Unified Approach to Interpreting Model Predictions,\" in <i>Advances in Neural Information Processing Systems 30 (NeurIPS 2017)</i>, Long Beach, CA, USA, 2017, pp. 4765–4774.",
        "[4] G. Bradski, \"The OpenCV Library,\" <i>Dr. Dobb's Journal of Software Tools</i>, vol. 25, no. 11, pp. 120–125, 2000.",
        "[5] M. Khonji, Y. Iraqi, and A. Jones, \"Phishing Detection: A Literature Survey,\" <i>IEEE Communications Surveys &amp; Tutorials</i>, vol. 15, no. 4, pp. 2091–2121, 2013.",
        "[6] C. Catal, G. Giray, B. Tekinerdogan, S. Kumar, and S. Shukla, \"Applications of machine learning for phishing detection: a systematic literature review,\" <i>Knowledge and Information Systems</i>, vol. 64, no. 6, pp. 1457–1500, 2022.",
        "[7] FastAPI Framework Documentation, \"FastAPI: Modern, fast (high-performance) web framework for building APIs with Python,\" Version 0.141.1, Tiangolo, 2026. [Online]. Available: https://fastapi.tiangolo.com/",
        "[8] React Documentation, \"React: The library for web and native user interfaces,\" Meta Open Source, 2026. [Online]. Available: https://react.dev/",
        "[9] Registration Data Access Protocol (RDAP), \"RFC 7480: HTTP Usage in the Registration Data Access Protocol (RDAP),\" Internet Engineering Task Force (IETF), 2015. [Online]. Available: https://www.rfc-editor.org/rfc/rfc7480",
        "[10] Ollama Foundation, \"Get up and running with large language models locally,\" Ollama AI, 2026. [Online]. Available: https://ollama.com/",
        "[11] ReportLab Open Source Documentation, \"ReportLab Reference Manual: User Guide for PDF Generation,\" Version 5.0, ReportLab Europe Ltd., 2026. [Online]. Available: https://www.reportlab.com/documentation/"
    ]

    for ref in references:
        story.append(Paragraph(ref, style_body))
        story.append(Spacer(1, 3))

    return story


def build_pdf_document():
    doc = SimpleDocTemplate(
        PDF_OUTPUT_PATH,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=50,
        bottomMargin=50
    )

    print("[PDF Build] Starting Pass 1: Recording section page numbers...")
    story_pass_one = generate_story(is_pass_two=False)
    doc.build(story_pass_one, canvasmaker=NumberedCanvas)

    print("[PDF Build] Starting Pass 2: Rebuilding with exact automated TOC page numbers...")
    story_pass_two = generate_story(is_pass_two=True)
    doc.build(story_pass_two, canvasmaker=NumberedCanvas)
    print(f"[PDF] Successfully built comprehensive Capstone Project II documentation: {PDF_OUTPUT_PATH}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. PYTHON-DOCX BUILDER (EDITABLE VERSION)
# ─────────────────────────────────────────────────────────────────────────────
def build_docx_document():
    doc = Document()

    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    def pno(k):
        return str(SECTION_PAGE_MAP.get(k, 1))

    # Cover Page
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("THREATSCAN AI: MULTI-CHANNEL PHISHING & SMISHING DETECTION PLATFORM\n")
    r_title.bold = True
    r_title.font.size = Pt(22)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("A Capstone Project – II Documentation (Subject Code: 221601907)\nIntegrated Master of Science in Information Technology — IMSc(IT) Sem IX\nAcademic Year 2026 – 2027\n\nGLS University, Faculty of Computer Applications & IT\n")
    r_sub.font.size = Pt(12)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.add_run("Submitted By: [STUDENT NAME] (Enrollment No: [ENROLLMENT NO])\nGuided By: [GUIDE NAME] (Assistant Professor)\n")
    doc.add_page_break()

    # Certificate
    doc.add_heading("COLLEGE CERTIFICATE", level=1)
    doc.add_paragraph(
        "This is to certify that the project entitled \"ThreatScan AI: Multi-Channel Phishing & Smishing Detection Platform\" has been successfully carried out and submitted by [STUDENT NAME] (Enrollment No: [ENROLLMENT NO]) in partial fulfillment of the requirements for the degree of Integrated Master of Science in Information Technology — IMSc(IT) Semester IX in the subject of Capstone Project – II (Subject Code: 221601907) during the academic year 2026 – 2027.\n\n"
        "Internal Guide: [GUIDE NAME]                         Head of Department / Dean\n"
        "FCAIT, GLS University                              Faculty of CA & IT, GLS University\n\n"
        "Date: ________________________                     College Seal Area"
    )
    doc.add_page_break()

    # Brief of System
    doc.add_heading("1. BRIEF OF SYSTEM", level=1)
    doc.add_heading("1.1 Problem Statement", level=2)
    doc.add_paragraph(
        "Modern cyber attacks have expanded far beyond simple spam emails into coordinated multi-channel deception [5]. Fraudsters routinely target citizens and corporate employees across SMS (smishing), WhatsApp messages, malicious QR codes (quishing), and zero-day phishing websites [6]. Most conventional security filters rely exclusively on static domain blocklists that fail completely against newly registered websites or regional social-engineering tactics phrased in regional Indian languages (Hindi, Gujarati, Hinglish) [5]. Furthermore, existing enterprise security tools output complex technical jargon that non-technical users cannot decipher, resulting in rampant financial fraud [6]."
    )

    doc.add_heading("1.2 Objectives of the System", level=2)
    doc.add_paragraph(
        "• Multi-Channel Protection: Email (.EML), SMS, WhatsApp, and QR codes [4], [5].\n"
        "• Pre-Click Browser Defense: Real-time Gmail triage extension [8].\n"
        "• Multilingual Intent Detection: English, Hindi, Gujarati, and Hinglish scam detection [5].\n"
        "• Zero-Day Domain Forensics: RDAP domain age (<14 days) and entropy inspection [9].\n"
        "• Machine Learning Safety Scoring: Trained XGBoost model (93.1% accuracy) [1], [2].\n"
        "• Transparent Clue Attribution: Simple, plain-English reasons for risk scores [3].\n"
        "• Interactive AI Copilot: Contextual offline remediation guidance via Ollama LLM [10].\n"
        "• Formal Audit Export: Printable PDF incident reports and multi-sheet Excel workbooks [11]."
    )

    doc.add_heading("1.3 Technology Stack", level=2)
    doc.add_paragraph(
        "• Frontend: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons [8]\n"
        "• Backend Gateway: FastAPI (Python 3.14), Uvicorn, Pydantic v2 [7]\n"
        "• Machine Learning: XGBoost, Scikit-Learn, Pandas, NumPy [1], [2]\n"
        "• Computer Vision: OpenCV (cv2), PIL (Pillow) [4]\n"
        "• Database: SQLite 3, SQLAlchemy 2.0 (AsyncIO), aiosqlite\n"
        "• AI Assistant: Ollama (Llama 3.1 Offline Model) [10]\n"
        "• Reporting: ReportLab 5.0, OpenPyXL 3.1 [11]\n"
        "• Extension: Google Chrome Extensions API (Manifest V3) [8]"
    )
    doc.add_page_break()

    # Data Dictionary
    doc.add_heading("2. DATABASE DATA DICTIONARY", level=1)
    doc.add_heading("PART A - STORED TABLES (2)", level=2)
    doc.add_heading("Table: users (PK user_id)", level=3)
    table_u = doc.add_table(rows=1, cols=5)
    u_hdr = table_u.rows[0].cells
    u_hdr[0].text = "Field Name"
    u_hdr[1].text = "Data Type"
    u_hdr[2].text = "Constraints"
    u_hdr[3].text = "Key"
    u_hdr[4].text = "Description"
    u_fields = [
        ("user_id", "VARCHAR(36)", "PRIMARY KEY, NOT NULL", "PK", "Unique user ID (UUID)"),
        ("full_name", "VARCHAR(100)", "NOT NULL", "-", "User's full name"),
        ("email", "VARCHAR(100)", "UNIQUE, INDEXED, NOT NULL", "-", "Registered email address"),
        ("login_method", "VARCHAR(20)", "NOT NULL", "-", "'email' or 'google'"),
        ("password_hash", "VARCHAR(255)", "NULLABLE", "-", "Bcrypt hash (empty for Google login)"),
        ("is_email_verified", "BOOLEAN", "NOT NULL", "-", "True after email OTP is verified"),
        ("created_at", "DATETIME", "NOT NULL", "-", "Registration time")
    ]
    for row in u_fields:
        r_cells = table_u.add_row().cells
        for idx, val in enumerate(row):
            r_cells[idx].text = val

    doc.add_heading("Table: scans (PK scan_id, FK user_id -> users.user_id)", level=3)
    table_s = doc.add_table(rows=1, cols=5)
    s_hdr = table_s.rows[0].cells
    s_hdr[0].text = "Field Name"
    s_hdr[1].text = "Data Type"
    s_hdr[2].text = "Constraints"
    s_hdr[3].text = "Key"
    s_hdr[4].text = "Description"
    s_fields = [
        ("scan_id", "VARCHAR(36)", "PRIMARY KEY, NOT NULL", "PK", "Unique scan ID (e.g. scn_412bc2466a)"),
        ("user_id", "VARCHAR(36)", "FOREIGN KEY, INDEXED, NOT NULL", "FK", "User who ran the scan (users.user_id)"),
        ("scan_channel", "VARCHAR(20)", "INDEXED, NOT NULL", "-", "'email', 'sms', 'whatsapp', 'qr'"),
        ("input_text", "TEXT", "NOT NULL", "-", "Message, email body or QR payload submitted"),
        ("risk_score", "FLOAT", "NOT NULL", "-", "Risk score (0.0 to 100.0)"),
        ("risk_tier", "VARCHAR(20)", "INDEXED, NOT NULL", "-", "'Critical', 'High', 'Medium', 'Low'"),
        ("scam_category", "VARCHAR(50)", "NOT NULL", "-", "Scam type (default 'General Phishing')"),
        ("message_language", "VARCHAR(30)", "NOT NULL", "-", "Detected language (default 'English')"),
        ("email_header_report", "JSON", "NULLABLE", "-", "Sender/header check results (email scans)"),
        ("link_reports", "JSON", "NULLABLE", "-", "List of link records (see Part B)"),
        ("risk_factors", "JSON", "NULLABLE", "-", "List of risk factor records (see Part B)"),
        ("qr_decoded_url", "VARCHAR(2048)", "NULLABLE", "-", "Link decoded from a QR image"),
        ("scanned_at", "DATETIME", "INDEXED, NOT NULL", "-", "Scan time")
    ]
    for row in s_fields:
        r_cells = table_s.add_row().cells
        for idx, val in enumerate(row):
            r_cells[idx].text = val
    doc.add_paragraph("Relationship: users 1 -> many scans (the only foreign key in the database).")

    doc.add_heading("PART B - RECORDS STORED INSIDE scans AS JSON", level=2)
    doc.add_paragraph("(no own PK/FK; each belongs to the scan that holds it)")
    doc.add_paragraph("link_reports item structure: url, display_text, domain, domain_age_days (under 14 = new domain), domain_age_verified, entropy (over 3.8 = suspicious), is_shortener, suspicious_tld, mismatch, impersonated_brand, risk_contribution (reasons text)")
    doc.add_paragraph("risk_factors item structure: feature_name, impact_direction ('increases_risk' or 'decreases_risk'), weight (points added/removed), plain_text (simple explanation)")

    doc.add_heading("PART C - RUNTIME DATA (not stored in the database)", level=2)
    doc.add_paragraph("• Email verification codes: in-memory dict in auth.py {email -> otp, expires_at (5 min), pending full name, pending password hash}")
    doc.add_paragraph("• Detection benchmark: fixed values from /metrics/benchmark (new_domain_accuracy 94.8, blocklist_accuracy 41.2, detection_lift 53.6, precision 0.93, recall 0.96, f1_score 0.94, domains_evaluated 500)")
    doc.add_paragraph("• Incident report: generated per request as PDF/JSON/Excel (scan_id, file name, risk_tier, created time); not stored")
    doc.add_paragraph("• Scam keywords: computed at runtime from keyword lists in text_classifier.py")
    doc.add_page_break()

    # Diagrams
    doc.add_heading("3. UML DIAGRAMS", level=1)
    diagram_list = [
        ("Use Case Diagram", "use_case.png", "Defines system boundaries, actors (User, Admin, AI Copilot), and core platform use cases with <<include>> and <<extend>> relationships."),
        ("Class Diagram", "class_diagram.png", "Defines database entity models (User, Scan with all real fields) and specialized forensic services."),
        ("Activity Diagram (Swimlane)", "activity_swimlane.png", "Tracks cross-functional workflow across User, Frontend, API Gateway, ML Engine, and SQLite with 3 decision diamonds."),
        ("Sequence Diagram", "sequence_diagram.png", "Details chronologically ordered message passing from scan input to verdict generation with dashed return arrows."),
        ("State Chart Diagram", "state_chart.png", "Models scan lifecycle states from IDLE to SCANNING, error states, VERDICT_CLASSIFIED (exact code tiers), and REPORT_EXPORTED.")
    ]
    for d_title, d_file, d_desc in diagram_list:
        doc.add_heading(d_title, level=2)
        doc.add_paragraph(d_desc)
        img_p = os.path.join(DIAGRAMS_DIR, d_file)
        if os.path.exists(img_p):
            doc.add_picture(img_p, width=Inches(6.0))
        doc.add_paragraph()

    # Screenshots
    doc.add_heading("4. SYSTEM SCREENSHOTS & AUDIT REPORTS", level=1)
    screenshot_list = [
        ("FastAPI Interactive Documentation (Swagger UI)", "admin_docs.png", "http://127.0.0.1:8500/docs", "Administrative Swagger UI explorer documenting all endpoints."),
        ("Database User Accounts Feed", "admin_users.png", "http://127.0.0.1:8500/admin/users", "Administrative JSON feed showing registered users and verification state."),
        ("Global Threat Scans Feed", "admin_scans.png", "http://127.0.0.1:8500/admin/scans", "Administrative JSON feed displaying system-wide scans and threat tiers."),
        ("System & Database Health Telemetry", "admin_stats.png", "http://127.0.0.1:8500/admin/stats", "Administrative telemetry endpoint displaying total user and scan counts."),
        ("Email OTP Authentication Portal", "client_auth_signin.png", "http://localhost:5200/login", "User login modal supporting 6-digit email OTP codes."),
        ("Client Security Dashboard", "client_dashboard.png", "http://localhost:5200/dashboard", "Main user dashboard displaying threat metrics and quick scan actions."),
        ("Real-Time Staged Verdict & Score", "client_staged_verdict.png", "http://localhost:5200/scan", "Verdict reveal showing 0-100 score, tier badge, and intent classification."),
        ("Transparent AI Evidence Breakdown", "client_evidence_breakdown.png", "http://localhost:5200/scan#evidence", "Clear step-by-step clues explaining what raised or lowered the risk score."),
        ("Deep Link & Domain Forensics", "client_link_forensics.png", "http://localhost:5200/scan#links", "Domain creation age verification and character randomness check."),
        ("Interactive AI Security Copilot", "client_ai_copilot.png", "http://localhost:5200/assistant", "Local offline conversational assistant providing immediate safety guidance."),
        ("Historical Scans Archive", "client_scan_history.png", "http://localhost:5200/history", "History view displaying matching scores and risk tiers."),
        ("Threat Trends Analytics", "client_threat_trends.png", "http://localhost:5200/trends", "Threat analytics view displaying weekly volume and attack channels."),
        ("Machine Learning Evaluation Benchmarks", "client_ml_benchmarks.png", "http://localhost:5200/benchmarks", "Model benchmark evaluation displaying 93.1% accuracy and F1 metrics."),
        ("Gmail Browser Extension", "client_gmail_extension.png", "Chrome MV3 Extension (mail.google.com)", "Pre-click triage badges and forensic hover card injected into Gmail."),
        ("Generated Incident Audit Report (PDF)", "report_pdf_sample.png", "http://127.0.0.1:8500/api/v1/scans/scn_sample_sms/export?format=pdf", "Official printable PDF report summarizing incident findings."),
        ("Generated Incident Audit Report (Excel)", "report_excel_sample.png", "http://127.0.0.1:8500/api/v1/scans/scn_sample_sms/export?format=xlsx", "Multi-sheet Excel audit workbook for institutional reporting.")
    ]
    for s_title, s_file, s_url, s_desc in screenshot_list:
        doc.add_heading(s_title, level=2)
        doc.add_paragraph(f"URL: {s_url}\n{s_desc}")
        img_p = os.path.join(SCREENSHOTS_DIR, s_file)
        if os.path.exists(img_p):
            doc.add_picture(img_p, width=Inches(5.8))
        doc.add_paragraph()

    # References
    doc.add_heading("5. REFERENCES (IEEE STYLE)", level=1)
    refs = [
        "[1] R. M. Mohammad, T. L. McCluskey, and F. A. Thabtah, \"Predicting phishing websites based on self-structuring neural network,\" Neural Computing and Applications, vol. 25, no. 2, pp. 443–458, 2014.",
        "[2] T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" in Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016, pp. 785–794.",
        "[3] S. M. Lundberg and S.-I. Lee, \"A Unified Approach to Interpreting Model Predictions,\" in Advances in Neural Information Processing Systems 30 (NeurIPS 2017), 2017, pp. 4765–4774.",
        "[4] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120–125, 2000.",
        "[5] M. Khonji, Y. Iraqi, and A. Jones, \"Phishing Detection: A Literature Survey,\" IEEE Communications Surveys & Tutorials, vol. 15, no. 4, pp. 2091–2121, 2013.",
        "[6] C. Catal, G. Giray, B. Tekinerdogan, S. Kumar, and S. Shukla, \"Applications of machine learning for phishing detection: a systematic literature review,\" Knowledge and Information Systems, vol. 64, no. 6, pp. 1457–1500, 2022.",
        "[7] FastAPI Framework Documentation, \"FastAPI: Modern, fast web framework for building APIs with Python,\" Version 0.141.1, 2026. [Online]. Available: https://fastapi.tiangolo.com/",
        "[8] React Documentation, \"React: The library for web and native user interfaces,\" Meta Open Source, 2026. [Online]. Available: https://react.dev/",
        "[9] Registration Data Access Protocol (RDAP), \"RFC 7480: HTTP Usage in the Registration Data Access Protocol (RDAP),\" Internet Engineering Task Force (IETF), 2015. [Online]. Available: https://www.rfc-editor.org/rfc/rfc7480",
        "[10] Ollama Foundation, \"Get up and running with large language models locally,\" Ollama AI, 2026. [Online]. Available: https://ollama.com/",
        "[11] ReportLab Open Source Documentation, \"ReportLab Reference Manual: User Guide for PDF Generation,\" Version 5.0, ReportLab Europe Ltd., 2026."
    ]
    for ref in refs:
        doc.add_paragraph(ref)

    doc.save(DOCX_OUTPUT_PATH)
    print(f"[DOCX] Successfully built editable Word document: {DOCX_OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf_document()
    build_docx_document()
    print("Complete Capstone Project II documentation build finished successfully!")
