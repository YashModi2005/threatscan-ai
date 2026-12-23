"""
ThreatScanAI: loads the trained URL model and scores links in live scans.
Features come from url_features.extract_features(), the same function the model was trained with.
If the model files are missing or do not match, the app keeps working with its rules only.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

import numpy as np

from app.services.url_features import FEATURE_DESCRIPTIONS, FEATURE_NAMES, extract_features

logger = logging.getLogger("threatscan.url_ml")

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ML_MODELS_DIR = os.path.join(os.path.dirname(BACKEND_DIR), "ml_training", "models")
MODEL_PATH = os.path.join(ML_MODELS_DIR, "url_risk_model.json")
SCHEMA_PATH = os.path.join(ML_MODELS_DIR, "feature_schema.json")

ML_MODEL_AVAILABLE = False
MODEL_METRICS: Dict[str, Any] = {}
_booster = None

try:
    if os.path.exists(MODEL_PATH) and os.path.exists(SCHEMA_PATH):
        import xgboost as xgb

        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            _schema = json.load(f)
        if _schema.get("feature_names") != FEATURE_NAMES:
            raise ValueError("the model was trained with different features; run ml_training/train_url_model.py")
        _booster = xgb.Booster()
        _booster.load_model(MODEL_PATH)
        MODEL_METRICS = _schema.get("metrics", {})
        ML_MODEL_AVAILABLE = True
        print(f"[ThreatScanAI ML] URL Risk XGBoost Model online (test accuracy: {MODEL_METRICS.get('accuracy', 0) * 100:.1f}%)")
    else:
        print("[ThreatScanAI ML] Notice: Model files not found. Operating in heuristic-only mode.")
except Exception as e:
    logger.warning(f"[ThreatScanAI ML] Failed to initialize XGBoost model: {e}")
    print(f"[ThreatScanAI ML] Warning: Model loader exception ({e}). Falling back to heuristics.")
    _booster = None


def predict_url_ml_risk(link: Dict[str, Any]) -> Optional[float]:
    """Probability (0.0 to 1.0) that a link is phishing, or None when the model cannot judge it (UPI, no model)."""
    result = explain_url_ml_risk(link, top=0)
    return result["probability"] if result else None


def explain_url_ml_risk(link: Dict[str, Any], top: int = 3) -> Optional[Dict[str, Any]]:
    """The probability plus the features that pushed it up or down most, from the model's own SHAP values."""
    if link.get("is_upi") or _booster is None:
        return None
    try:
        features = extract_features(str(link.get("url") or ""))
        row = xgb.DMatrix(np.array([[features[n] for n in FEATURE_NAMES]]), feature_names=FEATURE_NAMES)
        probability = float(_booster.predict(row)[0])
        reasons: List[str] = []
        if top:
            shap_values = _booster.predict(row, pred_contribs=True)[0][:-1]  # last column is the base value
            direction = 1 if probability >= 0.5 else -1
            order = np.argsort(-direction * shap_values)[:top]
            reasons = [FEATURE_DESCRIPTIONS[FEATURE_NAMES[i]] for i in order if direction * shap_values[i] > 0]
        return {"probability": round(probability, 4), "reasons": reasons}
    except Exception as e:
        logger.error(f"[ThreatScanAI ML] Inference error: {e}")
        return None
