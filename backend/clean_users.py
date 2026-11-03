import sqlite3
import shutil
import os

db_path = os.path.join(os.path.dirname(__file__), "threatscan.db")
backup_db_path = r"C:\Users\yashu\OneDrive\Desktop\threatscan-ai-backup\backend\threatscan.db"

if not os.path.exists(db_path):
    print(f"Database file not found at: {db_path}")
    exit(0)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. Reassign scans from demo accounts to Yash (usr_2937b21dbb) if present
yash_id = "usr_2937b21dbb"
demo_ids = ("usr_demo123", "usr_9c36aa2b52", "usr_8550cd21c1", "usr_657ba2dc94")

cursor.execute(
    "UPDATE scans SET user_id=? WHERE user_id IN (?, ?, ?, ?)",
    (yash_id, *demo_ids)
)

# 2. Delete test accounts by email
accounts_to_delete = [
    "demo.user@gmail.com",
    "test_user_otp_99@example.com",
]

for acc in accounts_to_delete:
    cursor.execute("DELETE FROM users WHERE email=?", (acc,))

conn.commit()

# Print remaining users with updated column names
cursor.execute("SELECT user_id, email, full_name, login_method, is_email_verified, created_at FROM users")
remaining = cursor.fetchall()
print("=== REMAINING REGISTERED USERS ===")
for r in remaining:
    cursor.execute("SELECT count(*) FROM scans WHERE user_id=?", (r[0],))
    cnt = cursor.fetchone()[0]
    print(f"User: {r[1]} ({r[2]}) | ID: {r[0]} | Scans: {cnt}")

conn.close()

# Sync to Desktop backup if directory exists
if os.path.exists(os.path.dirname(backup_db_path)):
    shutil.copy2(db_path, backup_db_path)
    print("Cleaned database synced to Desktop Backup successfully!")
