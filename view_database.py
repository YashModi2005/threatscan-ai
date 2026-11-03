import sqlite3
import os
import sys

# Ensure UTF-8 output encoding on Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Resolve database path (checks local dir, backend/ dir, or parent backend/ dir)
base_dir = os.path.dirname(os.path.abspath(__file__))
candidate_paths = [
    os.path.join(base_dir, "threatscan.db"),
    os.path.join(base_dir, "backend", "threatscan.db"),
    os.path.join(os.path.dirname(base_dir), "backend", "threatscan.db")
]

db_path = None
for p in candidate_paths:
    if os.path.exists(p):
        db_path = p
        break

if not db_path:
    db_path = os.path.join(base_dir, "backend", "threatscan.db")

def view_data():
    if not os.path.exists(db_path):
        print(f"Database file not found at: {db_path}")
        return

    print("=" * 80)
    print(f" [DATABASE INSPECTOR] File: {db_path}")
    print("=" * 80)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 1. VIEW USERS TABLE (New schema columns)
    print("\n[+] TABLE: users (User Credentials & Registered Accounts)")
    print("-" * 80)
    try:
        cursor.execute("SELECT user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("  [No registered users found yet in database]")
        else:
            for u in users:
                print(f"  * User ID:          {u['user_id']}")
                print(f"    Email:            {u['email']}")
                print(f"    Full Name:        {u['full_name']}")
                print(f"    Login Method:     {u['login_method']}")
                print(f"    Password Hash:    {u['password_hash']}")
                print(f"    User Role:        {u['user_role']}")
                print(f"    Is Email Verified:{bool(u['is_email_verified'])}")
                print(f"    Created At:       {u['created_at']}")
                print("  " + "-" * 76)
    except sqlite3.OperationalError as e:
        print(f"  [Error querying users table: {e}]")

    # 2. VIEW SCANS TABLE (New schema columns)
    print("\n[+] TABLE: scans (Historical Threat Scans & Verdict Logs)")
    print("-" * 80)
    try:
        cursor.execute("SELECT scan_id, user_id, scan_channel, risk_score, risk_tier, scam_category, message_language, input_text, scanned_at FROM scans ORDER BY scanned_at DESC LIMIT 10")
        scans = cursor.fetchall()

        if not scans:
            print("  [No scan records found yet in database]")
        else:
            for s in scans:
                print(f"  * Scan ID:       {s['scan_id']}")
                print(f"    User ID:       {s['user_id']}")
                print(f"    Channel:       {s['scan_channel'].upper()}")
                print(f"    Risk Score:    {s['risk_score']} / 100 ({s['risk_tier']})")
                print(f"    Scam Category: {s['scam_category']}")
                print(f"    Language:      {s['message_language']}")
                raw = str(s['input_text']).replace('\n', ' ')
                print(f"    Message:       {raw[:75]}..." if len(raw) > 75 else f"    Message:       {raw}")
                print(f"    Scanned At:    {s['scanned_at']}")
                print("  " + "-" * 76)
    except sqlite3.OperationalError as e:
        print(f"  [Error querying scans table: {e}]")

    conn.close()
    print("\n" + "=" * 80)

if __name__ == "__main__":
    view_data()
