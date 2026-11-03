import httpx
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Auto-detect whether backend is running on port 8500 or port 8000
BASE = "http://127.0.0.1:8500/api/v1"
for candidate in ["http://127.0.0.1:8500", "http://127.0.0.1:8000"]:
    try:
        r = httpx.get(f"{candidate}/docs", timeout=1.5)
        if r.status_code == 200 and ("Swagger UI" in r.text or "openapi" in r.text):
            BASE = f"{candidate}/api/v1"
            break
    except Exception:
        continue

print(f"Connecting to ThreatScan API at: {BASE}\n")

# Step 1: Authenticate via login or register
r = httpx.post(f"{BASE}/auth/login", json={"email": "analyst@threatscan.ai", "password": "Password@123"})
if r.status_code != 200:
    r = httpx.post(f"{BASE}/auth/register", json={
        "display_name": "Security Analyst",
        "email": "analyst@threatscan.ai",
        "password": "Password@123"
    })

data = r.json()
if "access_token" not in data:
    print("Authentication failed:", data)
    exit(1)

token = data['access_token']
print('Auth OK. user_id:', data.get('user_id'))

# Step 2: Submit scan - SMS smishing
r2 = httpx.post(
    f"{BASE}/scans",
    headers={'Authorization': 'Bearer ' + token},
    data={
        'channel': 'sms',
        'content': '[SBI ALERT] Dear Customer, your YONO Account is suspended due to pending KYC update. Submit PAN immediately: http://rb.gy/sbi-kyc-verify'
    },
    timeout=15.0
)
result = r2.json()
print('=== SCAN RESULT ===')
print('risk_tier:', result.get('risk_tier'))
print('risk_score:', result.get('risk_score'))
print('category:', result.get('detected_category'))
print('language:', result.get('detected_language'))
print('links found:', len(result.get('link_analysis', [])))
shap = result.get('shap_explanations', [])
print('risk factor explanations:', len(shap))
for s in shap:
    print('  -', s.get('feature_name'), '|', s.get('impact_direction'), '| weight:', s.get('weight'))

assert result.get('risk_tier') in ["Critical", "High"], f"Unexpected tier: {result.get('risk_tier')}"
print("\nSCAN VERIFICATION COMPLETED SUCCESSFULLY!")
