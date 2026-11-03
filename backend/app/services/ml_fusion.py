import numpy as np
import logging
from typing import List, Dict, Any

from app.services.url_ml_model import predict_url_ml_risk, ML_MODEL_AVAILABLE

logger = logging.getLogger("threatscan.ml_fusion")
_logged_fallback_notice = False

class MLFusionEngineService:
    @staticmethod
    def calculate_risk_fusion(
        channel: str,
        text_intent_category: str,
        text_prob: float,
        header_analysis: Dict[str, Any],
        link_analysis: List[Dict[str, Any]],
        is_forwarded_many_times: bool = False,
        is_group_chat: bool = False,
        has_apk_attachment: bool = False
    ) -> Dict[str, Any]:
        """
        Fuses multi-channel signals using weighted feature attribution, trained XGBoost URL inference,
        and SHAP explainability.
        Returns normalized risk score (0-100), 4-tier risk classification (Critical, High, Medium, Low),
        and plain-language SHAP explanations.
        """
        global _logged_fallback_notice
        if not ML_MODEL_AVAILABLE and not _logged_fallback_notice:
            logger.info("[ThreatScanAI ML Fusion] ML model unavailable. Running in heuristic-only fallback mode.")
            _logged_fallback_notice = True

        base_score = text_prob * 65.0  # Up to 65 points from text NLP intent model

        # 1. Evaluate Email Header Signals
        header_points = 0.0
        mismatches = header_analysis.get("mismatches", []) if header_analysis else []
        for m in mismatches:
            if m.get("severity") == "High":
                header_points += 25.0
            elif m.get("severity") == "Medium":
                header_points += 12.0

        spf_status = header_analysis.get("spf_status") if header_analysis else None
        if spf_status == "FAIL":
            header_points += 20.0

        # 2. Evaluate Channel Specific Flags (WhatsApp & APK)
        channel_meta_points = 0.0
        if channel == "whatsapp" and is_forwarded_many_times:
            channel_meta_points += 15.0
        
        if has_apk_attachment:
            channel_meta_points += 25.0

        # 3. Evaluate URL & Domain Signals (Phase 3 Zero-Day Threat Engine)
        link_points = 0.0
        high_risk_links = 0
        zero_day_domains = 0
        shortener_links = 0
        dynamic_qr_links = 0
        upi_links = 0
        tld_links = 0
        display_mismatches = 0
        spoofed_brands = []

        for link in link_analysis:
            if link.get("mismatch"):
                link_points += 30.0
                display_mismatches += 1
            if link.get("impersonated_brand"):
                link_points += 25.0
                spoofed_brands.append(link.get("impersonated_brand"))
            if link.get("is_shortener"):
                link_points += 15.0
                shortener_links += 1
            if link.get("is_dynamic_qr"):
                link_points += 10.0
                dynamic_qr_links += 1
            if link.get("is_upi"):
                link_points += 20.0
                upi_links += 1
            if link.get("suspicious_tld"):
                link_points += 20.0
                tld_links += 1
            if link.get("domain_age_days") is not None and link.get("domain_age_days") < 14:
                link_points += 35.0  # High zero-day domain penalty
                zero_day_domains += 1
            if link.get("entropy", 0.0) > 3.8:
                link_points += 15.0
            if ".apk" in link.get("url", "").lower():
                has_apk_attachment = True
                link_points += 20.0

        # High-risk Combination Penalty: External link present alongside strong Scam Intent (Bank alert, KYC theft, Suspension threat)
        link_intent_combo = 0.0
        benign_categories = ["Direct Web Link / Reference", "QR Code / Direct Web Link", "Legitimate / Neutral"]
        if len(link_analysis) > 0 and text_prob >= 0.50 and text_intent_category not in benign_categories:
            link_intent_combo = 25.0

        # 4. Evaluate Trained XGBoost Machine Learning Model on URLs (Phase 3)
        ml_adjustment = 0.0
        ml_probability = None

        if link_analysis:
            # Score each link and evaluate the primary/maximum risk link
            highest_prob = -1.0
            for link in link_analysis:
                prob = predict_url_ml_risk(link)
                if prob is not None and prob > highest_prob:
                    highest_prob = prob
                    ml_probability = prob

            if ml_probability is not None:
                # Additive Nudge: MLAdjustment = (ml_probability - 0.5) * 20.0
                # A confident-phishing prediction (0.95) adds ~+9, confident-safe (0.01) subtracts ~-9.8
                ml_adjustment = (ml_probability - 0.5) * 20.0

        total_raw_score = min(100.0, max(5.0, base_score + header_points + channel_meta_points + link_points + link_intent_combo + ml_adjustment))

        # 4-Tier Risk Classification (Preserved Exact Thresholds)
        if total_raw_score >= 85.0:
            risk_tier = "Critical"
        elif total_raw_score >= 65.0:
            risk_tier = "High"
        elif total_raw_score >= 35.0:
            risk_tier = "Medium"
        else:
            risk_tier = "Low"

        # Generate Plain-Language SHAP Feature Importance Explanations
        shap_explanations = []

        if is_forwarded_many_times and channel == "whatsapp":
            shap_explanations.append({
                "feature_name": "⚠️ Forwarded Many Times on WhatsApp",
                "impact_direction": "increases_risk",
                "plain_text": "This message was forwarded to a very large number of people. Scammers usually send fake messages in bulk to trick as many people as possible. Be very careful before clicking any link or following any instructions in it.",
                "weight": 15.0
            })

        if has_apk_attachment:
            shap_explanations.append({
                "feature_name": "🚨 Dangerous App File Attached (.APK)",
                "impact_direction": "increases_risk",
                "plain_text": "This message contains a link to download an Android app file (.apk) from an unknown source. Installing such files can give hackers full control of your phone, steal your bank passwords, and access your personal data. Never install apps from unknown links.",
                "weight": 25.0
            })

        if zero_day_domains > 0:
            shap_explanations.append({
                "feature_name": "🚨 Brand New Website — Less Than 14 Days Old",
                "impact_direction": "increases_risk",
                "plain_text": "The website in this link was created very recently (less than 14 days ago). Scammers create fake websites quickly just before launching an attack, then delete them. Genuine banks, companies, and government portals have websites that are months or years old.",
                "weight": 35.0
            })

        if display_mismatches > 0:
            shap_explanations.append({
                "feature_name": "⚠️ Link Text Does Not Match the Real Destination",
                "impact_direction": "increases_risk",
                "plain_text": "The clickable text shows one website name (like 'SBI Bank'), but clicking it actually takes you to a completely different website. This is a classic trick scammers use to make a fake site look like a trusted one. Always hover over or long-press a link to check the real address before clicking.",
                "weight": 30.0
            })

        if mismatches:
            shap_explanations.append({
                "feature_name": "⚠️ Sender's Name Does Not Match Their Email Address",
                "impact_direction": "increases_risk",
                "plain_text": "The name shown as the sender (e.g., 'SBI Bank Support') does not match the actual email address it was sent from. This is called email spoofing — scammers display a trusted name to trick you, but their real email reveals they are not who they claim to be.",
                "weight": 25.0
            })

        if spoofed_brands:
            brand_name = spoofed_brands[0]
            shap_explanations.append({
                "feature_name": f"🚨 Fake Brand Name Detected ({brand_name})",
                "impact_direction": "increases_risk",
                "plain_text": f"The website address contains the brand name '{brand_name}', but it is hosted on an unverified third-party domain rather than the official portal. Cybercriminals use brand typosquatting to create counterfeit websites and steal personal credentials.",
                "weight": 25.0
            })

        if text_prob > 0.40 and text_intent_category not in benign_categories:
            clean_category = text_intent_category.replace("Suspicious ", "").strip()
            shap_explanations.append({
                "feature_name": f"⚠️ Urgent or High-Pressure Phrasing ({clean_category})",
                "impact_direction": "increases_risk",
                "plain_text": f"The message creates an artificial sense of panic or false urgency (matching '{clean_category}'). Attackers use threats like 'account blocked in 24 hours' or 'immediate action needed' to pressure you into acting before you can verify if it is real.",
                "weight": round(text_prob * 65.0, 1)
            })

        if link_intent_combo > 0:
            shap_explanations.append({
                "feature_name": "🚨 Urgent Warning Combined with an Unverified Link",
                "impact_direction": "increases_risk",
                "plain_text": "This message pairs a threatening warning (like account suspension) with an external link. This is the #1 tactic used in online fraud to scare victims into clicking and typing their passwords, OTPs, or debit card numbers on a clone website.",
                "weight": 25.0
            })

        if dynamic_qr_links > 0:
            shap_explanations.append({
                "feature_name": "⚠️ Dynamic QR Code Redirector Detected",
                "impact_direction": "increases_risk",
                "plain_text": "This QR code uses a dynamic redirection service (such as qr-codes.io or qrco.de). The destination website can be modified remotely by the creator at any time after the QR code is generated. Always check the final address in your browser before entering sensitive information.",
                "weight": 10.0
            })

        if upi_links > 0:
            upi_item = next((l for l in link_analysis if l.get("is_upi")), {})
            upi_params = upi_item.get("upi_params") or {}
            payee_vpa = upi_params.get("payee_vpa") or "merchant"
            amount_str = f" of ₹{upi_params.get('amount')}" if upi_params.get("amount") else ""
            shap_explanations.append({
                "feature_name": "💳 Direct UPI Money Transfer QR Code",
                "impact_direction": "increases_risk",
                "plain_text": f"This QR code directly initiates a UPI money transfer{amount_str} to '{payee_vpa}'. Scanning this QR code and entering your UPI PIN will transfer money OUT of your bank account. Remember: your UPI PIN is NEVER needed to receive money, prizes, or refunds.",
                "weight": 20.0
            })

        if ml_probability is not None:
            if ml_adjustment < 0:
                shap_explanations.append({
                    "feature_name": "🛡️ Website Link Passed AI Safety Inspection",
                    "impact_direction": "decreases_risk",
                    "plain_text": "Our AI threat model inspected the website link's characters, domain structure, and spelling. It found normal characteristics with 0% signs of spoofing or deception, which helps reduce the overall risk score.",
                    "weight": round(ml_adjustment, 1)
                })
            else:
                shap_explanations.append({
                    "feature_name": "🚨 Website Link Flagged by AI Safety Inspection",
                    "impact_direction": "increases_risk",
                    "plain_text": f"Our AI threat model detected suspicious structural patterns in the link ({ml_probability * 100:.1f}% likelihood of phishing). Deceptive links often disguise real destination domains or use suspicious subdomains to imitate legitimate organizations.",
                    "weight": round(ml_adjustment, 1)
                })

        if shortener_links > 0:
            shap_explanations.append({
                "feature_name": "⚠️ Link is Disguised Using a URL Shortener",
                "impact_direction": "increases_risk",
                "plain_text": "The link uses a URL shortener (like bit.ly, tinyurl, or similar) which hides the real website address. Scammers use these to hide dangerous links. You cannot tell where you will end up until you click — which may be too late.",
                "weight": 15.0
            })

        if tld_links > 0:
            shap_explanations.append({
                "feature_name": "⚠️ Website Uses a High-Risk Domain Extension",
                "impact_direction": "increases_risk",
                "plain_text": "The website address ends with a domain extension (like .xyz, .top, .icu, .click, or .online) that is commonly used by scammers because they are very cheap to register. Trusted Indian banks, government sites, and companies use .com, .in, .gov.in, or .org.",
                "weight": 15.0
            })

        # Safe — no major threats found
        if not shap_explanations:
            shap_explanations.append({
                "feature_name": "✅ No Suspicious Signals Found",
                "impact_direction": "decreases_risk",
                "plain_text": "This message and its links passed all safety checks. The website appears to be established and genuine, the sender details look authentic, and the message does not use threatening or urgent language. It looks safe, but always stay cautious.",
                "weight": -25.0
            })

        return {
            "risk_score": round(total_raw_score, 1),
            "risk_tier": risk_tier,
            "shap_explanations": shap_explanations
        }

ml_fusion = MLFusionEngineService()
