import os
import sys
import asyncio

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure backend root is on Python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from app.services.url_engine import url_engine
from app.services.text_classifier import text_classifier
from app.services.ml_fusion import ml_fusion

async def test_cases():
    test_inputs = [
        ("1. Obvious Phishing URL Pattern", "URGENT: Your SBI bank account is suspended. Verify KYC now at http://sbi-kyc-update.account-alert.xyz/verify.php immediately within 24 hours."),
        ("2. Obvious Legitimate Domain", "Hi team, please find attached the meeting notes and project presentation at https://www.google.com/docs for our quarterly review."),
        ("3. Borderline Case (Link Shortener)", "Check out the new design resources and weekly prompt newsletter at https://bit.ly/prompt-digest-2026.")
    ]
    
    print("=" * 70)
    print("THREATSCAN AI - LIVE ML INFERENCE & ATTRIBUTION TESTS")
    print("=" * 70)
    
    for label, text in test_inputs:
        url_items = url_engine.extract_urls(text)
        analyzed_links = [await url_engine.analyze_url(item) for item in url_items]
        category, text_prob, lang = text_classifier.classify_text_intent(text)
        
        result = ml_fusion.calculate_risk_fusion(
            channel="email",
            text_intent_category=category,
            text_prob=text_prob,
            header_analysis={},
            link_analysis=analyzed_links
        )
        
        print("\n" + "-" * 50)
        print("Test Case:", label)
        print("Input:", text)
        print(f"Detected Category: {category} (Base Prob: {text_prob})")
        print(f"Final Risk Score: {result['risk_score']}/100 | Tier: {result['risk_tier']}")
        print("SHAP Attribution Breakdown:")
        for s in result.get("shap_explanations", []):
            w = s['weight']
            sign = "+" if w >= 0 else ""
            print(f"  * {s['feature_name']}: {sign}{w:.1f} pts ({s['impact_direction']})")
        
        # Validation assertions
        assert "risk_score" in result
        assert "risk_tier" in result
        assert 0 <= result["risk_score"] <= 100

    print("\n" + "=" * 70)
    print("ALL ML INFERENCE TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(test_cases())
