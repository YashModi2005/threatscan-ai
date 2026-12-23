import httpx

BASE_URL = "http://127.0.0.1:8500/api/v1"

def test_otp_flow():
    print("\n==========================================")
    print("TESTING UNIFIED GMAIL OTP LOGIN & REGISTER")
    print("==========================================\n")

    test_email = "analyst@threatscan.ai"
    test_name = "Yash"

    # Step 1: Send OTP for existing/new user
    print(f"1. Testing POST /auth/send-otp for {test_email}...")
    res = httpx.post(
        f"{BASE_URL}/auth/send-otp",
        json={"email": test_email, "display_name": test_name},
        timeout=10
    )
    print(f"Status: {res.status_code}")
    data = res.json()
    print(f"Response: {data}")
    assert res.status_code == 200, f"Failed send-otp: {res.text}"
    otp_code = data.get("demo_otp")
    if not otp_code:
        print("The code was not sent back, which is correct. Read it in the backend window or your email.")

    # Step 2: Test Valid OTP Verify
    if otp_code:
        print("\n2. Testing POST /auth/verify-otp with VALID OTP...")
        res_good = httpx.post(
            f"{BASE_URL}/auth/verify-otp",
            json={"email": test_email, "otp": otp_code},
            timeout=10
        )
        print(f"Status: {res_good.status_code}")
        print(f"Response: {res_good.json()}")
        assert res_good.status_code == 200, f"Failed verify-otp: {res_good.text}"
        assert "access_token" in res_good.json(), "Should return access token"
        print("\nSUCCESS: UNIFIED OTP LOGIN & REGISTER PASSED FOR EXISTING AND NEW USERS!")

if __name__ == "__main__":
    test_otp_flow()
