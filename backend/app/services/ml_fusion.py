import logging
from typing import List, Dict, Any

from app.services.url_ml_model import explain_url_ml_risk, ML_MODEL_AVAILABLE

logger = logging.getLogger("threatscan.ml_fusion")
_logged_fallback_notice = False

# Chosen on the training URLs only (websites kept apart): about 80% of phishing links caught, 8% false alarms
LINK_WARNING_LEVEL = 0.65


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
        Adds up points from the message, the email headers, the links and the trained XGBoost URL model.
        The weight shown for each finding is the number of points it added.
        Returns normalized risk score (0-100), 4-tier risk classification (Critical, High, Medium, Low),
        and plain-language SHAP explanations.
        """
        global _logged_fallback_notice
        if not ML_MODEL_AVAILABLE and not _logged_fallback_notice:
            logger.info("[ThreatScanAI ML Fusion] ML model unavailable. Running in heuristic-only fallback mode.")
            _logged_fallback_notice = True

        # Up to 90 points: a message that asks for your OTP is dangerous even with no link in it
        base_score = text_prob * 90.0

        # 1. Evaluate Email Header Signals
        header_points = 0.0
        mismatches = header_analysis.get("mismatches", []) if header_analysis else []
        for m in mismatches:
            if m.get("severity") == "High":
                header_points += 25.0
            elif m.get("severity") == "Medium":
                header_points += 12.0
        header_points = min(50.0, header_points)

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
        bait_domains = []

        for link in link_analysis:
            if link.get("mismatch"):
                link_points += 30.0
                display_mismatches += 1
            if link.get("impersonated_brand"):
                link_points += 35.0
                spoofed_brands.append(link.get("impersonated_brand"))
            elif len(link.get("lure_words") or []) >= 2:
                link_points += 40.0
                bait_domains.append(link.get("domain"))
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
            if link.get("domain_age_verified") and link.get("domain_age_days") is not None and link["domain_age_days"] < 14:
                link_points += 35.0
                zero_day_domains += 1
            if link.get("entropy", 0.0) > 3.8 and not link.get("is_official"):
                link_points += 5.0
            if link.get("url", "").lower().split("?")[0].endswith(".apk"):
                has_apk_attachment = True
                link_points += 20.0

        # A worrying message together with a link to a website we cannot vouch for
        link_intent_combo = 0.0
        benign_categories = ["Direct Web Link / Reference", "QR Code / Direct Web Link", "Legitimate / Neutral",
                             "One-Time Password (OTP) Message"]
        unverified_links = [l for l in link_analysis if not l.get("is_official") and not l.get("is_upi")]
        if unverified_links and text_prob >= 0.35:
            link_intent_combo = 25.0
        elif unverified_links and text_prob >= 0.20:
            link_intent_combo = 15.0

        # 4. Trained XGBoost model on each link; the riskiest link counts.
        # Official websites are skipped: the model reads only the text of a URL and cannot know who owns it.
        ml_adjustment = 0.0
        ml_result = None
        for link in unverified_links:
            result = explain_url_ml_risk(link)
            if result and (ml_result is None or result["probability"] > ml_result["probability"]):
                ml_result = result
        ml_probability = ml_result["probability"] if ml_result else None
        if ml_probability is not None:
            # At the warning level a link alone becomes Medium. Below it the model may lower the score by only a few
            # points: it misses some phishing links, so "looks normal" must never cancel out other warnings.
            if ml_probability >= LINK_WARNING_LEVEL:
                ml_adjustment = 31.0 + (ml_probability - LINK_WARNING_LEVEL) * 40.0
            else:
                ml_adjustment = (ml_probability - LINK_WARNING_LEVEL) * 8.0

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

        serious = [m for m in mismatches if m.get("severity") in ("High", "Medium")]
        if serious:
            shap_explanations.append({
                "feature_name": "⚠️ Sender Could Not Be Confirmed",
                "impact_direction": "increases_risk",
                "plain_text": "; ".join(m["issue"] for m in serious) + ". Scammers often fake the sender. Contact the person or company another way before you do anything.",
                "weight": header_points
            })

        if spoofed_brands:
            brand_name = spoofed_brands[0]
            shap_explanations.append({
                "feature_name": f"🚨 Fake Brand Name Detected ({brand_name})",
                "impact_direction": "increases_risk",
                "plain_text": f"The website address contains the brand name '{brand_name}', but it is hosted on an unverified third-party domain rather than the official portal. Cybercriminals use brand typosquatting to create counterfeit websites and steal personal credentials.",
                "weight": 35.0
            })

        if bait_domains:
            shap_explanations.append({
                "feature_name": "🚨 Website Name Made to Look Official",
                "impact_direction": "increases_risk",
                "plain_text": f"The website name '{bait_domains[0]}' is built from words like bank, login, refund or prize. Real banks and companies use their own name, not these words.",
                "weight": 40.0
            })

        if text_prob >= 0.35 and text_intent_category not in benign_categories:
            clean_category = text_intent_category.replace("Suspicious ", "").strip()
            shap_explanations.append({
                "feature_name": f"⚠️ Message Matches a Known Scam ({clean_category})",
                "impact_direction": "increases_risk",
                "plain_text": f"What this message asks for matches '{clean_category}'. Scammers ask for codes, money or an app install and push you to act before you can check.",
                "weight": round(base_score, 1)
            })

        if link_intent_combo > 0:
            shap_explanations.append({
                "feature_name": "⚠️ Suspicious Message Combined with an Unverified Link",
                "impact_direction": "increases_risk",
                "plain_text": "This message pushes you towards a website that is not on our list of known official sites. Open the company's own app or type its address yourself instead of using the link.",
                "weight": link_intent_combo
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
            reasons = ", ".join(ml_result["reasons"])
            chance = "over 99%" if ml_probability > 0.99 else f"{ml_probability * 100:.0f}%"
            if ml_probability < LINK_WARNING_LEVEL:
                shap_explanations.append({
                    "feature_name": "🛡️ Website Link Looks Normal to the AI Model",
                    "impact_direction": "decreases_risk",
                    "plain_text": f"The AI model gives this link a {chance} chance of being phishing. What helped most: {reasons}. The model can be wrong, so still check the address.",
                    "weight": round(ml_adjustment, 1)
                })
            else:
                shap_explanations.append({
                    "feature_name": "🚨 Website Link Flagged by the AI Model",
                    "impact_direction": "increases_risk",
                    "plain_text": f"The AI model gives this link a {chance} chance of being phishing. What counted most: {reasons}.",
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
                "weight": 20.0
            })

        # Safe — no major threats found
        if not shap_explanations:
            shap_explanations.append({
                "feature_name": "✅ No Suspicious Signals Found",
                "impact_direction": "decreases_risk",
                "plain_text": "We found no known scam signs in this message. That is not a guarantee, so stay careful with links, codes and payments.",
                "weight": 0.0
            })

        return {
            "risk_score": round(total_raw_score, 1),
            "risk_tier": risk_tier,
            "shap_explanations": shap_explanations
        }

ml_fusion = MLFusionEngineService()
