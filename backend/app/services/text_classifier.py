import re
from typing import Tuple

from app.services.message_signals import read_signals


def _mentions(keyword: str, text: str) -> bool:
    """Whole words for Latin script ("otp" is not in "hotpot"); plain search for Hindi and Gujarati."""
    if keyword.isascii():
        return re.search(rf"(?<!\w){re.escape(keyword)}(?!\w)", text) is not None
    return keyword in text


# What the message is called when a request was found, most serious first
_CATEGORY_BY_SIGNAL = [
    ({"gift_card"}, "Fake Boss / Gift Card Scam"),
    ({"police"}, "Fake Police / Legal Threat Scam"),
    ({"remote_access"}, "Remote Access / Malicious App Scam"),
    ({"install"}, "Remote Access / Malicious App Scam"),
    ({"pay", "reward"}, "Lottery / Prize Scam"),
    ({"reward", "enter_secret"}, "UPI Refund / PIN Theft Scam"),
    ({"ask_secret"}, "OTP / KYC Theft Attempt"),
    ({"enter_secret"}, "Password / PIN Theft Attempt"),
    ({"pay", "parcel"}, "Courier / Delivery Scam"),
    ({"pay", "secrecy"}, "Fake Boss / Payment Fraud"),
    ({"pay", "new_contact"}, "Changed Number or Bank Details Scam"),
    ({"threat", "verify"}, "Fake Bank Alert / Suspicious Activity"),
    ({"pay", "authority"}, "Fake Boss / Payment Fraud"),
    ({"job"}, "Fake Job Offer / Part-Time Scam"),
    ({"reward"}, "Lottery / Prize Scam"),
]

class MultilingualTextClassifierService:
    # Key regex signatures for multilingual Indian scam phrasing
    HINDI_DEVANAGARI_REGEX = r'[\u0900-\u097F]'
    GUJARATI_REGEX = r'[\u0A80-\u0AFF]'

    EVERYDAY_TOPICS = {
        "Account Security Alert / Login Advisory", "Subscription / Billing Invoice Advisory",
        "HR & Workplace Policy Notification", "Financial Statement & Bank Account Summary",
        "Unverified Shared File / Document Request", "WhatsApp / SMS Group & Community Link",
        "SMS Service & Delivery Tracking Update"
    }

    # Topic keywords with rich Hinglish, Gujarati, and Hindi dictionaries
    SCAM_PATTERNS = {
        "OTP / KYC Theft Attempt": {
            "keywords": [
                # English / Hinglish
                "otp", "share otp", "verification code", "verification otp", "security code",
                "auth code", "one-time password", "email verification", "otp code", "6-digit",
                "kyc update", "pan card update", "bank account suspend", "sim block",
                "trai disconnect", "aadhare", "bank block", "verify now",
                "account block ho gaya", "turant verify karo", "pancard link", "kyc expire",
                # Gujarati
                "આધાર", "કેવાયસી", "ઓટીપી", "ઓળખ ચકાસો", "ચકાસો", "પાન કાર્ડ", "એકાઉન્ટ બ્લોક",
                "સ્થગિત", "અસ્થાયી રીતે સ્થગિત", "કાયમી રીતે બંધ", "એકાઉન્ટ ચકાસો",
                # Hindi
                "ओटीपी", "केवाईसी", "आधार", "पेन कार्ड", "खाता ब्लॉक", "खाता निलंबित", "निलंबित",
                "पहचान सत्यापित", "सत्यापित करें", "तुरंत ब्लॉक"
            ]
        },
        "Fake Bank Alert / Suspicious Activity": {
            "keywords": [
                # English / Hinglish
                "sbi alert", "hdfc alert", "icici alert", "account debited",
                "unauthorized transaction", "click to refund", "claim reward points",
                "yono update", "netbanking blocked", "bank account", "unusual activity",
                "account suspended", "verify identity", "permanently closed", "account deactive",
                "paisa kat gaya", "turant click karo", "bank se bol raha hu",
                # Gujarati
                "અસામાન્ય પ્રવૃત્તિ", "અસ્થાયી રીતે સ્થગિત", "સ્થગિત", "ઓળખ ચકાસો",
                "બેંક એકાઉન્ટ", "બંધ થઈ શકે છે", "કાયમી રીતે બંધ", "ચકાસો", "પ્રિય ગ્રાહક",
                "બેંક ખાતું", "ખાતામાં શંકાસ્પદ", "ચકાસણી કરો",
                # Hindi
                "असामान्य गतिविधि", "खाता निलंबित", "निलंबित", "पहचान सत्यापित",
                "बैंक खाता", "स्थायी रूप से बंद", "प्रिय ग्राहक", "खाता अनधिकृत"
            ]
        },
        "Electricity Bill Scam": {
            "keywords": [
                "electricity bill", "light bill", "power disconnect", "bijli bill",
                "bijli", "line kat jayegi", "bill update", "officer number", "power cut",
                "વીજળી", "લાઇટ બિલ", "વીજળી બિલ", "જોડાણ કાપી નાખવામાં આવશે",
                "बिजली बिल", "लाइट बिल", "बिजली कनेक्शन कट जाएगा", "अधिकारी नंबर"
            ]
        },
        "Lottery / Prize Scam": {
            "keywords": [
                "kbc lottery", "congratulations won", "spin wheel", "claim prize",
                "lucky draw", "whatapp lottery", "25 lakh", "lakh jeete", "win 10000",
                "ઇનામ", "લોટરી", "જીત્યા", "૨૫ લાખ",
                "इनाम", "लॉटरी", "25 लाख", "जीते हैं"
            ]
        },
        "Fake Job Offer / Part-Time Scam": {
            "keywords": [
                "work from home", "part time job", "earn daily", "telegram job",
                "youtube like job", "earn 5000", "earn 2000", "daily payout",
                "naukri", "kamaye", "ghar ba बैठे", "રોજના કમાઓ", "પાર્ટ ટાઇમ",
                "घर बैठे पैसे कमाएं", "रोजाना कमाएं", "पार्ट टाइम जॉब"
            ]
        },
        "Courier / Delivery Scam": {
            "keywords": [
                "india post", "parcel delayed", "delivery failed", "address update",
                "customs duty", "package waiting", "fedex", "courier", "post parcel",
                "પાર્સલ", "ડિલિવરી", "કસ્ટમ ડ્યુટી",
                "पार्सल", "डिलीवरी", "कस्टम ड्यूटी"
            ]
        },
        "Account Security Alert / Login Advisory": {
            "keywords": [
                "new device sign-in", "new device", "sign-in detected", "new login",
                "unrecognized sign-in", "security alert", "account sign-in", "login attempt",
                "password change request", "login from new location", "device sign-in",
                "review recent activity", "suspicious sign-in", "sign in detected",
                "password update reminder", "password update", "changing your password",
                "change your password", "password reset", "password expiry", "password expire",
                "reset your password", "password policy", "account security", "official portal",
                "it support", "support@company",
                "નવું ડિવાઇસ", "સાઇન-ઇન", "સુરક્ષા ચેતવણી", "પાસવર્ડ અપડેટ", "પાસવર્ડ બદલો",
                "नया डिवाइस", "साइन-इन", "सुरक्षा अलर्ट", "खाता लॉगिन", "पासवर्ड अपडेट"
            ]
        },
        "Subscription / Billing Invoice Advisory": {
            "keywords": [
                "invoice", "subscription renewed", "auto-renewal", "order confirmation",
                "payment receipt", "billing alert", "membership renewed", "charge processed",
                "રસીદ", "બિલિંગ", "રિન્યૂ"
            ]
        },
        "HR & Workplace Policy Notification": {
            "keywords": [
                "w-2 form", "form 16", "employee survey", "hr portal", "benefits enrollment",
                "policy update", "payroll update", "direct deposit", "open enrollment",
                "performance review", "staff announcement"
            ]
        },
        "Financial Statement & Bank Account Summary": {
            "keywords": [
                "e-statement", "monthly statement", "credit score alert", "account summary",
                "transaction summary", "transfer processed", "estatement", "balance update"
            ]
        },
        "Unverified Shared File / Document Request": {
            "keywords": [
                "shared a document", "view document", "docusign", "onedrive share",
                "google docs", "dropbox link", "review document", "file shared with you"
            ]
        },
        "WhatsApp / SMS Group & Community Link": {
            "keywords": [
                "join group", "group link", "community invite", "group admin",
                "telegram link", "chat link", "whatsapp link", "chat invite",
                "ગ્રુપ લિંક", "ચેટ લિંક", "વોટ્સએપ ગ્રુપ",
                "ग्रुप लिंक", "चैट लिंक", "व्हाट्सएप ग्रुप"
            ]
        },
        "Unknown Contact & Unsolicited Greeting": {
            "keywords": [
                "wrong number", "hey friend", "save my number",
                "new whatsapp number", "kem cho", "kaise ho", "hi how are you",
                "નવો નંબર", "નંબર સેવ કરો", "नया नंबर", "नंबर सेव करें"
            ]
        },
        "SMS Service & Delivery Tracking Update": {
            "keywords": [
                "tracking number", "shipment update", "package status", "delivery attempt",
                "out for delivery", "courier tracking", "parcel status", "post tracking",
                "ડિલિવરી સ્ટેટસ", "ટ્રેકિંગ નંબર", "डिलीवरी स्टेटस", "ट्रैकिंग नंबर"
            ]
        }
    }

    @classmethod
    def detect_language_and_script(cls, text: str) -> str:
        if re.search(cls.GUJARATI_REGEX, text):
            return "Gujarati (ગુજરાતી)"
        elif re.search(cls.HINDI_DEVANAGARI_REGEX, text):
            return "Hindi (हिंदी)"

        # Two or more, because "main" or "hai" alone can be English or a name
        hinglish_words = ["aapka", "karein", "turant", "paisa", "kat", "baitho", "miloge", "hai", "nahi", "karo", "gaya",
                          "karne", "kal", "kab", "tum", "bhejo", "mera", "raha", "hoga", "aaj", "ko", "pe", "ho"]
        lower_text = text.lower()
        if sum(_mentions(w, lower_text) for w in hinglish_words) >= 2:
            return "Hinglish (Code-Mixed)"

        return "English"

    @classmethod
    def classify_text_intent(cls, text: str) -> Tuple[str, float, str]:
        """
        Returns (detected_category, scam_probability, detected_language).
        The probability comes from what the message asks for; keywords only name the topic.
        """
        detected_language = cls.detect_language_and_script(text)
        lower_text = text.lower()
        if lower_text.strip().startswith(("http://", "https://", "upi://", "www.")) and len(text.split()) == 1:
            return "Direct Web Link / Reference", 0.05, detected_language

        signals = read_signals(text)
        found = set(signals.found)
        if signals.probability >= 0.35:
            for needed, category in _CATEGORY_BY_SIGNAL:
                if needed <= found:
                    return category, signals.probability, detected_language
        elif signals.delivers_otp:
            return "One-Time Password (OTP) Message", signals.probability, detected_language

        counts = {category: sum(_mentions(kw.lower(), lower_text) for kw in info["keywords"])
                  for category, info in cls.SCAM_PATTERNS.items()}
        topic = max(counts, key=counts.get)
        if signals.probability < 0.35:
            if "offer" in found:
                return "Promotional Message", signals.probability, detected_language
            # Below the scam level, only everyday topics are named: a real power bill is not an "Electricity Bill Scam"
            if counts[topic] and topic in cls.EVERYDAY_TOPICS:
                return topic, signals.probability, detected_language
            return "Legitimate / Neutral", signals.probability, detected_language
        return topic if counts[topic] else "Suspicious Urgency / Spam", signals.probability, detected_language

    @classmethod
    def extract_suspicious_keywords(cls, text: str) -> list:
        """
        Scans input text for suspicious keywords, urgency triggers, and scam phrasing.
        Returns a list of structured keyword objects.
        """
        lower_text = text.lower()
        asks = read_signals(text).found
        found_keywords = []
        if "ask_secret" in asks or "enter_secret" in asks:
            found_keywords.append({"keyword": "Asks for OTP, PIN or Password", "risk_level": "high", "category": "Credential Theft",
                                   "description": "Asks you to give away a secret code. No bank or company ever needs it."})
        keyword_rules = [
            # High / Critical Risk - Credential & OTP Theft
            {"pattern": r"kyc update|કેવાયસી|केवाईसी", "keyword": "KYC Update Trap", "risk_level": "high", "category": "Identity Theft", "description": "Fake KYC verification to steal PAN/Aadhaar identity info."},
            {"pattern": r"pan card|પાન કાર્ડ|पेन कार्ड", "keyword": "PAN Card Harvesting", "risk_level": "high", "category": "Identity Theft", "description": "Harvests national identity numbers for fraudulent credit."},
            {"pattern": r"account suspend(ed)?|અસ્થાયી રીતે સ્થગિત|સ્થગિત|ખાતા નતિલંબિત|निलंबित", "keyword": "Account Suspended (સ્થગિત)", "risk_level": "high", "category": "Banking Alarm", "description": "False bank account suspension warning intended to provoke panic."},
            {"pattern": r"unusual activity|અસામાન્ય પ્રવૃત્તિ|असामान्य गतिविधि", "keyword": "Unusual Activity (અસામાન્ય)", "risk_level": "high", "category": "Banking Alarm", "description": "Fraudulent security alert claiming suspicious transaction/activity."},
            {"pattern": r"verify identity|ઓળખ ચકાસો|ચકાસો|पहचान सत्यापित|ચકાસણી કરો", "keyword": "Verify Identity (ઓળખ ચકાસો)", "risk_level": "high", "category": "Credential Theft", "description": "Phishing trap requesting identity & banking verification."},
            {"pattern": r"permanently closed|કાયમી રીતે બંધ|બંધ થઈ શકે છે|स्थायी रूप से बंद", "keyword": "Account Closure Threat", "risk_level": "high", "category": "Account Threat", "description": "Threatens permanent account deletion to force urgent action."},
            {"pattern": r"sim block(ed)?|સિમને બ્લોક|सिम ब्लॉक", "keyword": "SIM Block Notice", "risk_level": "high", "category": "Telecom Scam", "description": "Fake SIM termination notice pressuring immediate compliance."},
            {"pattern": r"power disconnect(ed)?|line kat jayegi|light bill|વીજળી|લાઇટ બિલ|बिजली बिल", "keyword": "Power Disconnect Threat", "risk_level": "high", "category": "Utility Scam", "description": "Threatens electricity shutoff to force immediate payment."},
            {"pattern": r"unauthorized transaction|account debited|paisa kat gaya", "keyword": "Unauthorized Account Debit", "risk_level": "high", "category": "Financial Panic", "description": "Fake money deduction alert to trigger unverified login."},

            # Medium Risk - Urgency Triggers & Call-to-Actions
            {"pattern": r"urgent(ly)?|turant|immediately|within 24 hours|આગામી 24 કલાકમાં|24 કલાકમાં|24 घंटे|તાત્કાલિક", "keyword": "Urgent 24h Deadline", "risk_level": "high", "category": "Urgency Pressure", "description": "Artificial 24-hour deadline to bypass user caution."},
            {"pattern": r"click (here|link|to verify)|verify now|તમારું એકાઉન્ટ ચકાસો", "keyword": "Verify Link Action", "risk_level": "medium", "category": "Phishing Link", "description": "Generic call-to-action redirecting to unverified forms."},
            {"pattern": r"work from home|part time job|earn daily|2000 daily|રોજના કમાઓ|घर बैठे", "keyword": "Part Time Job Scam", "risk_level": "medium", "category": "Employment Fraud", "description": "Task-based job scam leading to advance-fee loss."},
            {"pattern": r"kbc lottery|25 lakh|claim reward|spin wheel|congratulations won|ઇનામ|लॉटरी", "keyword": "Lottery Prize Bait", "risk_level": "high", "category": "Lottery Bait", "description": "Unrealistic monetary reward used as clickbait."},
            {"pattern": r"parcel delayed|package waiting|customs duty|પાર્સલ|पार्सल", "keyword": "Parcel Duty Trap", "risk_level": "medium", "category": "Package Scam", "description": "Fake courier notice requesting small fee or address theft."},
            {"pattern": r"new device|sign-in detected|unrecognized sign-in|security alert|login attempt|device sign-in", "keyword": "New Device Sign-in Advisory", "risk_level": "medium", "category": "Account Advisory", "description": "Security advisory reporting a new login or unknown device sign-in attempt."},
            {"pattern": r"password update|changing your password|password reset|password expiry|password policy", "keyword": "Password Policy / Reset Advisory", "risk_level": "medium", "category": "Credential Hygiene", "description": "Routine or security notification recommending password updates."},
            {"pattern": r"w-2 form|form 16|employee survey|hr portal|benefits enrollment|payroll update|direct deposit", "keyword": "HR / Payroll Policy Advisory", "risk_level": "medium", "category": "Workplace Advisory", "description": "Workplace notification requesting HR or payroll portal login."},
            {"pattern": r"e-statement|monthly statement|credit score alert|account summary|estatement", "keyword": "Financial Statement Summary", "risk_level": "medium", "category": "Financial Advisory", "description": "Monthly banking statement or routine credit score update."},
            {"pattern": r"shared a document|view document|docusign|onedrive share|google docs|dropbox link", "keyword": "Shared Document Link Request", "risk_level": "medium", "category": "File Access", "description": "Request to view or sign an external cloud file/document."},
            {"pattern": r"join group|group link|community invite|group admin|telegram link|chat link|whatsapp link|ગ્રુપ લિંક|ગ્રુપ લિંક|ग्रुप लिंक", "keyword": "WhatsApp / SMS Group Invite Link", "risk_level": "medium", "category": "Community Link", "description": "Invite link to join an unknown WhatsApp or Telegram group/community."},
            {"pattern": r"wrong number|hey friend|save my number|new whatsapp number|kem cho|kaise ho|hi how are you|નવો નંબર|नया नंबर", "keyword": "Unknown Contact Greeting", "risk_level": "medium", "category": "Social Engineering", "description": "Unsolicited contact or greeting from an unknown mobile number."},
            {"pattern": r"tracking number|shipment update|package status|delivery attempt|out for delivery|courier tracking|parcel status", "keyword": "Delivery / Tracking Update Notice", "risk_level": "medium", "category": "Logistics Notice", "description": "Package or courier tracking notice with link/SMS update."}
        ]

        seen = set()

        for rule in keyword_rules:
            if re.search(rule["pattern"], lower_text, re.IGNORECASE):
                kw_key = rule["keyword"]
                if kw_key not in seen:
                    seen.add(kw_key)
                    found_keywords.append({
                        "keyword": rule["keyword"],
                        "risk_level": rule["risk_level"],
                        "category": rule["category"],
                        "description": rule["description"]
                    })

        return found_keywords

    @classmethod
    def generate_security_recommendations(cls, category: str, risk_tier: str, keywords: list, links: list) -> list:
        """
        Generates actionable security steps for the user based on scan analysis.
        """
        recs = []

        if risk_tier in ["Critical", "CRITICAL", "High", "HIGH"]:
            recs.append("🚫 Do NOT click any links, download attachments, or call phone numbers in this message.")
            recs.append("🔐 Never share 6-digit OTP codes, PINs, or passwords with anyone over text or phone.")
            if any(k["category"] in ["Identity Theft", "Credential Theft"] for k in keywords):
                recs.append("⚠️ Do NOT upload PAN card, Aadhaar, or passport details to unofficial external links.")
            if links:
                recs.append("🌐 Verify the domain directly by opening your browser and navigating to the official website.")
            recs.append("📢 Report this message as spam/phishing to your email provider or organization IT security.")
        elif risk_tier in ["Medium", "MEDIUM"]:
            recs.append("🔍 Proceed with caution. Independently verify the sender identity before taking action.")
            recs.append("📱 Avoid dialing phone numbers provided inside suspicious SMS or WhatsApp messages.")
            if links:
                recs.append("🔗 Inspect destination URLs carefully for misspelled brand names or unusual .xyz/.top extensions.")
        else:
            recs.append("✅ No major threat signals detected. Always maintain cybersecurity hygiene when opening external links.")

        return recs

text_classifier = MultilingualTextClassifierService()
