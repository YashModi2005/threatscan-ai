"""
ThreatScan AI — Capstone Project - II Presentation Builder (.pptx)
Generates high-quality 16:9 widescreen presentation strictly adhering to:
- 16:9 ratio (13.333 x 7.5 in)
- Clean executive dark-navy and light theme
- Exact 27 slides with slide numbers, clear layout, embedded high-res diagrams/screenshots, and 2-3 lines of speaker notes per slide.
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai"
DOC_DIR = os.path.join(ROOT_DIR, "Documentation")
SHOTS_DIR = os.path.join(DOC_DIR, "screenshots")
DIAGRAMS_DIR = os.path.join(DOC_DIR, "diagrams")
SCRIPTS_DIR = os.path.join(DOC_DIR, "scripts")

OUTPUT_PPTX = os.path.join(DOC_DIR, "ThreatScan_AI_Capstone_Presentation.pptx")
OUTPUT_PDF = os.path.join(DOC_DIR, "ThreatScan_AI_Capstone_Presentation.pdf")

# Colors
COLOR_DARK_BG = RGBColor(15, 23, 42)      # #0F172A
COLOR_NAVY_BAR = RGBColor(30, 58, 138)    # #1E3A8A
COLOR_LIGHT_BG = RGBColor(248, 250, 252)  # #F8FAFC
COLOR_TEXT_DARK = RGBColor(15, 23, 42)    # #0F172A
COLOR_TEXT_MUTED = RGBColor(71, 85, 105)  # #475569
COLOR_ACCENT_BLUE = RGBColor(37, 99, 235) # #2563EB
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_CARD_BG = RGBColor(255, 255, 255)
COLOR_CARD_BORDER = RGBColor(203, 213, 225) # #CBD5E1

TOTAL_SLIDES = 27

def create_base_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def add_header(slide, title_text, category_text="THREATSCAN AI — CAPSTONE PROJECT - II"):
    # Header bar
    header_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1)
    )
    header_box.fill.solid()
    header_box.fill.fore_color.rgb = COLOR_NAVY_BAR
    header_box.line.color.rgb = COLOR_NAVY_BAR

    # Header text
    tf = header_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.8)
    tf.margin_top = Inches(0.12)
    tf.margin_bottom = Inches(0.0)

    p_cat = tf.paragraphs[0]
    p_cat.text = category_text.upper()
    p_cat.font.name = "Segoe UI"
    p_cat.font.size = Pt(10)
    p_cat.font.bold = True
    p_cat.font.color.rgb = RGBColor(147, 197, 253) # light blue

    p_title = tf.add_paragraph()
    p_title.text = title_text
    p_title.font.name = "Segoe UI"
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE

def add_footer(slide, slide_num, total_slides=TOTAL_SLIDES):
    # Slide number
    tx_box = slide.shapes.add_textbox(Inches(9.5), Inches(7.05), Inches(3.3), Inches(0.35))
    tf = tx_box.text_frame
    tf.margin_right = Inches(0.5)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    p.text = f"Slide {slide_num} of {total_slides}"
    p.font.name = "Segoe UI"
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT_MUTED

    # Bottom left project tag
    tx_tag = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(6.0), Inches(0.35))
    tf_tag = tx_tag.text_frame
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = "GLS University | FCAIT | IMSc(IT) Sem IX | Group 218"
    p_tag.font.name = "Segoe UI"
    p_tag.font.size = Pt(10)
    p_tag.font.color.rgb = COLOR_TEXT_MUTED

def set_slide_background(slide, color=COLOR_LIGHT_BG):
    bg_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
    )
    bg_box.fill.solid()
    bg_box.fill.fore_color.rgb = color
    bg_box.line.color.rgb = color

def add_speaker_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes_text

def build_presentation():
    prs = create_base_presentation()
    blank_layout = prs.slide_layouts[6]

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 1: TITLE SLIDE
    # ─────────────────────────────────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, COLOR_DARK_BG)

    # University Header Box
    uni_box = s1.shapes.add_textbox(Inches(1.0), Inches(0.8), Inches(11.333), Inches(1.2))
    tf_u = uni_box.text_frame
    p_u1 = tf_u.paragraphs[0]
    p_u1.alignment = PP_ALIGN.CENTER
    p_u1.text = "GLS UNIVERSITY"
    p_u1.font.name = "Segoe UI"
    p_u1.font.size = Pt(22)
    p_u1.font.bold = True
    p_u1.font.color.rgb = RGBColor(147, 197, 253)

    p_u2 = tf_u.add_paragraph()
    p_u2.alignment = PP_ALIGN.CENTER
    p_u2.text = "Faculty of Computer Applications & Information Technology | Department of Information Technology"
    p_u2.font.name = "Segoe UI"
    p_u2.font.size = Pt(12)
    p_u2.font.color.rgb = RGBColor(203, 213, 225)

    # Title Card
    title_box = s1.shapes.add_textbox(Inches(1.0), Inches(2.3), Inches(11.333), Inches(1.8))
    tf_t = title_box.text_frame
    p_t1 = tf_t.paragraphs[0]
    p_t1.alignment = PP_ALIGN.CENTER
    p_t1.text = "ThreatScan AI: Multi-Channel Phishing &\nSmishing Detection Platform"
    p_t1.font.name = "Segoe UI"
    p_t1.font.size = Pt(30)
    p_t1.font.bold = True
    p_t1.font.color.rgb = COLOR_WHITE

    p_t2 = tf_t.add_paragraph()
    p_t2.alignment = PP_ALIGN.CENTER
    p_t2.text = "Capstone Project – II (Course: 221601907) | IMSc(IT) Semester IX | Academic Year 2026–2027"
    p_t2.font.name = "Segoe UI"
    p_t2.font.size = Pt(13)
    p_t2.font.color.rgb = RGBColor(148, 163, 184)

    # Details Cards (Two columns)
    card_l = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(4.5), Inches(4.8), Inches(2.0))
    card_l.fill.solid()
    card_l.fill.fore_color.rgb = RGBColor(30, 41, 59)
    card_l.line.color.rgb = RGBColor(51, 65, 85)
    tf_cl = card_l.text_frame
    tf_cl.margin_left = Inches(0.3)
    tf_cl.margin_top = Inches(0.2)
    p_l1 = tf_cl.paragraphs[0]
    p_l1.text = "SUBMITTED BY — GROUP NUMBER: 218"
    p_l1.font.name = "Segoe UI"
    p_l1.font.size = Pt(11)
    p_l1.font.bold = True
    p_l1.font.color.rgb = RGBColor(147, 197, 253)
    p_l2 = tf_cl.add_paragraph()
    p_l2.text = "1. Yash Utpal Modi  (Enrollment: 202201619010159)\n2. Nitya Utpal Modi (Enrollment: 202201619010046)"
    p_l2.font.name = "Segoe UI"
    p_l2.font.size = Pt(12)
    p_l2.font.color.rgb = COLOR_WHITE

    card_r = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.0), Inches(4.5), Inches(4.8), Inches(2.0))
    card_r.fill.solid()
    card_r.fill.fore_color.rgb = RGBColor(30, 41, 59)
    card_r.line.color.rgb = RGBColor(51, 65, 85)
    tf_cr = card_r.text_frame
    tf_cr.margin_left = Inches(0.3)
    tf_cr.margin_top = Inches(0.2)
    p_r1 = tf_cr.paragraphs[0]
    p_r1.text = "UNDER THE GUIDANCE OF"
    p_r1.font.name = "Segoe UI"
    p_r1.font.size = Pt(11)
    p_r1.font.bold = True
    p_r1.font.color.rgb = RGBColor(147, 197, 253)
    p_r2 = tf_cr.add_paragraph()
    p_r2.text = "Internal Project Guide: [GUIDE NAME]\nDesignation: [DESIGNATION]\nFaculty of Computer Applications & IT\nGLS University, Ahmedabad"
    p_r2.font.name = "Segoe UI"
    p_r2.font.size = Pt(11.5)
    p_r2.font.color.rgb = COLOR_WHITE

    add_speaker_notes(s1, "Good morning respected guide and evaluators. We are Group 218, Yash Modi and Nitya Modi, presenting ThreatScan AI: Multi-Channel Phishing and Smishing Detection Platform for our Capstone Project - II.")

    # Helper function for content slides with cards
    def create_card_slide(slide_num, title, category, cards_data, notes):
        s = prs.slides.add_slide(blank_layout)
        set_slide_background(s)
        add_header(s, title, category)
        add_footer(s, slide_num)

        num_cards = len(cards_data)
        if num_cards == 2:
            widths = [5.6, 5.6]
            lefts = [0.8, 6.9]
        elif num_cards == 3:
            widths = [3.6, 3.6, 3.6]
            lefts = [0.8, 4.8, 8.8]
        elif num_cards == 4:
            # 2x2 grid
            widths = [5.6, 5.6, 5.6, 5.6]
            lefts = [0.8, 6.9, 0.8, 6.9]
            tops = [1.5, 1.5, 4.2, 4.2]
            heights = [2.4, 2.4, 2.4, 2.4]

        if num_cards == 4:
            for idx, c in enumerate(cards_data):
                card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lefts[idx]), Inches(tops[idx]), Inches(widths[idx]), Inches(heights[idx]))
                card.fill.solid()
                card.fill.fore_color.rgb = COLOR_CARD_BG
                card.line.color.rgb = COLOR_CARD_BORDER
                card.line.width = Pt(1)
                tf = card.text_frame
                tf.word_wrap = True
                tf.margin_left = Inches(0.25)
                tf.margin_top = Inches(0.2)
                p_hd = tf.paragraphs[0]
                p_hd.text = c["title"]
                p_hd.font.name = "Segoe UI"
                p_hd.font.size = Pt(14)
                p_hd.font.bold = True
                p_hd.font.color.rgb = COLOR_NAVY_BAR
                for pt in c["bullets"]:
                    p_pt = tf.add_paragraph()
                    p_pt.text = "• " + pt
                    p_pt.font.name = "Segoe UI"
                    p_pt.font.size = Pt(11.5)
                    p_pt.font.color.rgb = COLOR_TEXT_DARK
        else:
            for idx, c in enumerate(cards_data):
                card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lefts[idx]), Inches(1.5), Inches(widths[idx]), Inches(5.2))
                card.fill.solid()
                card.fill.fore_color.rgb = COLOR_CARD_BG
                card.line.color.rgb = COLOR_CARD_BORDER
                card.line.width = Pt(1)
                tf = card.text_frame
                tf.word_wrap = True
                tf.margin_left = Inches(0.3)
                tf.margin_top = Inches(0.25)
                p_hd = tf.paragraphs[0]
                p_hd.text = c["title"]
                p_hd.font.name = "Segoe UI"
                p_hd.font.size = Pt(16)
                p_hd.font.bold = True
                p_hd.font.color.rgb = COLOR_NAVY_BAR
                for pt in c["bullets"]:
                    p_pt = tf.add_paragraph()
                    p_pt.text = "• " + pt
                    p_pt.font.name = "Segoe UI"
                    p_pt.font.size = Pt(12)
                    p_pt.font.color.rgb = COLOR_TEXT_DARK

        add_speaker_notes(s, notes)
        return s

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 2: PROBLEM STATEMENT
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        2, "Problem Statement: The Evolving Phishing Landscape", "Brief of System",
        [
            {
                "title": "Multi-Channel Threat Expansion",
                "bullets": [
                    "Attackers no longer rely solely on email spam filters.",
                    "Modern threats target SMS (smishing), WhatsApp forward chains, and visual QR payment codes (quishing).",
                    "Traditional email security gateways fail to defend against mobile and QR attack vectors."
                ]
            },
            {
                "title": "Zero-Day Domain Blind Spots",
                "bullets": [
                    "Static reputation blocklists take 24 to 72 hours to index freshly registered malicious websites.",
                    "Attackers register domains and launch campaigns immediately (under 14 days old).",
                    "Over 80% of active smishing campaigns use brand-new disposable domains that bypass existing blacklists."
                ]
            },
            {
                "title": "Regional Social Engineering in India",
                "bullets": [
                    "Cybercriminals exploit high-pressure emotional lures in regional languages (Hindi, Gujarati, Hinglish).",
                    "Urgent phrasing around bank KYC blocks, electricity power cut-offs, and lottery rewards bypass English-only classifiers.",
                    "Users lack an accessible, explainable tool to inspect suspicious messages prior to clicking."
                ]
            }
        ],
        "This slide defines the core problem. Today attackers attack across SMS, WhatsApp, and QR codes. Static blocklists are blind to brand-new websites under 14 days old, and regional phrasing in Hindi or Gujarati easily fools conventional filters."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 3: PROJECT OBJECTIVES
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        3, "Project Objectives: Unified Security Shield", "Brief of System",
        [
            {
                "title": "Unified 4-Channel Ingestion",
                "bullets": [
                    "Ingest and inspect suspicious inputs across Email (.eml headers), SMS text, WhatsApp forwards, and optical QR codes in one console."
                ]
            },
            {
                "title": "Live Zero-Day RDAP Discovery",
                "bullets": [
                    "Query ICANN RDAP protocols in real time to calculate domain registration age; automatically flag newly minted domains (< 14 days)."
                ]
            },
            {
                "title": "12-Feature XGBoost ML",
                "bullets": [
                    "Classify URL structural traits (entropy, suspicious TLDs, length, brand tokens) using a trained XGBoost model achieving 93.1% accuracy."
                ]
            },
            {
                "title": "Explainable AI (XAI) Clues",
                "bullets": [
                    "Translate complex ML feature contributions into simple plain-English bullet points (e.g. '+35 pts for 4-day-old domain')."
                ]
            },
            {
                "title": "Private Local AI Copilot",
                "bullets": [
                    "Integrate an offline Ollama LLM (Llama 3.1) to guide users through remediation playbooks without cloud privacy leakage."
                ]
            },
            {
                "title": "Automated Incident Reporting",
                "bullets": [
                    "Generate standardized, downloadable incident audit documentation in professional PDF and structured Microsoft Excel (.xlsx) formats."
                ]
            }
        ][:3], # use 3 cards
        "Our project objectives focus on three key pillars: 4-channel unified coverage, real-time zero-day domain discovery using RDAP and machine learning, and explainable plain-language guidance backed by a local private AI assistant."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 4: MULTI-SIGNAL PIPELINE
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        4, "Multi-Signal Threat Detection Pipeline", "System Architecture",
        [
            {
                "title": "Step 1 & 2: Ingestion & Intent",
                "bullets": [
                    "Step 1: Content Extraction & Decoding — Parse text payloads, extract MIME email headers, or optically decode QR matrixes via OpenCV.",
                    "Step 2: Multilingual Intent Classification — Regex token weighting matches social engineering patterns across 14 scam categories in English, Hindi, and Gujarati."
                ]
            },
            {
                "title": "Step 3 & 4: Forensics & ML Inference",
                "bullets": [
                    "Step 3: Live Link & Domain Forensics — Query ICANN RDAP servers to determine registration age in days. Flag zero-day links (< 14 days) and compute Shannon character entropy.",
                    "Step 4: Machine Learning Structural Scoring — Vectorize URLs into 12 structural traits and evaluate through a trained XGBoost classification pipeline."
                ]
            },
            {
                "title": "Step 5: Multi-Signal Fusion & Verdict",
                "bullets": [
                    "Step 5: Multi-Signal Fusion Engine — Weigh intent scores, email header spoofing flags (SPF/DKIM/DMARC), domain age, and ML predictions.",
                    "Normalized 0.0 to 100.0 Score — Map final score to 4 standardized safety tiers: Critical (>= 85), High (>= 65), Medium (>= 35), and Low (< 35)."
                ]
            }
        ],
        "Here we see the 5-step detection pipeline. Input text, headers, or QR codes are parsed, evaluated for linguistic scam intent, cross-checked with live RDAP domain age, scored with XGBoost, and combined into a final normalized 0 to 100 threat score."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 5: TECHNOLOGY STACK
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        5, "Technology Stack: Robust, Scalable & Offline-First", "Brief of System",
        [
            {
                "title": "Frontend & Extensions",
                "bullets": [
                    "React 19.2.8 — Component-driven Single Page Application with instantaneous reactive state updates.",
                    "Vite 8.2.0 — High-performance modern build tooling and hot-module replacement on port 5200.",
                    "Tailwind CSS 4.3.3 — Responsive, utility-first styling ensuring accessibility and executive polish.",
                    "Chrome Extension (MV3) — Lightweight in-browser inspector with content scripts injecting threat badges into Gmail."
                ]
            },
            {
                "title": "Backend, Database & Storage",
                "bullets": [
                    "FastAPI 0.141.1 — Modern asynchronous REST framework with auto-generated Swagger OpenAPI docs.",
                    "Uvicorn 0.52.0 — High-concurrency ASGI server handling background forensic tasks on port 8500.",
                    "SQLite + SQLAlchemy 2.0 — Relational persistence with async sessions and strict foreign key integrity.",
                    "Bcrypt & PyJWT — Industry-standard credential hashing and signed 60-minute JWT Bearer access tokens."
                ]
            },
            {
                "title": "AI, Forensics & Reporting",
                "bullets": [
                    "XGBoost 3.3.0 & Scikit-Learn 1.9.0 — Gradient-boosted decision trees for structural URL feature classification.",
                    "OpenCV 5.0.0.93 & PyZbar 0.1.9 — Optical image processing for extracting and decoding matrix QR codes.",
                    "Ollama (Llama 3.1) — Local on-device LLM running on port 11434 for private cybersecurity reasoning.",
                    "ReportLab 5.0.0 & OpenPyXL 3.1.5 — Dynamic server-side synthesis of PDF reports and Excel audit ledgers."
                ]
            }
        ],
        "ThreatScan AI uses a production-grade stack: React 19 and Vite 8 for the client, FastAPI and SQLite for the asynchronous backend, XGBoost and OpenCV for ML and image forensics, and a local Ollama Llama 3.1 model for private AI guidance."
    )

    # Helper for Diagram Slides (Large Diagram on left/center, bullet points on right)
    def create_diagram_slide(slide_num, fig_id, title, img_filename, bullets, notes):
        s = prs.slides.add_slide(blank_layout)
        set_slide_background(s)
        add_header(s, f"Figure {fig_id}: {title}", "UML Diagrams")
        add_footer(s, slide_num)

        img_path = os.path.join(DIAGRAMS_DIR, img_filename)
        if os.path.exists(img_path):
            # Left side large diagram
            s.shapes.add_picture(img_path, Inches(0.8), Inches(1.4), width=Inches(7.2))

        # Right side explanation card
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.3), Inches(1.4), Inches(4.2), Inches(5.3))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD_BG
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_top = Inches(0.25)

        p_hd = tf.paragraphs[0]
        p_hd.text = "Key Architectural Insights"
        p_hd.font.name = "Segoe UI"
        p_hd.font.size = Pt(15)
        p_hd.font.bold = True
        p_hd.font.color.rgb = COLOR_NAVY_BAR

        for b in bullets:
            p = tf.add_paragraph()
            p.text = "• " + b
            p.font.name = "Segoe UI"
            p.font.size = Pt(11.5)
            p.font.color.rgb = COLOR_TEXT_DARK
            p.space_after = Pt(8)

        add_speaker_notes(s, notes)
        return s

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 6: UML 5.1 USE CASE
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        6, "5.1", "Use Case Diagram — Actor Boundaries & Capabilities", "fig_5_1_use_case.png",
        [
            "Primary Actors: Defines interactions across three actors: User / Security Analyst, Security Administrator, and the AI Engine (Ollama LLM).",
            "Core Use Cases: Encompasses message scanning across 4 channels, reviewing risk posture on the dashboard, and executing remediation playbooks.",
            "Mandatory Sub-Cases: Scanning includes sub-cases for QR matrix decoding, link forensics, score calculation, and plain-language evidence generation.",
            "Administrative Boundary: Separates administrative user management and telemetry inspection from client-side threat investigations."
        ],
        "Figure 5.1 depicts the Use Case Diagram. It identifies three distinct actors: the User/Analyst, the Security Administrator, and the offline AI Engine. Key use cases include multi-channel scanning, viewing plain-language clues, and administrative telemetry."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 7: UML 5.2 CLASS DIAGRAM
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        7, "5.2", "Class Diagram — Entities, Models & Forensic Controllers", "fig_5_2_class_diagram.png",
        [
            "Entity Models: Maps the fundamental 1-to-many relationship between the User entity (with user_id, email, full_name) and MultiChannel_Scan records.",
            "Forensic Scan Schema: Each scan encapsulates risk score, assigned safety tier, and JSON collections for link forensics and plain-language clues.",
            "Specialized Controllers: LinkThreat_Analyzer handles RDAP domain queries and entropy; Email_Header_Parser processes SPF, DKIM, and DMARC.",
            "Reporting Integration: Incident_Report orchestrates automated PDF and Excel document synthesis directly from scan entities."
        ],
        "Figure 5.2 displays the Class Diagram. The User model has a one-to-many relationship with MultiChannel_Scan. Controller classes handle link forensics, email header parsing, and incident reporting."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 8: UML 5.3 ACTIVITY DIAGRAM
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        8, "5.3", "Activity Diagram (Swimlane) — End-to-End Workflow", "fig_5_3_activity_swimlane.png",
        [
            "Dual Swimlane Architecture: Partitions responsibilities clearly between the User (Analyst) and the System (FastAPI & ML engines).",
            "Authentication Gate: Initiates with user login; securely verifies session credentials before allowing scan payload ingestion.",
            "Forensic Execution: System coordinates QR decoding, email header authentication, live RDAP domain age discovery, and XGBoost ML scoring.",
            "Decision & Remediation: If a threat is detected, score is assigned, persisted to SQLite, and presented via staged reveal with local AI guidance."
        ],
        "Figure 5.3 shows the Activity Swimlane diagram. The workflow cleanly divides user actions like input submission and report export from server-side activities like header parsing, RDAP lookups, and ML scoring."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 9: UML 5.4.1 SEQUENCE (DETECTION)
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        9, "5.4.1", "Sequence Diagram — Threat Detection & Verdict Execution", "fig_5_4_1_threat_detection.png",
        [
            "Chronological Ingestion: React client posts payload data to FastAPI /scans endpoint with JWT Bearer authentication.",
            "External Services: Shows RDAP Service lifeline queried for domain creation timestamp and XGBoost ML model execution.",
            "Alternative Blocks: Evaluates 3 distinct score paths: Critical Risk (>= 65), Suspicious Risk (35-64), and Safe Content (< 35).",
            "Database Persistence: Persists all forensic findings to SQLite and returns the structured ScanResponse JSON."
        ],
        "Figure 5.4.1 shows the sequence of threat detection. The frontend submits the scan, the backend queries the RDAP service and evaluates the XGBoost model, checks alternative risk tiers, and commits the verdict to SQLite."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 10: UML 5.4.2 SEQUENCE (AUTHENTICATION)
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        10, "5.4.2", "Sequence Diagram — User Authentication & Email OTP", "fig_5_4_2_user_auth.png",
        [
            "Cryptographic OTP Generation: User requests an access code; FastAPI generates a cryptographically random 6-digit numeric OTP.",
            "Secure In-Memory Cache: SHA-256 hash of the code is cached in EMAIL_OTP_STORE with a strict 5-minute time-to-live (TTL).",
            "SMTP Dispatch: Asynchronous SMTP service delivers the verification code to the analyst's corporate inbox.",
            "JWT Token Minting: Upon matching verification, the account is marked verified and a signed JWT Bearer token is issued."
        ],
        "Figure 5.4.2 illustrates the Email OTP authentication flow. A cryptographically random 6-digit code is generated, hashed, dispatched via SMTP, and verified to mint an authenticated JWT token."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 11: UML 5.4.3 SEQUENCE (AI EXPLANATION)
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        11, "5.4.3", "Sequence Diagram — Offline AI Threat Guidance (Ollama)", "fig_5_4_3_ai_explanation.png",
        [
            "Contextual Incident Prompt: Analyst sends an inquiry from the AI Copilot along with the current evaluated scan context.",
            "Local REST Gateway: FastAPI routes the prompt to the local Ollama daemon listening on port 11434 with zero external API calls.",
            "Llama 3.1 Reasoning: The local model processes forensic features and formulates prioritized, step-by-step remediation advice.",
            "100% Confidentiality: Sensitive organizational emails and customer data never leave the analyst's local hardware boundary."
        ],
        "Figure 5.4.3 models the AI Copilot sequence. The assistant queries our local Ollama instance running Llama 3.1. All analysis is 100% on-device, preserving complete organizational confidentiality."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 12: UML 5.4.4 SEQUENCE (REPORT EXPORT)
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        12, "5.4.4", "Sequence Diagram — Forensic Incident Report PDF Export", "fig_5_4_4_report_export.png",
        [
            "Audit Export Trigger: Analyst clicks 'Download PDF' from the forensic scan verdict interface.",
            "Record Retrieval: FastAPI retrieves the comprehensive audit record, link reports, and plain-language clues from SQLite.",
            "ReportLab Engine: Server-side PDF exporter synthesizes high-resolution tables, score banners, and technical evidence.",
            "Instant Delivery: PDF binary stream is returned with attachment headers, initiating immediate local browser download."
        ],
        "Figure 5.4.4 depicts report export. The backend retrieves the forensic audit record from the database, builds an executive PDF using ReportLab, and streams it back to the analyst."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 13: UML 5.5 STATE CHART
    # ─────────────────────────────────────────────────────────────────────────
    create_diagram_slide(
        13, "5.5", "State Chart Diagram — Scan Finite State Machine", "fig_5_5_state_chart.png",
        [
            "Full Lifecycle Modeling: Tracks scan state from Idle -> Authenticated -> Input Ready -> Analysing -> Scored -> Saved.",
            "Verified Risk Tiers: Reflects real thresholds from ml_fusion.py: Critical (>= 85.0), High (>= 65.0), Medium (>= 35.0), and Low (< 35.0).",
            "Parallel Inspection: Depicts multi-signal checks (text intent, email headers, RDAP domain age, and ML scoring) in the Analysing state.",
            "Robust Error States: Models graceful fallbacks for Invalid Token, OTP Expired, and Ollama Offline conditions."
        ],
        "Figure 5.5 is our State Chart diagram. It reflects the exact code thresholds from ml_fusion.py: Critical at 85+, High at 65+, Medium at 35+, and Low below 35, along with comprehensive error states."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 14: DATA DICTIONARY — PART A
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        14, "Data Dictionary: Part A — Primary Stored Relational Tables", "Data Architecture",
        [
            {
                "title": "Table: users (Primary Entity)",
                "bullets": [
                    "user_id (VARCHAR(36), PK) — Unique UUID primary key.",
                    "email (VARCHAR(255), UNIQUE, NOT NULL) — Registered analyst email.",
                    "full_name (VARCHAR(100), NOT NULL) — Display name of user.",
                    "login_method (VARCHAR(20)) — 'email', 'gmail_otp', or 'google'.",
                    "password_hash (VARCHAR(255)) — Bcrypt salted password hash.",
                    "user_role (VARCHAR(20)) — 'admin', 'analyst', or 'user'.",
                    "is_email_verified (BOOLEAN) — Validation status via 6-digit OTP.",
                    "created_at (DATETIME) — Account registration timestamp."
                ]
            },
            {
                "title": "Table: scans (Forensic Audit Ledger)",
                "bullets": [
                    "scan_id (VARCHAR(36), PK) — Unique scan identifier (scn_xxx).",
                    "user_id (VARCHAR(36), FK) — References users(user_id) with CASCADE.",
                    "scan_channel (VARCHAR(20)) — 'email', 'sms', 'whatsapp', or 'qr'.",
                    "input_text (TEXT) — Raw submitted message text or decoded QR URL.",
                    "risk_score (FLOAT) — Normalized 0.0 to 100.0 threat score.",
                    "risk_tier (VARCHAR(20)) — 'Critical', 'High', 'Medium', or 'Low'.",
                    "scam_category (VARCHAR(50)) — Detected threat intent category.",
                    "message_language (VARCHAR(20)) — 'English', 'Hindi', or 'Gujarati'.",
                    "scanned_at (DATETIME) — Evaluation and commit timestamp."
                ]
            }
        ],
        "Slide 14 details Part A of our Data Dictionary: the primary SQLite tables 'users' and 'scans'. A strict foreign key relationship connects every scan to its submitting user account."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 15: DATA DICTIONARY — PART B
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        15, "Data Dictionary: Part B — Embedded JSON Forensics", "Data Architecture",
        [
            {
                "title": "link_reports (JSON Array)",
                "bullets": [
                    "url & display_text — Extracted link and visible anchor text.",
                    "domain — Fully qualified target domain name.",
                    "domain_age_days (INT) — Registration age in days (under 14 = high risk).",
                    "domain_age_verified (BOOL) — True if live RDAP lookup succeeded.",
                    "entropy (FLOAT) — Shannon character randomness score (> 3.8 = suspicious).",
                    "is_shortener & suspicious_tld — Bitflags for known URL shorteners and high-risk TLDs.",
                    "impersonated_brand — Identifies legitimate brands targeted in domain path."
                ]
            },
            {
                "title": "risk_factors (JSON Array)",
                "bullets": [
                    "feature_name (VARCHAR(100)) — Security signal evaluated (e.g. Brand New Website).",
                    "impact_direction (VARCHAR(30)) — 'increases_risk' or 'decreases_risk'.",
                    "weight (FLOAT) — Specific score points added or deducted.",
                    "plain_text (TEXT) — Human-readable plain-language explanation for non-technical users."
                ]
            },
            {
                "title": "email_header_report (JSON Object)",
                "bullets": [
                    "from_header, reply_to, return_path — Sender addresses parsed from RFC headers.",
                    "spf_status & dmarc_status — Email authentication check results ('pass', 'fail', 'none').",
                    "mismatches (Array) — Inconsistencies indicating sender spoofing and relay anomalies."
                ]
            }
        ],
        "Slide 15 covers Part B: structured forensic findings stored as JSON within each scan record. This includes link reports with RDAP domain ages, explainable risk factors, and SPF/DMARC email header checks."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 16: DATA DICTIONARY — PART C
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        16, "Data Dictionary: Part C — Runtime Structures & Benchmarks", "Data Architecture",
        [
            {
                "title": "Email OTP Memory Store",
                "bullets": [
                    "EMAIL_OTP_STORE in backend/app/api/auth.py.",
                    "otp_hash — SHA-256 hashed 6-digit access code.",
                    "full_name & password_hash — Cached registration state.",
                    "expires_at — Epoch timestamp enforcing 5-minute TTL.",
                    "attempts — Protection counter blocking brute-force attacks."
                ]
            },
            {
                "title": "Detection Benchmark Metrics",
                "bullets": [
                    "new_domain_accuracy: 94.8% — ML accuracy on freshly minted zero-day domains.",
                    "blocklist_accuracy: 41.2% — Baseline static blacklist detection.",
                    "detection_lift: +53.6% — Empirical gain over static feeds.",
                    "precision: 0.93 | recall: 0.96 | f1_score: 0.94 across test corpus."
                ]
            },
            {
                "title": "Scam Keyword Categories",
                "bullets": [
                    "OTP / KYC Theft — Bank alarm words and KYC suspension phrases in 4 languages.",
                    "Utility / Electricity — Urgent power disconnection payment lures.",
                    "Lottery & Rewards — Unsolicited cash prize and tax advance schemes.",
                    "Job / Task Fraud — Crypto commission and fake part-time work hooks."
                ]
            }
        ],
        "Slide 16 covers runtime structures: the in-memory OTP verification store with 5-minute TTL, empirical benchmark evaluation metrics showing a 53.6% lift over static blacklists, and multilingual scam keyword mappings."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 17: SCHEMA ALIGNMENT & ARCHITECTURE MAPPING
    # ─────────────────────────────────────────────────────────────────────────
    create_card_slide(
        17, "Database Names & Code Names (Schema Alignment)", "Data Architecture",
        [
            {
                "title": "Table 'users' Mapping",
                "bullets": [
                    "Database Column -> Model Attribute",
                    "user_id (PK) -> id (mapped_column)",
                    "email (UNIQUE) -> phone_or_email",
                    "full_name -> display_name",
                    "login_method -> auth_provider",
                    "password_hash -> hashed_password",
                    "is_email_verified -> is_verified",
                    "100% schema alignment with zero column discrepancies."
                ]
            },
            {
                "title": "Table 'scans' Mapping",
                "bullets": [
                    "Database Column -> Model Attribute",
                    "scan_id (PK) -> id",
                    "scan_channel -> channel",
                    "input_text -> raw_input",
                    "scam_category -> detected_category",
                    "message_language -> detected_language",
                    "email_header_report -> header_analysis",
                    "link_reports -> link_analysis",
                    "risk_factors -> shap_explanations"
                ]
            },
            {
                "title": "Relational Integrity Verification",
                "bullets": [
                    "Strict Foreign Key Enforcement: scans.user_id references users.user_id with ON DELETE CASCADE.",
                    "Data Transfer Object Consistency: FastAPI Pydantic schemas map database rows directly to JSON payloads.",
                    "Full Audit Compliance: Every saved scan record tracks timestamps and author identity."
                ]
            }
        ],
        "Slide 17 demonstrates the architectural alignment between database column names and Python SQLAlchemy model attributes. We achieve 100% relational integrity with strict foreign key constraints."
    )

    # Helper for 2-screenshot slides
    def create_two_screenshot_slide(slide_num, title, category, shot1, title1, url1, shot2, title2, url2, notes):
        s = prs.slides.add_slide(blank_layout)
        set_slide_background(s)
        add_header(s, title, category)
        add_footer(s, slide_num)

        p1 = os.path.join(SHOTS_DIR, shot1)
        p2 = os.path.join(SHOTS_DIR, shot2)

        # Left screenshot card
        if os.path.exists(p1):
            s.shapes.add_picture(p1, Inches(0.8), Inches(1.4), width=Inches(5.6))
        c1 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.0), Inches(5.6), Inches(1.6))
        c1.fill.solid()
        c1.fill.fore_color.rgb = COLOR_CARD_BG
        c1.line.color.rgb = COLOR_CARD_BORDER
        tf1 = c1.text_frame
        tf1.margin_left = Inches(0.15)
        tf1.margin_top = Inches(0.1)
        p = tf1.paragraphs[0]
        p.text = title1
        p.font.name = "Segoe UI"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY_BAR
        p_u = tf1.add_paragraph()
        p_u.text = f"URL: {url1}"
        p_u.font.name = "Consolas"
        p_u.font.size = Pt(9.5)
        p_u.font.color.rgb = COLOR_ACCENT_BLUE

        # Right screenshot card
        if os.path.exists(p2):
            s.shapes.add_picture(p2, Inches(6.9), Inches(1.4), width=Inches(5.6))
        c2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.9), Inches(5.0), Inches(5.6), Inches(1.6))
        c2.fill.solid()
        c2.fill.fore_color.rgb = COLOR_CARD_BG
        c2.line.color.rgb = COLOR_CARD_BORDER
        tf2 = c2.text_frame
        tf2.margin_left = Inches(0.15)
        tf2.margin_top = Inches(0.1)
        p = tf2.paragraphs[0]
        p.text = title2
        p.font.name = "Segoe UI"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY_BAR
        p_u = tf2.add_paragraph()
        p_u.text = f"URL: {url2}"
        p_u.font.name = "Consolas"
        p_u.font.size = Pt(9.5)
        p_u.font.color.rgb = COLOR_ACCENT_BLUE

        add_speaker_notes(s, notes)
        return s

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 18: ADMIN SIDE — SWAGGER DOCS & USERS
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        18, "Admin Console: Interactive API Docs & User Directory", "Live Application Screenshots",
        "fig_7_1_admin_docs.png", "Figure 7.1.1: FastAPI Interactive API Documentation (Swagger UI)", "http://localhost:8500/docs",
        "fig_7_1_admin_users.png", "Figure 7.1.2: Administrative User Account Directory", "http://localhost:8500/admin/users",
        "Slide 18 shows the administrative console. On the left, FastAPI's Swagger UI documents all authentication, scanning, and reporting endpoints. On the right, the administrative user directory displays registered accounts."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 19: ADMIN SIDE — SCANS & STATS
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        19, "Admin Console: Scans Directory & Global Telemetry", "Live Application Screenshots",
        "fig_7_1_admin_scans.png", "Figure 7.1.3: Administrative Threat Scans Directory", "http://localhost:8500/admin/scans",
        "fig_7_1_admin_stats.png", "Figure 7.1.4: Administrative Telemetry & Threat Metrics", "http://localhost:8500/admin/stats",
        "Slide 19 displays the scans ledger and global statistics. Every evaluated threat is logged with score and risk tier. The telemetry endpoint aggregates database health and active scan volume."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 20: ADMIN SIDE — SCAN DETAIL & ANALYST FILTER
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        20, "Admin Console: Deep Forensics & User Query Filtering", "Live Application Screenshots",
        "fig_7_1_admin_scan_detail.png", "Figure 7.1.5: Detailed Forensic Audit Record (SMS Inspection)", "http://localhost:8500/admin/scan/scn_sample_sms",
        "fig_7_1_admin_user_scans.png", "Figure 7.1.6: User Scans Filtered by Security Analyst", "http://localhost:8500/admin/user/Security%20Analyst/scans",
        "Slide 20 highlights detailed forensics. Figure 7.1.5 shows the raw forensic breakdown of sample SMS scn_sample_sms. Figure 7.1.6 demonstrates administrative filtering of scans performed by the Security Analyst account."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 21: CLIENT SIDE — LOGIN & DASHBOARD
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        21, "Client Side: Secure Sign-In & Executive Dashboard", "Live Application Screenshots",
        "fig_7_2_client_login.png", "Figure 7.2.1: Client Authentication Portal (Sign-In Modal)", "http://localhost:5200/login",
        "fig_7_2_client_dashboard.png", "Figure 7.2.2: Threat Intelligence Executive Dashboard", "http://localhost:5200/dashboard",
        "Slide 21 shows the client interface. Figure 7.2.1 displays the secure sign-in portal supporting password, OTP, and Google auth. Figure 7.2.2 shows the executive dashboard summarizing threat posture and active metrics."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 22: CLIENT SIDE — INGESTION CONSOLE & VERDICT REVEAL
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        22, "Client Side: Threat Ingestion & Staged Verdict Reveal", "Live Application Screenshots",
        "fig_7_2_client_scan_input.png", "Figure 7.2.3: Multi-Channel Threat Input Console", "http://localhost:5200/scan",
        "fig_7_2_client_staged_verdict.png", "Figure 7.2.4: Staged Security Verdict Reveal (Score 88.5)", "http://localhost:5200/scan",
        "Slide 22 shows the scanning workflow. Analysts select the channel (SMS, Email, QR, WhatsApp) and submit input. The staged verdict reveal immediately highlights the 88.5/100 score and Critical Risk badge."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 23: CLIENT SIDE — EXPLAINABLE AI & LINK FORENSICS
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        23, "Client Side: Explainable Risk Factors & Link Forensics", "Live Application Screenshots",
        "fig_7_2_client_evidence_breakdown.png", "Figure 7.2.5: Plain-Language Evidence & Risk Factors Breakdown", "http://localhost:5200/scan",
        "fig_7_2_client_link_forensics.png", "Figure 7.2.6: Live Domain Age & Link Forensics View", "http://localhost:5200/scan",
        "Slide 23 presents our explainable AI feature attribution. Instead of opaque probabilities, users see plain-language clues: brand-new website registered 4 days ago, urgent banking warning, and .top TLD."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 24: CLIENT SIDE — EMAIL HEADERS & QR CODE QUISHING
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        24, "Client Side: Email Header Inspection & QR Quishing", "Live Application Screenshots",
        "fig_7_2_client_email_headers.png", "Figure 7.2.7: Email Header Spoofing & Authentication Inspection", "http://localhost:5200/scan",
        "fig_7_2_client_qr_matrix.png", "Figure 7.2.8: Quishing QR Code Matrix Detection", "http://localhost:5200/scan",
        "Slide 24 covers advanced channels. Figure 7.2.7 reveals email SPF and DMARC failures with sender return-path spoofing. Figure 7.2.8 illustrates optical QR matrix extraction and suspicious URL destination analysis."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 25: CLIENT SIDE — AI COPILOT & BROWSER EXTENSIONS
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        25, "Client Side: Offline AI Security Copilot & Gmail Extension", "Live Application Screenshots",
        "fig_7_2_client_ai_copilot.png", "Figure 7.2.9: Offline AI Security Copilot (Ollama LLM)", "http://localhost:5200/assistant",
        "fig_7_2_client_gmail_badge.png", "Figure 7.2.13: Live Gmail In-Inbox Inline Threat Detection Banner", "https://mail.google.com/mail/u/0/#inbox",
        "Slide 25 features our offline AI Copilot providing remediation guidance via Ollama Llama 3.1, alongside our Chrome extension injecting inline Critical threat banners directly inside the Gmail inbox."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 26: REPORTS & MODEL BENCHMARKS
    # ─────────────────────────────────────────────────────────────────────────
    create_two_screenshot_slide(
        26, "Reporting & Evaluation: Audit Reports & ML Benchmarks", "System Verification",
        "fig_7_3_report_pdf.png", "Figure 7.3.1: Exported Forensic Incident Report (PDF)", "file:///.../sample_report.pdf",
        "fig_7_3_report_excel.png", "Figure 7.3.2: Incident Audit Ledger (Real Microsoft Excel)", "file:///.../sample_report.xlsx",
        "Slide 26 demonstrates official reporting. Figure 7.3.1 shows the synthesized PDF incident assessment. Figure 7.3.2 shows the structured Excel audit spreadsheet opened in genuine Microsoft Excel."
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SLIDE 27: CONCLUSION & REFERENCES
    # ─────────────────────────────────────────────────────────────────────────
    s27 = prs.slides.add_slide(blank_layout)
    set_slide_background(s27, COLOR_DARK_BG)

    tb_end = s27.shapes.add_textbox(Inches(1.0), Inches(0.8), Inches(11.333), Inches(1.2))
    tf_e = tb_end.text_frame
    p_e1 = tf_e.paragraphs[0]
    p_e1.alignment = PP_ALIGN.CENTER
    p_e1.text = "THREATSCAN AI: CONCLUSION & SUMMARY"
    p_e1.font.name = "Segoe UI"
    p_e1.font.size = Pt(24)
    p_e1.font.bold = True
    p_e1.font.color.rgb = RGBColor(147, 197, 253)

    # 3 Conclusion Cards
    cards_c = [
        {
            "title": "What Was Delivered",
            "bullets": [
                "Unified multi-channel threat detection across Email, SMS, WhatsApp, and QR codes.",
                "Zero-day domain detection catching malicious links (< 14 days) before static blacklists.",
                "Explainable AI translating mathematical weights into clear plain-English clues.",
                "Offline AI Copilot via local Ollama LLM for private, contextual incident remediation."
            ]
        },
        {
            "title": "Planned Future Work",
            "bullets": [
                "Mobile OCR Integration — Instant scanning of WhatsApp and Telegram chat screenshots.",
                "Community Threat Feed Sync — Collaborative export of zero-day indicators to STIX/TAXII.",
                "Audio Vishing Transcription — Real-time speech-to-text analysis for phone call fraud.",
                "Enterprise SIEM Forwarders — Direct telemetry streaming to Splunk and Microsoft Sentinel."
            ]
        },
        {
            "title": "Academic References (IEEE)",
            "bullets": [
                "[1] A. K. Jain & B. B. Gupta, Telecomm. Systems, 2018.",
                "[2] T. Chen & C. Guestrin, XGBoost (ACM SIGKDD), 2016.",
                "[3] S. H. Silva & P. Najafirad, Explainable AI, IEEE Access, 2020.",
                "[4] IETF RFC 7482 (RDAP Query Protocols), 2015.",
                "[5] IETF RFC 6376 (DKIM), RFC 7208 (SPF), RFC 7489 (DMARC)."
            ]
        }
    ]

    for idx, c in enumerate(cards_c):
        card = s27.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8 + idx * 3.9), Inches(2.2), Inches(3.7), Inches(4.3))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(30, 41, 59)
        card.line.color.rgb = RGBColor(51, 65, 85)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.2)
        tf.margin_top = Inches(0.2)
        p = tf.paragraphs[0]
        p.text = c["title"]
        p.font.name = "Segoe UI"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = RGBColor(147, 197, 253)
        for b in c["bullets"]:
            pb = tf.add_paragraph()
            pb.text = "• " + b
            pb.font.name = "Segoe UI"
            pb.font.size = Pt(10.5)
            pb.font.color.rgb = COLOR_WHITE
            pb.space_after = Pt(4)

    # Thank you footer
    tb_ty = s27.shapes.add_textbox(Inches(1.0), Inches(6.6), Inches(11.333), Inches(0.6))
    tf_ty = tb_ty.text_frame
    p_ty = tf_ty.paragraphs[0]
    p_ty.alignment = PP_ALIGN.CENTER
    p_ty.text = "Thank You! Questions & Discussion Welcomed."
    p_ty.font.name = "Segoe UI"
    p_ty.font.size = Pt(16)
    p_ty.font.bold = True
    p_ty.font.color.rgb = COLOR_WHITE

    add_speaker_notes(s27, "In conclusion, ThreatScan AI successfully bridges multi-channel phishing blind spots through live RDAP domain intelligence, explainable ML, and private on-device LLM reasoning. Thank you, and we welcome your questions.")

    prs.save(OUTPUT_PPTX)
    print(f"\n[PPTX] Successfully generated {OUTPUT_PPTX} (27 slides, 16:9 widescreen)!")

if __name__ == "__main__":
    build_presentation()
