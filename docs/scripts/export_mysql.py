import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'backend', 'threatscan.db')
target_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'threatscan_database.sql')
backup_path = "C:/Users/yashu/OneDrive/Desktop/threatscan-ai-backup/threatscan_database.sql"

conn = sqlite3.connect(db_path)
c = conn.cursor()

lines = []
lines.append("-- ================================================================")
lines.append("-- ThreatScan AI — MySQL Database Schema and Seed Data")
lines.append("-- Compatible with MySQL Workbench 8.0+ and MySQL Server")
lines.append("-- ================================================================")
lines.append("CREATE DATABASE IF NOT EXISTS threatscan;")
lines.append("USE threatscan;")
lines.append("")
lines.append("SET FOREIGN_KEY_CHECKS = 0;")
lines.append("DROP TABLE IF EXISTS scans;")
lines.append("DROP TABLE IF EXISTS users;")
lines.append("SET FOREIGN_KEY_CHECKS = 1;")
lines.append("")

# 1. USERS TABLE
lines.append("-- ----------------------------------------------------------------")
lines.append("-- Table: users (PK user_id)")
lines.append("-- ----------------------------------------------------------------")
lines.append("CREATE TABLE users (")
lines.append("    user_id VARCHAR(36) NOT NULL,")
lines.append("    email VARCHAR(100) NOT NULL UNIQUE,")
lines.append("    full_name VARCHAR(100) NOT NULL,")
lines.append("    login_method VARCHAR(20) NOT NULL,")
lines.append("    password_hash VARCHAR(255) NULL,")
lines.append("    user_role VARCHAR(20) NOT NULL DEFAULT 'analyst',")
lines.append("    is_email_verified BOOLEAN NOT NULL DEFAULT FALSE,")
lines.append("    created_at DATETIME NOT NULL,")
lines.append("    PRIMARY KEY (user_id)")
lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;")
lines.append("")

c.execute("SELECT user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at FROM users;")
for r in c.fetchall():
    u_id, em, fn, lm, ph, ur, ev, ca = r
    ph_val = f"'{ph}'" if ph else "NULL"
    fn_esc = fn.replace("'", "''")
    lines.append(f"INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at) VALUES ('{u_id}', '{em}', '{fn_esc}', '{lm}', {ph_val}, '{ur}', {int(bool(ev))}, '{ca}');")

lines.append("")

# 2. SCANS TABLE
lines.append("-- ----------------------------------------------------------------")
lines.append("-- Table: scans (PK scan_id, FK user_id -> users.user_id)")
lines.append("-- ----------------------------------------------------------------")
lines.append("CREATE TABLE scans (")
lines.append("    scan_id VARCHAR(36) NOT NULL,")
lines.append("    user_id VARCHAR(36) NOT NULL,")
lines.append("    scan_channel VARCHAR(20) NOT NULL,")
lines.append("    input_text TEXT NOT NULL,")
lines.append("    risk_score FLOAT NOT NULL,")
lines.append("    risk_tier VARCHAR(20) NOT NULL,")
lines.append("    scam_category VARCHAR(50) NOT NULL,")
lines.append("    message_language VARCHAR(30) NOT NULL,")
lines.append("    email_header_report JSON NULL,")
lines.append("    link_reports JSON NULL,")
lines.append("    risk_factors JSON NULL,")
lines.append("    qr_decoded_url VARCHAR(2048) NULL,")
lines.append("    scanned_at DATETIME NOT NULL,")
lines.append("    PRIMARY KEY (scan_id),")
lines.append("    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE")
lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;")
lines.append("")

c.execute("SELECT scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at FROM scans;")
for r in c.fetchall():
    sid, uid, sc, it, rs, rt, cat, lang, eh, lr, rf, qr, sat = r
    it_esc = it.replace("'", "''").replace("\\", "\\\\")
    eh_val = f"'{eh}'" if eh and eh != "null" else "NULL"
    lr_cleaned = lr.replace("'", "''") if lr and lr != "null" else None
    rf_cleaned = rf.replace("'", "''") if rf and rf != "null" else None
    lr_val = f"'{lr_cleaned}'" if lr_cleaned else "NULL"
    rf_val = f"'{rf_cleaned}'" if rf_cleaned else "NULL"
    qr_val = f"'{qr}'" if qr else "NULL"
    lines.append(f"INSERT INTO scans (scan_id, user_id, scan_channel, input_text, risk_score, risk_tier, scam_category, message_language, email_header_report, link_reports, risk_factors, qr_decoded_url, scanned_at) VALUES ('{sid}', '{uid}', '{sc}', '{it_esc}', {rs}, '{rt}', '{cat}', '{lang}', {eh_val}, {lr_val}, {rf_val}, {qr_val}, '{sat}');")

lines.append("")
lines.append("-- Verification queries:")
lines.append("SELECT COUNT(*) AS total_users FROM users;")
lines.append("SELECT COUNT(*) AS total_scans FROM scans;")

conn.close()

sql_content = "\n".join(lines)
with open(target_path, "w", encoding="utf-8") as f:
    f.write(sql_content)

try:
    with open(backup_path, "w", encoding="utf-8") as f:
        f.write(sql_content)
    print("Also updated backup at:", backup_path)
except Exception as e:
    print("Could not update desktop backup directly:", e)

print("Generated clean MySQL script at:", target_path)
