"""
ThreatScanAI — URL Risk Machine Learning Model Loader
Loads trained XGBoost model (UCI Phishing Websites dataset) and performs live inference.
Provides graceful fallback if model or schema files are absent.
"""

import os
import json
import logging
import re
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

logger = logging.getLogger("threatscan.url_ml")

# Resolve paths to trained model and schema
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
ML_MODELS_DIR = os.path.join(PROJECT_ROOT, "ml_training", "models")

MODEL_PATH = os.path.join(ML_MODELS_DIR, "url_risk_model.json")
SCHEMA_PATH = os.path.join(ML_MODELS_DIR, "feature_schema.json")

ML_MODEL_AVAILABLE = False
_xgb_model = None
_feature_schema = None
_feature_names = []

try:
    if os.path.exists(MODEL_PATH) and os.path.exists(SCHEMA_PATH):
        import xgboost as xgb

        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            _feature_schema = json.load(f)
        
        _feature_names = _feature_schema.get("feature_names", [])

        _xgb_model = xgb.XGBClassifier()
        _xgb_model.load_model(MODEL_PATH)

        ML_MODEL_AVAILABLE = True
        logger.info(f"[ThreatScanAI ML] Successfully loaded XGBoost URL Risk Model from {MODEL_PATH} ({len(_feature_names)} features, test F1: {_feature_schema.get('metrics', {}).get('f1_score', 'N/A')})")
        print(f"[ThreatScanAI ML] URL Risk XGBoost Model online (Accuracy: {_feature_schema.get('metrics', {}).get('accuracy', 0)*100:.1f}%)")
    else:
        logger.warning(f"[ThreatScanAI ML] Model files not found at {MODEL_PATH}. Running in heuristic-only fallback mode.")
        print("[ThreatScanAI ML] Notice: Model files not found. Operating in heuristic-only mode.")
except Exception as e:
    logger.warning(f"[ThreatScanAI ML] Failed to initialize XGBoost model: {e}. Falling back to heuristics.")
    print(f"[ThreatScanAI ML] Warning: Model loader exception ({e}). Falling back to heuristics.")
    ML_MODEL_AVAILABLE = False
    _xgb_model = None


def extract_uci_feature_vector(feature_dict: Dict[str, Any]) -> Dict[str, int]:
    """
    Maps extracted features from url_engine.py to the UCI Phishing Websites feature schema.
    Values are mapped to {-1: Phishing Indicator, 0: Suspicious/Neutral, 1: Legitimate}.
    """
    url = str(feature_dict.get("url") or "")
    domain = str(feature_dict.get("domain") or "").lower()
    
    is_shortener = bool(feature_dict.get("is_shortener", False))
    suspicious_tld = bool(feature_dict.get("suspicious_tld", False))
    domain_age_days = feature_dict.get("domain_age_days")
    entropy = float(feature_dict.get("entropy", 0.0))
    excessive_subdomains = bool(feature_dict.get("excessive_subdomains", False))
    impersonated_brand = feature_dict.get("impersonated_brand")
    ssl_valid = bool(feature_dict.get("ssl_valid", True))

    # 1. having_ip_address: Direct IPv4 or IPv6 in domain
    is_ip = bool(re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', domain.split(':')[0]))
    having_ip_address = -1 if is_ip else 1

    # 2. url_length: length >= 75 -> -1, 54-75 -> 0, < 54 -> 1
    url_len = len(url)
    if url_len >= 75:
        url_length = -1
    elif url_len >= 54:
        url_length = 0
    else:
        url_length = 1

    # 3. shortining_service: -1 if shortener, 1 if normal
    shortining_service = -1 if is_shortener else 1

    # 4. having_at_symbol: -1 if '@' present, 1 otherwise
    having_at_symbol = -1 if "@" in url else 1

    # 5. double_slash_redirecting: -1 if '//' appears after position 7
    double_slash_redirecting = -1 if url.rfind("//") > 7 else 1

    # 6. prefix_suffix: -1 if '-' in domain or brand typosquatting
    prefix_suffix = -1 if ("-" in domain or bool(impersonated_brand)) else 1

    # 7. having_sub_domain: -1 if excessive subdomains, 0 if 2-3 levels, 1 if 1
    if excessive_subdomains or entropy > 3.8:
        having_sub_domain = -1
    elif len(domain.split('.')) > 2:
        having_sub_domain = 0
    else:
        having_sub_domain = 1

    # 8. sslfinal_state: -1 if suspicious TLD or invalid SSL, 1 if valid
    sslfinal_state = -1 if (suspicious_tld or not ssl_valid) else 1

    # 9. domain_registration_length: -1 if <= 1 year (or zero-day), 1 if > 1 year
    if domain_age_days is not None:
        domain_registration_length = -1 if domain_age_days < 365 else 1
    else:
        domain_registration_length = -1 if suspicious_tld else 1

    # 10. age_of_domain: -1 if < 6 months (<180 days), 1 if >= 6 months
    if domain_age_days is not None:
        age_of_domain = -1 if domain_age_days < 180 else 1
    else:
        age_of_domain = -1 if suspicious_tld else 1

    # 11. dnsrecord: -1 if high-risk zero-day without DNS reputation, 1 otherwise
    dnsrecord = -1 if (suspicious_tld and (domain_age_days is not None and domain_age_days < 14)) else 1

    # 12. web_traffic: -1 if unranked/zero-day, 0 if shortener, 1 if established
    if (domain_age_days is not None and domain_age_days < 30) or suspicious_tld or is_ip:
        web_traffic = -1
    elif is_shortener:
        web_traffic = 0
    else:
        web_traffic = 1

    # Continuous / count metrics for Real URL features (pirocheto/phishing-url schema)
    digits_count = sum(c.isdigit() for c in url)
    ratio_digits = round(digits_count / max(1, len(url)), 4)
    nb_subdomains = max(0, len(domain.split('.')) - 2) if len(domain.split('.')) > 2 else 0

    return {
        # Real URL Schema (17 features)
        "length_url": len(url),
        "length_hostname": len(domain),
        "ip": 1 if is_ip else 0,
        "nb_dots": url.count('.'),
        "nb_hyphens": url.count('-'),
        "nb_at": url.count('@'),
        "nb_slash": url.count('/'),
        "nb_www": 1 if "www" in url.lower() else 0,
        "ratio_digits_url": ratio_digits,
        "nb_subdomains": nb_subdomains,
        "prefix_suffix": 1 if ("-" in domain or bool(impersonated_brand)) else 0,
        "shortening_service": 1 if is_shortener else 0,
        "domain_registration_length": domain_age_days if domain_age_days is not None else (30 if suspicious_tld else 365),
        "domain_age": domain_age_days if domain_age_days is not None else (7 if suspicious_tld else 180),
        "web_traffic": 980000 if (domain_age_days is not None and domain_age_days < 14) or suspicious_tld else 250000,
        "google_index": 1 if (suspicious_tld or is_ip or (domain_age_days is not None and domain_age_days < 14)) else 0,
        "page_rank": 0 if (suspicious_tld or is_ip or (domain_age_days is not None and domain_age_days < 14)) else 5,

        # Legacy UCI Feature Vector Compatibility
        "having_ip_address": having_ip_address,
        "url_length": url_length,
        "shortining_service": shortining_service,
        "having_at_symbol": having_at_symbol,
        "double_slash_redirecting": double_slash_redirecting,
        "sslfinal_state": sslfinal_state,
        "dnsrecord": dnsrecord,
    }


def predict_url_ml_risk(feature_dict: Dict[str, Any]) -> Optional[float]:
    """
    Computes ML-derived probability of phishing (0.0 to 1.0) using trained XGBoost model.
    Returns None if model is not available or if the link is a non-HTTP protocol (e.g. UPI).
    """
    if feature_dict.get("is_upi"):
        return None

    if not ML_MODEL_AVAILABLE or _xgb_model is None or not _feature_names:
        return None

    try:
        raw_vector = extract_uci_feature_vector(feature_dict)
        
        # Build DataFrame in the exact feature order defined in feature_schema.json
        df_row = pd.DataFrame([[raw_vector.get(name, 1) for name in _feature_names]], columns=_feature_names)
        
        # Model output: probability of positive class (1 = Phishing)
        probabilities = _xgb_model.predict_proba(df_row)
        phishing_prob = float(probabilities[0, 1])
        
        return round(phishing_prob, 4)
    except Exception as e:
        logger.error(f"[ThreatScanAI ML] Inference error: {e}")
        return None
