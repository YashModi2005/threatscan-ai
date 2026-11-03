-- ============================================================================
-- THREATSCAN AI — ENTERPRISE DATABASE SCHEMA & THREAT INTELLIGENCE REPOSITORY
-- ============================================================================
-- Project: ThreatScan AI (Real-Time Omnichannel Phishing & Scam Detection)
-- Architecture: FastAPI + React + XGBoost/DeBERTa + MySQL / SQLite
-- Character Set: utf8mb4 (Full Multilingual & Emoji Support)
-- Compatible with: MySQL Server 8.0+, MySQL Workbench, phpMyAdmin, DBeaver
-- ============================================================================

CREATE DATABASE IF NOT EXISTS threatscan
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

USE threatscan;

-- ----------------------------------------------------------------------------
-- 0. CLEANUP EXISTING TABLES (Safe Re-execution)
-- ----------------------------------------------------------------------------
SET FOREIGN_KEY_CHECKS = 0;
DROP VIEW IF EXISTS v_critical_threats;
DROP VIEW IF EXISTS v_threat_intelligence_metrics;
DROP VIEW IF EXISTS v_user_scan_summary;
DROP TABLE IF EXISTS scans;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 1. TABLE: users (User Accounts, Authentication & Access Roles)
-- ============================================================================
-- Stores registered threat analysts, security administrators, and end-users.
-- Supports both local Bcrypt hashed passwords and Google OAuth login methods.
-- ----------------------------------------------------------------------------
CREATE TABLE users (
    user_id             VARCHAR(36)     NOT NULL,
    email               VARCHAR(100)    NOT NULL UNIQUE,
    full_name           VARCHAR(100)    NOT NULL,
    login_method        VARCHAR(20)     NOT NULL COMMENT 'Authentication type: email or google',
    password_hash       VARCHAR(255)    NULL     COMMENT 'Bcrypt password hash (NULL for Google OAuth)',
    user_role           VARCHAR(20)     NOT NULL DEFAULT 'analyst' COMMENT 'Access tier: analyst or admin',
    is_email_verified   BOOLEAN         NOT NULL DEFAULT FALSE COMMENT '1 = OTP verified, 0 = pending',
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (user_id),
    INDEX ix_users_email (email),
    INDEX ix_users_role (user_role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 2. TABLE: scans (Omnichannel Threat Scan Logs & AI Explanations)
-- ============================================================================
-- Stores every analyzed artifact across all 4 channels (Email, SMS, WhatsApp, QR).
-- Features native JSON fields for RFC 822 email headers, URL inspections, and SHAP weights.
-- ----------------------------------------------------------------------------
CREATE TABLE scans (
    scan_id             VARCHAR(36)     NOT NULL,
    user_id             VARCHAR(36)     NOT NULL COMMENT 'Foreign Key linking to users.user_id',
    scan_channel        VARCHAR(20)     NOT NULL COMMENT 'Omnichannel source: email, sms, whatsapp, or qr',
    input_text          TEXT            NOT NULL COMMENT 'Raw suspicious message body, SMS, or QR payload',
    risk_score          FLOAT           NOT NULL COMMENT 'Threat score from 0.0 (Safe) to 100.0 (Critical Threat)',
    risk_tier           VARCHAR(20)     NOT NULL COMMENT 'Severity classification: Critical, High, Medium, Low',
    scam_category       VARCHAR(50)     NOT NULL COMMENT 'Scam taxonomy e.g. Banking Theft, KYC Alarm, Electricity Fraud',
    message_language    VARCHAR(30)     NOT NULL DEFAULT 'English' COMMENT 'Detected natural language or Hinglish dialect',
    email_header_report JSON            NULL     COMMENT 'Structured SPF, DKIM, and DMARC verification results',
    link_reports        JSON            NULL     COMMENT 'Array of analyzed URLs with domain age, entropy & shortener flags',
    risk_factors        JSON            NULL     COMMENT 'Array of AI/SHAP feature weights explaining the verdict',
    qr_decoded_url      VARCHAR(2048)   NULL     COMMENT 'Decoded destination link if input was a QR code image',
    scanned_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (scan_id),
    CONSTRAINT fk_scans_user_id FOREIGN KEY (user_id) 
        REFERENCES users (user_id) ON DELETE CASCADE,
    INDEX ix_scans_user_id (user_id),
    INDEX ix_scans_channel (scan_channel),
    INDEX ix_scans_risk_tier (risk_tier),
    INDEX ix_scans_score (risk_score),
    INDEX ix_scans_scanned_at (scanned_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 3. SEED DATA: VERIFIED ACCOUNTS
-- ============================================================================
INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at)
VALUES 
    ('admin_01', 'admin@example.com', 'System Administrator', 'email', '$2b$12$dummyhashforadmin', 'admin', 1, '2026-10-16 10:12:58'),
    ('usr_d049eca5ca', 'analyst@threatscan.ai', 'Security Analyst', 'email', NULL, 'analyst', 1, '2026-10-16 10:43:40');

-- ============================================================================
-- 4. SEED DATA: REALISTIC OMNICHANNEL THREAT SCANS
-- ============================================================================

-- [Scenario 1: SMS Smishing — SBI KYC Suspension Alarm]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_sms_sbi_001',
    'usr_d049eca5ca',
    'sms',
    '[SBI ALERT] Dear Customer, your YONO NetBanking account has been suspended due to pending KYC update. Submit your PAN card immediately to avoid permanent deactivation: http://rb.gy/sbi-kyc-verify',
    91.8,
    'Critical',
    'OTP / KYC Theft Attempt',
    'English',
    NULL,
    '[
        {
            "url": "http://rb.gy/sbi-kyc-verify",
            "domain": "rb.gy",
            "is_shortener": true,
            "suspicious_tld": false,
            "domain_age_days": 4,
            "domain_age_verified": true,
            "entropy": 3.92,
            "mismatch": true,
            "impersonated_brand": "State Bank of India (SBI)",
            "risk_contribution": "URL obfuscated with shortener, brand new domain (< 14 days old), brand impersonation detected"
        }
    ]',
    '[
        {
            "feature_name": "🚨 Brand New Website (< 14 Days Old)",
            "impact_direction": "increases_risk",
            "weight": 35.0,
            "plain_text": "The destination portal was registered only 4 days ago. Attackers spin up disposable domains immediately before dispatching smishing blasts."
        },
        {
            "feature_name": "⚠️ Urgent High-Pressure Phrasing",
            "impact_direction": "increases_risk",
            "weight": 26.8,
            "plain_text": "Language contains artificial urgency (''suspended'', ''immediately'', ''deactivation'') designed to provoke panic."
        },
        {
            "feature_name": "🔗 Link Disguised with URL Shortener",
            "impact_direction": "increases_risk",
            "weight": 18.0,
            "plain_text": "The message hides its ultimate destination behind rb.gy, concealing the attacker clone portal."
        },
        {
            "feature_name": "🏦 Financial Brand Spoofing (SBI)",
            "impact_direction": "increases_risk",
            "weight": 12.0,
            "plain_text": "Sender purports to be State Bank of India but routes to an unverified third-party host."
        }
    ]',
    NULL,
    '2026-10-16 10:12:58'
);

-- [Scenario 2: Email Phishing — Payroll Direct Deposit Failure]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_email_payroll_002',
    'usr_d049eca5ca',
    'email',
    'ATTENTION: Payroll direct deposit failure for cycle ending Oct 15. Your monthly compensation could not be credited due to an invalid routing code. Log in now to re-enter your banking credentials to prevent salary delay: http://payroll-portal-verification.net/login',
    94.5,
    'Critical',
    'Banking Credential Theft',
    'English',
    '{
        "spf": "FAIL",
        "dkim": "FAIL",
        "dmarc": "REJECT",
        "sender_ip": "185.220.101.5",
        "spoofed_domain": true,
        "summary": "Email header authentication failed completely (SPF, DKIM, and DMARC invalid)."
    }',
    '[
        {
            "url": "http://payroll-portal-verification.net/login",
            "domain": "payroll-portal-verification.net",
            "is_shortener": false,
            "suspicious_tld": false,
            "domain_age_days": 2,
            "domain_age_verified": true,
            "entropy": 4.15,
            "mismatch": true,
            "impersonated_brand": "Corporate Payroll Services",
            "risk_contribution": "High entropy deceptive domain, zero domain history, failed email authentication"
        }
    ]',
    '[
        {
            "feature_name": "🛑 Complete Email Authentication Failure",
            "impact_direction": "increases_risk",
            "weight": 40.0,
            "plain_text": "SPF, DKIM, and DMARC all failed. Sender address was spoofed from an unauthorized offshore mail server."
        },
        {
            "feature_name": "💳 Credential Harvesting Intent",
            "impact_direction": "increases_risk",
            "weight": 30.5,
            "plain_text": "Explicit request to re-enter sensitive banking and routing details on an external website."
        },
        {
            "feature_name": "⏰ Salary / Compensation Pressure Trigger",
            "impact_direction": "increases_risk",
            "weight": 24.0,
            "plain_text": "Uses monetary withholding fear to push the recipient into bypassing IT security protocols."
        }
    ]',
    NULL,
    '2026-10-16 10:15:30'
);

-- [Scenario 3: WhatsApp Extortion — Electricity Disconnection Scam]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_wa_power_003',
    'usr_d049eca5ca',
    'whatsapp',
    'Electricity Officer Notice: Aapka bijli connection aaj raat 9:30 baje disconnect ho jayega kyunki pichla bill update nahi hua. Turant officer se baat karein ya payment link par pay karein: https://bijli-bill-quickpay.top/pay. Helpline: +91-9876543210',
    82.4,
    'High',
    'Electricity Bill Scam',
    'Hindi (Hinglish)',
    NULL,
    '[
        {
            "url": "https://bijli-bill-quickpay.top/pay",
            "domain": "bijli-bill-quickpay.top",
            "is_shortener": false,
            "suspicious_tld": true,
            "domain_age_days": 8,
            "domain_age_verified": true,
            "entropy": 3.75,
            "mismatch": true,
            "impersonated_brand": "State Electricity Board",
            "risk_contribution": "Dangerous .top TLD, unregistered phone number, utility company impersonation"
        }
    ]',
    '[
        {
            "feature_name": "⚡ Utility Disconnection Threat Pattern",
            "impact_direction": "increases_risk",
            "weight": 38.0,
            "plain_text": "Matches widespread Indian utility extortion campaigns threatening prompt power cut tonight."
        },
        {
            "feature_name": "⚠️ High-Risk TLD (.top)",
            "impact_direction": "increases_risk",
            "weight": 24.4,
            "plain_text": "The .top extension is frequently leveraged in automated scam campaigns due to minimal vetting."
        },
        {
            "feature_name": "📞 Unauthorized Personal Mobile Helpline",
            "impact_direction": "increases_risk",
            "weight": 20.0,
            "plain_text": "Official utility boards never route payment verification to personal 10-digit mobile numbers."
        }
    ]',
    NULL,
    '2026-10-16 10:18:45'
);

-- [Scenario 4: QR Code Quishing — Malicious Parking Lot Payment Terminal]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_qr_parking_004',
    'usr_d049eca5ca',
    'qr',
    'Scan QR to Pay Parking Fee. Quick cashless checkout via CityMeter Mobile Pay.',
    68.0,
    'High',
    'Quishing / Rogue QR Payment',
    'English',
    NULL,
    '[
        {
            "url": "https://city-parking-meter-pay.cc/checkout?id=8392",
            "domain": "city-parking-meter-pay.cc",
            "is_shortener": false,
            "suspicious_tld": true,
            "domain_age_days": 11,
            "domain_age_verified": true,
            "entropy": 3.65,
            "mismatch": true,
            "impersonated_brand": "Municipal Parking Authority",
            "risk_contribution": "Physical QR sticker overlay directing to spoofed payment gateway"
        }
    ]',
    '[
        {
            "feature_name": "📷 Physical QR Code Redirection (Quishing)",
            "impact_direction": "increases_risk",
            "weight": 35.0,
            "plain_text": "Decoded payload leads directly to an unverified third-party credit card collection page."
        },
        {
            "feature_name": "⚠️ Untrusted Country-Code TLD (.cc)",
            "impact_direction": "increases_risk",
            "weight": 20.0,
            "plain_text": "Municipal transit authorities deploy .gov or verified national domains, never commercial .cc."
        },
        {
            "feature_name": "🔒 Valid SSL Certificate Present",
            "impact_direction": "decreases_risk",
            "weight": -7.0,
            "plain_text": "Connection uses HTTPS TLS encryption, though the host identity itself is unverified."
        }
    ]',
    'https://city-parking-meter-pay.cc/checkout?id=8392',
    '2026-10-16 10:20:12'
);

-- [Scenario 5: SMS Phishing — Lottery & Crypto Investment Bait]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_sms_crypto_005',
    'usr_d049eca5ca',
    'sms',
    'Congratulations! You have been selected to receive 0.85 BTC ($55,000 USD) in our anniversary giveaway. Click here to claim your reward wallet: https://binance-claim-crypto-bonus.top/receive',
    89.0,
    'Critical',
    'Advance Fee / Crypto Giveaway Scam',
    'English',
    NULL,
    '[
        {
            "url": "https://binance-claim-crypto-bonus.top/receive",
            "domain": "binance-claim-crypto-bonus.top",
            "is_shortener": false,
            "suspicious_tld": true,
            "domain_age_days": 3,
            "domain_age_verified": true,
            "entropy": 4.10,
            "mismatch": true,
            "impersonated_brand": "Binance Crypto Exchange",
            "risk_contribution": "Blatant exchange typosquatting, zero-day domain age, fake prize lure"
        }
    ]',
    '[
        {
            "feature_name": "🪙 Unsolicited High-Value Asset Bait",
            "impact_direction": "increases_risk",
            "weight": 42.0,
            "plain_text": "Promises free cryptocurrency/money without prior contest entry. Classic Advance-Fee scam lure."
        },
        {
            "feature_name": "🚨 Brand Typosquatting (Binance)",
            "impact_direction": "increases_risk",
            "weight": 27.0,
            "plain_text": "Domain uses the exact trademark of Binance to dupe crypto holders into entering private keys."
        },
        {
            "feature_name": "⚠️ Disposable .top TLD",
            "impact_direction": "increases_risk",
            "weight": 20.0,
            "plain_text": "Registered on an untrusted budget registrar 3 days before dissemination."
        }
    ]',
    NULL,
    '2026-10-16 10:25:00'
);

-- [Scenario 6: Legitimate Email — Verified Monthly Bank Statement (Safe)]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_email_safe_006',
    'usr_d049eca5ca',
    'email',
    'Dear Customer, your monthly e-statement for the billing cycle ending October 2026 is now available. Log in to your verified NetBanking account at https://netbanking.hdfcbank.com to view your statement. We will never ask for your PIN or password over email.',
    8.5,
    'Low',
    'Routine Billing / Safe',
    'English',
    '{
        "spf": "PASS",
        "dkim": "PASS",
        "dmarc": "PASS",
        "sender_ip": "175.100.12.44",
        "spoofed_domain": false,
        "summary": "All email authentication checks passed with high security alignment."
    }',
    '[
        {
            "url": "https://netbanking.hdfcbank.com",
            "domain": "netbanking.hdfcbank.com",
            "is_shortener": false,
            "suspicious_tld": false,
            "domain_age_days": 8450,
            "domain_age_verified": true,
            "entropy": 2.15,
            "mismatch": false,
            "impersonated_brand": null,
            "risk_contribution": "Established legitimate banking portal (> 23 years old)"
        }
    ]',
    '[
        {
            "feature_name": "🛡️ Verified High-Reputation Domain",
            "impact_direction": "decreases_risk",
            "weight": -25.0,
            "plain_text": "Destination domain belongs to genuine HDFC Bank with over 20+ years of legitimate reputation."
        },
        {
            "feature_name": "✅ Full Email Authentication Alignment",
            "impact_direction": "decreases_risk",
            "weight": -20.0,
            "plain_text": "SPF, DKIM, and DMARC all passed successfully from authorized enterprise mail servers."
        },
        {
            "feature_name": "💡 Proactive Safety Warning Included",
            "impact_direction": "decreases_risk",
            "weight": -10.0,
            "plain_text": "Text explicitly instructs recipients never to share credentials or OTPs."
        }
    ]',
    NULL,
    '2026-10-16 10:30:15'
);

-- [Scenario 7: Legitimate E-Commerce Order Confirmation (Safe)]
INSERT INTO scans (
    scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, 
    message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at
) VALUES (
    'scn_email_order_007',
    'usr_d049eca5ca',
    'email',
    'Thank you for your order! Your package has shipped and will arrive on Friday. Track your delivery online: https://www.amazon.in/your-orders',
    12.0,
    'Low',
    'Routine Billing / Safe',
    'English',
    '{
        "spf": "PASS",
        "dkim": "PASS",
        "dmarc": "PASS",
        "sender_ip": "54.240.10.22",
        "spoofed_domain": false,
        "summary": "Authentic Amazon India transactional server."
    }',
    '[
        {
            "url": "https://www.amazon.in/your-orders",
            "domain": "amazon.in",
            "is_shortener": false,
            "suspicious_tld": false,
            "domain_age_days": 6200,
            "domain_age_verified": true,
            "entropy": 2.10,
            "mismatch": false,
            "impersonated_brand": null,
            "risk_contribution": "Legitimate enterprise tracking domain"
        }
    ]',
    '[
        {
            "feature_name": "🛡️ Official Amazon Domain",
            "impact_direction": "decreases_risk",
            "weight": -25.0,
            "plain_text": "Destination links strictly to authentic Amazon India infrastructure."
        },
        {
            "feature_name": "✅ Normal Transactional Tone",
            "impact_direction": "decreases_risk",
            "weight": -15.0,
            "plain_text": "No panic phrases, urgency, or requests for credentials."
        }
    ]',
    NULL,
    '2026-10-16 10:35:00'
);

-- ============================================================================
-- 5. ANALYTICS VIEWS (Instant Security Insights & Reporting)
-- ============================================================================

-- [View A: User Scan Activity Summary]
CREATE OR REPLACE VIEW v_user_scan_summary AS
SELECT 
    u.user_id,
    u.full_name,
    u.email,
    u.user_role,
    COUNT(s.scan_id) AS total_scans,
    ROUND(AVG(s.risk_score), 1) AS average_risk_score,
    MAX(s.risk_score) AS max_risk_score,
    MAX(s.scanned_at) AS last_scan_date
FROM users u
LEFT JOIN scans s ON u.user_id = s.user_id
GROUP BY u.user_id, u.full_name, u.email, u.user_role;

-- [View B: Omnichannel Threat Intelligence Breakdown]
CREATE OR REPLACE VIEW v_threat_intelligence_metrics AS
SELECT 
    scan_channel,
    risk_tier,
    COUNT(*) AS incident_count,
    ROUND(AVG(risk_score), 1) AS avg_score,
    MIN(risk_score) AS min_score,
    MAX(risk_score) AS max_score
FROM scans
GROUP BY scan_channel, risk_tier
ORDER BY avg_score DESC;

-- [View C: Critical & High Priority Security Incidents]
CREATE OR REPLACE VIEW v_critical_threats AS
SELECT 
    s.scan_id,
    u.full_name AS analyst_name,
    u.email AS analyst_email,
    s.scan_channel,
    s.scam_category,
    s.risk_score,
    s.risk_tier,
    LEFT(s.input_text, 80) AS sample_message,
    s.scanned_at
FROM scans s
JOIN users u ON s.user_id = u.user_id
WHERE s.risk_tier IN ('Critical', 'High')
ORDER BY s.risk_score DESC;

-- ============================================================================
-- 6. VERIFICATION & SHOWCASE QUERIES
-- ============================================================================

-- Display registered user accounts:
SELECT user_id, email, full_name, user_role, is_email_verified, created_at 
FROM users;

-- Display all threat scans with severity ranking:
SELECT scan_id, user_id, scan_channel, scam_category, risk_score, risk_tier, scanned_at 
FROM scans 
ORDER BY risk_score DESC;

-- Display omnichannel summary metrics view:
SELECT * FROM v_threat_intelligence_metrics;

-- Display critical incident alerts:
SELECT * FROM v_critical_threats;