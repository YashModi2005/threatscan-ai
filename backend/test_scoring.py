"""Scoring checks: links, messages, email headers and the model.

Run: python test_scoring.py   or   pytest test_scoring.py      (no server and no internet needed)
"""
import asyncio
import csv
import datetime
import json
import os
import time

import httpx

from app.schemas.scan import BenchmarkMetrics, LinkThreat
from app.services import url_engine as engine_module
from app.services.email_parser import email_parser
from app.services.message_signals import read_signals
from app.services.ml_fusion import ml_fusion
from app.services.text_classifier import text_classifier
from app.services.url_engine import URLEngineService
from app.services.url_features import FEATURE_NAMES, extract_features, impersonated_brand, is_official, parse_url
from app.services.url_ml_model import MODEL_METRICS, SCHEMA_PATH, predict_url_ml_risk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOW, MEDIUM_UP, HIGH_UP = ("Low",), ("Medium", "High", "Critical"), ("High", "Critical")


class FakeRegistry:
    """Stands in for httpx.AsyncClient, so no test needs the internet."""
    reply, calls = None, []

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def get(self, url):
        FakeRegistry.calls.append(url)
        if FakeRegistry.reply is None:
            raise httpx.ConnectError("offline")
        return httpx.Response(200, json=FakeRegistry.reply)


def scan(channel: str, text: str, registry_reply=None) -> dict:
    FakeRegistry.reply, FakeRegistry.calls = registry_reply, []
    engine_module.RDAP_CACHE.clear()
    real, engine_module.httpx.AsyncClient = engine_module.httpx.AsyncClient, FakeRegistry
    try:
        links = [asyncio.run(URLEngineService.analyze_url(i)) for i in URLEngineService.extract_urls(text)]
    finally:
        engine_module.httpx.AsyncClient = real
    if channel == "qr":
        category, probability = "QR Code / Direct Web Link", 0.0
    else:
        category, probability, _ = text_classifier.classify_text_intent(text)
    headers = email_parser.parse_raw_email(text) if channel == "email" else {}
    return {**ml_fusion.calculate_risk_fusion(channel, category, probability, headers, links), "links": links, "category": category}


def check(rows) -> None:
    wrong = []
    for channel, text, allowed in rows:
        result = scan(channel, text)
        if result["risk_tier"] not in allowed:
            wrong.append((text[:60], result["risk_score"], result["risk_tier"], read_signals(text).found))
    assert not wrong, wrong


# ── Domain age ──

def test_domain_age_is_real():
    registered = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=5, hours=1)
    reply = {"events": [{"eventAction": "registration", "eventDate": registered.isoformat().replace("+00:00", "Z")}]}
    result = scan("qr", "https://www.shop.fresh-site.co.in/a", reply)
    assert (result["links"][0]["domain_age_days"], result["links"][0]["domain_age_verified"]) == (5, True)
    assert FakeRegistry.calls == ["https://rdap.org/domain/fresh-site.co.in"], "must ask about the registered name"
    assert any("14 Days" in s["feature_name"] for s in result["shap_explanations"])


def test_domain_age_is_never_invented():
    for reply in (None, {}, {"events": [{"eventAction": "registration", "eventDate": "not a date"}]}):
        link = scan("qr", "http://some-new-site.xyz/", reply)["links"][0]
        assert link["domain_age_days"] is None and link["domain_age_verified"] is False
    old_scan = LinkThreat(url="http://a.xyz", domain="a.xyz", domain_age_days=7, risk_contribution="")
    assert old_scan.domain_age_days is None, "ages invented by older versions must not be shown"


# ── Links ──

def test_shorteners_and_brands_are_matched_exactly():
    for url in ("https://microsoft.com/a", "https://reddit.com/r/x", "https://www.pinterest.com/"):
        assert not scan("qr", url)["links"][0]["is_shortener"], url
    assert scan("qr", "https://t.co/abc")["links"][0]["is_shortener"]
    for real in ("https://www.amazon.in/x", "https://www.hdfcbank.com", "https://onlinesbi.sbi", "https://www.google.co.in/maps",
                 "https://pineapple.com", "https://busbies.com"):
        assert not impersonated_brand(parse_url(real)), real
    for fake, brand in (("http://sbi-kyc.xyz", "sbi"), ("http://paypal.com.secure-login.top", "paypal"), ("http://amaz0n-offers.com", "amazon")):
        assert impersonated_brand(parse_url(fake)) == brand


def test_official_sites_cannot_be_borrowed():
    assert is_official(parse_url("https://accounts.google.com/signin"))
    for url in ("http://google.com@evil.com/x", "https://docs.google.com/forms/d/1", "https://www.google.com/url?q=http://evil.com",
                "https://bucket.s3.amazonaws.com/login.html", "https://github.com.evil.top/login"):
        assert not is_official(parse_url(url)), url


def test_qr_and_link_levels():
    check([
        ("qr", "https://google.com", LOW),
        ("qr", "https://www.irctc.co.in/nget/train-search", LOW),
        ("qr", "upi://pay?pa=canteen.merchant@oksbi&pn=CampusCanteen&am=120.00&cu=INR", LOW),
        ("qr", "http://bank-login.example/verify", HIGH_UP),
        ("qr", "http://upi-refund.example/claim", MEDIUM_UP),
        ("qr", "http://prize-claim.example/pay-fee", MEDIUM_UP),
        ("qr", "https://free-gift-rewards.top/claim", MEDIUM_UP),
        ("qr", "https://sbi-kyc-update.xyz/login.html", HIGH_UP),
        ("qr", "http://sbi-security-patch.xyz/banking-update.apk", ("Critical",)),
    ])


# ── Messages ──

def test_normal_messages_are_low():
    check([(channel, text, LOW) for channel, text in [
        ("whatsapp", "Team lunch today at 1pm"),
        ("sms", "123456 is your OTP for transaction of Rs 500 at Amazon. Valid for 10 minutes. Do not share it with anyone. - HDFC Bank"),
        ("sms", "Dear customer, 902211 is the one-time password for INR 799 at Myntra. SBI never asks for your OTP."),
        ("sms", "Rs 1,250.00 debited from A/c XX4821 on 12-Dec to VPA grocer@upi. Not you? Call 18001234 - ICICI Bank"),
        ("sms", "Your electricity bill of Rs 940 is due on 20 Dec. Pay on the official app or at any office."),
        ("sms", "Your parcel arrives today. Please pay Rs 450 cash on delivery."),
        ("email", "Your invoice from GitHub for December is ready. View it at https://github.com/settings/billing"),
        ("whatsapp", "Can you send me the notes for the DBMS exam? It is urgent, the test is tomorrow"),
        ("whatsapp", "कल सुबह 9 बजे क्लास है, समय पर आ जाना"),
        ("whatsapp", "કાલે આપણે ફિલ્મ જોવા જઈશું? ટિકિટ હું લઈ લઈશ"),
        ("whatsapp", "Kal lunch pe milte hain, tum kab free ho?"),
    ]])


def test_scams_are_high():
    check([(channel, text, HIGH_UP) for channel, text in [
        ("sms", "Pay Rs 5 for your parcel"),
        ("sms", "SBI: Your KYC is pending. Update now http://sbi-kyc-update.xyz/verify or your account will be blocked today"),
        ("email", "From: CEO <ceo@mail.example>\nSubject: Payment\n\nI need you to transfer Rs 50,000 to this account now. Keep it confidential."),
        ("email", "Are you at your desk? I am in a meeting and cannot talk. Buy 5 gift cards and send me the codes."),
        ("sms", "Dear user your SIM will be blocked in 24 hours. Call 9876543210 and tell the verification code to our officer."),
        ("sms", "Do not share this OTP with anyone except our bank officer. Send the OTP now."),
        ("whatsapp", "Congratulations! You won Rs 25 lakh in KBC lottery. Send Rs 5000 processing fee to claim your prize."),
        ("whatsapp", "Bhai mera UPI kaam nahi kar raha, 6 digit code aaya hoga tumhare phone par, turant bhejo"),
        ("sms", "आपका बैंक खाता आज बंद हो जाएगा। केवाईसी अपडेट करने के लिए लिंक खोलें http://kyc-bank.online/update"),
        ("whatsapp", "તમારું એકાઉન્ટ બ્લોક થશે. તમારા ફોન પર આવેલો OTP અમને તરત મોકલો."),
        ("sms", "Download AnyDesk and share the 9 digit code with our bank executive to receive your refund"),
    ]])


def test_the_project_test_messages():
    """Every labelled example in Scam_Email_SMS_WhatsApp_Test_Dataset.txt."""
    with open(os.path.join(ROOT, "Scam_Email_SMS_WhatsApp_Test_Dataset.txt"), encoding="utf-8") as f:
        blocks = f.read().split("\n[")[1:]
    allowed = {"LOW": LOW, "MEDIUM": MEDIUM_UP, "HIGH": HIGH_UP, "VERY-HIGH": HIGH_UP}
    rows = []
    for block in blocks:
        title, rest = block.split("\n", 1)
        if "Expected label" not in rest:
            continue
        level = title.split("]")[0].rsplit("-", 1)[0]
        text = rest.split("Expected label")[0].replace("Message:\n", "").strip()
        rows.append((title.split("]")[1].split("|")[0].strip().lower(), text, allowed[level]))
    assert len(rows) == 15, len(rows)
    check(rows)


def test_hostile_text_stays_fast():
    for piece in ("pay ", "otp ", "share otp ", "never asks ", "शेयर ", "verify a-", "call 9", "won "):
        start = time.perf_counter()
        text_classifier.classify_text_intent((piece * 100_000)[:100_000])
        assert time.perf_counter() - start < 5, piece


# ── Email headers ──

def test_sender_checks():
    def parse(results, body="", extra=""):
        return email_parser.parse_raw_email(f"From: a@shop.com\n{extra}Authentication-Results: mx; {results}\nSubject: x\n\n{body}")

    failed = parse("spf=fail; dkim=pass")
    assert failed["spf_status"] == "FAIL", "'dkim=pass' must not hide 'spf=fail'"
    assert parse("spf=pass; dmarc=fail")["dmarc_status"] == "FAIL"
    assert not parse("spf=softfail; dmarc=pass")["mismatches"], "forwarded mail that passes DMARC is fine"
    assert not parse("spf=pass", extra="Return-Path: <bounce@mail.shop.com>\n")["mismatches"], "same owner"
    assert not parse("spf=pass", body="Reply-To: x@other.com")["mismatches"], "body text is not a header"
    boss = scan("email", "From: Boss <boss@company.example>\nReply-To: b@mail.example\nAuthentication-Results: mx; spf=fail; dkim=pass\n\n"
                         "Please send the payment to the new vendor today.")
    assert boss["risk_tier"] in HIGH_UP


# ── Model ──

def test_live_app_matches_the_published_score():
    """The number on the ML Benchmarks page must be what the running app achieves on the same test links."""
    with open(os.path.join(ROOT, "dataset", "Real_URLs_Phishing_Dataset.csv"), encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if not r["Split_Allocation"].startswith("Training")]
    right = sum((predict_url_ml_risk({"url": r["url"]}) >= 0.5) == (r["status"] == "phishing") for r in rows)
    assert len(rows) == MODEL_METRICS["test_samples"]
    assert abs(right / len(rows) - MODEL_METRICS["accuracy"]) < 0.001, right / len(rows)


def test_benchmark_numbers_come_from_training():
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = json.load(f)
    assert schema["feature_names"] == FEATURE_NAMES == list(extract_features("https://example.com/a?b=1"))
    assert BenchmarkMetrics(available=True, **MODEL_METRICS).unseen_websites.accuracy == schema["metrics"]["unseen_websites"]["accuracy"]


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in list(globals().items()) if name.startswith("test_")]
    for name, fn in tests:
        fn()
        print(f"PASS  {name}")
    print(f"\n{len(tests)}/{len(tests)} scoring checks passed")
