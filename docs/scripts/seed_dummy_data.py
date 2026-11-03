"""
Seed ThreatScan AI Database with Clean Dummy Account & Consistent SMS Scan
Zero personal Gmail, zero OTPs, zero visible passwords.
Updated with renamed database column names:
users: user_id, email, full_name, login_method, password_hash, is_email_verified, created_at
scans: scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category,
       message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
"""

import os
import sys
import json
import sqlite3
import datetime

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
DB_PATH = os.path.join(BACKEND_DIR, "threatscan.db")

def seed_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create tables if not exist using new schema column names
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id VARCHAR(36) PRIMARY KEY,
        email VARCHAR(100) UNIQUE,
        full_name VARCHAR(100),
        login_method VARCHAR(20),
        password_hash VARCHAR(255),
        user_role VARCHAR(20) DEFAULT 'analyst',
        is_email_verified BOOLEAN,
        created_at DATETIME
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS scans (
        scan_id VARCHAR(36) PRIMARY KEY,
        user_id VARCHAR(36),
        scan_channel VARCHAR(20),
        input_text TEXT,
        risk_score FLOAT,
        risk_tier VARCHAR(20),
        scam_category VARCHAR(50),
        message_language VARCHAR,
        email_header_report JSON,
        link_reports JSON,
        risk_factors JSON,
        qr_decoded_url VARCHAR,
        scanned_at DATETIME,
        FOREIGN KEY(user_id) REFERENCES users(user_id)
    )
    """)

    # 1. Admin user
    cur.execute("DELETE FROM users WHERE user_id IN ('admin_01', 'usr_dummy_analyst')")
    now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    # Valid bcrypt hash for 'Password@123'
    analyst_hash = "$2b$12$Pd8heOzcxvD/wvPdkeMc9uQPhpw5pc15CSag9TC/QIr/J/Iy03bKe"
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")

    cur.execute("""
    INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ("admin_01", admin_email, "System Administrator", "email", "$2b$12$dummyhashforadmin", "admin", 1, now))

    # 2. Dummy Student / Security Analyst user
    cur.execute("""
    INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ("usr_dummy_analyst", "analyst@threatscan.ai", "Security Analyst", "email", analyst_hash, "analyst", 1, now))

    # 3. Clean Phishing SMS Scan Sample (used across all figures and reports)
    cur.execute("DELETE FROM scans WHERE scan_id = 'scn_sample_sms'")
    
    sms_raw = "Dear SBI Customer, your YONO NetBanking account has been suspended due to incomplete KYC. Please verify immediately at http://sbi-kyc-verify-portal.top/update to avoid permanent account block."
    
    sms_links = [
        {
            "url": "http://sbi-kyc-verify-portal.top/update",
            "domain": "sbi-kyc-verify-portal.top",
            "domain_age_days": 4,
            "domain_age_verified": True,
            "entropy": 3.92,
            "is_shortener": False,
            "suspicious_tld": True,
            "mismatch": False,
            "impersonated_brand": "State Bank of India (SBI)",
            "risk_contribution": "Zero-Day Domain (< 14 days old), Suspicious .top TLD, Impersonated Brand (SBI)"
        }
    ]

    sms_clues = [
        {
            "feature_name": "🚨 Brand New Website (< 14 Days Old)",
            "impact_direction": "increases_risk",
            "plain_text": "The destination website was registered only 4 days ago. Attackers register fresh domains immediately before launching scams to bypass reputation blocklists.",
            "weight": 35.0
        },
        {
            "feature_name": "🚨 Urgent Warning Combined with Link",
            "impact_direction": "increases_risk",
            "plain_text": "The message pairs an urgent banking suspension threat with an unverified external hyperlink. This is the primary social engineering pattern used in smishing fraud.",
            "weight": 25.0
        },
        {
            "feature_name": "⚠️ High-Risk Domain Extension (.top)",
            "impact_direction": "increases_risk",
            "plain_text": "The link uses the .top generic top-level domain, frequently associated with disposable phishing campaigns due to low acquisition cost.",
            "weight": 20.0
        },
        {
            "feature_name": "⚠️ Urgent High-Pressure Phrasing (KYC / Bank Alarm)",
            "impact_direction": "increases_risk",
            "plain_text": "The text contains high-pressure phrases like 'suspended' and 'verify immediately', designed to provoke panic and prevent cautious inspection.",
            "weight": 18.5
        }
    ]

    cur.execute("""
    INSERT INTO scans (
        scan_id, user_id, scan_channel, input_text, risk_score, risk_tier,
        scam_category, message_language, email_header_report,
        link_reports, risk_factors, qr_decoded_url, scanned_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "scn_sample_sms",
        "usr_dummy_analyst",
        "sms",
        sms_raw,
        88.5,
        "Critical",
        "OTP / KYC Theft Attempt",
        "English",
        json.dumps({}),
        json.dumps(sms_links),
        json.dumps(sms_clues),
        None,
        now
    ))

    # Add 4 additional consistent history records with 100% matched score and tier logic
    additional_scans = [
        ("scn_hist_001", "usr_dummy_analyst", "email", "URGENT: Payroll direct deposit failure. Re-enter NetBanking credentials.", 92.0, "Critical", "Banking Credential Theft", "English"),
        ("scn_hist_002", "usr_dummy_analyst", "whatsapp", "Electricity power cut tonight at 9:30 PM due to unpaid bill. Pay immediately.", 74.0, "High", "Electricity Bill Scam", "Hindi (Hinglish)"),
        ("scn_hist_003", "usr_dummy_analyst", "qr", "Scanned parking lot payment QR code pointing to external payment gateway.", 42.0, "Medium", "Suspicious Payment Portal", "English"),
        ("scn_hist_004", "usr_dummy_analyst", "email", "Your monthly broadband e-statement for October is ready for download.", 12.0, "Low", "Routine Billing / Safe", "English"),
    ]

    for sid, uid, ch, raw, score, tier, cat, lang in additional_scans:
        cur.execute("DELETE FROM scans WHERE scan_id = ?", (sid,))
        cur.execute("""
        INSERT INTO scans (
            scan_id, user_id, scan_channel, input_text, risk_score, risk_tier,
            scam_category, message_language, email_header_report,
            link_reports, risk_factors, qr_decoded_url, scanned_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sid, uid, ch, raw, score, tier, cat, lang,
            json.dumps({}), json.dumps([]), json.dumps([]), None, now
        ))

    conn.commit()
    conn.close()
    print("[DB] Dummy users and scans successfully seeded with updated schema!")

if __name__ == "__main__":
    seed_db()
