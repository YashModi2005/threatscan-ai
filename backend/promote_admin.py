"""
ThreatScan AI — Controlled Administrator Provisioning Script
Usage:
    python promote_admin.py <email_address>
    python promote_admin.py admin@threatscan.ai --create
"""

import sys
import os
import sqlite3
import uuid
import datetime

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BACKEND_DIR, "threatscan.db")

def promote_user(email: str, create_if_missing: bool = False, full_name: str = "ThreatScan Admin"):
    clean_email = email.strip().lower()
    if not clean_email:
        print("[ERROR] Email address cannot be empty.")
        return False

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database not found at {DB_PATH}")
        return False

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT user_id, full_name, user_role FROM users WHERE lower(email) = ?", (clean_email,))
    user = c.fetchone()

    if user:
        user_id, name, current_role = user
        c.execute("UPDATE users SET user_role = 'admin' WHERE user_id = ?", (user_id,))
        conn.commit()
        print(f"[SUCCESS] User '{name}' ({clean_email}) has been promoted to 'admin' (User ID: {user_id}).")
        conn.close()
        return True
    else:
        if create_if_missing:
            new_id = f"usr_{uuid.uuid4().hex[:10]}"
            now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            c.execute(
                "INSERT INTO users (user_id, email, full_name, login_method, user_role, is_email_verified, created_at) "
                "VALUES (?, ?, ?, 'email', 'admin', 1, ?)",
                (new_id, clean_email, full_name, now)
            )
            conn.commit()
            print(f"[SUCCESS] Created new administrator '{full_name}' ({clean_email}) with 'admin' role (User ID: {new_id}).")
            conn.close()
            return True
        else:
            print(f"[NOTICE] No registered user found with email '{clean_email}'.")
            print("To create a new administrator account, pass the --create flag:")
            print(f"    python promote_admin.py {clean_email} --create")
            conn.close()
            return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_email = sys.argv[1]
        create_flag = "--create" in sys.argv
        promote_user(target_email, create_if_missing=create_flag)
    else:
        print("ThreatScan AI — Admin Role Provisioning")
        print("---------------------------------------")
        email_input = input("Enter email to promote to admin: ").strip()
        if email_input:
            promote_user(email_input, create_if_missing=True)
