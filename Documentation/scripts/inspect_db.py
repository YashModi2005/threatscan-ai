import sqlite3
import os

db_path = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\backend\threatscan.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = c.fetchall()
print("Tables:", tables)
for t in tables:
    tname = t[0]
    c.execute(f"SELECT count(*) FROM {tname};")
    cnt = c.fetchone()[0]
    print(f"Table {tname}: {cnt} rows")

print("\nUsers:")
c.execute("SELECT user_id, email, full_name, user_role FROM users LIMIT 10;")
for row in c.fetchall():
    print(row)

print("\nRecent Scans:")
c.execute("SELECT scan_id, user_id, scan_channel, risk_score, risk_tier, scam_category FROM scans LIMIT 10;")
for row in c.fetchall():
    print(row)

conn.close()
