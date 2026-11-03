"""
Seed clean demo data for ThreatScan AI documentation screenshots.
Zero personal emails, zero personal names, zero sensitive credentials.
"""

import os
import json
import sqlite3
import datetime

BACKEND_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\backend"
DB_PATH = os.path.join(BACKEND_DIR, "threatscan.db")

def seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Clear existing data in working demo db
    cur.execute("DELETE FROM scans;")
    cur.execute("DELETE FROM users;")

    now = datetime.datetime.now(datetime.timezone.utc)
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # Bcrypt hash for 'Password@123'
    analyst_hash = "$2b$12$Pd8heOzcxvD/wvPdkeMc9uQPhpw5pc15CSag9TC/QIr/J/Iy03bKe"

    # 1. Admin user
    cur.execute("""
    INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ("usr_admin_01", "admin@threatscan.ai", "Security Administrator", "email", analyst_hash, "admin", 1, now_str))

    # 2. Security Analyst user
    analyst_id = "usr_analyst_01"
    cur.execute("""
    INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (analyst_id, "analyst@threatscan.ai", "Security Analyst", "email", analyst_hash, "analyst", 1, now_str))

    # 3. Primary Consistent Phishing SMS (used across verdict, evidence, links, and reports)
    sms_raw = "Dear SBI Customer, your YONO NetBanking account has been suspended due to incomplete KYC. Please verify immediately at http://sbi-kyc-verify-portal.top/update to avoid permanent account block."
    sms_links = [
        {
            "url": "http://sbi-kyc-verify-portal.top/update",
            "display_text": "http://sbi-kyc-verify-portal.top/update",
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
        analyst_id,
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
        now_str
    ))

    # 4. Email Scan with full SPF/DKIM/DMARC headers for Email Header Analysis figure
    email_raw = "From: State Bank Notice <alert@sbi-security-update.com>\nSubject: Immediate Action Required: Account Deactivation Notice\nTo: user@threatscan.ai\n\nYour online access will be terminated within 24 hours. Submit verification at http://sbi-security-update.com/login."
    email_headers = {
        "from_header": "alert@sbi-security-update.com",
        "reply_to": "attacker-dropzone@darknet-mail.cc",
        "return_path": "bounce@mailer-node-91.xyz",
        "spf_status": "fail",
        "dmarc_status": "fail",
        "received_hops": 4,
        "mismatches": [
            "Display name 'State Bank Notice' does not match domain 'sbi-security-update.com'",
            "Reply-To address 'attacker-dropzone@darknet-mail.cc' redirects replies away from From domain",
            "SPF authentication failed: sender IP is not permitted to send on behalf of domain",
            "DMARC policy failure: aligned authentication record missing"
        ]
    }
    email_links = [
        {
            "url": "http://sbi-security-update.com/login",
            "display_text": "http://sbi-security-update.com/login",
            "domain": "sbi-security-update.com",
            "domain_age_days": 2,
            "domain_age_verified": True,
            "entropy": 3.75,
            "is_shortener": False,
            "suspicious_tld": False,
            "mismatch": False,
            "impersonated_brand": "State Bank of India (SBI)",
            "risk_contribution": "Domain age 2 days, SPF failure, Display name spoofing"
        }
    ]
    email_clues = [
        {
            "feature_name": "🚨 Failed SPF & DMARC Authentication",
            "impact_direction": "increases_risk",
            "plain_text": "Both SPF and DMARC checks failed. The sender server is not authorized by the legitimate domain owner, indicating forged email headers.",
            "weight": 35.0
        },
        {
            "feature_name": "🚨 Mismatched Reply-To Dropzone",
            "impact_direction": "increases_risk",
            "plain_text": "Email replies are routed to a completely separate darknet mailbox instead of the purported sender address.",
            "weight": 30.0
        }
    ]

    cur.execute("""
    INSERT INTO scans (
        scan_id, user_id, scan_channel, input_text, risk_score, risk_tier,
        scam_category, message_language, email_header_report,
        link_reports, risk_factors, qr_decoded_url, scanned_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "scn_sample_email",
        analyst_id,
        "email",
        email_raw,
        92.0,
        "Critical",
        "Banking Credential Theft",
        "English",
        json.dumps(email_headers),
        json.dumps(email_links),
        json.dumps(email_clues),
        None,
        (now - datetime.timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    ))

    # 5. QR Scan with decoded URL
    qr_url = "http://quick-parking-meter-payment.top/pay?bay=248&amount=150"
    qr_links = [
        {
            "url": qr_url,
            "display_text": qr_url,
            "domain": "quick-parking-meter-payment.top",
            "domain_age_days": 6,
            "domain_age_verified": True,
            "entropy": 3.88,
            "is_shortener": False,
            "suspicious_tld": True,
            "mismatch": False,
            "impersonated_brand": "City Parking Authority",
            "risk_contribution": "Zero-day .top domain embedded in physical parking QR code sticker"
        }
    ]
    qr_clues = [
        {
            "feature_name": "🚨 Malicious QR Destination (Quishing)",
            "impact_direction": "increases_risk",
            "plain_text": "The decoded QR matrix redirects users to an unauthorized payment page hosted on an untrusted .top domain.",
            "weight": 35.0
        }
    ]

    cur.execute("""
    INSERT INTO scans (
        scan_id, user_id, scan_channel, input_text, risk_score, risk_tier,
        scam_category, message_language, email_header_report,
        link_reports, risk_factors, qr_decoded_url, scanned_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "scn_sample_qr",
        analyst_id,
        "qr",
        f"QR Code Matrix decoded to: {qr_url}",
        78.0,
        "High",
        "Quishing QR Payment Scam",
        "English",
        json.dumps({}),
        json.dumps(qr_links),
        json.dumps(qr_clues),
        qr_url,
        (now - datetime.timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")
    ))

    # 6. Additional diverse scans for History and Trends
    history_scans = [
        ("scn_hist_001", "whatsapp", "Electricity alert: Power cut tonight at 9:30 PM due to pending bill Rs 1450. Call officer at 9876543210 immediately.", 74.0, "High", "Electricity Bill Scam", "Hindi (Hinglish)", 1),
        ("scn_hist_002", "sms", "Part time work from home opportunity! Earn Rs 2500 daily by rating Google Maps hotels. Join telegram t.me/task_rewards_99", 68.0, "High", "Job / Task Fraud", "English", 2),
        ("scn_hist_003", "whatsapp", "Amazon Lucky Draw! You won iPhone 15 Pro. Claim your prize here: http://amazon-winner-claim.xyz/gift", 84.0, "High", "Lottery / Rewards Scam", "English", 3),
        ("scn_hist_004", "email", "Invoice INV-2026-8819 from Cloud Services Inc. is attached for your reference.", 14.0, "Low", "Routine Billing / Safe", "English", 4),
        ("scn_hist_005", "sms", "Your monthly Netflix membership has renewed successfully. Thank you for streaming with us.", 8.0, "Low", "Safe Notification", "English", 5),
        ("scn_hist_006", "whatsapp", "Namaste, SBI KYC update pending. Please click http://sbi-net-login.cc to link Aadhaar card today.", 89.0, "Critical", "OTP / KYC Theft Attempt", "Gujarati / English", 6),
        ("scn_hist_007", "qr", "Scanned restaurant tabletop menu pointing to https://order.delicious-bites.com/menu", 11.0, "Low", "Safe Menu Portal", "English", 7)
    ]

    for sid, ch, raw, score, tier, cat, lang, days_ago in history_scans:
        sdate = (now - datetime.timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("""
        INSERT INTO scans (
            scan_id, user_id, scan_channel, input_text, risk_score, risk_tier,
            scam_category, message_language, email_header_report,
            link_reports, risk_factors, qr_decoded_url, scanned_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sid, analyst_id, ch, raw, score, tier, cat, lang,
            json.dumps({}), json.dumps([]), json.dumps([]), None, sdate
        ))

    conn.commit()
    conn.close()
    print("Demo database successfully seeded with clean analyst account and 10 realistic scans!")

if __name__ == "__main__":
    seed()
