import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'backend', 'threatscan.db')

conn = sqlite3.connect(db_path)
c = conn.cursor()

# 1. Reassign all sample scans to user analyst@threatscan.ai
c.execute("UPDATE scans SET user_id = 'usr_d049eca5ca';")
print("Reassigned all scans to user_id 'usr_d049eca5ca' (analyst@threatscan.ai)")

# 2. Delete test/impostor users, keeping only admin and analyst
c.execute("DELETE FROM users WHERE user_id NOT IN ('admin_01', 'usr_d049eca5ca');")
conn.commit()

c.execute("SELECT user_id, email, full_name, user_role, is_email_verified FROM users;")
print("\nREMAINING USERS IN DATABASE:")
for r in c.fetchall():
    print(" ", r)

c.execute("SELECT scan_id, user_id, scam_category, risk_tier FROM scans LIMIT 3;")
print("\nSAMPLE SCANS NOW ASSIGNED TO:")
for r in c.fetchall():
    print(" ", r)

conn.close()
